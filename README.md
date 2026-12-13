# 🏠 NTU Roommate Matcher

A web app that helps NTU hall residents find compatible roommates before hall applications. Students fill in a 3-minute lifestyle questionnaire, sign in with their NTU email, and get their top matches, with an explanation of **why** each person is a good fit.

**Live app:** https://roommate-matcher-efvtfhszt7z9wymhejw5ux.streamlit.app
**API docs:** https://roommate-matcher-1b7s.onrender.com/docs

> Student-built pilot project. Not affiliated with NTU or the Office of Housing & Hospitality Services.

---

## Screenshots

| Questionnaire | My matches | Connections |
|---|---|---|
| ![Questionnaire](docs/questionnaire.png) | ![Matches](docs/matches.png) | ![Connections](docs/connections.png) |

---

## Features

- **NTU-only sign-in.** Email one-time codes, restricted to `@e.ntu.edu.sg` addresses.
- **Hybrid matching.** Lifestyle scoring combined with text-embedding similarity on free-text answers.
- **Explainable results.** Each match shows its top agreements and clashes ("✅ Similar bedtime · ⚠️ They have guests more often").
- **Global pairing.** Maximum-weight graph matching finds the best set of pairs across everyone, not just each person's own top pick.
- **Mutual opt-in.** Contact details are revealed only when both students choose to connect.
- **Feedback loop.** 👍/👎 ratings are stored with the scores at rating time, to train better weights later.
- **Privacy by design.** One-click deletion of profile, connections, ratings and sign-in account.

---

## How the matching works

```mermaid
flowchart LR
    A[Profiles] --> B{Hard filters<br/>room gender, smoking}
    B -->|compatible| C[Structured score<br/>7 lifestyle answers]
    B -->|compatible| D[Text score<br/>MiniLM embeddings]
    C --> E[Combined score<br/>0.7 structured + 0.3 text]
    D --> E
    E --> F[Top 5 matches<br/>+ explanations]
    E --> G[Max-weight matching<br/>best pairs overall]
```

1. **Hard filters.** Pairs with a different room gender, or a smoker paired with someone who isn't OK with smoking, are never matched.
2. **Structured score.** Each of 7 answers (bedtime, wake time, tidiness, noise, guests, studying in the room, air-con) is on a 1–5 scale. Per-question similarity is `(1 − |a − b| / 4)²`. The **square makes big gaps much worse than small ones**, so a 9pm sleeper and a 2am sleeper can't be "averaged away" by agreeing on everything else. Similarities are weighted by what *each* person said matters to them, computed in both directions (A→B and B→A) and combined with a **geometric mean**, which penalises one-sided matches.
3. **Text score.** Each student's *"ideal roommate"* text is compared with the other's *"about me"* text, in both directions, using `all-MiniLM-L6-v2` sentence embeddings (via ONNX Runtime). The scores are rescaled from their typical cosine range onto 0–1.
4. **Combined score.** `0.7 × structured + 0.3 × text`. The sliders carry most of the signal, and the text breaks ties and captures things the sliders miss.
5. **Pairing.** Students are nodes in a graph, compatible pairs are edges weighted by their combined score, and **maximum-weight matching** (NetworkX) finds the pairing with the highest total compatibility.

### Results (200 synthetic profiles)

| Pairing method | Average pair score | Worst pair score |
|---|---|---|
| Greedy (take the best remaining pair) | 0.680 | 0.380 |
| **Maximum-weight matching** | **0.690** | **0.521** |

Maximum-weight matching improved the **worst-case pair by 37%** at almost the same average. In other words, nobody gets left with a bad match at the end.

*Results on real users will be added after the January pilot.*

---

## Architecture

```mermaid
flowchart LR
    U[Student's browser] --> S[Streamlit frontend<br/>Streamlit Community Cloud]
    S -->|HTTPS + access token| F[FastAPI backend<br/>Docker on Render]
    F --> DB[(Supabase Postgres)]
    F --> AUTH[Supabase Auth]
    AUTH --> MAIL[Brevo SMTP<br/>sign-in codes]
```

- **Frontend:** Streamlit (multi-page: Questionnaire, My matches, Connections, Privacy)
- **Backend:** FastAPI, Pydantic validation, NetworkX, fastembed (ONNX Runtime)
- **Database and auth:** Supabase (Postgres, email one-time-code sign-in, row-level security enabled)
- **Email:** Brevo SMTP
- **Deployment:** Docker on Render (backend), Streamlit Community Cloud (frontend)
- **Testing:** pytest (13 tests covering scoring, embeddings, explanations and pairing)

### Engineering notes

- **Identity comes from the token, not the request.** Every `/me/...` endpoint reads the user's email from their verified access token, so nobody can view or change another student's data by changing a URL.
- **Scores are recomputed on the server** when feedback is saved; scores sent by the browser are never trusted.
- **Memory.** Replaced PyTorch (`sentence-transformers`) with ONNX Runtime (`fastembed`), using the same model, so the backend fits in a 512 MB free-tier container. Embeddings are cached in memory, so each student's text is embedded once.
- **Data integrity.** Connections and feedback use foreign keys with `ON DELETE CASCADE`, so deleting a profile removes everything linked to it.

---

## Project structure

```
backend/
  main.py            API endpoints (auth, profiles, matches, connections, feedback)
  auth.py            reads the signed-in user from the access token
  db.py              Supabase clients
  models.py          request validation (Pydantic)
  matching/
    structured.py    hard filters + nonlinear weighted lifestyle score
    text.py          embeddings + text similarity
    combine.py       combined score + top-k matches
    explain.py       "why you matched" agreements and clashes
    pairing.py       maximum-weight matching + greedy baseline
frontend/
  app.py             page navigation
  questionnaire.py   sign-in + questionnaire + delete my data
  pages/             My matches, Connections
  privacy.py         privacy notice
scripts/             fake data generator, match explorer, pairing report
tests/               pytest suite
Dockerfile           backend container
```

---

## Running locally

```bash
git clone https://github.com/SamrithiSatish/roommate-matcher.git
cd roommate-matcher
python3 -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
```

Create a `.env` file:
```
SUPABASE_URL=...
SUPABASE_KEY=...               # secret key (server only)
SUPABASE_PUBLISHABLE_KEY=...   # publishable key (sign-in)
```

Run the backend and the frontend in two terminals:
```bash
uvicorn backend.main:app --reload
streamlit run frontend/app.py
```

Tests and scripts:
```bash
pytest -v
python -m scripts.seed_fake        # 200 synthetic profiles
python -m scripts.pairing_report   # greedy vs optimal pairing
```

---

## Roadmap

- [ ] January pilot with NTU hall residents
- [ ] Train matching weights from 👍/👎 feedback and connection requests (logistic regression), and compare against the hand-tuned weights
- [ ] Store embeddings in Postgres (pgvector) instead of an in-memory cache
- [ ] Custom email domain for better sign-in email delivery

---

## Privacy

See the **Privacy** page in the app. In short: data is used only for matching, emails are shared only on mutual opt-in, and students can delete everything at any time.