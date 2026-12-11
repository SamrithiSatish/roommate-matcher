import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")


def _error(r) -> str:
    try:
        return r.json().get("detail", f"Error {r.status_code}")
    except ValueError:
        return f"Error {r.status_code}"


def api(method: str, path: str, **kwargs):
    """Call the backend as the signed-in user."""
    headers = {"Authorization": f"Bearer {st.session_state['token']}"}
    try:
        r = requests.request(method, f"{API_URL}{path}", headers=headers, timeout=60, **kwargs)
    except requests.RequestException:
        st.error("Can't reach the server. Is the backend running?")
        st.stop()
    if r.status_code == 401:               # token expired: send them back to sign in
        st.session_state.clear()
        st.rerun()
    return r


def require_login() -> str:
    """Shows the sign-in screen until the user is signed in. Returns their email."""
    if "token" in st.session_state:
        with st.sidebar:
            st.caption(f"Signed in as {st.session_state['email']}")
            if st.button("Sign out"):
                st.session_state.clear()
                st.rerun()
        return st.session_state["email"]

    st.subheader("Sign in with your NTU email")

    if "pending_email" not in st.session_state:
        email = st.text_input("NTU email", placeholder="yourname@e.ntu.edu.sg")
        if st.button("Send me a code", disabled=not email):
            try:
                r = requests.post(f"{API_URL}/auth/send-code", json={"email": email}, timeout=30)
            except requests.RequestException:
                st.error("Can't reach the server. Is the backend running?")
                st.stop()
            if r.ok:
                st.session_state["pending_email"] = email.strip().lower()
                st.rerun()
            else:
                st.error(_error(r))
    else:
        st.info(f"We sent a code to **{st.session_state['pending_email']}**. "
                "It can take a minute. Check your Junk folder too.")
        code = st.text_input("Code")
        col1, col2 = st.columns(2)
        if col1.button("Sign in", type="primary", disabled=not code):
            r = requests.post(f"{API_URL}/auth/verify", timeout=30,
                              json={"email": st.session_state["pending_email"], "code": code})
            if r.ok:
                st.session_state["token"] = r.json()["access_token"]
                st.session_state["email"] = r.json()["email"]
                del st.session_state["pending_email"]
                st.rerun()
            else:
                st.error(_error(r))
        if col2.button("Use a different email"):
            del st.session_state["pending_email"]
            st.rerun()

    st.stop()   # nothing below this runs until they're signed in