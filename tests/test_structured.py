from backend.matching.structured import compatible, directional_score, structured_score
from backend.models import SCORED


def make(**overrides):
    p = {"email": "a@e.ntu.edu.sg", "room_gender": "female",
         "smoker": False, "ok_with_smoker": False,
         **{k: 3 for k in SCORED},
         "importance": {k: 2 for k in SCORED}}
    p.update(overrides)
    return p


def test_identical_profiles_score_1():
    a, b = make(), make(email="b@e.ntu.edu.sg")
    assert structured_score(a, b) == 1.0


def test_opposite_profiles_score_0():
    a = make(**{k: 1 for k in SCORED})
    b = make(email="b@e.ntu.edu.sg", **{k: 5 for k in SCORED})
    assert structured_score(a, b) == 0.0


def test_different_gender_incompatible():
    assert not compatible(make(), make(email="b@e.ntu.edu.sg", room_gender="male"))


def test_smoker_rules():
    smoker = make(email="b@e.ntu.edu.sg", smoker=True, ok_with_smoker=True)
    assert not compatible(make(ok_with_smoker=False), smoker)
    assert compatible(make(ok_with_smoker=True), smoker)


def test_same_person_incompatible():
    assert not compatible(make(), make())


def test_importance_changes_direction():
    # A cares only about bedtime (same), B cares only about cleanliness (very different)
    a = make(importance={k: 1 for k in SCORED} | {"bedtime": 3}, cleanliness=1)
    b = make(email="b@e.ntu.edu.sg", importance={k: 1 for k in SCORED} | {"cleanliness": 3},
             cleanliness=5)
    assert directional_score(a, b) > directional_score(b, a)