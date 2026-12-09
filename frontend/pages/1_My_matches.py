import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="My matches", page_icon="🤝")
st.title("🤝 My matches")
st.caption("Your most compatible roommates, and why.")


def label(score: float) -> str:
    if score >= 0.75:
        return "🌟 Great match"
    if score >= 0.60:
        return "👍 Good match"
    return "🙂 Possible match"


email = st.text_input("Your NTU email", placeholder="yourname@e.ntu.edu.sg")

if st.button("Show my matches", disabled=not email):
    with st.spinner("Finding your best matches..."):
        try:
            r = requests.get(f"{API_URL}/matches/{email.strip().lower()}",
                             params={"k": 5}, timeout=60)
        except requests.RequestException:
            st.error("Can't reach the server. Is the backend running?")
            st.stop()

    if r.status_code == 404:
        st.warning("No profile found for that email. Fill in the questionnaire first.")
    elif r.status_code != 200:
        st.error(f"Something went wrong ({r.status_code}). Please try again.")
    elif not r.json():
        st.info("No compatible matches yet. Check back as more students join!")
    else:
        for i, m in enumerate(r.json(), start=1):
            with st.container(border=True):
                st.subheader(f"{i}. {m['name']} · Year {m['year']}")
                st.caption(label(m["score"]))
                for a in m["why"]["agreements"]:
                    st.markdown(f"✅ {a}")
                for c in m["why"]["clashes"]:
                    st.markdown(f"⚠️ {c}")
                if m["about_me"]:
                    with st.expander("About them"):
                        st.write(m["about_me"])