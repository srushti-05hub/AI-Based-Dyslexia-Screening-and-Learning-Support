from __future__ import annotations

import random
import time
import json
from typing import Optional, List, Tuple, Dict, Any, Deque, Union
from streamlit_drawable_canvas import st_canvas
from collections import deque
from dataclasses import dataclass

import cv2
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from streamlit_drawable_canvas import st_canvas

from backend import repo
from components import ui
from services.eye_detection import (
    compute_mock_metrics, 
    estimate_from_webcam_available,
    EyeTrackingSession,
    EyeMetrics
)
from services.eye_tracker import (
    GazePoint,
    generate_heatmap_data,
    apply_colormap,
    overlay_heatmap,
    smooth_gaze_points,
    calculate_fixations
)
from services.translations import get_translation, get_available_languages

# Try to import the real-time eye tracker
try:
    from services.real_time_eye_tracker import RealTimeEyeTracker, EyeTrackingResult
    REAL_TRACKER_AVAILABLE = True
except (ImportError, Exception) as e:
    print(f"Real-time eye tracker not available: {e}")
    REAL_TRACKER_AVAILABLE = False
    # Try to use simple eye tracker as fallback
    try:
        from services.simple_eye_tracker import SimpleEyeTracker
        REAL_TRACKER_AVAILABLE = True
        print("Using simple eye tracker as fallback")
    except Exception as fallback_error:
        print(f"Simple eye tracker also not available: {fallback_error}")
        REAL_TRACKER_AVAILABLE = False

# Initialize session state for tracking
if 'eye_tracking_session' not in st.session_state:
    st.session_state.eye_tracking_session = EyeTrackingSession(max_positions=500)
    
if 'eye_positions' not in st.session_state:
    st.session_state.eye_positions: List[Tuple[float, float]] = []
    
if 'gaze_points' not in st.session_state:
    st.session_state.gaze_points: List[GazePoint] = []
    
if 'tracking_active' not in st.session_state:
    st.session_state.tracking_active = False
    
if 'eye_tracker' not in st.session_state and REAL_TRACKER_AVAILABLE:
    try:
        # Try to use MediaPipe tracker first
        st.session_state.eye_tracker = RealTimeEyeTracker(
            smoothing_window=5,
            min_face_detection_confidence=0.5
        )
        st.session_state.tracker_type = "mediapipe"
    except (NameError, Exception):
        # Fallback to simple tracker
        try:
            st.session_state.eye_tracker = SimpleEyeTracker(smoothing_window=5)
            st.session_state.tracker_type = "simple"
        except Exception as e:
            print(f"Could not initialize any eye tracker: {e}")
            REAL_TRACKER_AVAILABLE = False

# Initialize language settings
if 'language' not in st.session_state:
    st.session_state.language = 'en'  # Default to English
    
# Word bank for the word guessing game
WORD_BANK = {
    'en': {
        'c_t': 'cat',
        'd_g': 'dog',
        's_n': 'sun',
        'm_p': 'map',
        'c_p': 'cup',
        'b_t': 'bat',
        'h_t': 'hat',
        'r_n': 'run',
        's_t': 'sit',
        'j_m': 'jam',
        'b_g': 'bag',
        'p_n': 'pen',
        't_n': 'ten',
        'h_t': 'hot',
        'b_d': 'bed'
    },
    'es': {
        's_l': 'sol',
        'm_r': 'mar',
        'p_n': 'pan',
        's_l': 'sal',
        'l_z': 'luz',
        'm_s': 'mes',
        'p_z': 'pez',
        'r_d': 'red',
        's_l': 'sol',
        't_j': 'tij',
        'v_r': 'ver',
        'y_a': 'ya',
        's_l': 'sal',
        'n_o': 'no',
        's_': 'si'
    }
}

def get_word_bank() -> Dict[str, str]:
    """Get the word bank for the current language"""
    return WORD_BANK.get(st.session_state.language, WORD_BANK['en'])


def _get_user():
    name = st.session_state.get("user_name") or "Guest"
    age = st.session_state.get("user_age")
    sex = st.session_state.get("user_sex")
    user = repo.get_or_create_user(name, age, sex)
    return user


# Set page config
st.set_page_config(
    page_title=get_translation("detection_page_title", st.session_state.language, default="Detection • Dyslexia Awareness"),
    page_icon="🧪",
    layout="wide"
)

# Add language selector to sidebar
with st.sidebar:
    st.subheader(get_translation("language", st.session_state.language, default="Language"))
    selected_language = st.selectbox(
        get_translation("select_language", st.session_state.language, default="Select Language"),
        options=get_available_languages(),
        format_func=lambda x: x['name'],
        index=0    # Stylus detection (simplified implementation)
    )
    # This checks for touch input or pen pressure if available
    try:
        # Simple check for touch screen (may not work on all systems)
        import ctypes
        has_touch = ctypes.windll.user32.GetSystemMetrics(95) != 0  # SM_DIGITIZER
        
        # Check for pen/stylus (Windows Ink)
        has_stylus = ctypes.windll.user32.GetSystemMetrics(94) & 0x40 != 0  # SM_TABLETPC
        
        stylus_detected = has_touch or has_stylus
    except:
        # Fallback if platform doesn't support these checks
        stylus_detected = False
    
    if selected_language['code'] != st.session_state.language:
        st.session_state.language = selected_language['code']
        st.rerun()
    
    # Display user info
    st.divider()
    st.subheader(get_translation("user_profile", st.session_state.language, default="User Profile"))
    user_name = st.session_state.get("user_name", "Guest")
    st.write(f"👤 {get_translation('name', st.session_state.language, default='Name')}: {user_name}")
    
    # Add a button to edit profile
    if st.button(get_translation("edit_profile", st.session_state.language, default="Edit Profile")):
        st.session_state["user_profile_complete"] = False
        st.rerun()

# Add fun header with animations
st.markdown(f"""
    <div style="text-align: center; margin-bottom: 20px;">
        <h1 style="color: #9B59B6; font-size: 2.5em;">🧪 {get_translation('eye_detective_game', st.session_state.language, default='Eye Detective Game!')} 👀</h1>
        <p style="font-size: 1.2em; color: #8E44AD;">{get_translation('track_eyes_reading', st.session_state.language, default='Track your eyes while reading!')} 🎯</p>
    </div>
""", unsafe_allow_html=True)

# Get user info
user = _get_user()

# Initialize reading text based on language
if "reading_text" not in st.session_state:
    if st.session_state.language == 'es':
        st.session_state["reading_text"] = "El rápido zorro marrón salta sobre el perro perezoso. 🌟"
    else:
        st.session_state["reading_text"] = "The quick brown fox jumps over the lazy dog. 🌟"

# Create tabs
tab1, tab2, tab3 = st.tabs([
    f"👁️ {get_translation('real_time_tracker', st.session_state.language, default='Real-Time Eye Tracker')}",
    f"🔤 {get_translation('word_detective', st.session_state.language, default='Word Detective')}",
    f"✍️ {get_translation('letter_artist', st.session_state.language, default='Letter Artist')}"
])

