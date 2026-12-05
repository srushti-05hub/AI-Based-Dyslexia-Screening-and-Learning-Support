from __future__ import annotations

import os
import tempfile
import base64
from pathlib import Path
import streamlit as st

try:
    from gtts import gTTS
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False


def generate_audio_file(text: str) -> str | None:
    """Generate audio file and return path for browser playback."""
    if not TTS_AVAILABLE:
        return None
    try:
        tts = gTTS(text=text, lang='en', slow=True)
        # Use tempfile with a name we can track
        temp_path = os.path.join(tempfile.gettempdir(), f"audio_{hash(text) % 1000000}.mp3")
        tts.save(temp_path)
        return temp_path
    except Exception as e:
        return None


def play_audio(text: str, autoplay: bool = True):
    """Play audio using Streamlit's audio component (works in browser)."""
    audio_path = generate_audio_file(text)
    if audio_path and os.path.exists(audio_path):
        with open(audio_path, 'rb') as audio_file:
            audio_bytes = audio_file.read()
            st.audio(audio_bytes, format='audio/mp3', autoplay=autoplay)
            # Clean up after a delay
            try:
                # Don't delete immediately as audio might still be loading
                pass
            except:
                pass
        return True
    return False


def get_audio_bytes(text: str) -> bytes | None:
    """Get audio bytes for playback."""
    audio_path = generate_audio_file(text)
    if audio_path and os.path.exists(audio_path):
        with open(audio_path, 'rb') as audio_file:
            return audio_file.read()
    return None


def speak_phoneme(phoneme: str) -> bool:
    """Generate and play phoneme sound using browser audio."""
    if not TTS_AVAILABLE:
        return False
    audio_bytes = get_audio_bytes(phoneme)
    if audio_bytes:
        st.audio(audio_bytes, format='audio/mp3', autoplay=True)
        return True
    return False


def speak_word(word: str) -> bool:
    """Generate and play word sound."""
    return speak_phoneme(word)
