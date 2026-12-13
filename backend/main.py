from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from backend.auth import current_email, current_user
from backend.db import auth_client, supabase
from backend.matching.combine import match_score, top_matches
from backend.matching.text import embed_profiles
from backend.models import ProfileIn

app = FastAPI(title="Roommate Matcher API")


class EmailIn(BaseModel):
    email: str


class VerifyIn(BaseModel):
    email: str
    code: str


class FeedbackIn(BaseModel):
    rating: Literal[1, -1]   # 1 = 👍, -1 = 👎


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


# ---------- Connection helpers ----------

def connections_for(email: str):
    """Who I've asked to connect with, and who has asked me."""
    sent = {r["target_email"] for r in supabase.table("connections")
            .select("target_email").eq("requester_email", email).execute().data}
    received = {r["requester_email"] for r in supabase.table("connections")
                .select("requester_email").eq("target_email", email).execute().data}
    return sent, received


def status_of(other: str, sent: set, received: set):
    if other in sent and other in received:
        return "mutual"
    if other in sent:
        return "sent"
    if other in received:
        return "received"
    return None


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
def delete_my_profile(user=Depends(current_user)):
    email = user.email.lower()
    # Deleting the profile also removes connections and feedback (on delete cascade)
    supabase.table("profiles").delete().eq("email", email).execute()
    # Remove the sign-in account too, so nothing about this person is left
    supabase.auth.admin.delete_user(user.id)
    return {"deleted": True}


@app.get("/me/matches")
def my_matches(k: int = 5, email: str = Depends(current_email)):
    profiles = supabase.table("profiles").select("*").execute().data
    me = next((p for p in profiles if p["email"] == email), None)
    if me is None:
        raise HTTPException(status_code=404, detail="Profile not found")

    matches = top_matches(me, profiles, k)
    sent, received = connections_for(email)
    email_by_id = {p["id"]: p["email"] for p in profiles}
    my_ratings = {r["rated_email"]: r["rating"] for r in supabase.table("feedback")
                  .select("rated_email,rating").eq("rater_email", email).execute().data}

    for m in matches:
        other = email_by_id[m["id"]]
        m["status"] = status_of(other, sent, received)
        m["contact"] = other if m["status"] == "mutual" else None   # only revealed when mutual
        m["my_rating"] = my_ratings.get(other)
    return matches


@app.post("/me/connect/{profile_id}")
def connect(profile_id: str, email: str = Depends(current_email)):
    target = supabase.table("profiles").select("email").eq("id", profile_id).execute().data
    if not target:
        raise HTTPException(status_code=404, detail="That student no longer exists")
    target_email = target[0]["email"]
    if target_email == email:
        raise HTTPException(status_code=400, detail="You can't connect with yourself")
    if not supabase.table("profiles").select("email").eq("email", email).execute().data:
        raise HTTPException(status_code=404, detail="Fill in the questionnaire first")

    supabase.table("connections").upsert(
        {"requester_email": email, "target_email": target_email},
        on_conflict="requester_email,target_email").execute()

    sent, received = connections_for(email)
    status = status_of(target_email, sent, received)
    return {"status": status, "contact": target_email if status == "mutual" else None}


@app.get("/me/connections")
def my_connections(email: str = Depends(current_email)):
    sent, received = connections_for(email)
    result = {"mutual": [], "received": [], "sent": []}
    others = sent | received
    if not others:
        return result
    rows = (supabase.table("profiles").select("id,email,name,year")
            .in_("email", list(others)).execute().data)
    for p in rows:
        s = status_of(p["email"], sent, received)
        item = {"id": p["id"], "name": p["name"], "year": p["year"]}
        if s == "mutual":
            item["contact"] = p["email"]
        result[s].append(item)
    return result


@app.post("/me/feedback/{profile_id}")
def give_feedback(profile_id: str, body: FeedbackIn, email: str = Depends(current_email)):
    me = supabase.table("profiles").select("*").eq("email", email).execute().data
    other = supabase.table("profiles").select("*").eq("id", profile_id).execute().data
    if not me or not other:
        raise HTTPException(status_code=404, detail="Profile not found")
    me, other = me[0], other[0]

    # Recompute the scores on the server (never trust scores sent by the browser)
    score, structured, text = match_score(me, other, embed_profiles([me, other]))

    supabase.table("feedback").upsert({
        "rater_email": email,
        "rated_email": other["email"],
        "rating": body.rating,
        "score": score,
        "structured": structured,
        "text_score": text,
    }, on_conflict="rater_email,rated_email").execute()
    return {"saved": True}