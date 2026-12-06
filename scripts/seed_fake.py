import random
from faker import Faker
from backend.db import supabase
from backend.models import ProfileIn, SCORED

fake = Faker()
random.seed(42)          # same fake data every run

HALLS = [f"Hall {i}" for i in range(1, 17)] + [
    "Crescent", "Pioneer", "Binjai", "Tanjong", "Banyan", "Tamarind", "Saraca",
]

BED = {1: "I'm usually asleep before 11pm", 2: "I sleep around 11:30pm",
       3: "I go to bed around midnight to 1am", 4: "I often stay up until 2am",
       5: "I'm a night owl and regularly up past 2am"}
CLEAN = {1: "My space gets pretty messy", 2: "I'm a bit messy but tidy up weekly",
         3: "I keep things reasonably neat", 4: "I like my room tidy",
         5: "I'm very particular about cleanliness"}
STUDY = {1: "I always study in the library", 2: "I mostly study outside my room",
         3: "I study both in my room and outside", 4: "I mostly study in my room",
         5: "I study in my room almost all the time"}
SOCIAL = {1: "I prefer a quiet room and rarely have guests",
          2: "I'm fairly quiet and occasionally have a friend over",
          3: "I'm social but respect quiet hours",
          4: "I like having friends over and playing music",
          5: "My room is usually the hangout spot"}
IDEAL = {"bedtime": "someone with a similar sleep schedule",
         "waketime": "someone who wakes up around the same time as me",
         "cleanliness": "someone who keeps shared space clean",
         "noise": "someone respectful about noise",
         "guests": "someone okay with my approach to having guests",
         "study_in_room": "someone who respects study time in the room",
         "aircon": "someone with similar air-con preferences"}


def clamp(x):
    return max(1, min(5, x))


def make_profile(i):
    bedtime = random.randint(1, 5)
    waketime = clamp(bedtime + random.choice([-1, 0, 0, 1]))
    cleanliness = random.choices([1, 2, 3, 4, 5], weights=[1, 2, 4, 4, 2])[0]
    noise = random.randint(1, 5)
    guests = clamp(noise + random.choice([-1, 0, 1]))
    study = random.randint(1, 5)
    aircon = random.randint(1, 5)
    importance = {k: random.randint(1, 3) for k in SCORED}
    smoker = random.random() < 0.05
    top_two = sorted(importance, key=importance.get, reverse=True)[:2]

    data = {
        "email": f"fake_{i:03d}@e.ntu.edu.sg",
        "name": fake.first_name(),
        "year": random.choice([1, 1, 2, 2, 3, 4]),
        "room_gender": random.choice(["female", "male"]),
        "halls": random.choice([[], [random.choice(HALLS)]]),
        "smoker": smoker,
        "ok_with_smoker": smoker or random.random() < 0.15,
        "bedtime": bedtime, "waketime": waketime, "cleanliness": cleanliness,
        "noise": noise, "guests": guests, "study_in_room": study, "aircon": aircon,
        "importance": importance,
        "about_me": f"{BED[bedtime]}. {CLEAN[cleanliness]}. {STUDY[study]}. {SOCIAL[guests]}.",
        "ideal_roommate": f"I'd like {IDEAL[top_two[0]]} and {IDEAL[top_two[1]]}.",
        "consent": True,
    }
    return ProfileIn(**data).model_dump()   # validate with the same rules as real users


if __name__ == "__main__":
    rows = [make_profile(i) for i in range(200)]
    supabase.table("profiles").upsert(rows, on_conflict="email").execute()
    print(f"Inserted {len(rows)} fake profiles ✅")