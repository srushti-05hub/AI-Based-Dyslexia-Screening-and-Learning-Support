from __future__ import annotations

import random
import streamlit as st

from backend import repo
from components import ui
from services.games import generate_scramble_round, make_matching_pairs, make_phoneme_choices
from services.phonetics_sound import speak_phoneme, speak_word, get_audio_bytes, play_audio, TTS_AVAILABLE


def _get_user():
    name = st.session_state.get("user_name") or "Guest"
    age = st.session_state.get("user_age")
    sex = st.session_state.get("user_sex")
    return repo.get_or_create_user(name, age, sex)


st.set_page_config(page_title="Games • Dyslexia Awareness", page_icon="🎮", layout="wide")

# Fun colorful header
st.markdown("""
    <div style="text-align: center; margin: 20px 0;">
        <h1 style="color: #9B59B6; font-size: 3em; margin-bottom: 10px;">🎮 Let's Play Games! 🎮</h1>
        <p style="font-size: 1.5em; color: #8E44AD;">Fun games to learn and practice! 🌟</p>
    </div>
""", unsafe_allow_html=True)

user = _get_user()

# Initialize score tracking
if "game_score" not in st.session_state:
    st.session_state["game_score"] = 0
if "stars_earned" not in st.session_state:
    st.session_state["stars_earned"] = 0

# Show score
col_score, col_stars = st.columns(2)
with col_score:
    st.metric("🏆 Your Score", st.session_state["game_score"])
with col_stars:
    st.metric("⭐ Stars Earned", st.session_state["stars_earned"])

tab1, tab2, tab3, tab4 = st.tabs(["🔊 Sound Match", "🔀 Word Scramble", "🔗 Matching Game", "⌨️ Typing Race"])

with tab1:
    st.markdown("### 🔊 Sound Match Game")
    st.info("🎯 Listen to the sound and pick the right letter! 🎵")
    
    if "phoneme_game_state" not in st.session_state:
        st.session_state["phoneme_game_state"] = {"target": None, "options": None, "attempts": 0}
    
    if st.session_state["phoneme_game_state"]["target"] is None:
        target, options = make_phoneme_choices()
        st.session_state["phoneme_game_state"]["target"] = target
        st.session_state["phoneme_game_state"]["options"] = options
    
    target = st.session_state["phoneme_game_state"]["target"]
    options = st.session_state["phoneme_game_state"]["options"]
    
    # Big colorful display
    st.markdown(f"""
    <div style="text-align: center; font-size: 5em; color: #9B59B6; margin: 30px 0;">
        🔊
    </div>
    """, unsafe_allow_html=True)
    
    # Sound buttons
    if TTS_AVAILABLE:
        col_sound1, col_sound2, col_sound3 = st.columns([1, 1, 1])
        with col_sound2:
            if st.button("🔊 Play Sound!", use_container_width=True, type="primary", key="play_phoneme_main"):
                audio_bytes = get_audio_bytes(target)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                    st.success("🎵 Sound playing! Listen carefully!")
                else:
                    st.warning("⚠️ Could not generate audio.")
    
    # Options as big colorful buttons
    st.markdown("### Which letter makes this sound?")
    
    picked = None
    cols = st.columns(len(options))
    for i, opt in enumerate(options):
        with cols[i]:
            button_style = "primary" if i == 0 else "secondary"
            if st.button(f"**{opt.upper()}**", use_container_width=True, key=f"phoneme_opt_{i}", type=button_style):
                picked = opt
    
    # Check answer
    if picked:
        correct = picked == target
        if correct:
            st.balloons()
            st.success(f"🎉 AMAZING! You got it! The letter is **{target.upper()}**! ⭐")
            st.session_state["game_score"] += 10
            st.session_state["stars_earned"] += 1
            repo.add_score(user.id, "game_phoneme", "accuracy", 1)
            st.session_state["phoneme_game_state"] = {"target": None, "options": None, "attempts": 0}
            st.rerun()
        else:
            st.error(f"💪 Good try! It's **{target.upper()}**. Try again! 🌟")
            repo.add_score(user.id, "game_phoneme", "accuracy", 0)
    
    # New game button
    if st.button("🔄 New Sound Game", use_container_width=True):
        st.session_state["phoneme_game_state"] = {"target": None, "options": None, "attempts": 0}
        st.rerun()

