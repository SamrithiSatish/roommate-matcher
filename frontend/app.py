import streamlit as st

pg = st.navigation([
    st.Page("questionnaire.py", title="Questionnaire", icon="📝", default=True),
    st.Page("pages/1_My_matches.py", title="My matches", icon="🤝"),
    st.Page("pages/2_Connections.py", title="Connections", icon="💌"),
    st.Page("privacy.py", title="Privacy", icon="🔒"),
])
pg.run()