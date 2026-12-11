import os
from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"   # same model as before
CACHE_DIR = os.getenv("MODEL_CACHE", "models")

_vectors: dict[str, np.ndarray] = {}   # text -> embedding, reused between requests


@lru_cache(maxsize=1)
def get_model():
    return TextEmbedding(MODEL_NAME, cache_dir=CACHE_DIR)


def _embed(texts: list[str]) -> list:
    """Embed only texts we haven't seen before; reuse the rest."""
    missing = [t for t in set(texts) if t and t not in _vectors]
    if missing:
        for t, v in zip(missing, get_model().embed(missing)):
            _vectors[t] = v / np.linalg.norm(v)
    return [_vectors.get(t) if t else None for t in texts]


def embed_profiles(profiles: list[dict]) -> dict:
    about = [(p.get("about_me") or "").strip() for p in profiles]
    ideal = [(p.get("ideal_roommate") or "").strip() for p in profiles]
    about_vecs, ideal_vecs = _embed(about), _embed(ideal)
    return {
        p["email"]: {"about": about_vecs[i], "ideal": ideal_vecs[i]}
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