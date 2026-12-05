import streamlit as st
import cv2
import numpy as np
import time
from typing import Optional, Tuple, Dict, Any
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    st.warning("MediaPipe not available - some features may be limited")
from components.eye_tracking_canvas import EyeTrackingCanvas, CanvasConfig
from services.eye_detection import EyeTrackingSession

def main():
    st.set_page_config(
        page_title="👁️ Eye Tracking Demo",
        page_icon="👁️",
        layout="wide"
    )
    
    st.title("👁️ Eye Tracking with Heatmap Visualization")
    
    # Initialize session state
    if 'tracking_session' not in st.session_state:
        st.session_state.tracking_session = EyeTrackingSession()
        st.session_state.tracking_session.start()
    
    # Create canvas
    config = CanvasConfig(
        width=800,
        height=600,
        show_heatmap=True,
        heatmap_alpha=0.3,
        show_gaze_point=True,
        show_metrics=True,
        metrics_position="top_right"
    )
    
    canvas = EyeTrackingCanvas(config)
    
    # Add controls to the sidebar
    canvas.show_controls()
    
    # Add a button to clear the heatmap
    if st.sidebar.button("Clear Heatmap"):
        st.session_state.tracking_session.clear_heatmap()
    
    # Webcam capture
    cap = cv2.VideoCapture(0)
    
    # Main loop
    frame_placeholder = st.empty()
    stop_button = st.button("Stop")
    
    while cap.isOpened() and not stop_button:
        ret, frame = cap.read()
        if not ret:
            st.error("Failed to capture video from webcam")
            break
            
        # Process frame with MediaPipe Face Mesh (if available)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        if MEDIAPIPE_AVAILABLE:
            # MediaPipe processing code here
            pass
        else:
            # Fallback processing without MediaPipe
            pass
        
        # Simulate gaze point (replace with actual eye tracking)
        h, w = frame.shape[:2]
        gaze_x = int(w / 2 + (w / 4) * np.sin(time.time()))
        gaze_y = int(h / 2 + (h / 4) * np.cos(time.time() * 0.5))
        
        # Add the gaze point to the tracking session
        st.session_state.tracking_session.add_position(gaze_x, gaze_y)
        
        # Get the current heatmap
        heatmap = st.session_state.tracking_session.get_colored_heatmap()
        
        # Update metrics
        metrics = {
            "Gaze X": f"{gaze_x}px",
            "Gaze Y": f"{gaze_y}px",
            "Tracking Quality": "High",
            "FPS": "30"
        }
        
        # Update the canvas
        canvas.update_frame(
            frame=frame,
            heatmap=heatmap,
            gaze_point=(gaze_x, gaze_y),
            metrics=metrics
        )
        
        # Add a small delay to reduce CPU usage
        time.sleep(0.03)
        
        # Check if stop button was pressed
        if stop_button:
            break
    
    # Release resources
    cap.release()
    st.session_state.tracking_session.stop()
    
    st.write("Tracking session ended. Refresh the page to start a new session.")

if __name__ == "__main__":
    main()
