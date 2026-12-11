from typing import Literal
from pydantic import BaseModel, Field, field_validator

SCORED = ["bedtime", "waketime", "cleanliness", "noise", "guests", "study_in_room", "aircon"]

class ProfileIn(BaseModel):
    email: str | None = None   # filled in from the sign-in, not the form
    name: str = Field(min_length=1, max_length=80)
    year: int = Field(ge=1, le=5)
    room_gender: Literal["male", "female"]
    halls: list[str] = []
    smoker: bool
    ok_with_smoker: bool
    bedtime: int = Field(ge=1, le=5)
    waketime: int = Field(ge=1, le=5)
    cleanliness: int = Field(ge=1, le=5)
    noise: int = Field(ge=1, le=5)
    guests: int = Field(ge=1, le=5)
    study_in_room: int = Field(ge=1, le=5)
    aircon: int = Field(ge=1, le=5)
    importance: dict[str, int]          # e.g. {"bedtime": 3, "noise": 1, ...}
    about_me: str = Field(default="", max_length=1000)
    ideal_roommate: str = Field(default="", max_length=1000)
    consent: bool

    @field_validator("email")
    @classmethod
    def ntu_email_only(cls, v: str) -> str:
        v = v.strip().lower()
        if not v.endswith("@e.ntu.edu.sg"):
            raise ValueError("Please use your NTU email (@e.ntu.edu.sg)")
        return v

    @field_validator("importance")
    @classmethod
    def check_importance(cls, v: dict) -> dict:
        for key in SCORED:
            if v.get(key) not in (1, 2, 3):
                raise ValueError(f"importance['{key}'] must be 1, 2 or 3")
        return {k: v[k] for k in SCORED}

    @field_validator("consent")
    @classmethod
    def must_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Consent is required to join")
        return v