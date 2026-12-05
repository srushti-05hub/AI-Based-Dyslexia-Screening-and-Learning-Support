from __future__ import annotations

import time
import streamlit as st

from backend import repo
from components import ui
from services.therapy import (
    get_og_activity,
    get_og_letter_sequence,
    get_phoneme_for_sound,
    next_phono_drill,
    ran_sequence,
)
from services.phonetics_sound import speak_phoneme, speak_word, get_audio_bytes, TTS_AVAILABLE


def _get_user():
    name = st.session_state.get("user_name") or "Guest"
    age = st.session_state.get("user_age")
    sex = st.session_state.get("user_sex")
    return repo.get_or_create_user(name, age, sex)


st.set_page_config(page_title="Therapy • Dyslexia Awareness", page_icon="🧩", layout="wide")
ui.section("🧩 Therapy", "Orton-Gillingham multi-sensory structured literacy activities")

user = _get_user()

tab1, tab2, tab3 = st.tabs(["Orton-Gillingham", "Phonological Awareness", "RAN"])

with tab1:
    st.header("🔤 Orton-Gillingham Method")
    st.write("Multi-sensory approach: Visual, Auditory, Kinesthetic, Tactile")
    
    level = st.slider("Level", min_value=0, max_value=20, value=0, step=1, key="og_level")
    letter, phoneme, keyword = get_og_letter_sequence(level)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Letter", letter.upper())
    with col2:
        st.metric("Sound", phoneme)
    with col3:
        st.metric("Keyword", keyword)
    
    st.markdown("---")
    
    activity_type, activity_desc = get_og_activity()
    st.info(f"**{activity_type} Activity:** {activity_desc}")
    
    # Sound playback
    if TTS_AVAILABLE:
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            if st.button("🔊 Play Sound", key="play_sound"):
                audio_bytes = get_audio_bytes(phoneme)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                    st.success("🎵 Sound playing!")
                else:
                    st.warning("⚠️ Could not generate audio.")
        with col_s2:
            if st.button("🔊 Play Keyword", key="play_keyword"):
                audio_bytes = get_audio_bytes(keyword)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                    st.success("🎵 Word playing!")
                else:
                    st.warning("⚠️ Could not generate audio.")
        with col_s3:
            if st.button("✅ Complete", key="og_complete"):
                repo.add_score(user.id, "therapy_og", f"level_{level}", 1)
                st.success("Great job! Move to the next level.")
    else:
        st.caption("💡 Install gtts and pygame for sound playback: pip install gtts pygame")
        if st.button("✅ Complete"):
            repo.add_score(user.id, "therapy_og", f"level_{level}", 1)
            st.success("Great job! Move to the next level.")

with tab2:
    ui.card("Phonological Awareness", "Say, blend, and segment sounds")
    idx = st.number_input("Drill #", min_value=0, max_value=99, value=0, step=1, key="phono_idx")
    drill_text = next_phono_drill(int(idx))
    st.info(drill_text)
    
    # Extract phonemes from drill for sound playback
    if "b-a-t" in drill_text.lower():
        phonemes = ["b", "a", "t"]
    elif "s-u-n" in drill_text.lower():
        phonemes = ["s", "u", "n"]
    elif "m-a-p" in drill_text.lower():
        phonemes = ["m", "a", "p"]
    else:
        phonemes = []
    
    if TTS_AVAILABLE and phonemes:
        if st.button("🔊 Play Sounds", key="play_phono"):
            for p in phonemes:
                audio_bytes = get_audio_bytes(p)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=False)
            st.success("🎵 Sounds ready to play! Click the audio controls above.")
    
    if st.button("Mark complete", key="phono_complete"):
        repo.add_score(user.id, "therapy_phono", "completed", 1)
        st.success("Nice! Drill completed.")

with tab3:
    ui.card("Rapid Automatized Naming (RAN)", "Name items quickly and clearly")
    length = st.slider("Items count", 4, 12, 8, key="ran_length")
    items = ran_sequence(length)
    st.write("Sequence:", ", ".join(items))
    
    if st.button("Start timer", key="ran_start_btn"):
        st.session_state["ran_start"] = time.time()
        st.success("Timer started! Name the items.")
    
    if st.button("Stop timer", key="ran_stop_btn"):
        if st.session_state.get("ran_start"):
            elapsed = time.time() - st.session_state["ran_start"]
            st.success(f"Time: {elapsed:.1f}s for {length} items")
            score = max(1, int(100 - elapsed))
            repo.add_score(user.id, "therapy_ran", "speed", score)
