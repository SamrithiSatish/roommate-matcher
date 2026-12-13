import streamlit as st
from auth_ui import api, require_login

IMPORTANCE = ["Not much", "Somewhat", "A lot"]
HALLS = [f"Hall {i}" for i in range(1, 17)] + [
    "Crescent", "Pioneer", "Binjai", "Tanjong", "Banyan", "Tamarind", "Saraca",
]

st.set_page_config(page_title="NTU Roommate Matcher", page_icon="🏠")
st.title("🏠 NTU Roommate Matcher")
st.caption("About 3 minutes. Your answers are only used to suggest compatible roommates.")

email = require_login()


def scaled_question(label, options, key):
    """Returns (answer 1-5, importance 1-3)."""
    choice = st.select_slider(label, options=options, key=key)
    imp = st.radio("How much does this matter to you?", IMPORTANCE,
                   index=1, horizontal=True, key=f"{key}_imp")
    st.divider()
    return options.index(choice) + 1, IMPORTANCE.index(imp) + 1


with st.form("profile_form"):
    st.subheader("About you")
    name = st.text_input("Name")
    year = st.selectbox("Year of study", [1, 2, 3, 4, 5])
    room_gender = st.radio("Room gender", ["female", "male"], horizontal=True)

    hall_choice = st.selectbox("Current hall (optional)", ["—"] + HALLS)
    halls = [] if hall_choice == "—" else [hall_choice]

    smoker = st.radio("Do you smoke or vape?", ["No", "Yes"], horizontal=True) == "Yes"
    ok_with_smoker = st.radio("OK living with someone who smokes or vapes?",
                              ["No", "Yes"], horizontal=True) == "Yes"

    st.subheader("Lifestyle")
    bedtime, i_bed = scaled_question("Usual bedtime",
        ["Before 11pm", "11pm–12am", "12–1am", "1–2am", "After 2am"], "bedtime")
    waketime, i_wake = scaled_question("Usual wake time",
        ["Before 7am", "7–8am", "8–9am", "9–11am", "After 11am"], "waketime")
    cleanliness, i_clean = scaled_question("How tidy do you keep your space?",
        ["Messy", "A bit messy", "Average", "Tidy", "Spotless"], "cleanliness")
    noise, i_noise = scaled_question("Noise in the room (music, calls, gaming)",
        ["Need silence", "Mostly quiet", "Some noise OK", "Noise is fine", "Don't mind at all"], "noise")
    guests, i_guests = scaled_question("How often do friends visit your room?",
        ["Never", "Rarely", "Sometimes", "Often", "Most days"], "guests")
    study, i_study = scaled_question("Where do you usually study?",
        ["Always elsewhere", "Mostly elsewhere", "Mix", "Mostly in room", "Always in room"], "study")
    aircon, i_aircon = scaled_question("Preferred air-con setting",
        ["≤22°C", "23–24°C", "25–26°C", "≥27°C", "Fan only"], "aircon")

    st.subheader("In your own words")
    about_me = st.text_area("Describe your daily routine and habits (2–3 sentences)")
    ideal = st.text_area("Describe your ideal roommate (2–3 sentences)")

    consent = st.checkbox("I agree my answers are used only to suggest roommate matches, "
                          "and I can delete my data at any time.")
    submitted = st.form_submit_button("Save my profile")

if submitted:
    payload = {
        "name": name, "year": year, "room_gender": room_gender,
        "halls": halls, "smoker": smoker, "ok_with_smoker": ok_with_smoker,
        "bedtime": bedtime, "waketime": waketime, "cleanliness": cleanliness,
        "noise": noise, "guests": guests, "study_in_room": study, "aircon": aircon,
        "importance": {"bedtime": i_bed, "waketime": i_wake, "cleanliness": i_clean,
                       "noise": i_noise, "guests": i_guests, "study_in_room": i_study,
                       "aircon": i_aircon},
        "about_me": about_me, "ideal_roommate": ideal, "consent": consent,
    }
    r = api("POST", "/me/profile", json=payload)
    if r.status_code == 200:
        st.success("Profile saved! Open **My matches** in the sidebar to see your matches.")
        st.balloons()
    elif r.status_code == 422:
        for err in r.json()["detail"]:
            st.error(err["msg"].replace("Value error, ", ""))
    else:
        st.error(f"Something went wrong ({r.status_code}). Please try again.")

with st.expander("Delete my data"):
    st.write("This permanently deletes your profile, answers, connections, feedback "
             "and sign-in account.")
    if st.button("Delete everything"):
        r = api("DELETE", "/me/profile")
        if r.ok:
            st.session_state.clear()
            st.success("Your data and account have been deleted. You've been signed out.")
            st.stop()