def process_eye_tracking_frame(frame: np.ndarray):
    """
    Process a single frame for eye tracking with enhanced error handling and validation.
    
    Args:
        frame: Input frame in BGR format
        
    Returns:
        EyeTrackingResult object if successful, None otherwise
    """
    try:
        if frame is None or frame.size == 0:
            st.warning("Empty frame received")
            return None
            
        if not hasattr(st.session_state, 'eye_tracker'):
            try:
                # Try MediaPipe tracker first
                from services.real_time_eye_tracker import RealTimeEyeTracker
                st.session_state.eye_tracker = RealTimeEyeTracker()
                st.session_state.tracker_type = "mediapipe"
            except Exception:
                try:
                    # Fallback to simple tracker
                    from services.simple_eye_tracker import SimpleEyeTracker
                    st.session_state.eye_tracker = SimpleEyeTracker()
                    st.session_state.tracker_type = "simple"
                except Exception as e:
                    st.error(f"Failed to initialize any eye tracker: {e}")
                    return None
        
        # Process the frame with the eye tracker
        result = st.session_state.eye_tracker.track_eyes(frame)
        
        if result and hasattr(result, 'is_valid') and result.is_valid():
            # Add gaze points to session
            current_time = time.time()
            
            # Initialize gaze points if not exists
            if 'gaze_points' not in st.session_state:
                st.session_state.gaze_points = []
                
            # Add left eye point if available
            if result.left_eye and all(0 <= x <= 1 for x in result.left_eye):
                st.session_state.gaze_points.append(GazePoint(
                    x=result.left_eye[0],
                    y=result.left_eye[1],
                    timestamp=current_time,
                    confidence=getattr(result, 'confidence', 0.8),
                    source='left_eye'
                ))
            
            # Add right eye point if available
            if result.right_eye and all(0 <= x <= 1 for x in result.right_eye):
                st.session_state.gaze_points.append(GazePoint(
                    x=result.right_eye[0],
                    y=result.right_eye[1],
                    timestamp=current_time,
                    confidence=getattr(result, 'confidence', 0.8),
                    source='right_eye'
                ))
            
            # Add combined gaze point (average of both eyes if available)
            valid_eyes = []
            if result.left_eye and all(0 <= x <= 1 for x in result.left_eye):
                valid_eyes.append(result.left_eye)
            if result.right_eye and all(0 <= x <= 1 for x in result.right_eye):
                valid_eyes.append(result.right_eye)
                
            if valid_eyes:
                avg_x = sum(eye[0] for eye in valid_eyes) / len(valid_eyes)
                avg_y = sum(eye[1] for eye in valid_eyes) / len(valid_eyes)
                
                # Initialize eye_positions if not exists
                if 'eye_positions' not in st.session_state:
                    st.session_state.eye_positions = []
                    
                st.session_state.eye_positions.append((avg_x, avg_y))
                
                # Update the eye tracking session
                if 'eye_tracking_session' not in st.session_state:
                    from services.eye_detection import EyeTrackingSession
                    st.session_state.eye_tracking_session = EyeTrackingSession()
                    
                st.session_state.eye_tracking_session.add_position(avg_x, avg_y)
            
            return result
        
        return None
        
    except Exception as e:
        st.error(f"Error processing frame: {str(e)}")
        import traceback
        st.text(traceback.format_exc())
        return None

