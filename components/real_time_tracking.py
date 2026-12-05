"""
Real-time eye tracking component with continuous video capture and heatmap generation
"""

import cv2
import numpy as np
import streamlit as st
import time
from typing import Optional, List, Tuple, Deque
from collections import deque
import threading

class RealTimeTrackingComponent:
    """
    Real-time eye tracking component with continuous video capture
    and automatic heatmap generation
    """
    
    def __init__(self):
        self.cap = None
        self.tracker = None
        self.is_running = False
        self.thread = None
        self.eye_positions: Deque[Tuple[float, float]] = deque(maxlen=500)
        self.heatmap = None
        self.last_frame = None
        self.tracking_result = None
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        
    def initialize_tracker(self):
        """Initialize the eye tracker"""
        try:
            # Try MediaPipe first
            from services.real_time_eye_tracker import RealTimeEyeTracker
            self.tracker = RealTimeEyeTracker(smoothing_window=5)
            st.session_state.tracker_type = "mediapipe"
            return True
        except Exception:
            try:
                # Fallback to simple tracker
                from services.simple_eye_tracker import SimpleEyeTracker
                self.tracker = SimpleEyeTracker(smoothing_window=5)
                st.session_state.tracker_type = "simple"
                return True
            except Exception as e:
                st.error(f"Failed to initialize eye tracker: {e}")
                return False
    
    def initialize_camera(self):
        """Initialize camera with multiple backend attempts"""
        # Try different camera backends
        backends = [
            cv2.CAP_DSHOW,      # DirectShow (Windows)
            cv2.CAP_MSMF,       # Media Foundation (Windows)
            cv2.CAP_ANY,         # Auto-detect
        ]
        
        camera_indices = [0, 1, 2]  # Try multiple camera indices
        
        for backend in backends:
            for cam_idx in camera_indices:
                try:
                    print(f"Trying camera {cam_idx} with backend {backend}")
                    self.cap = cv2.VideoCapture(cam_idx + backend)
                    
                    if not self.cap.isOpened():
                        continue
                    
                    # Test if we can actually read a frame
                    ret, test_frame = self.cap.read()
                    if not ret or test_frame is None:
                        self.cap.release()
                        continue
                    
                    # Successfully opened and can read frames
                    print(f"Camera {cam_idx} with backend {backend} works!")
                    
                    # Set camera properties with error handling
                    try:
                        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                        self.cap.set(cv2.CAP_PROP_FPS, 30)
                        self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
                    except:
                        pass  # Ignore if any property fails
                    
                    # Warm up the camera
                    for _ in range(3):
                        self.cap.read()
                    
                    return True
                    
                except Exception as e:
                    print(f"Failed to initialize camera {cam_idx} with backend {backend}: {e}")
                    if self.cap:
                        self.cap.release()
                    self.cap = None
                    continue
        
        st.error("❌ Could not initialize any camera. Please check:")
        st.error("• Camera is not being used by another application")
        st.error("• Camera permissions are granted in browser/system")
        st.error("• Camera is properly connected")
        return False
    
    def capture_frame(self):
        """Capture a single frame with error handling"""
        if not self.cap or not self.cap.isOpened():
            return None
        
        try:
            ret, frame = self.cap.read()
            if ret and frame is not None and frame.size > 0:
                return frame
            else:
                # Try to reinitialize camera if frame capture fails
                print("Frame capture failed, attempting to reinitialize...")
                self.cap.release()
                if self.initialize_camera():
                    ret, frame = self.cap.read()
                    if ret and frame is not None:
                        return frame
        except Exception as e:
            print(f"Error capturing frame: {e}")
        
        return None
    
    def update_heatmap(self):
        """Update heatmap with current eye positions"""
        if not self.eye_positions:
            return
        
        # Get frame dimensions
        if self.last_frame is not None:
            height, width = self.last_frame.shape[:2]
        else:
            width, height = 640, 480
        
        # Initialize heatmap if needed
        if self.heatmap is None:
            self.heatmap = np.zeros((height, width), dtype=np.float32)
        
        # Add recent eye positions to heatmap
        recent_positions = list(self.eye_positions)[-50:]  # Last 50 positions
        for x, y in recent_positions:
            if 0 <= x <= 1 and 0 <= y <= 1:
                # Convert to absolute coordinates
                abs_x = int(x * width)
                abs_y = int(y * height)
                
                # Add Gaussian blob at gaze position
                if 0 <= abs_x < width and 0 <= abs_y < height:
                    cv2.circle(self.heatmap, (abs_x, abs_y), 20, 1.0, -1)
        
        # Apply Gaussian blur for smooth heatmap
        if np.max(self.heatmap) > 0:
            self.heatmap = cv2.GaussianBlur(self.heatmap, (51, 51), 30)
            # Normalize
            self.heatmap = self.heatmap / np.max(self.heatmap)
    
    def tracking_loop(self):
        """Main tracking loop running in separate thread"""
        while self.is_running:
            frame = self.capture_frame()
            if frame is not None:
                self.last_frame = frame.copy()
                
                # Process frame with eye tracker
                if self.tracker:
                    result = self.tracker.track_eyes(frame)
                    self.tracking_result = result
                    
                    # Update eye positions
                    if result.is_valid():
                        if result.left_eye:
                            self.eye_positions.append(result.left_eye)
                        if result.right_eye:
                            self.eye_positions.append(result.right_eye)
                        
                        # Calculate average position
                        if result.left_eye and result.right_eye:
                            avg_x = (result.left_eye[0] + result.right_eye[0]) / 2
                            avg_y = (result.left_eye[1] + result.right_eye[1]) / 2
                            self.eye_positions.append((avg_x, avg_y))
                        elif result.left_eye:
                            self.eye_positions.append(result.left_eye)
                        elif result.right_eye:
                            self.eye_positions.append(result.right_eye)
                    
                    # Update heatmap periodically
                    if len(self.eye_positions) % 10 == 0:  # Update every 10 frames
                        self.update_heatmap()
                
                # Update FPS
                self.frame_count += 1
                if time.time() - self.start_time > 1.0:
                    self.fps = self.frame_count / (time.time() - self.start_time)
                    self.frame_count = 0
                    self.start_time = time.time()
            
            time.sleep(0.03)  # ~30 FPS
    
    def start_tracking(self):
        """Start real-time tracking"""
        if self.is_running:
            return
        
        if not self.initialize_tracker():
            return False
        
        if not self.initialize_camera():
            return False
        
        self.is_running = True
        self.thread = threading.Thread(target=self.tracking_loop, daemon=True)
        self.thread.start()
        return True
    
    def stop_tracking(self):
        """Stop real-time tracking"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=1.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
    
    def get_current_frame(self):
        """Get the current frame with annotations"""
        if self.tracking_result and self.tracking_result.annotated_frame is not None:
            return self.tracking_result.annotated_frame
        elif self.last_frame is not None:
            return self.last_frame
        return None
    
    def get_heatmap(self):
        """Get the current heatmap"""
        if self.heatmap is not None:
            # Convert to colored heatmap
            heatmap_colored = cv2.applyColorMap(
                (self.heatmap * 255).astype(np.uint8), 
                cv2.COLORMAP_JET
            )
            return heatmap_colored
        return None
    
    def get_stats(self):
        """Get tracking statistics"""
        return {
            'fps': self.fps,
            'eye_positions_count': len(self.eye_positions),
            'tracking_active': self.is_running,
            'tracker_type': st.session_state.get('tracker_type', 'unknown'),
            'confidence': self.tracking_result.confidence if self.tracking_result else 0.0
        }

def show_real_time_tracking():
    """Display real-time eye tracking interface"""
    st.markdown("### 🎯 Real-Time Eye Tracking with Heatmap")
    
    # Initialize tracking component in session state
    if 'real_time_tracker' not in st.session_state:
        st.session_state.real_time_tracker = RealTimeTrackingComponent()
    
    tracker = st.session_state.real_time_tracker
    
    # Control buttons
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("▶️ Start Tracking", use_container_width=True, type="primary"):
            if tracker.start_tracking():
                st.success("Eye tracking started!")
            else:
                st.error("Failed to start eye tracking")
    
    with col2:
        if st.button("⏹️ Stop Tracking", use_container_width=True):
            tracker.stop_tracking()
            st.success("Eye tracking stopped")
    
    with col3:
        if st.button("🔄 Reset", use_container_width=True):
            tracker.stop_tracking()
            tracker.eye_positions.clear()
            tracker.heatmap = None
            st.success("Tracking reset")
    
    st.markdown("---")
    
    # Display tracking results
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 📷 Camera Feed")
        
        # Create placeholder for video feed
        video_placeholder = st.empty()
        
        # Update video feed
        if tracker.is_running:
            frame = tracker.get_current_frame()
            if frame is not None:
                # Convert BGR to RGB for Streamlit
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                video_placeholder.image(frame_rgb, channels="RGB", use_column_width=True)
            else:
                video_placeholder.info("Waiting for camera feed...")
        else:
            video_placeholder.info("Click 'Start Tracking' to begin")
    
    with col2:
        st.markdown("#### 📊 Tracking Stats")
        
        # Display statistics
        stats = tracker.get_stats()
        
        st.metric("FPS", f"{stats['fps']:.1f}")
        st.metric("Eye Positions", stats['eye_positions_count'])
        st.metric("Tracker", stats['tracker_type'].title())
        st.metric("Confidence", f"{stats['confidence']:.2f}")
        
        st.markdown("#### 🔥 Heatmap")
        
        # Display heatmap
        heatmap_placeholder = st.empty()
        if tracker.heatmap is not None:
            heatmap = tracker.get_heatmap()
            if heatmap is not None:
                heatmap_rgb = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
                heatmap_placeholder.image(heatmap_rgb, channels="RGB", use_column_width=True)
            else:
                heatmap_placeholder.info("Generating heatmap...")
        else:
            heatmap_placeholder.info("No heatmap data yet")
    
    # Auto-refresh for real-time updates
    if tracker.is_running:
        time.sleep(0.1)
        st.rerun()
