from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer


@lru_cache(maxsize=1)
def get_model():
    # Loaded once, then reused. The first run downloads ~90MB.
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed_profiles(profiles: list[dict]) -> dict:
    """Embed every profile's two text answers in one batch."""
    model = get_model()
    about = [(p.get("about_me") or "").strip() for p in profiles]
    ideal = [(p.get("ideal_roommate") or "").strip() for p in profiles]
    about_vecs = model.encode(about, normalize_embeddings=True)
    ideal_vecs = model.encode(ideal, normalize_embeddings=True)
    return {
        p["email"]: {
            "about": about_vecs[i] if about[i] else None,
            "ideal": ideal_vecs[i] if ideal[i] else None,
        }
        for i, p in enumerate(profiles)
    }


def text_score(a: dict, b: dict, emb: dict) -> float | None:
    """Cross-similarity: A's ideal vs B's about, and B's ideal vs A's about."""
    ea, eb = emb[a["email"]], emb[b["email"]]
    sims = []
    if ea["ideal"] is not None and eb["about"] is not None:
        sims.append(float(np.dot(ea["ideal"], eb["about"])))
    if eb["ideal"] is not None and ea["about"] is not None:
        sims.append(float(np.dot(eb["ideal"], ea["about"])))
    if not sims:
        return None
    return max(0.0, min(1.0, sum(sims) / len(sims)))