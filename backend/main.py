from fastapi import FastAPI, HTTPException
from backend.db import supabase
from backend.models import ProfileIn
from backend.matching.combine import top_matches

app = FastAPI(title="Roommate Matcher API")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/profiles")
def save_profile(profile: ProfileIn):
    # upsert = create a new profile, or update it if this email already exists
    res = supabase.table("profiles").upsert(profile.model_dump(), on_conflict="email").execute()
    return res.data[0]

@app.get("/profiles/{email}")
def get_profile(email: str):
    res = supabase.table("profiles").select("*").eq("email", email.lower()).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return res.data[0]

@app.delete("/profiles/{email}")
def delete_profile(email: str):
    res = supabase.table("profiles").delete().eq("email", email.lower()).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"deleted": email}

@app.get("/matches/{email}")
def get_matches(email: str, k: int = 5):
    profiles = supabase.table("profiles").select("*").execute().data
    me = next((p for p in profiles if p["email"] == email.lower()), None)
    if me is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return top_matches(me, profiles, k)