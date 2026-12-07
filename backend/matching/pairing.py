import networkx as nx
from backend.matching.structured import compatible
from backend.matching.combine import match_score
from backend.matching.text import embed_profiles

MIN_SCORE = 0.35   # don't pair people below this, even if it leaves them unpaired


def build_graph(profiles: list[dict], min_score: float = MIN_SCORE) -> nx.Graph:
    emb = embed_profiles(profiles)
    G = nx.Graph()
    G.add_nodes_from(p["email"] for p in profiles)
    for i, a in enumerate(profiles):
        for b in profiles[i + 1:]:
            if compatible(a, b):
                score, _, _ = match_score(a, b, emb)
                if score >= min_score:
                    G.add_edge(a["email"], b["email"], weight=score)
    return G


def optimal_pairs(G: nx.Graph) -> list[tuple]:
    """Maximum-weight matching: the best total score across everyone."""
    return [(a, b, G[a][b]["weight"]) for a, b in nx.max_weight_matching(G)]


def greedy_pairs(G: nx.Graph) -> list[tuple]:
    """Baseline: repeatedly take the highest-scoring remaining pair."""
    edges = sorted(G.edges(data="weight"), key=lambda e: e[2], reverse=True)
    used, pairs = set(), []
    for a, b, w in edges:
        if a not in used and b not in used:
            pairs.append((a, b, w))
            used.update([a, b])
    return pairs