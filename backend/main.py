from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from backend.auth import current_email
from backend.db import auth_client, supabase
from backend.matching.combine import top_matches
from backend.models import ProfileIn

app = FastAPI(title="Roommate Matcher API")


class EmailIn(BaseModel):
    email: str


class VerifyIn(BaseModel):
    email: str
    code: str


def ntu_only(email: str) -> str:
    email = email.strip().lower()
    if not email.endswith("@e.ntu.edu.sg"):
        raise HTTPException(status_code=400, detail="Please use your NTU email (@e.ntu.edu.sg)")
    return email


@app.get("/health")
def health():
    return {"status": "ok"}


# ---------- Sign-in ----------

@app.post("/auth/send-code")
def send_code(body: EmailIn):
    email = ntu_only(body.email)
    try:
        auth_client().auth.sign_in_with_otp({"email": email})
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Couldn't send code: {e}")
    return {"sent": True}


@app.post("/auth/verify")
def verify_code(body: VerifyIn):
    email = ntu_only(body.email)
    try:
        res = auth_client().auth.verify_otp(
            {"email": email, "token": body.code.strip(), "type": "email"})
    except Exception:
        raise HTTPException(status_code=401, detail="Wrong or expired code")
    return {"access_token": res.session.access_token, "email": email}


# ---------- Signed-in users only ----------

@app.post("/me/profile")
def save_my_profile(profile: ProfileIn, email: str = Depends(current_email)):
    data = profile.model_dump()
    data["email"] = email                      # always the signed-in user
    res = supabase.table("profiles").upsert(data, on_conflict="email").execute()
    return res.data[0]


@app.get("/me/profile")
def get_my_profile(email: str = Depends(current_email)):
    res = supabase.table("profiles").select("*").eq("email", email).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return res.data[0]


@app.delete("/me/profile")
def delete_my_profile(email: str = Depends(current_email)):
    supabase.table("profiles").delete().eq("email", email).execute()
    return {"deleted": True}


@app.get("/me/matches")
def my_matches(k: int = 5, email: str = Depends(current_email)):
    profiles = supabase.table("profiles").select("*").execute().data
    me = next((p for p in profiles if p["email"] == email), None)
    if me is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return top_matches(me, profiles, k)