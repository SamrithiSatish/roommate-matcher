from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from backend.db import supabase

bearer = HTTPBearer(auto_error=False)


def current_email(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    """Reads the signed-in user's email from their access token."""
    if creds is None:
        raise HTTPException(status_code=401, detail="Please sign in")
    try:
        user = supabase.auth.get_user(creds.credentials).user
    except Exception:
        raise HTTPException(status_code=401, detail="Session expired. Please sign in again")
    if not user or not user.email:
        raise HTTPException(status_code=401, detail="Please sign in")
    return user.email.lower()