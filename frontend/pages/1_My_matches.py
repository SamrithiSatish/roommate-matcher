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


def load_matches():
    with st.spinner("Finding your best matches..."):
        r = api("GET", "/me/matches", params={"k": 5})
    if r.status_code == 404:
        st.session_state["matches"] = None
        st.warning("You haven't filled in the questionnaire yet. Open **app** in the sidebar.")
    elif r.status_code != 200:
        st.error(f"Something went wrong ({r.status_code}). Please try again.")
    else:
        st.session_state["matches"] = r.json()


if st.button("Show my matches", type="primary"):
    load_matches()

matches = st.session_state.get("matches")
if matches == []:
    st.info("No compatible matches yet. Check back as more students join!")

for i, m in enumerate(matches or [], start=1):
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

        if m["status"] == "mutual":
            st.success(f"🎉 It's a match! Contact: **{m['contact']}**")
        elif m["status"] == "sent":
            st.info("⏳ Request sent. Waiting for them to connect too.")
        else:
            if m["status"] == "received":
                st.info("💌 They'd like to connect with you!")
            if st.button("I'd like to connect", key=f"connect_{m['id']}"):
                r = api("POST", f"/me/connect/{m['id']}")
                if r.ok:
                    m["status"] = r.json()["status"]
                    m["contact"] = r.json()["contact"]
                    st.rerun()
                else:
                    st.error(r.json().get("detail", "Couldn't connect"))