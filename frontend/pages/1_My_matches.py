import streamlit as st
from auth_ui import api, require_login

st.set_page_config(page_title="My matches", page_icon="🤝")
st.title("🤝 My matches")
st.caption("Your most compatible roommates, and why.")

email = require_login()


def label(score: float) -> str:
    if score >= 0.75:
        return "🌟 Great match"
    if score >= 0.60:
        return "👍 Good match"
    return "🙂 Possible match"


if st.button("Show my matches", type="primary"):
    with st.spinner("Finding your best matches..."):
        r = api("GET", "/me/matches", params={"k": 5})

    if r.status_code == 404:
        st.warning("You haven't filled in the questionnaire yet. Open **app** in the sidebar.")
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