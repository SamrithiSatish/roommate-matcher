import streamlit as st

st.set_page_config(page_title="Privacy", page_icon="🔒")
st.title("🔒 Privacy")
st.caption("A student-built pilot project. Not affiliated with NTU or the Office of Housing & Hospitality Services.")

st.subheader("What we collect")
st.markdown("""
- Your **NTU email** (to sign you in)
- Your **name, year and room gender**, plus your current hall if you choose to share it
- Your **lifestyle answers** and the two **short descriptions** you write
- Who you **ask to connect with**, and your **👍/👎 ratings** on suggestions
""")

st.subheader("Why")
st.markdown("""
Only to **suggest compatible roommates** and to **improve the matching**.
Nothing is sold, shared with third parties, or used for advertising.
""")

st.subheader("Who can see what")
st.markdown("""
- Other students can see your **name, year, your "about me" text** and **why you match**.
- Your **email is only shown when you both choose to connect**.
- Nobody else sees your individual answers.
""")

st.subheader("Where it's stored")
st.markdown("""
- Answers and accounts: **Supabase** (database hosted in Australia)
- Sign-in emails: sent through **Brevo**
- The app runs on **Render** and **Streamlit Community Cloud**
""")

st.subheader("Deleting your data")
st.markdown("""
Go to **Questionnaire → Delete my data**. This immediately and permanently removes your
profile, answers, connections, ratings and sign-in account.
""")

st.subheader("Questions")
st.markdown("Email **satishsamrithi@gmail.com**.")