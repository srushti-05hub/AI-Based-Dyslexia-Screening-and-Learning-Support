import os
import pathlib
import streamlit as st
from services.multilingual import get_translation, set_language, translator


def _inject_open_dyslexic_font():
    # Using OpenDyslexic via CDN as a dyslexia-friendly font
    st.markdown(
        """
        <link href="https://fonts.cdnfonts.com/css/open-dyslexic" rel="stylesheet" />
        <style>
            :root {
                --primary: #9B59B6;
                --bg: #E8DAEF;
                --bg-2: #D7BDE2;
                --bg-3: #C9A7DD;
                --text: #2C2C2C;
                --accent: #8E44AD;
                --success: #2ECC71;
                --warning: #F39C12;
            }
            body, .main, .stApp, [data-baseweb="baseweb"] {
                background: linear-gradient(135deg, #E8DAEF 0%, #D7BDE2 50%, #C9A7DD 100%) !important;
                background-attachment: fixed !important;
            }
            .main .block-container, .stSidebar, .element-container, [data-testid="stAppViewContainer"] {
                background-color: rgba(232, 218, 239, 0.95) !important;
                border-radius: 20px !important;
                padding: 20px !important;
                box-shadow: 0 8px 32px rgba(155, 89, 182, 0.3) !important;
            }
            [data-testid="stHeader"] {
                background-color: #9B59B6 !important;
            }
            [data-testid="stToolbar"] {
                background-color: #8E44AD !important;
            }
            .stButton>button {
                background: linear-gradient(45deg, #9B59B6, #8E44AD) !important;
                color: white !important;
                border-radius: 25px !important;
                font-weight: bold !important;
                padding: 0.75rem 2rem !important;
                transition: all 0.3s !important;
                box-shadow: 0 4px 15px rgba(155, 89, 182, 0.4) !important;
            }
            .stButton>button:hover {
                transform: scale(1.05) !important;
                box-shadow: 0 6px 20px rgba(155, 89, 182, 0.6) !important;
            }
            @keyframes bounce {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-10px); }
            }
            .bounce-animation {
                animation: bounce 2s infinite;
            }
            @keyframes pulse {
                0%, 100% { transform: scale(1); }
                50% { transform: scale(1.1); }
            }
            .pulse-animation {
                animation: pulse 2s infinite;
            }
            html, body, [class^="css"], .stMarkdown, .stButton>button, .stTextInput>div>div>input {
                font-family: 'OpenDyslexic', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif !important;
                letter-spacing: 0.2px;
            }
            .dys-card {
                background: linear-gradient(135deg, #D7BDE2, #C9A7DD) !important;
                border: 2px solid var(--primary);
                border-radius: 20px;
                padding: 20px;
                margin-bottom: 15px;
                box-shadow: 0 4px 15px rgba(155, 89, 182, 0.3);
            }
            .dys-heading {
                color: var(--primary);
                margin-bottom: 0.25rem;
            }
            .muted { color: #59636a; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title="Dyslexia Awareness and Support",
        page_icon="🪶",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_open_dyslexic_font()

    # Initialize language if not set
    if 'language' not in st.session_state:
        st.session_state.language = 'en'
    
    # Profile/Registration Section - MUST appear first
    if "user_profile_complete" not in st.session_state:
        st.session_state["user_profile_complete"] = False
    
    if not st.session_state.get("user_profile_complete", False):
        st.markdown(f"""
        <div style="text-align: center; margin: 30px 0;">
            <h1 style="color: #9B59B6; font-size: 3em; margin-bottom: 10px;">🪶 {get_translation('welcome', st.session_state.language, default='Welcome to Dyslexia Awareness and Support!')}</h1>
            <h2 style="color: #8E44AD; font-size: 1.5em;">🌟 {get_translation('fun_learning_games', st.session_state.language, default='Fun Learning Games for Kids!')} 🌟</h2>
            <p style="font-size: 1.2em; color: #555; margin-top: 20px;">{get_translation('lets_start_journey', st.session_state.language, default="Let's start your amazing journey!")} 🚀</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"### 📝 {get_translation('complete_profile', st.session_state.language, default='Complete Your Profile to Begin!')}")
        
        # Fun animated info box
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #E8DAEF, #D7BDE2, #C9A7DD); padding: 20px; border-radius: 15px; margin: 20px 0; box-shadow: 0 4px 15px rgba(155, 89, 182, 0.3);">
            <h3 style="color: #9B59B6; margin: 0;">👋 {get_translation('hey_there', st.session_state.language, default='Hey there!')} 👋</h3>
            <p style="color: #555; margin-top: 10px;">{get_translation('fill_out_form', st.session_state.language, default='Fill out the form below to start playing awesome games!')} 🎮✨</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input(f"{get_translation('name', st.session_state.language, default='Name')} *", placeholder=f"{get_translation('enter_name', st.session_state.language, default='Enter your name')}", key="reg_name")
                age = st.number_input(f"{get_translation('age', st.session_state.language, default='Age')}", min_value=5, max_value=100, value=10, step=1, key="reg_age")
            with col2:
                sex = st.selectbox(f"{get_translation('sex', st.session_state.language, default='Sex')}", ["Male", "Female", "Other", "Prefer not to say"], key="reg_sex")
            
            submitted = st.form_submit_button("Start Learning", use_container_width=True)
            
            if submitted:
                if name:
                    st.session_state["user_name"] = name
                    st.session_state["user_age"] = age
                    st.session_state["user_sex"] = sex
                    st.session_state["user_profile_complete"] = True
                    st.rerun()
                else:
                    st.error("Please enter your name")
    else:
        st.title("🪶 Dyslexia Awareness and Support")
        st.caption("A gentle, gamified space for detection, therapy, and progress tracking.")

        with st.sidebar:
            # Language selector
            language_options = translator.get_language_options()
            selected_language = st.selectbox(
                get_translation('language', st.session_state.language, default='Language'),
                options=list(language_options.keys()),
                format_func=lambda x: language_options[x],
                index=list(language_options.keys()).index(st.session_state.language) if st.session_state.language in language_options else 0
            )
            
            if selected_language != st.session_state.language:
                if set_language(selected_language):
                    st.success(f"Language changed to {translator.get_language_name(selected_language)}")
                    st.rerun()
            
            st.header(get_translation('welcome', st.session_state.language, default='Welcome'))
            st.write(get_translation('use_pages', st.session_state.language, default='Use the pages on the left to explore modules:'))
            st.markdown(f"- 🧪 {get_translation('detection', st.session_state.language, default='Detection')}\n- 🧩 {get_translation('therapy', st.session_state.language, default='Therapy')}\n- 🎮 {get_translation('games', st.session_state.language, default='Games')}\n- 📈 {get_translation('progress', st.session_state.language, default='Progress')}")

            st.divider()
            st.subheader(get_translation('profile', st.session_state.language, default='Profile'))
            user_name = st.session_state.get("user_name", "Guest")
            user_age = st.session_state.get("user_age", "N/A")
            user_sex = st.session_state.get("user_sex", "N/A")
            st.write(f"**{get_translation('name', st.session_state.language, default='Name')}:** {user_name}")
            st.write(f"**{get_translation('age', st.session_state.language, default='Age')}:** {user_age}")
            st.write(f"**{get_translation('sex', st.session_state.language, default='Sex')}:** {user_sex}")
            
            if st.button(get_translation("edit_profile", st.session_state.language, default="Edit Profile")):
                st.session_state["user_profile_complete"] = False
                st.rerun()

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("### 🧪 Detection")
            st.write(get_translation('detection_description', st.session_state.language, default='Eye movement (optional webcam), word guessing, and letter writing tasks.'))
            st.page_link("pages/1_🧪_Detection.py", label=f"{get_translation('open_detection', st.session_state.language, default='Open Detection')}")
        with c2:
            st.markdown(f"### 🧩 {get_translation('therapy', st.session_state.language, default='Therapy')}")
            st.write(get_translation('therapy_description', st.session_state.language, default='Short, structured activities based on multi-sensory learning.'))
            st.page_link("pages/2_🧩_Therapy.py", label=f"{get_translation('open_therapy', st.session_state.language, default='Open Therapy')}")
        with c3:
            st.markdown(f"### 🎮 {get_translation('games', st.session_state.language, default='Games')}")
            st.write(get_translation('games_description', st.session_state.language, default='Phonetics puzzles, word scrambles, matching, and typing practice.'))
            st.page_link("pages/3_🎮_Games.py", label=f"{get_translation('open_games', st.session_state.language, default='Open Games')}")

        st.divider()


if __name__ == "__main__":
    main()


