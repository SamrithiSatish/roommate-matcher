import networkx as nx
from backend.matching.pairing import optimal_pairs, greedy_pairs


def total(pairs):
    return sum(w for _, _, w in pairs)


def test_optimal_beats_greedy_on_tricky_case():
    # Greedy grabs A-B (0.9) and is left with C-D (0.1): total 1.0
    # Optimal picks A-C + B-D: total 1.6
    G = nx.Graph()
    G.add_weighted_edges_from([("A", "B", 0.9), ("A", "C", 0.8),
                               ("B", "D", 0.8), ("C", "D", 0.1)])
    assert round(total(greedy_pairs(G)), 2) == 1.0
    assert round(total(optimal_pairs(G)), 2) == 1.6


def test_nobody_is_paired_twice():
    G = nx.complete_graph(6)
    nx.set_edge_attributes(G, 0.5, "weight")
    people = [p for a, b, _ in optimal_pairs(G) for p in (a, b)]
    assert len(people) == len(set(people)) == 6