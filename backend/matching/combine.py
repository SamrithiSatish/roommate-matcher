from backend.matching.structured import compatible, structured_score
from backend.matching.text import embed_profiles, text_score
from backend.matching.explain import explain

W_STRUCT, W_TEXT = 0.7, 0.3        # sliders matter more; text breaks ties
TEXT_LOW, TEXT_HIGH = 0.15, 0.65   # typical cosine range for this model


def rescale_text(t: float) -> float:
    """Stretch the bunched-up cosine scores onto 0-1."""
    return min(1.0, max(0.0, (t - TEXT_LOW) / (TEXT_HIGH - TEXT_LOW)))


def match_score(a: dict, b: dict, emb: dict):
    s = structured_score(a, b)
    t = text_score(a, b, emb)
    if t is None:                       # no text: use structured only
        return s, s, None
    t = rescale_text(t)
    return W_STRUCT * s + W_TEXT * t, s, t


def top_matches(me: dict, profiles: list[dict], k: int = 5) -> list[dict]:
    emb = embed_profiles(profiles)
    results = []
    for p in profiles:
        if not compatible(me, p):
            continue
        total, s, t = match_score(me, p, emb)
        results.append({
            "id": p["id"],              # no email: contact is shared only on mutual opt-in
            "name": p["name"],
            "year": p["year"],
            "about_me": p["about_me"],
            "score": round(total, 3),
            "structured": round(s, 3),
            "text": None if t is None else round(t, 3),
            "why": explain(me, p),
        })
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:k]