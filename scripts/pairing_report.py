from backend.db import supabase
from backend.matching.pairing import build_graph, optimal_pairs, greedy_pairs

profiles = supabase.table("profiles").select("*").execute().data
G = build_graph(profiles)
names = {p["email"]: p["name"] for p in profiles}

for label, pairs in [("Greedy", greedy_pairs(G)), ("Optimal", optimal_pairs(G))]:
    scores = [w for _, _, w in pairs]
    paired = 2 * len(pairs)
    print(f"\n{label}: {len(pairs)} pairs, {len(profiles) - paired} unpaired")
    print(f"  average score: {sum(scores) / len(scores):.3f}")
    print(f"  worst pair:    {min(scores):.3f}")

print("\nTop 5 optimal pairs:")
for a, b, w in sorted(optimal_pairs(G), key=lambda p: p[2], reverse=True)[:5]:
    print(f"  {w:.2f}  {names[a]} + {names[b]}")