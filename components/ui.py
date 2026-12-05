from __future__ import annotations

import streamlit as st


def section(title: str, subtitle: str | None = None):
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)


def card(title: str, body: str | None = None):
    st.markdown(
        f"""
        <div class="dys-card">
            <h4 class="dys-heading">{title}</h4>
            {f'<p class="muted">{body}</p>' if body else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def pill(text: str, color: str = "#2B7A78"):
    st.markdown(
        f"""
        <span style="display:inline-block;background:{color};color:white;padding:4px 10px;border-radius:999px;font-size:0.9rem;">
            {text}
        </span>
        """,
        unsafe_allow_html=True,
    )





