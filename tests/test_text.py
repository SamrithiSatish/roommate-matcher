from backend.matching.text import embed_profiles, text_score


def test_text_score_prefers_relevant_match():
    a = {"email": "a", "about_me": "I sleep early and keep my room spotless.",
         "ideal_roommate": "Someone quiet who goes to bed early."}
    good = {"email": "g", "about_me": "I'm asleep by 10:30pm and very quiet.",
            "ideal_roommate": "Someone tidy who sleeps early."}
    bad = {"email": "b", "about_me": "I party late and have friends over every night.",
           "ideal_roommate": "Someone who loves loud music."}
    emb = embed_profiles([a, good, bad])
    assert text_score(a, good, emb) > text_score(a, bad, emb)


def test_blank_text_returns_none():
    a = {"email": "a", "about_me": "", "ideal_roommate": ""}
    b = {"email": "b", "about_me": "", "ideal_roommate": ""}
    assert text_score(a, b, embed_profiles([a, b])) is None
    