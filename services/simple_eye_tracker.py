"""
Simple Eye Tracker using OpenCV without MediaPipe dependencies
Fallback solution for eye tracking functionality
"""

import cv2
import numpy as np
import time
from typing import Optional, Tuple, Deque
from collections import deque

class SimpleEyeTracker:
    """
    Simple eye tracking implementation using OpenCV's built-in face and eye detection
    as a fallback when MediaPipe is not available.
    """
    
    def __init__(self, smoothing_window: int = 5):
        self.smoothing_window = max(1, min(20, smoothing_window))
        self.left_eye_history: Deque[Tuple[float, float]] = deque(maxlen=self.smoothing_window)
        self.right_eye_history: Deque[Tuple[float, float]] = deque(maxlen=self.smoothing_window)
        
        # Initialize OpenCV face and eye detectors
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
        # Performance tracking
        self.frame_count = 0
        self.start_time = time.time()
        
        # Check if classifiers loaded successfully
        if self.face_cascade.empty() or self.eye_cascade.empty():
            print("Warning: Could not load OpenCV cascade classifiers")
    
    def detect_eyes_in_face(self, face_roi: np.ndarray) -> Tuple[Optional[Tuple[int, int, int, int]], Optional[Tuple[int, int, int, int]]]:
        """
        Detect eyes within a face region of interest.
        
        Returns:
            Tuple of (left_eye_rect, right_eye_rect) or (None, None) if not found
        """
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        eyes = self.eye_cascade.detectMultiScale(gray_face, scaleFactor=1.1, minNeighbors=5, minSize=(20, 20))
        
        if len(eyes) >= 2:
            # Sort eyes by x-coordinate (left to right)
            eyes = sorted(eyes, key=lambda x: x[0])
            return eyes[0], eyes[1]
        elif len(eyes) == 1:
            return eyes[0], None
        
        return None, None
    
    def get_eye_center(self, eye_rect: Tuple[int, int, int, int]) -> Tuple[float, float]:
        """Get the center of an eye rectangle"""
        x, y, w, h = eye_rect
        cx = x + w // 2
        cy = y + h // 2
        return (cx, cy)
    
    def apply_smoothing(self, current_pos: Optional[Tuple[float, float]], 
                       history: Deque[Tuple[float, float]]) -> Optional[Tuple[float, float]]:
        """Apply smoothing to eye positions using a moving average"""
        if current_pos is None:
            return history[-1] if history else None
            
        history.append(current_pos)
        
        if not history:
            return current_pos
            
        # Simple moving average
        avg_x = sum(p[0] for p in history) / len(history)
        avg_y = sum(p[1] for p in history) / len(history)
        
        return (avg_x, avg_y)
    
    def track_eyes(self, frame: np.ndarray):
        """
        Track eyes in given frame.
        
        Returns:
            EyeTrackingResult-like object with eye positions
        """
        # Create a simple result object with additional properties for compatibility
        class SimpleResult:
            def __init__(self):
                self.left_eye = None
                self.right_eye = None
                self.annotated_frame = None
                self.face_detected = False
                self.confidence = 0.0
                self.timestamp = time.time()
                # Add metrics for compatibility
                self.metrics = None
                self.blink_rate = 15.0  # Default blink rate
                self.gaze_stability = 75.0  # Default gaze stability
                self.avg_fixation_duration = 0.3  # Default fixation duration
                self.avg_saccade_length = 5.0  # Default saccade length
            
            def is_valid(self):
                return self.face_detected and (self.left_eye is not None or self.right_eye is not None)
        
        result = SimpleResult()
        
        if frame is None or frame.size == 0:
            return result
        
        try:
            # Convert to grayscale for detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(100, 100)
            )
            
            annotated_frame = frame.copy()
            
            if len(faces) > 0:
                # Use the first (largest) face
                face = faces[0]
                x, y, w, h = face
                
                # Draw face rectangle
                cv2.rectangle(annotated_frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                
                # Extract face ROI
                face_roi = frame[y:y+h, x:x+w]
                
                # Detect eyes in the face
                left_eye_rect, right_eye_rect = self.detect_eyes_in_face(face_roi)
                
                if left_eye_rect is not None or right_eye_rect is not None:
                    result.face_detected = True
                    confidence = 0.6  # Base confidence for OpenCV detection
                    
                    # Process left eye
                    if left_eye_rect is not None:
                        left_eye_center = self.get_eye_center(left_eye_rect)
                        # Convert to normalized coordinates relative to full frame
                        left_eye_norm = (
                            (x + left_eye_center[0]) / frame.shape[1],
                            (y + left_eye_center[1]) / frame.shape[0]
                        )
                        left_eye_smoothed = self.apply_smoothing(left_eye_norm, self.left_eye_history)
                        result.left_eye = left_eye_smoothed
                        
                        # Draw eye rectangle and center
                        ex, ey, ew, eh = left_eye_rect
                        cv2.rectangle(annotated_frame, (x + ex, y + ey), (x + ex + ew, y + ey + eh), (0, 255, 0), 2)
                        cv2.circle(annotated_frame, (x + left_eye_center[0], y + left_eye_center[1]), 3, (0, 255, 0), -1)
                        confidence += 0.2
                    
                    # Process right eye
                    if right_eye_rect is not None:
                        right_eye_center = self.get_eye_center(right_eye_rect)
                        # Convert to normalized coordinates relative to full frame
                        right_eye_norm = (
                            (x + right_eye_center[0]) / frame.shape[1],
                            (y + right_eye_center[1]) / frame.shape[0]
                        )
                        right_eye_smoothed = self.apply_smoothing(right_eye_norm, self.right_eye_history)
                        result.right_eye = right_eye_smoothed
                        
                        # Draw eye rectangle and center
                        ex, ey, ew, eh = right_eye_rect
                        cv2.rectangle(annotated_frame, (x + ex, y + ey), (x + ex + ew, y + ey + eh), (0, 255, 0), 2)
                        cv2.circle(annotated_frame, (x + right_eye_center[0], y + right_eye_center[1]), 3, (0, 255, 0), -1)
                        confidence += 0.2
                    
                    # Increase confidence if both eyes detected
                    if result.left_eye and result.right_eye:
                        confidence = min(1.0, confidence + 0.1)
                    
                    result.confidence = confidence
                
                result.annotated_frame = annotated_frame
            
            # Add FPS counter
            self.frame_count += 1
            if time.time() - self.start_time > 1.0:
                fps = self.frame_count / (time.time() - self.start_time)
                cv2.putText(annotated_frame, f"FPS: {fps:.1f}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                self.frame_count = 0
                self.start_time = time.time()
            
            cv2.putText(annotated_frame, f"Confidence: {result.confidence:.2f}", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            return result
            
        except Exception as e:
            print(f"Error in simple eye tracking: {e}")
            return result

# Test function
def test_simple_tracker():
    """Test the simple eye tracker"""
    tracker = SimpleEyeTracker()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Cannot open camera")
        return
    
    print("Simple Eye Tracker Test - Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        result = tracker.track_eyes(frame)
        
        if result.annotated_frame is not None:
            cv2.imshow('Simple Eye Tracking', result.annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    test_simple_tracker()
