import streamlit as st
from auth_ui import api, require_login

st.set_page_config(page_title="Connections", page_icon="💌")
st.title("💌 Connections")

email = require_login()

r = api("GET", "/me/connections")
data = r.json() if r.ok else {"mutual": [], "received": [], "sent": []}

st.subheader("🎉 Mutual: you can contact each other")
for p in data["mutual"]:
    st.success(f"**{p['name']}** (Year {p['year']}): {p['contact']}")
if not data["mutual"]:
    st.caption("None yet.")

st.subheader("💌 They'd like to connect with you")
for p in data["received"]:
    col1, col2 = st.columns([3, 1])
    col1.write(f"**{p['name']}** (Year {p['year']})")
    if col2.button("Connect back", key=f"back_{p['id']}"):
        api("POST", f"/me/connect/{p['id']}")
        st.rerun()
if not data["received"]:
    st.caption("No requests yet.")

st.subheader("⏳ Waiting for them")
for p in data["sent"]:
    st.write(f"**{p['name']}** (Year {p['year']})")
if not data["sent"]:
    st.caption("Nothing pending.")