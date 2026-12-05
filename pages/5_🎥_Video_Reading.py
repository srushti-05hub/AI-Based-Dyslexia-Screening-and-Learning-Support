import streamlit as st
import re
import html

from streamlit_webrtc import (
    webrtc_streamer,
    VideoTransformerBase
)

from components.eye_tracker import EyeTracker


# =====================================================
# LANGUAGE SETTINGS
# =====================================================

LANGUAGES = {
    "English": {"code": "en", "flag": "🇬🇧"},
    "Hindi": {"code": "hi", "flag": "🇮🇳"},
    "Kannada": {"code": "kn", "flag": "🇮🇳"},
    "Tamil": {"code": "ta", "flag": "🇮🇳"},
    "Telugu": {"code": "te", "flag": "🇮🇳"},
    "Bengali": {"code": "bn", "flag": "🇮🇳"},
    "Marathi": {"code": "mr", "flag": "🇮🇳"},
    "Gujarati": {"code": "gu", "flag": "🇮🇳"},
    "Punjabi": {"code": "pa", "flag": "🇮🇳"},
    "Malayalam": {"code": "ml", "flag": "🇮🇳"},
    "Odia": {"code": "or", "flag": "🇮🇳"},
    "Urdu": {"code": "ur", "flag": "🇵🇰"},
    "Spanish": {"code": "es", "flag": "🇪🇸"},
    "French": {"code": "fr", "flag": "🇫🇷"},
    "German": {"code": "de", "flag": "🇩🇪"},
    "Japanese": {"code": "ja", "flag": "🇯🇵"},
    "Chinese": {"code": "zh-CN", "flag": "🇨🇳"}
}


# =====================================================
# READING PASSAGES
# =====================================================

PASSAGES = {
    "👶 Beginner": (
        "This is a little cat. "
        "The cat is sitting in the garden. "
        "It likes to play with a small ball. "
        "The girl gives the cat some milk."
    ),

    "🧒 Intermediate": (
        "One beautiful morning, a little girl went to the garden. "
        "She saw colourful flowers and butterflies. "
        "She watered the plants and enjoyed the fresh air. "
        "It was a wonderful day."
    ),

    "🧠 Advanced": (
        "Reading is an important skill that helps us understand "
        "the world around us. Regular reading improves vocabulary, "
        "concentration and communication. Every student learns "
        "at a different pace, and patient practice can help "
        "develop stronger reading abilities."
    )
}


# =====================================================
# VIDEO PROCESSOR
# =====================================================

class ReadingVideoProcessor(VideoTransformerBase):

    def __init__(self, tracker):

        self.tracker = tracker

    def transform(self, frame):

        try:

            image = frame.to_ndarray(format="bgr24")

            processed = self.tracker.process_frame(image)

            return processed

        except Exception as e:

            print("Video processing error:", e)

            return frame.to_ndarray(format="bgr24")


# =====================================================
# INITIALIZE SESSION STATE
# =====================================================

