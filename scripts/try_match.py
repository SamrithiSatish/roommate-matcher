import sys
from backend.db import supabase
from backend.matching.structured import compatible, structured_score
from backend.matching.text import embed_profiles, text_score

email = sys.argv[1] if len(sys.argv) > 1 else "fake_000@e.ntu.edu.sg"
profiles = supabase.table("profiles").select("*").execute().data
me = next(p for p in profiles if p["email"] == email)
emb = embed_profiles(profiles)

rows = []
for p in profiles:
    if compatible(me, p):
        rows.append((structured_score(me, p), text_score(me, p, emb), p))
rows.sort(key=lambda r: r[0], reverse=True)

print(f"\n{me['name']}: {me['about_me']}\nWants: {me['ideal_roommate']}\n")
print("struct  text   match")
for s, t, p in rows[:8]:
    t_str = f"{t:.2f}" if t is not None else " -- "
    print(f"{s:.2f}    {t_str}   {p['name']}: {p['about_me'][:70]}...")