with tab2:
    st.markdown("### 🔀 Word Scramble Challenge")
    st.info("🎯 Unscramble the word! The middle letters are mixed up! 🔤")
    
    if "scramble_word" not in st.session_state:
        word, scrambled = generate_scramble_round()
        st.session_state["scramble_word"] = word
        st.session_state["scramble_scrambled"] = scrambled
    
    word = st.session_state["scramble_word"]
    scrambled = st.session_state["scramble_scrambled"]
    
    # Big colorful scrambled word
    st.markdown(f"""
    <div style="text-align: center; font-size: 4em; color: #9B59B6; margin: 30px 0; font-weight: bold; letter-spacing: 0.3em;">
        {scrambled.upper()}
    </div>
    """, unsafe_allow_html=True)
    
    # Sound buttons
    if TTS_AVAILABLE:
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            if st.button("🔊 Hear Scrambled", use_container_width=True, key="play_scrambled_btn"):
                audio_bytes = get_audio_bytes(scrambled)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                    st.success("🎵 Playing!")
        with col_s2:
            if st.button("🔊 Hear Answer", use_container_width=True, type="secondary", key="play_answer_btn"):
                audio_bytes = get_audio_bytes(word)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                    st.success("🎵 Playing!")
    
    answer = st.text_input("✏️ What word is this?", key="scramble_ans", placeholder="Type your answer...")
    
    col_check, col_new = st.columns(2)
    with col_check:
        if st.button("✅ Check Answer", use_container_width=True, type="primary", key="check_scramble"):
            if answer.strip().lower() == word:
                st.balloons()
                st.success(f"🎉 PERFECT! You unscrambled it! The word is **{word.upper()}**! ⭐")
                if TTS_AVAILABLE:
                    audio_bytes = get_audio_bytes(word)
                    if audio_bytes:
                        st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                st.session_state["game_score"] += 15
                st.session_state["stars_earned"] += 2
                repo.add_score(user.id, "game_scramble", "accuracy", 1)
                st.session_state["scramble_word"] = None
                st.rerun()
            else:
                st.error(f"💪 Almost! The word was **{word}**. Try again! 🌟")
                if TTS_AVAILABLE:
                    audio_bytes = get_audio_bytes(word)
                    if audio_bytes:
                        st.audio(audio_bytes, format='audio/mp3', autoplay=True)
                repo.add_score(user.id, "game_scramble", "accuracy", 0)
    
    with col_new:
        if st.button("🔄 New Scramble", use_container_width=True):
            word_new, scrambled_new = generate_scramble_round()
            st.session_state["scramble_word"] = word_new
            st.session_state["scramble_scrambled"] = scrambled_new
            st.rerun()

with tab3:
    st.markdown("### 🔗 Matching Pairs Game")
    st.info("🎯 Match the words on the left with the words on the right! 🎯")
    
    pairs = make_matching_pairs(4)
    left = [p[0] for p in pairs]
    right = [p[1] for p in pairs]
    
    # Colorful columns
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 📝 Left Column")
        selected_left = []
        for i, w in enumerate(left):
            col_word, col_btn = st.columns([3, 1])
            with col_word:
                if st.button(f"**{w.upper()}**", key=f"left_{i}", use_container_width=True, type="primary"):
                    selected_left.append((i, w))
                with col_btn:
                    if TTS_AVAILABLE:
                        if st.button("🔊", key=f"play_left_{i}"):
                            audio_bytes = get_audio_bytes(w)
                            if audio_bytes:
                                st.audio(audio_bytes, format='audio/mp3', autoplay=True)
    
    with c2:
        st.markdown("### 📝 Right Column")
        selected_right = []
        for j, w in enumerate(right):
            col_word, col_btn = st.columns([3, 1])
            with col_word:
                if st.button(f"**{w.upper()}**", key=f"right_{j}", use_container_width=True, type="secondary"):
                    selected_right.append((j, w))
                with col_btn:
                    if TTS_AVAILABLE:
                        if st.button("🔊", key=f"play_right_{j}"):
                            audio_bytes = get_audio_bytes(w)
                            if audio_bytes:
                                st.audio(audio_bytes, format='audio/mp3', autoplay=True)
    
    st.caption("💡 Click matching words to pair them! Each word matches itself!")
    
    # Match checking
    if st.button("✅ Check Matches", use_container_width=True, type="primary"):
        matches = 0
        for li, lw in selected_left:
            for rj, rw in selected_right:
                if lw == rw:
                    matches += 1
        if matches > 0:
            st.success(f"🎉 Great! You matched {matches} pair(s)! ⭐")
            st.session_state["game_score"] += matches * 5
            st.session_state["stars_earned"] += matches

with tab4:
    st.markdown("### ⌨️ Typing Race!")
    st.info("🎯 Type the words quickly and accurately! 🏃‍♂️")
    
    prompt = "sun map dog cat"
    
    # Big colorful display
    st.markdown(f"""
    <div style="text-align: center; background: linear-gradient(135deg, #E8DAEF, #D7BDE2, #C9A7DD); padding: 20px; border-radius: 15px; margin: 20px 0;">
        <h2 style="color: #9B59B6; font-size: 2em; margin: 0;">Type this:</h2>
        <p style="font-size: 2.5em; color: #8E44AD; font-weight: bold; margin: 10px 0; letter-spacing: 0.2em;">
            {prompt.upper()}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if TTS_AVAILABLE:
        if st.button("🔊 Play All Words", use_container_width=True, type="primary", key="play_all_words"):
            words = prompt.split()
            for word in words:
                audio_bytes = get_audio_bytes(word)
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=False)
            st.success("🎵 All words ready to play! Click audio controls above.")
    
    typed = st.text_input("⌨️ Type here:", key="typing_input", placeholder="Type exactly as shown...")
    
    if st.button("✅ Check Typing", use_container_width=True, type="primary"):
        accuracy = 1 if typed.strip() == prompt else 0
        repo.add_score(user.id, "game_typing", "accuracy", accuracy)
        
        if accuracy == 1:
            st.balloons()
            st.success("🎉 PERFECT TYPING! You got it exactly right! ⭐⭐⭐")
            if TTS_AVAILABLE:
                audio_bytes = get_audio_bytes("correct")
                if audio_bytes:
                    st.audio(audio_bytes, format='audio/mp3', autoplay=True)
            st.session_state["game_score"] += 20
            st.session_state["stars_earned"] += 3
        else:
            st.warning(f"💪 Close! You typed: '{typed}'. The correct answer was: '{prompt}'. Try again! 🌟")
        
        st.success(f"🏆 Your total score is now: {st.session_state['game_score']}!")