def show_eye_tracking_tab():
    """Show the eye tracking tab with camera input and visualization"""
    st.markdown(f"### 🎮 {get_translation('real_time_eye_tracking', st.session_state.language, default='Real-Time Live Eye Tracking')}")
    
    # Initialize canvas key in session state if not exists
    if 'canvas_key' not in st.session_state:
        st.session_state.canvas_key = str(time.time())
    
    # Define columns for the control buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    # Check if webcam is available with better error handling
    try:
        webcam_available = estimate_from_webcam_available()
        if not webcam_available:
            # Try to initialize the camera directly to get more detailed error
            test_cam = cv2.VideoCapture(0)
            if not test_cam.isOpened():
                st.error(get_translation('webcam_not_opening', st.session_state.language, 
                                      default='⚠️ Could not open webcam. Please check if it is being used by another application.'))
                test_cam.release()
                return
            test_cam.release()
            
            st.warning(get_translation('webcam_not_available', st.session_state.language, 
                                     default='⚠️ Webcam not detected. Please connect a webcam to use this feature.'))
            return
    except Exception as e:
        st.error(f"Error accessing webcam: {str(e)}")
        return
    
    # Display instructions
    st.info(get_translation('eye_tracking_instructions', st.session_state.language, 
                          default='🎯 Position yourself in front of the camera and read the text. We\'ll track your eyes in real-time! 👀'))
    
    # Reading text area
    reading_text = st.text_area(
        get_translation('read_this_text', st.session_state.language, default='📚 Read this text while we track your eyes:'),
        st.session_state["reading_text"],
        height=150,
        key="reading_text_input",
    )
    st.session_state["reading_text"] = reading_text
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button(
            f"▶️ {get_translation('start_tracking', st.session_state.language, default='Start Live Tracking')}", 
            use_container_width=True, 
            type="primary",
            key="start_live_tracking_button"
        ):
            st.session_state.tracking_active = True
            st.session_state.tracking_start_time = time.time()
            st.session_state.eye_positions = []
            st.session_state.gaze_points = []
            if 'eye_tracking_session' not in st.session_state:
                st.session_state.eye_tracking_session = EyeTrackingSession(max_positions=500)
            st.rerun()
            
    with col2:
        if st.button(
            f"⏹️ {get_translation('stop_tracking', st.session_state.language, default='Stop Tracking')}", 
            use_container_width=True,
            key="stop_tracking_button"
        ):
            st.session_state.tracking_active = False
            st.rerun()
            
    with col3:
        if st.button(
            f"🔄 {get_translation('reset_tracking', st.session_state.language, default='Reset')}", 
            use_container_width=True,
            key="reset_tracking_button"
        ):
            st.session_state.eye_positions = []
            st.session_state.gaze_points = []
            if 'eye_tracking_session' in st.session_state:
                st.session_state.eye_tracking_session = EyeTrackingSession(max_positions=500)
            st.rerun()
    
    st.markdown("---")
    
    # Initialize result variable at function scope
    result = None
    cv2_img = None
    
    # Main content area with camera and metrics
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Camera input
        st.markdown(f"### 📷 {get_translation('camera_feed', st.session_state.language, default='Camera Feed')}")
        
        # Show camera with face mesh overlay
        camera_container = st.empty()
        
        # Get camera input
        img_file_buffer = st.camera_input(
            get_translation('look_at_camera', st.session_state.language, default='Look at the camera'),
            key="camera"
        )
        
        if img_file_buffer is not None:
            try:
                # Convert the image to OpenCV format
                bytes_data = img_file_buffer.getvalue()
                cv2_img = cv2.imdecode(
                    np.frombuffer(bytes_data, np.uint8), 
                    cv2.IMREAD_COLOR
                )
                
                # Process the frame for eye tracking
                if st.session_state.tracking_active:
                    result = process_eye_tracking_frame(cv2_img)
            except Exception as e:
                st.error(f"Error processing camera frame: {str(e)}")
            
            if result and hasattr(result, 'is_valid') and result.is_valid():
                # Display the annotated frame if available
                if hasattr(result, 'annotated_frame') and result.annotated_frame is not None:
                    camera_container.image(
                        cv2.cvtColor(result.annotated_frame, cv2.COLOR_BGR2RGB),
                        channels="RGB",
                        use_column_width=True,
                        caption=get_translation('camera_feed_with_landmarks', st.session_state.language, 
                                             default='Face mesh and eye landmarks')
                    )
                
                # Update eye positions if eyes are detected
                if result.left_eye is not None or result.right_eye is not None:
                    if 'eye_positions' not in st.session_state:
                        st.session_state.eye_positions = []
                    
                    # Calculate average position if both eyes are detected
                    if result.left_eye is not None and result.right_eye is not None:
                        avg_x = (result.left_eye[0] + result.right_eye[0]) / 2
                        avg_y = (result.left_eye[1] + result.right_eye[1]) / 2
                        st.session_state.eye_positions.append((avg_x, avg_y))
                    # Use single eye if only one is detected
                    elif result.left_eye is not None:
                        st.session_state.eye_positions.append((result.left_eye[0], result.left_eye[1]))
                    elif result.right_eye is not None:
                        st.session_state.eye_positions.append((result.right_eye[0], result.right_eye[1]))
    
    with col2:
        # Display metrics
        st.markdown(f"### 📊 {get_translation('eye_metrics', st.session_state.language, default='Eye Tracking Metrics')}")
        
        # Show basic metrics if available
        if result is not None and hasattr(result, 'metrics') and result.metrics:
            metrics = result.metrics
            
            # Basic metrics
            col1, col2 = st.columns(2)
            with col1:
                st.metric("", f"{metrics.blink_rate:.1f} blinks/min")
                st.metric("", f"{metrics.gaze_stability:.1f}%")
            with col2:
                st.metric("", f"{metrics.avg_fixation_duration:.1f}s")
                st.metric("", f"{metrics.avg_saccade_length:.1f}px")
                
        # Add heatmap visualization
        if st.session_state.get('eye_positions') and len(st.session_state.eye_positions) > 0:
            st.markdown("### 🔥 Your Real-Time Eye Movement")
            
            # Create a heatmap from gaze points
            try:
                # Set default dimensions for the heatmap
                default_width, default_height = 800, 600
                
                # Get dimensions from the camera feed if available
                if 'cv2_img' in locals() and cv2_img is not None and hasattr(cv2_img, 'shape') and len(cv2_img.shape) >= 2:
                    height, width = cv2_img.shape[:2]
                else:
                    width, height = default_width, default_height
                    st.warning("⚠️ Using default dimensions for heatmap. Camera feed not available.")
                
                # Create a blank heatmap with the determined dimensions
                heatmap = np.zeros((height, width), dtype=np.float32)
                
                # Add points to heatmap with error handling
                if hasattr(st.session_state, 'eye_positions') and st.session_state.eye_positions is not None:
                    for point in st.session_state.eye_positions:
                        try:
                            if len(point) >= 2:  # Ensure point has x and y coordinates
                                x, y = point[0], point[1]
                                # Convert from relative to absolute coordinates
                                abs_x = int(x * width)
                                abs_y = int(y * height)
                                
                                # Ensure coordinates are within bounds
                                if 0 <= abs_x < width and 0 <= abs_y < height:
                                    # Add a Gaussian blob at the gaze position
                                    cv2.circle(heatmap, (abs_x, abs_y), 30, 1.0, -1)
                        except Exception as e:
                            st.warning(f"Warning: Could not process point {point}: {str(e)}")
                            continue
                
                # Apply Gaussian blur to smooth the heatmap with error handling
                try:
                    # Ensure heatmap is not empty
                    if np.max(heatmap) > 0:
                        # Use an odd kernel size
                        kernel_size = 99
                        if kernel_size > min(heatmap.shape[0], heatmap.shape[1]):
                            kernel_size = min(heatmap.shape[0], heatmap.shape[1])
                            if kernel_size % 2 == 0:  # Ensure odd kernel size
                                kernel_size = max(3, kernel_size - 1)
                        heatmap = cv2.GaussianBlur(heatmap, (kernel_size, kernel_size), 30)
                except Exception as e:
                    st.warning(f"Warning: Could not apply Gaussian blur: {str(e)}")
                    # Create a simple blur as fallback
                    if np.max(heatmap) > 0:
                        heatmap = cv2.blur(heatmap, (15, 15))
                
                # Normalize the heatmap
                if np.max(heatmap) > 0:
                    heatmap = heatmap / np.max(heatmap)
                
                # Create the figure with a clean, modern style
                fig = go.Figure()
                
                # Add heatmap with blue-to-red colorscale matching the reference image
                fig.add_trace(go.Heatmap(
                    z=heatmap,
                    colorscale=[
                        [0.0, 'rgba(0, 0, 0, 0)'],      # Transparent for no data
                        [0.1, 'rgba(0, 0, 255, 0.3)'],   # Light blue
                        [0.3, 'rgba(0, 255, 255, 0.6)'], # Cyan
                        [0.5, 'rgba(0, 255, 0, 0.8)'],   # Green
                        [0.7, 'rgba(255, 255, 0, 0.9)'], # Yellow
                        [1.0, 'rgba(255, 0, 0, 1.0)']    # Red
                    ],
                    showscale=True,
                    hoverinfo='z',
                    colorbar=dict(
                        title=dict(
                            text='Gaze Intensity',
                            font=dict(size=12, color='#333'),
                            side='right'
                        ),
                        thickness=15,
                        len=0.8,
                        yanchor='middle',
                        y=0.5,
                        x=1.02,
                        tickvals=[0, 0.5, 1],
                        ticktext=['Low', 'Medium', 'High'],
                        tickfont=dict(color='#333')
                    )
                ))
                
                # Update layout to match the reference style
                fig.update_layout(
                    title=dict(
                        text='Gaze Heatmap Analysis',
                        font=dict(size=20, color='#333', family='Arial, sans-serif'),
                        x=0.5,
                        xanchor='center',
                        y=0.95,
                        pad=dict(b=20)
                    ),
                    width=800,
                    height=600,
                    margin=dict(l=60, r=100, t=80, b=60),
                    xaxis=dict(
                        title=dict(
                            text='X Position',
                            font=dict(size=12, color='#666')
                        ),
                        showgrid=False,
                        zeroline=False,
                        showline=True,
                        linewidth=1,
                        linecolor='#ddd',
                        showticklabels=True,
                        tickfont=dict(color='#666')
                    ),
                    yaxis=dict(
                        title=dict(
                            text='Y Position',
                            font=dict(size=12, color='#666')
                        ),
                        showgrid=False,
                        zeroline=False,
                        showline=True,
                        linewidth=1,
                        linecolor='#ddd',
                        showticklabels=True,
                        tickfont=dict(color='#666'),
                        scaleanchor="x",
                        scaleratio=1
                    ),
                    plot_bgcolor='white',
                    paper_bgcolor='white',
                    showlegend=False,
                    font=dict(family='Arial, sans-serif')
                )
                
                # Display metrics in a row
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Points", len(st.session_state.eye_positions))
                with col2:
                    st.metric("Time", "N/A")
                with col3:
                    if len(st.session_state.eye_positions) > 0:
                        points = np.array(st.session_state.eye_positions)
                        x_range = np.ptp(points[:, 0])
                        y_range = np.ptp(points[:, 1])
                        st.metric("X Range", f"{x_range:.3f}")
                        st.metric("Y Range", f"{y_range:.3f}")
                
                # Create columns for heatmap and drawing canvas
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    # Display the heatmap
                    st.plotly_chart(fig, use_container_width=True, config={
                        'displayModeBar': True,
                        'scrollZoom': False,
                        'displaylogo': False,
                        'modeBarButtonsToRemove': ['select2d', 'lasso2d', 'autoScale2d']
                    })
                
                with col2:
                    st.markdown("### ✏️ Drawing Tools")
                    
                    # Drawing mode selection
                    drawing_mode = st.selectbox(
                        "Tool:",
                        ["freedraw", "line", "rect", "circle", "transform"],
                        key="drawing_mode"
                    )
                    
                    # Color picker
                    stroke_color = st.color_picker("Color:", "#FF0000")
                    
                    # Stroke width
                    stroke_width = st.slider("Stroke width: ", 1, 25, 3)
                    
                    # Create a drawing canvas
                    canvas_result = st_canvas(
                        fill_color="rgba(255, 165, 0, 0.3)",
                        stroke_width=stroke_width,
                        stroke_color=stroke_color,
                        background_color="#000000",
                        height=400,
                        width=300,
                        drawing_mode=drawing_mode,
                        key="canvas",
                    )
                    
                    # Save drawing button
                    if st.button("💾 Save Drawing"):
                        if canvas_result.json_data is not None:
                            # Save the drawing data
                            st.session_state.drawing_data = canvas_result.json_data
                            st.success("Drawing saved!")
                    
                    # Clear canvas button
                    if st.button("🗑️ Clear Canvas"):
                        st.session_state.canvas_key = str(time.time())
                        st.rerun()
                
            except Exception as e:
                st.error(f"Error generating heatmap: {str(e)}")
                st.warning("Make sure you have enough tracking data and the eye tracker is working properly.")
        else:
            st.info(get_translation('no_tracking_data', st.session_state.language, 
                                  default='No tracking data available. Start tracking to see metrics.'))

    # ... rest of the code remains the same ...
