from backend.matching.explain import explain
from backend.models import SCORED


def make(**overrides):
    p = {**{k: 3 for k in SCORED}, "importance": {k: 2 for k in SCORED}}
    p.update(overrides)
    return p


def test_identical_has_no_clashes():
    result = explain(make(), make())
    assert result["clashes"] == []
    assert len(result["agreements"]) == 3


def test_big_bedtime_gap_is_a_clash_with_direction():
    me = make(bedtime=1, importance={k: 1 for k in SCORED} | {"bedtime": 3})
    them = make(bedtime=5)
    assert explain(me, them)["clashes"][0] == "They go to bed later"


def test_agreements_prioritise_what_i_care_about():
    me = make(importance={k: 1 for k in SCORED} | {"cleanliness": 3})
    assert explain(me, make())["agreements"][0] == "Similar tidiness"