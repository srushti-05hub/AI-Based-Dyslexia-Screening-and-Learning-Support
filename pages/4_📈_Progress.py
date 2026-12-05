from __future__ import annotations

import pandas as pd
import streamlit as st

from backend import repo
from components import ui


def _get_user():
    name = st.session_state.get("user_name") or "Guest"
    age = st.session_state.get("user_age")
    sex = st.session_state.get("user_sex")
    return repo.get_or_create_user(name, age, sex)


st.set_page_config(page_title="Progress • Dyslexia Awareness", page_icon="📈", layout="wide")
ui.section("📈 Progress", "See recent activity and scores")

user = _get_user()
st.write("Learner:", f"**{user.name}**")

scores = repo.get_user_scores(user.id)
if scores:
    df = pd.DataFrame([
        {"when": s.recorded_at, "activity": s.activity_name, "metric": s.metric, "value": s.value}
        for s in scores
    ])
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.bar_chart(df.groupby("activity")["value"].mean())
else:
    st.info("No scores yet. Play a game or try a therapy activity!")




