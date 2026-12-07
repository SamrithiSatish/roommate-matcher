from backend.models import SCORED

AGREE = {
    "bedtime": "Similar bedtime",
    "waketime": "Similar wake-up time",
    "cleanliness": "Similar tidiness",
    "noise": "Similar noise preferences",
    "guests": "Similar views on guests",
    "study_in_room": "Similar study habits",
    "aircon": "Similar air-con preference",
}
# What it means when THEIR answer is higher or lower than YOURS on the 1-5 scale
HIGHER = {
    "bedtime": "They go to bed later",
    "waketime": "They wake up later",
    "cleanliness": "They're tidier than you",
    "noise": "They're more relaxed about noise",
    "guests": "They have guests more often",
    "study_in_room": "They study in the room more",
    "aircon": "They prefer it warmer",
}
LOWER = {
    "bedtime": "They go to bed earlier",
    "waketime": "They wake up earlier",
    "cleanliness": "They're less tidy than you",
    "noise": "They need more quiet",
    "guests": "They have guests less often",
    "study_in_room": "They study in the room less",
    "aircon": "They prefer it cooler",
}


def explain(me: dict, other: dict) -> dict:
    """Why `other` matches `me`, from `me`'s point of view."""
    traits = [(k, me["importance"][k], other[k] - me[k]) for k in SCORED]

    agreements = [t for t in traits if abs(t[2]) <= 1]
    agreements.sort(key=lambda t: (t[1], -abs(t[2])), reverse=True)

    clashes = [t for t in traits if abs(t[2]) >= 2]
    clashes.sort(key=lambda t: t[1] * abs(t[2]), reverse=True)

    return {
        "agreements": [AGREE[k] for k, _, _ in agreements[:3]],
        "clashes": [(HIGHER if diff > 0 else LOWER)[k] for k, _, diff in clashes[:2]],
    }