def initialize_session():

    defaults = {

        "selected_language": "English",

        "reading_level": "👶 Beginner",

        "content_type": "📖 Story",

        "reading_text": PASSAGES["👶 Beginner"],

        "reading_started": False,

        "game_xp": 0,

        "words_learned": 0,

        "reading_session": False

    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value

    if "eye_tracker" not in st.session_state:

        st.session_state.eye_tracker = EyeTracker()


# =====================================================
# MAIN APPLICATION
# =====================================================

def main():

    st.set_page_config(

        page_title="Video Reading and Eye Tracking",

        page_icon="📚",

        layout="wide"

    )

    initialize_session()

    tracker = st.session_state.eye_tracker

    # -------------------------------------------------
    # SIDEBAR
    # -------------------------------------------------

    with st.sidebar:

        st.markdown("## 🔥 Your Progress")

        st.progress(
            min(st.session_state.game_xp % 100 / 100, 1.0)
        )

        st.caption(
            f"{st.session_state.game_xp % 100}/100 XP"
        )

        st.metric(
            "📚 Words in passage",
            len(st.session_state.reading_text.split())
        )

        st.markdown("---")

        st.markdown("### 🌐 Language")

        selected_language = st.selectbox(

            "Choose language",

            list(LANGUAGES.keys()),

            index=list(LANGUAGES.keys()).index(
                st.session_state.selected_language
            )

        )

        st.session_state.selected_language = selected_language

        st.markdown("---")

        st.markdown("### 📖 Reading Level")

        reading_level = st.radio(

            "Select reading difficulty",

            [
                "👶 Beginner",
                "🧒 Intermediate",
                "🧠 Advanced"
            ],

            index=[
                "👶 Beginner",
                "🧒 Intermediate",
                "🧠 Advanced"
            ].index(st.session_state.reading_level)

        )

        if reading_level != st.session_state.reading_level:

            st.session_state.reading_level = reading_level

            st.session_state.reading_text = PASSAGES[reading_level]

            st.session_state.reading_started = False

        st.markdown("---")

        st.markdown("### 📚 Content Type")

        content_type = st.radio(

            "Choose reading material",

            [
                "📺 YouTube Video",
                "📖 Story",
                "📰 News Article",
                "🎵 Song Lyrics"
            ],

            index=[
                "📺 YouTube Video",
                "📖 Story",
                "📰 News Article",
                "🎵 Song Lyrics"
            ].index(st.session_state.content_type)

        )

        st.session_state.content_type = content_type

    # -------------------------------------------------
    # PAGE TITLE
    # -------------------------------------------------

    st.title("📚 Learn to Read - The Fun Way!")

    st.markdown(
        "### Video & Eye Tracking"
    )

    st.markdown(
        """
        Read the passage displayed below while the webcam
        detects your face and eye landmarks.
        """
    )

    # -------------------------------------------------
    # CONTENT INPUT
    # -------------------------------------------------

    if content_type == "📺 YouTube Video":

        st.subheader("YouTube Video")

        youtube_url = st.text_input(
            "Enter YouTube URL",
            placeholder="https://www.youtube.com/watch?v=..."
        )

        if youtube_url:

            match = re.search(
                r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})",
                youtube_url
            )

            if match:

                st.video(
                    f"https://www.youtube.com/watch?v={match.group(1)}"
                )

            else:

                st.warning("Please enter a valid YouTube URL.")

    # -------------------------------------------------
    # READING MATERIAL
    # -------------------------------------------------

    st.markdown("---")

    st.subheader("📖 Reading Material")

    st.caption(
        f"Reading level: {reading_level}"
    )

    if content_type == "📖 Story":

        default_text = PASSAGES[reading_level]

    elif content_type == "📰 News Article":

        default_text = (
            "Trees are important for our environment. "
            "They provide oxygen, shade and shelter for animals. "
            "Planting more trees helps protect nature "
            "and keeps our surroundings healthy."
        )

    elif content_type == "🎵 Song Lyrics":

        default_text = (
            "The sun is shining in the sky. "
            "The birds are singing as they fly. "
            "A happy day is here again. "
            "We smile and dance in the rain."
        )

    else:

        default_text = PASSAGES[reading_level]

    if "previous_content_type" not in st.session_state:

        st.session_state.previous_content_type = content_type

    if (
        st.session_state.previous_content_type != content_type
        or st.session_state.previous_reading_level
        if "previous_reading_level" in st.session_state
        else False
    ):

        st.session_state.reading_text = default_text

    st.session_state.previous_content_type = content_type

    st.session_state.previous_reading_level = reading_level

    reading_text = st.text_area(

        "Reading passage",

        value=st.session_state.reading_text,

        height=150,

        key="reading_passage_input"

    )

    st.session_state.reading_text = reading_text

    # -------------------------------------------------
    # SET TRACKER TEXT
    # -------------------------------------------------

    language_data = LANGUAGES[
        st.session_state.selected_language
    ]

    if reading_text.strip():

        tracker.set_text(
            reading_text,
            language_data
        )

    # -------------------------------------------------
    # READING CONTROLS
    # -------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "▶ Start Reading",
            use_container_width=True
        ):

            tracker.set_text(
                reading_text,
                language_data
            )

            st.session_state.reading_started = True

    with col2:

        if st.button(
            "↺ Reset Reading",
            use_container_width=True
        ):

            tracker.set_text(
                reading_text,
                language_data
            )

            st.session_state.reading_started = False

            st.rerun()

    # -------------------------------------------------
    # DISPLAY COMPLETE READING TEXT
    # -------------------------------------------------

    st.markdown("### Read the following passage")

    safe_text = html.escape(reading_text)

    st.markdown(

        f"""
        <div style="
            background-color: #ffffff;
            color: #222222;
            padding: 25px;
            border-radius: 12px;
            font-size: 23px;
            line-height: 2;
            border: 1px solid #dddddd;
        ">
        {safe_text}
        </div>
        """,

        unsafe_allow_html=True

    )

    # -------------------------------------------------
    # CAMERA AND EYE TRACKING
    # -------------------------------------------------

    st.markdown("---")

    st.subheader("📷 Webcam Feed")

    st.info(
        """
        **Instructions**

        1. Sit comfortably in front of the webcam.
        2. Keep your face visible.
        3. Look at the reading passage.
        4. Read naturally.
        5. The camera will display facial and eye landmarks.
        """
    )

    video_context = webrtc_streamer(

        key="reading-eye-tracking",

        video_processor_factory=lambda: ReadingVideoProcessor(
            tracker
        ),

        media_stream_constraints={
            "video": True,
            "audio": False
        },

        async_processing=True

    )

    # -------------------------------------------------
    # TRACKING INFORMATION
    # -------------------------------------------------

    st.markdown("---")

    st.subheader("👁️ Eye Tracking Information")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Blink Count",
            tracker.blink_count
        )

    with col2:

        st.metric(
            "Face Detection",
            "Detected" if tracker.face_detected else "Not detected"
        )

    with col3:

        st.metric(
            "EAR Value",
            f"{tracker.current_ear:.3f}"
        )

    # -------------------------------------------------
    # READING SIGNAL STATUS
    # -------------------------------------------------

    st.subheader("📊 Reading Analysis")

    st.info(
        """
        Current stage: Camera-based facial and eye landmark detection.

        Screen calibration, word-level gaze recognition,
        fixation analysis, regression detection and
        machine-learning classification are not yet implemented.
        """
    )

    # -------------------------------------------------
    # PARENT MODE
    # -------------------------------------------------

    st.markdown("---")

    parent_mode = st.checkbox("👨‍👩‍👧 Parent Mode")

    if parent_mode:

        st.subheader("Parent Dashboard")

        st.write(
            "Parents can review reading activities and "
            "student progress."
        )

        st.metric(
            "Total blinks in current session",
            tracker.blink_count
        )

        st.metric(
            "Words in reading passage",
            len(reading_text.split())
        )

        st.caption(
            "Blink count is an eye activity measure, "
            "not a dyslexia indicator."
        )


if __name__ == "__main__":

    main()