def show_word_detective_tab():
    """Show the word guessing game tab"""
    st.markdown("### 🔤 Word Detective Game")
    st.info("🎯 Can you guess the missing letters?")
    
    # Initialize game state if not exists
    if "current_word" not in st.session_state:
        st.session_state.current_word = None
        st.session_state.guesses_left = 3
        st.session_state.score = 0
        st.session_state.guess = ""
        st.session_state.guessed_letters = set()
        st.session_state.game_started = False
        st.session_state.game_won = False
        
    # Get a new word if needed
    if st.session_state.current_word is None:
        # Get a random word from the word bank for the current language
        lang = st.session_state.language
        if lang in WORD_BANK and WORD_BANK[lang]:
            word_pairs = list(WORD_BANK[lang].items())
            if word_pairs:  # Ensure we have words to choose from
                word_pair = random.choice(word_pairs)
                if len(word_pair) == 2:  # Ensure we have exactly two values
                    st.session_state.current_word = word_pair
                    st.session_state.guesses_left = 3
                    st.session_state.guess = ""
                    st.session_state.guessed_letters = set()
                    st.session_state.game_started = True
                    st.session_state.game_won = False
    
    # Display the current word with blanks
    if st.session_state.game_started and st.session_state.current_word and len(st.session_state.current_word) == 2:
        try:
            masked, correct = st.session_state.current_word
            st.markdown(f"### {masked}")
            
            # Show word with blanks
            display_word = ""
            for i, c in enumerate(correct):
                if c.lower() in st.session_state.guessed_letters or c.upper() in st.session_state.guessed_letters:
                    display_word += c + " "
                elif c == " ":
                    display_word += "  "
                else:
                    display_word += "_ "
            
            st.markdown(f"### {display_word}")
            
            # Get user's guess
            guess = st.text_input("Guess a letter or the whole word:", 
                                key="guess_input", 
                                value=st.session_state.guess,
                                max_chars=20)
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                if st.button("Submit Guess", key="submit_guess"):
                    if guess:
                        guess = guess.lower()
                        # Check if the guess is correct
                        if guess == correct.lower():
                            st.session_state.score += 10
                            st.session_state.game_won = True
                            st.success("✅ Correct! Great job!")
                        elif len(guess) == 1 and guess.isalpha():
                            # Single letter guess
                            st.session_state.guessed_letters.add(guess)
                            if guess not in correct.lower():
                                st.session_state.guesses_left -= 1
                                st.error(f"❌ Letter not in word! {st.session_state.guesses_left} guesses left.")
                            else:
                                st.success(f"✅ Good guess!")
                        else:
                            # Whole word guess
                            st.session_state.guesses_left -= 1
                            st.error(f"❌ Incorrect! {st.session_state.guesses_left} guesses left.")
                        
                        # Check win/lose conditions
                        if (all(c.lower() in st.session_state.guessed_letters for c in correct if c.isalpha()) or 
                            guess == correct.lower()):
                            st.session_state.game_won = True
                            st.session_state.score += 10
                            st.success("🎉 You won! 🎉")
                        
                        if st.session_state.guesses_left <= 0 and not st.session_state.game_won:
                            st.error(f"❌ Game Over! The word was: {correct}")
                            st.session_state.game_started = False
                        
                        st.session_state.guess = ""
                        st.rerun()
            
            with col2:
                if st.button("New Word", key="new_word"):
                    st.session_state.current_word = None
                    st.session_state.guess = ""
                    st.rerun()
            
            # Show score and remaining guesses
            st.markdown(f"### 🏆 Score: {st.session_state.score}")
            st.markdown(f"### ❤️ Guesses Left: {st.session_state.guesses_left}")
            
            # Show used letters
            if st.session_state.guessed_letters:
                st.markdown("### 🔤 Used Letters: " + ", ".join(sorted(st.session_state.guessed_letters)))
            
        except (ValueError, TypeError) as e:
            st.error("Error initializing word game. Please try again or refresh the page.")
            st.session_state.current_word = None
            st.rerun()
    else:
        if not st.session_state.game_started:
            if st.button("Start New Game"):
                st.session_state.current_word = None
                st.session_state.guess = ""
                st.rerun()
        else:
            st.info("Loading a new word...")
            st.session_state.current_word = None
            st.rerun()
        st.session_state.game_won = False
    if 'hint_used' not in st.session_state:
        st.session_state.hint_used = False
    
    # Get word bank for current language
    word_bank = get_word_bank()
    
    # Start new game if not already started
    if not st.session_state.game_started or st.session_state.game_won:
        # Select a random word from the word bank
        word_key = np.random.choice(list(word_bank.keys()))
        st.session_state.current_word = word_bank[word_key]
        st.session_state.guessed_letters = set()
        st.session_state.game_started = True
        st.session_state.game_won = False
        st.session_state.hint_used = False
    
    # Display the word with blanks for unguessed letters
    display_word = ""
    for letter in st.session_state.current_word:
        if letter.lower() in st.session_state.guessed_letters:
            display_word += f" {letter} "
        else:
            display_word += " _ "
    
    st.markdown(f"### {display_word}", unsafe_allow_html=True)
    
    # Check if game is won
    if all(letter.lower() in st.session_state.guessed_letters for letter in st.session_state.current_word):
        st.balloons()
        st.success(get_translation('word_guessed_correctly', st.session_state.language, 
                                 default='🎉 Congratulations! You guessed the word correctly!'))
        st.session_state.game_won = True
        
        # Add score to user's profile
        user = _get_user()
        if user:
            score = len(st.session_state.current_word) * 10
            if st.session_state.hint_used:
                score = max(1, score // 2)  # Half points if hint was used
            repo.add_score(user.id, score, "word_game")
    
    # Display alphabet buttons
    st.markdown("### {}".format(get_translation('guess_letter', st.session_state.language, default='Guess a letter:')))
    
    # Create 3 columns for the alphabet buttons
    col1, col2, col3 = st.columns(3)
    
    # Split the alphabet into 3 parts
    alphabet = 'abcdefghijklmnopqrstuvwxyz'
    if st.session_state.language == 'es':
        # Add Spanish-specific letters
        alphabet = 'abcdefghijklmnñopqrstuvwxyz'
    
    part1 = alphabet[:len(alphabet)//3]
    part2 = alphabet[len(alphabet)//3:2*len(alphabet)//3]
    part3 = alphabet[2*len(alphabet)//3:]
    
    # Function to create a button for a letter
    def letter_button(letter, col):
        if col.button(letter.upper(), use_container_width=True, 
                     disabled=letter in st.session_state.guessed_letters):
            st.session_state.guessed_letters.add(letter)
            st.rerun()
    
    # Add buttons for each letter
    with col1:
        for letter in part1:
            letter_button(letter, col1)
    
    with col2:
        for letter in part2:
            letter_button(letter, col2)
    
    with col3:
        for letter in part3:
            letter_button(letter, col3)
    
    # Add hint button
    if not st.session_state.hint_used and not st.session_state.game_won:
        if st.button(f"💡 {get_translation('get_hint', st.session_state.language, default='Get a Hint')}"):
            # Find a letter that hasn't been guessed yet
            for letter in st.session_state.current_word.lower():
                if letter not in st.session_state.guessed_letters:
                    st.session_state.guessed_letters.add(letter)
                    st.session_state.hint_used = True
                    st.rerun()
                    break
    
    # Add new game button
    if st.button(f"🔄 {get_translation('new_word', st.session_state.language, default='New Word')}"):
        st.session_state.game_started = False
        st.rerun()
    
    # Display the current score
    user = _get_user()
    if user:
        scores = repo.get_user_scores(user.id)
        # Filter scores for word game and sum them
        word_game_scores = [score.value for score in scores if score.activity_name == "word_game"]
        total_score = sum(word_game_scores)
        st.markdown(f"### 🏆 {get_translation('your_score', st.session_state.language, default='Your Score')}: {total_score}")

# Create tabs for different features
tab1, tab2, tab3, tab4 = st.tabs([
    "👁️ " + get_translation('eye_tracking', st.session_state.language, default='Eye Tracking'),
    "🔤 " + get_translation('word_game', st.session_state.language, default='Word Game'),
    "✍️ " + get_translation('letter_artist', st.session_state.language, default='Letter Artist'),
    "✍️ " + get_translation('drawing', st.session_state.language, default='Drawing')
])

with tab1:
    # Add camera test option
    st.markdown("### 📷 Camera Setup")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("📸 Direct Camera", use_container_width=True, key="direct_camera_button"):
            try:
                from components.direct_camera import main_direct_camera
                main_direct_camera()
            except Exception as e:
                st.error(f"Direct camera not available: {e}")
    
    with col2:
        if st.button("🎯 Start Eye Tracking", use_container_width=True, type="primary", key="start_eye_tracking_button"):
            try:
                from components.real_time_tracking import show_real_time_tracking
                show_real_time_tracking()
            except Exception as e:
                st.error(f"Real-time tracking component not available: {e}")
                # Fallback to original eye tracking tab
                show_eye_tracking_tab()
    
    st.markdown("---")
    
    # Show real-time tracking by default
    try:
        from components.real_time_tracking import show_real_time_tracking
        show_real_time_tracking()
    except Exception as e:
        st.error(f"Real-time tracking component not available: {e}")
        # Fallback to original eye tracking tab
        show_eye_tracking_tab()
    
with tab2:
    show_word_detective_tab()
    
def generate_heatmap_from_drawing(drawing_data, width=600, height=400):
    """Generate a heatmap from drawing data"""
    if not drawing_data or 'objects' not in drawing_data or not drawing_data['objects']:
        return None
        
    # Create a blank canvas
    heatmap = np.zeros((height, width), dtype=np.float32)
    
    # Process each object in the drawing
    for obj in drawing_data['objects']:
        if obj['type'] == 'path':
            # Extract points from the path
            points = []
            path = obj['path']
            
            # Convert path to list of points
            for i in range(0, len(path), 2):
                if i + 1 < len(path):
                    x = int(path[i] * width)
                    y = int(path[i+1] * height)
                    points.append((x, y))
            
            # Draw lines between consecutive points
            for i in range(1, len(points)):
                x1, y1 = points[i-1]
                x2, y2 = points[i]
                
                # Draw a line with thickness based on stroke width
                stroke_width = obj.get('strokeWidth', 5)
                cv2.line(heatmap, (x1, y1), (x2, y2), 1.0, stroke_width)
                
                # Add points along the line for better coverage
                line_points = np.linspace([x1, y1], [x2, y2], 20).astype(int)
                for x, y in line_points:
                    if 0 <= x < width and 0 <= y < height:
                        heatmap[y, x] += 1.0
    
    # Apply Gaussian blur to create a smooth heatmap
    if np.max(heatmap) > 0:  # Only blur if there's something to blur
        kernel_size = min(51, min(width, height) // 10)  # Dynamic kernel size
        if kernel_size % 2 == 0:  # Ensure odd kernel size
            kernel_size += 1
        heatmap = cv2.GaussianBlur(heatmap, (kernel_size, kernel_size), 0)
    
    # Normalize the heatmap
    if np.max(heatmap) > 0:
        heatmap = heatmap / np.max(heatmap)
    
    return heatmap

with tab3:
    st.markdown(f"### ✍️ {get_translation('letter_artist', st.session_state.language, default='Letter Artist')}")
    
    # Initialize session state for drawing data with a default empty drawing
    if 'letter_artist' not in st.session_state:
        st.session_state.letter_artist = {
            'drawing_data': {
                'version': '4.4.0',
                'objects': [],
                'background': '#ffffff'
            },
            'show_heatmap': False,
            'stroke_width': 5,
            'stroke_color': '#4A6FA5',
            'drawing_mode': 'freedraw',
            'initialized': True
        }
    
    # Create two columns for canvas and controls
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Instructions with better visual hierarchy
        with st.expander("ℹ️ How to use", expanded=True):
            st.markdown("""
            ### Let's practice writing letters! ✨
            
            1. Select a letter to practice on the right
            2. Use your mouse or stylus to trace the letter
            3. Toggle heatmap to see your drawing intensity
            4. Use the tools below to customize your drawing
            """)
        
        # Create a canvas container with better styling
        st.markdown("### ✏️ Drawing Area")
        
        # Drawing tools in a row
        tool_col1, tool_col2, tool_col3, tool_col4 = st.columns([1, 1, 1, 2])
        
        with tool_col1:
            st.session_state.letter_artist['stroke_width'] = st.slider(
                "Brush Size", 1, 20, 
                st.session_state.letter_artist.get('stroke_width', 5),
                key="brush_size"
            )
        with tool_col2:
            st.session_state.letter_artist['stroke_color'] = st.color_picker(
                "Color", 
                st.session_state.letter_artist.get('stroke_color', '#4A6FA5'),
                key="brush_color"
            )
        with tool_col3:
            st.session_state.letter_artist['drawing_mode'] = st.selectbox(
                "Tool",
                ["freedraw", "line", "rect", "circle"],
                index=["freedraw", "line", "rect", "circle"].index(
                    st.session_state.letter_artist.get('drawing_mode', 'freedraw')
                ),
                key="drawing_mode_selector"
            )
        
        # Create a container with a border to make the drawing area more prominent
        drawing_container = st.container(border=True)
        
        with drawing_container:
            # Main drawing canvas with persistence
            canvas_result = st_canvas(
                fill_color="rgba(255, 255, 255, 0.0)",  # Transparent fill
                stroke_width=st.session_state.letter_artist['stroke_width'],
                stroke_color=st.session_state.letter_artist['stroke_color'],
                background_color="#ffffff",
                update_streamlit=True,
                height=400,
                width=600,
                drawing_mode=st.session_state.letter_artist['drawing_mode'],
                initial_drawing=st.session_state.letter_artist.get('drawing_data'),
                key="letter_canvas",
                display_toolbar=True,
                point_display_radius=st.session_state.letter_artist['stroke_width'] // 2
            )
        
        # Ensure we always have a valid drawing data structure
        if canvas_result.json_data is not None:
            st.session_state.letter_artist['drawing_data'] = {
                'version': '4.4.0',
                'objects': canvas_result.json_data.get('objects', []),
                'background': '#ffffff'
            }
        
        # Action buttons below the canvas
        action_col1, action_col2, action_col3 = st.columns(3)
        with action_col1:
            if st.button("🔄 Clear Drawing", use_container_width=True):
                st.session_state.letter_artist['drawing_data'] = {
                    'version': '4.4.0',
                    'objects': [],
                    'background': '#ffffff'
                }
                st.session_state.letter_artist['show_heatmap'] = False
                st.rerun()
        with action_col2:
            if st.button("🔥 Toggle Heatmap", use_container_width=True):
                st.session_state.letter_artist['show_heatmap'] = not st.session_state.letter_artist.get('show_heatmap', False)
        with action_col3:
            if st.button("💾 Save Drawing", use_container_width=True):
                if canvas_result.image_data is not None:
                    st.session_state.drawing_data = canvas_result.json_data
                    st.success("🎨 Drawing saved!")
        
        # Always maintain the drawing data in the session state
        st.session_state.drawing_data = st.session_state.letter_artist.get('drawing_data', {
            'version': '4.4.0',
            'objects': [],
            'background': '#ffffff'
        })
    
    with col2:
        st.markdown("### 🔤 Letter to Practice")
        
        # Show sample letter to trace in a card
        sample_letter = st.selectbox(
            "Select a letter to practice",
            ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", 
             "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"],
            index=0,
            key="selected_letter"
        )
        
        # Display the selected letter in a nice box with tracing guide
        st.markdown("### ✨ Trace This Letter")
        st.markdown(
            f"<div style='background: #f8f9fa; border-radius: 15px; padding: 20px; text-align: center;'>"
            f"<div style='font-size: 200px; color: #4A6FA5; line-height: 1;'>{sample_letter}</div>"
            f"<div style='margin-top: 15px; color: #666; font-size: 14px;'>"
            f"Trace this letter in the drawing area</div></div>",
            unsafe_allow_html=True
        )
        
        # Drawing stats
        st.markdown("### 📊 Drawing Stats")
        if st.session_state.get('drawing_data') and st.session_state.drawing_data.get('objects'):
            stroke_count = len([obj for obj in st.session_state.drawing_data['objects'] 
                              if obj.get('type') == 'path'])
            st.metric("Strokes Used", stroke_count)
        else:
            st.metric("Strokes Used", "0")
        
        # Drawing tips in an expander
        with st.expander("🎯 Drawing Tips", expanded=True):
            st.markdown("""
            **For best results:**
            - Start at the top of the letter
            - Follow the stroke order
            - Keep your lines smooth
            - Practice each letter 5 times
            
            **Hotkeys:**
            - `Z` to undo
            - `Shift+Z` to redo
            - `C` to clear
            """)
    
    # Display heatmap if enabled
    if st.session_state.letter_artist.get('show_heatmap', False) and st.session_state.letter_artist.get('drawing_data', {}).get('objects'):
        st.markdown("### 🔥 Drawing Heatmap Analysis")
        
        # Create columns for heatmap and metrics
        heat_col1, heat_col2 = st.columns([2, 1])
        
        with heat_col1:
            # Generate heatmap from drawing data
            heatmap = generate_heatmap_from_drawing(st.session_state.drawing_data)
            
            if heatmap is not None:
                # Calculate some basic metrics
                total_ink = np.sum(heatmap)
                max_intensity = np.max(heatmap) if heatmap.size > 0 else 0
                
                # Create a figure with the heatmap
                fig = go.Figure(data=go.Heatmap(
                    z=heatmap,
                    colorscale=[
                        [0, 'rgba(0,0,0,0)'],
                        [0.2, 'rgba(0,0,255,0.5)'],
                        [0.6, 'rgba(255,255,0,0.8)'],
                        [1.0, 'rgba(255,0,0,1)']
                    ],
                    showscale=True,
                    hoverinfo='z',
                    colorbar=dict(
                        title=dict(
                            text='Drawing Intensity',
                            side='right'
                        )
                    )
                ))
                
                fig.update_layout(
                    title='Where You Drew the Most',
                    width=600,
                    height=400,
                    xaxis_title="X Position",
                    yaxis_title="Y Position",
                    yaxis=dict(autorange='reversed'),  # Flip Y axis to match canvas
                    margin=dict(l=20, r=20, t=40, b=20)
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
        with heat_col2:
            st.markdown("### 📊 Drawing Analysis")
            
            if heatmap is not None:
                # Calculate metrics
                total_ink = np.sum(heatmap)
                max_intensity = np.max(heatmap) if heatmap.size > 0 else 0
                coverage = np.count_nonzero(heatmap) / heatmap.size * 100
                
                st.metric("Drawing Intensity", f"{max_intensity*100:.1f}%")
                st.metric("Canvas Coverage", f"{coverage:.1f}%")
                st.metric("Total Strokes", 
                         len(st.session_state.drawing_data.get('objects', [])))
                
                # Drawing feedback
                st.markdown("### 💡 Feedback")
                if max_intensity > 0.8:
                    st.success("Great pressure control!")
                elif max_intensity < 0.3:
                    st.warning("Try pressing harder for better visibility")
                
                if coverage < 20:
                    st.info("You might want to cover more of the canvas")
                
                # Practice tip
                st.markdown("""
                **Tip for next time:**
                - Try to maintain consistent pressure
                - Follow the letter strokes
                - Take your time with each line
                """)

    # Display the current drawing (for debugging)
    if st.session_state.get('debug_mode', False):
        st.json(st.session_state.drawing_data)

    # Define columns for the control buttons
    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button(
            f" {get_translation('clear_canvas', st.session_state.language, default='Clear Canvas')}", 
            use_container_width=True,
            key="clear_canvas_button"
        ):
            st.session_state["drawing_data"] = None
            st.rerun()

    with col2:
        if st.button(
            " Stop Tracking", 
            use_container_width=True,
            key="stop_tracking_button"
        ):
            st.session_state["tracking_active"] = False
            if st.session_state.get("tracking_start_time"):
                elapsed = time.time() - st.session_state["tracking_start_time"]
                st.success(f"⏱️ Tracked for {elapsed:.1f} seconds!")
                st.session_state["tracking_start_time"] = None
            st.rerun()
    
    with col3:
        if st.button(
            "🗑️ Clear Data", 
            use_container_width=True,
            key="clear_data_button"
        ):
            st.session_state["eye_positions"] = deque(maxlen=200)
            st.session_state["tracking_start_time"] = None
            st.success("🧹 Tracking data cleared!")
            st.rerun()
    
    # Add camera input for eye tracking
    video_frames = st.camera_input(
        "👁️ Live Eye Tracking - Read the text above!",
        key="live_eye_tracking",
        help="Position yourself so your face is visible. Read the text above while we track your eyes!"
    )
    
    if video_frames is not None:
        bytes_data = video_frames.getvalue()
        nparr = np.frombuffer(bytes_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is not None and st.session_state.get("eye_tracker"):
            tracker = st.session_state["eye_tracker"]
            result = tracker.track_eyes(frame)
            
            if result and hasattr(result, 'is_valid') and result.is_valid():
                # Display annotated frame if available
                if hasattr(result, 'annotated_frame') and result.annotated_frame is not None:
                    st.image(result.annotated_frame, channels="BGR", caption="👁️ Your eyes detected in real-time!")
                
                # Calculate and store gaze points if eyes are detected
                if 'eye_positions' not in st.session_state:
                    st.session_state.eye_positions = []
                    
                if result.left_eye is not None and result.right_eye is not None:
                    # Both eyes detected
                    avg_x = (result.left_eye[0] + result.right_eye[0]) / 2
                    avg_y = (result.left_eye[1] + result.right_eye[1]) / 2
                    st.session_state.eye_positions.append((avg_x, avg_y))
                elif result.left_eye is not None:
                    # Only left eye detected
                    st.session_state.eye_positions.append((result.left_eye[0], result.left_eye[1]))
                elif result.right_eye is not None:
                    # Only right eye detected
                    st.session_state.eye_positions.append((result.right_eye[0], result.right_eye[1]))
                    
                    # Show real-time metrics
                    col_metric1, col_metric2, col_metric3 = st.columns(3)
                    with col_metric1:
                        st.metric("🎯 Gaze X", f"{avg_x:.3f}")
                    with col_metric2:
                        st.metric("🎯 Gaze Y", f"{avg_y:.3f}")
                    with col_metric3:
                        st.metric("📊 Points Tracked", len(st.session_state["eye_positions"]))
                
                # Auto-refresh for continuous tracking
                if len(st.session_state["eye_positions"]) > 0:
                    time.sleep(0.1)  # Small delay to prevent too fast updates
                    st.rerun()
            else:
                st.warning("⚠️ Could not process frame. Make sure your face is visible!")
        else:
            st.warning("⚠️ Real-time tracking needs MediaPipe. Install: pip install mediapipe")
            st.info("💡 Using fallback manual tracking mode.")
            
            # Fallback manual tracking
            if st.session_state.get("tracking_start_time"):
                elapsed = time.time() - st.session_state["tracking_start_time"]
                st.info(f"📊 Tracking time: {elapsed:.1f}s")
    
    if video_frames is not None:
        bytes_data = video_frames.getvalue()
        nparr = np.frombuffer(bytes_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is not None and st.session_state.get("eye_tracker"):
            tracker = st.session_state["eye_tracker"]
            result = tracker.track_eyes(frame)
            
            if result and hasattr(result, 'is_valid') and result.is_valid():
                # Display annotated frame if available
                if hasattr(result, 'annotated_frame') and result.annotated_frame is not None:
                    st.image(result.annotated_frame, channels="BGR", caption="👁️ Your eyes detected in real-time!")
                
                # Calculate and store gaze points if eyes are detected
                if 'eye_positions' not in st.session_state:
                    st.session_state.eye_positions = []
                    
                if result.left_eye is not None and result.right_eye is not None:
                    # Both eyes detected
                    avg_x = (result.left_eye[0] + result.right_eye[0]) / 2
                    avg_y = (result.left_eye[1] + result.right_eye[1]) / 2
                    st.session_state.eye_positions.append((avg_x, avg_y))
                elif result.left_eye is not None:
                    # Only left eye detected
                    st.session_state.eye_positions.append((result.left_eye[0], result.left_eye[1]))
                elif result.right_eye is not None:
                    # Only right eye detected
                    st.session_state.eye_positions.append((result.right_eye[0], result.right_eye[1]))
                    
                    # Show real-time metrics
                    col_metric1, col_metric2, col_metric3 = st.columns(3)
                    with col_metric1:
                        st.metric("🎯 Gaze X", f"{avg_x:.3f}")
                    with col_metric2:
                        st.metric("🎯 Gaze Y", f"{avg_y:.3f}")
                    with col_metric3:
                        st.metric("📊 Points Tracked", len(st.session_state["eye_positions"]))
                elif left_eye:
                    st.session_state["eye_positions"].append(left_eye)
                    col_metric1, col_metric2 = st.columns(2)
                    with col_metric1:
                        st.metric("👁️ Left Eye X", f"{left_eye[0]:.3f}")
                    with col_metric2:
                        st.metric("👁️ Left Eye Y", f"{left_eye[1]:.3f}")
                elif right_eye:
                    st.session_state["eye_positions"].append(right_eye)
                    col_metric1, col_metric2 = st.columns(2)
                    with col_metric1:
                        st.metric("👁️ Right Eye X", f"{right_eye[0]:.3f}")
                    with col_metric2:
                        st.metric("👁️ Right Eye Y", f"{right_eye[1]:.3f}")
                        
                        # Auto-refresh for continuous tracking
                        if len(st.session_state["eye_positions"]) > 0:
                            time.sleep(0.1)  # Small delay to prevent too fast updates
                            st.rerun()
                else:
                    st.warning("⚠️ Could not process frame. Make sure your face is visible!")
        else:
            st.warning("⚠️ Real-time tracking needs MediaPipe. Install: pip install mediapipe")
            st.info("💡 Using fallback manual tracking mode.")
            
            # Fallback manual tracking
            if st.session_state.get("tracking_start_time"):
                elapsed = time.time() - st.session_state["tracking_start_time"]
                st.info(f"📊 Tracking time: {elapsed:.1f}s")
                
                # Simulate eye positions based on reading
                if len(st.session_state["eye_positions"]) < 200:
                    # Generate mock positions based on text length and time
                    for _ in range(min(5, 200 - len(st.session_state["eye_positions"]))):
                        x = 0.3 + (len(st.session_state["eye_positions"]) % 40) / 100
                        y = 0.4 + np.sin(len(st.session_state["eye_positions"]) / 10) * 0.1
                        st.session_state["eye_positions"].append((x, y))
                    st.rerun()
    
    # Real-time heatmap display
    if st.session_state.get("eye_positions") and len(st.session_state["eye_positions"]) > 5:
        st.markdown("### 🔥 Live Eye Movement Heatmap")
        
        try:
            # Convert deque to list and create GazePoint objects
            positions = list(st.session_state["eye_positions"])
            current_time = time.time()
            gaze_points_data = []
            
            for i, (x, y) in enumerate(positions):
                # Create a timestamp that's older for earlier points to show time decay
                timestamp = current_time - (len(positions) - i) * 0.1
                gaze_points_data.append(GazePoint(x=x, y=y, timestamp=timestamp))
            
            # Generate heatmap data
            heatmap = generate_heatmap_data(
                gaze_points_data,
                width=600,
                height=400,
                decay_factor=0.95
            )
            
            # Create and display the heatmap
            fig = go.Figure(data=go.Heatmap(
                z=heatmap,
                colorscale='Hot',
                showscale=True,
            ))
            
            fig.update_layout(
                title="👀 Your Real-Time Eye Movement",
                width=700,
                height=450,
                xaxis_title="X Position",
                yaxis_title="Y Position",
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Statistics
            col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
            with col_stat1:
                st.metric("📈 Total Points", len(positions))
            with col_stat2:
                if st.session_state.get("tracking_start_time"):
                    elapsed = time.time() - st.session_state["tracking_start_time"]
                    st.metric("⏱️ Time", f"{elapsed:.1f}s")
                else:
                    st.metric("⏱️ Time", "N/A")
            with col_stat3:
                if len(positions) > 1:
                    x_positions = [p[0] for p in positions]
                    x_range = max(x_positions) - min(x_positions)
                    st.metric("📏 X Range", f"{x_range:.3f}")
                else:
                    st.metric("📏 X Range", "N/A")
            with col_stat4:
                if len(positions) > 1:
                    y_positions = [p[1] for p in positions]
                    y_range = max(y_positions) - min(y_positions)
                    st.metric("📏 Y Range", f"{y_range:.3f}")
                else:
                    st.metric("📏 Y Range", "N/A")
                    
        except Exception as e:
            st.error(f"Error generating heatmap: {str(e)}")
            st.warning("Please make sure the eye tracker is working properly and you have enough tracking data.")
            
            # Save tracking data
            if not st.session_state.get("tracking_active") and st.session_state.get("tracking_start_time") is None:
                if st.button("💾 Save Tracking Session", use_container_width=True, type="primary"):
                    # Calculate metrics from tracking
                    if len(positions) > 10:
                        metrics = compute_mock_metrics(len(reading_text), elapsed if st.session_state.get("tracking_start_time") else 1.0)
                        repo.add_score(user.id, "detection_read", "reading_rate_proxy", int(metrics.saccade_rate or 0))
                        repo.add_score(user.id, "detection_read", "points_tracked", len(positions))
                        st.balloons()
                        st.success(f"🎉 Tracking session saved! Tracked {len(positions)} eye positions! ⭐")

with tab2:
    st.markdown("### 🔤 Word Detective Game")
    st.info("🎯 Can you guess the missing letters?")
    
    # Fun word guessing game
    words = {
        "c_t": "cat",
        "d_g": "dog",
        "s_n": "sun",
        "m_p": "map",
        "c_p": "cup",
        "b_t": "bat",
    }
    
    if "current_word" not in st.session_state:
        import random
        word_key = random.choice(list(words.keys()))
        st.session_state["current_word"] = (word_key, words[word_key])
    
    masked, correct = st.session_state["current_word"]
    
    st.markdown(f"""
    <div style="text-align: center; font-size: 3em; color: #9B59B6; margin: 20px 0;">
        {masked}
    </div>
    """, unsafe_allow_html=True)
    
    guess = st.text_input("✏️ What word is this?", key="guess_masked", placeholder="Type your guess...")
    
    col_guess, col_new = st.columns(2)
    with col_guess:
        if st.button("✅ Check Answer", use_container_width=True, type="primary"):
            if guess.strip().lower() == correct:
                st.balloons()
                st.success(f"🎉 AMAZING! You got it! The word is {correct.upper()}! 🌟")
                repo.add_score(user.id, "detection_guess", "accuracy", 1)
            else:
                st.error(f"💪 Good try! The word was '{correct}'. Try again! 🌟")
                repo.add_score(user.id, "detection_guess", "accuracy", 0)
    
    with col_new:
        if st.button("🔄 New Word", use_container_width=True):
            import random
            word_key = random.choice(list(words.keys()))
            st.session_state["current_word"] = (word_key, words[word_key])
            st.rerun()

with tab3:
    st.markdown("### ✍️ Letter Artist Studio")
    st.info("🎨 Draw the letters with your mouse or stylus!")
    
    target_letter = st.selectbox(
        "🎯 Choose a letter to draw",
        ["a", "b", "c", "d", "e", "f", "g", "h"],
        index=0,
        key="target_letter"
    )
    
    st.markdown(f"""
    <div style="text-align: center; font-size: 4em; color: #9B59B6; margin: 20px 0;">
        {target_letter.upper()}
    </div>
    """, unsafe_allow_html=True)
    
    canvas = st_canvas(
        fill_color="#00000000",
        stroke_width=10,
        stroke_color="#9B59B6",
        background_color="#F0E6F5",
        height=300,
        width=500,
        drawing_mode="freedraw",
        key="canvas_letter",
    )
    
    if st.button("💾 Save My Drawing", use_container_width=True, type="primary"):
        repo.add_score(user.id, "detection_letter", f"wrote_{target_letter}", 1)
        st.balloons()
        st.success("🌟 Great job! Your drawing is saved! Keep practicing!")
