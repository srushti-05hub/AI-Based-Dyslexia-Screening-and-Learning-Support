from __future__ import annotations

import cv2
import mediapipe as mp
import numpy as np
import time
import re
from typing import List, Optional, Tuple, Deque, Dict, Any
from collections import deque
from dataclasses import dataclass

# Import the base interface
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from components.eye_tracking_base import BaseEyeTracker

@dataclass
class EyeTrackingResult:
    left_eye: Optional[Tuple[float, float]] = None
    right_eye: Optional[Tuple[float, float]] = None
    annotated_frame: Optional[np.ndarray] = None
    face_detected: bool = False
    confidence: float = 0.0
    timestamp: float = 0.0
    
    def is_valid(self) -> bool:
        """Check if the tracking result is valid"""
        return self.face_detected and (self.left_eye is not None or self.right_eye is not None)
        
    # BaseEyeTracker implementation
    def set_text(self, text: str, language_data: Optional[Dict[str, Any]] = None) -> None:
        """Set the text to be tracked and optionally update language settings"""
        self.text = text
        self.words = [w for w in re.findall(r'\b\w+\b|\S', text) if w.strip()]
        self.current_word_index = 0
        self.word_start_time = time.time()
        self.language_code = language_data.get('code', 'en') if language_data else 'en'
        
        # Split into sentences (simple period-based splitting)
        self.sentences = [s.strip() for s in text.split('.') if s.strip()]
        self.current_sentence_index = 0 if self.sentences else -1
        
        # Initialize word tracking
        self.word_attention = {word: 0.0 for word in self.words}
        self.word_difficulty = {word: 0.0 for word in self.words}
        self.challenging_words = set()
        
    def get_current_word(self) -> str:
        """Get the current word being read"""
        if not self.words or self.current_word_index >= len(self.words):
            return ""
        return self.words[self.current_word_index]
        
    def process_frame(self, frame):
        """Process a video frame for eye tracking"""
        # This is a simplified version - you may want to add your actual frame processing logic here
        if self.face_mesh is None:
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
        # Convert the frame to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame with MediaPipe
        results = self.face_mesh.process(frame_rgb)
        
        # Return the processed frame (or just the original frame for now)
        return frame
        
    def get_current_sentence(self) -> str:
        """Get the current sentence being read"""
        if not self.sentences or self.current_sentence_index >= len(self.sentences):
            return ""
        return self.sentences[self.current_sentence_index]
        
    def get_sentences(self) -> List[str]:
        """Get all sentences"""
        return self.sentences
        
    def update_current_sentence(self) -> None:
        """Update the current sentence being displayed"""
        if not self.sentences:
            return
            
        self.current_sentence_index = (self.current_sentence_index + 1) % len(self.sentences)
        self.words = [w for w in re.findall(r'\b\w+\b|\S', self.sentences[self.current_sentence_index]) if w.strip()]
        self.current_word_index = 0
        self.word_start_time = time.time()
        
    def add_sentences(self, sentences: List[str]) -> None:
        """Add multiple sentences to the tracker"""
        self.sentences.extend(sentences)
        if not self.sentences and self.current_sentence_index == -1:
            self.current_sentence_index = 0
            
    def get_progress(self) -> float:
        """Get reading progress (0-1)"""
        if not self.words:
            return 0.0
        return min(1.0, self.current_word_index / len(self.words))

class RealTimeEyeTracker(BaseEyeTracker):
    """
    Enhanced real-time eye tracking using MediaPipe Face Mesh with improved
    error handling, performance optimizations, and smoothing.
    """
    
    def __init__(self, smoothing_window: int = 5, min_face_detection_confidence: float = 0.5):
        """
        Initialize the eye tracker.
        
        Args:
            smoothing_window: Number of frames to use for position smoothing (3-10 recommended)
            min_face_detection_confidence: Minimum confidence threshold for face detection (0.0-1.0)
        """
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = None
        self.mp_drawing = mp.solutions.drawing_utils
        self.drawing_spec = self.mp_drawing.DrawingSpec(
            color=(0, 255, 0),  # Green color for landmarks
            thickness=1, 
            circle_radius=1
        )
        
        # Text and language tracking
        self.text = ""
        self.words = []
        self.current_word_index = 0
        self.language_code = 'en'
        self.sentences = []
        self.current_sentence_index = 0
        self.word_attention = {}
        self.word_difficulty = {}
        self.challenging_words = set()
        self.avg_word_time = 0.5
        self.word_start_time = 0
        self.word_durations = []
        self.eye_tracking_data = []
        self.avg_word_duration = 0
        self.words_read = 0
        
        # Eye landmarks (left and right eye) - using more stable landmark points
        self.LEFT_EYE_INDICES = [
            33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246
        ]
        self.RIGHT_EYE_INDICES = [
            362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398
        ]
        
        # Smoothing settings
        self.smoothing_window = max(1, min(20, smoothing_window))  # Limit to reasonable range
        self.left_eye_history: Deque[Tuple[float, float]] = deque(maxlen=self.smoothing_window)
        self.right_eye_history: Deque[Tuple[float, float]] = deque(maxlen=self.smoothing_window)
        
        # Performance tracking
        self.frame_count = 0
        self.start_time = time.time()
        self.min_face_detection_confidence = max(0.1, min(1.0, min_face_detection_confidence))
        self.last_face_detection_time = 0
        self.face_lost_count = 0
        
        # Initialize the face mesh model
        self.initialize_face_mesh()
    
    def initialize_face_mesh(self) -> None:
        """Initialize or reinitialize the face mesh model"""
        if hasattr(self, 'face_mesh') and self.face_mesh is not None:
            try:
                self.face_mesh.close()
            except Exception as e:
                print(f"Error closing face mesh: {e}")
        
        try:
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=self.min_face_detection_confidence,
                min_tracking_confidence=0.3  # Lower tracking threshold for better continuity
            )
        except Exception as e:
            print(f"Error initializing face mesh: {e}")
            self.face_mesh = None
    
    def get_eye_center(self, landmarks, eye_indices, frame_shape: Tuple[int, int]) -> Optional[Tuple[float, float]]:
        """
        Calculate eye center from landmarks with error handling and normalization.
        
        Args:
            landmarks: MediaPipe face landmarks
            eye_indices: Indices of the eye landmarks
            frame_shape: (height, width) of the frame
            
        Returns:
            Normalized (x, y) coordinates of the eye center, or None if not found
        """
        try:
            if not landmarks or not eye_indices:
                return None
                
            h, w = frame_shape[:2]
            eye_points = []
            
            for idx in eye_indices:
                if idx < len(landmarks):
                    landmark = landmarks[idx]
                    eye_points.append((landmark.x, landmark.y))
            
            if not eye_points:
                return None
                
            # Calculate center of the eye points
            cx = sum(p[0] for p in eye_points) / len(eye_points)
            cy = sum(p[1] for p in eye_points) / len(eye_points)
            
            # Ensure coordinates are within [0, 1] range
            cx = max(0.0, min(1.0, cx))
            cy = max(0.0, min(1.0, cy))
            
            return (cx, cy)
        except Exception as e:
            print(f"Error in get_eye_center: {e}")
            return None
    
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
    
    def track_eyes(self, frame: np.ndarray) -> EyeTrackingResult:
        """
        Track both eyes and return their positions with confidence scores.
        
        Args:
            frame: Input BGR image frame
            
        Returns:
            EyeTrackingResult containing eye positions and annotated frame
        """
        result = EyeTrackingResult(timestamp=time.time())
        
        if frame is None or frame.size == 0:
            return result
            
        if self.face_mesh is None:
            self.initialize_face_mesh()
            if self.face_mesh is None:
                return result
        
        try:
            # Convert to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process the frame
            results = self.face_mesh.process(rgb_frame)
            
            # Create a copy for annotation
            annotated_frame = frame.copy()
            
            if results.multi_face_landmarks:
                result.face_detected = True
                
                # Just process the first face found
                face_landmarks = results.multi_face_landmarks[0]
                
                # Get eye centers with error handling
                h, w = frame.shape[:2]
                left_eye = self.get_eye_center(face_landmarks.landmark, self.LEFT_EYE_INDICES, (h, w))
                right_eye = self.get_eye_center(face_landmarks.landmark, self.RIGHT_EYE_INDICES, (h, w))
                
                # Apply smoothing
                left_eye_smoothed = self.apply_smoothing(left_eye, self.left_eye_history)
                right_eye_smoothed = self.apply_smoothing(right_eye, self.right_eye_history)
                
                # Update result
                result.left_eye = left_eye_smoothed
                result.right_eye = right_eye_smoothed
                
                # Calculate confidence based on detection quality
                confidence = 0.7  # Base confidence
                
                # Increase confidence if both eyes are detected
                if left_eye_smoothed and right_eye_smoothed:
                    confidence = 0.9
                    
                    # Check for reasonable distance between eyes
                    dx = abs(left_eye_smoothed[0] - right_eye_smoothed[0])
                    dy = abs(left_eye_smoothed[1] - right_eye_smoothed[1])
                    
                    # Eyes should be roughly at the same height and a reasonable distance apart
                    if 0.1 < dx < 0.5 and dy < 0.2:
                        confidence = min(1.0, confidence + 0.1)
                
                result.confidence = confidence
                
                # Draw landmarks and annotations if needed
                if annotated_frame is not None:
                    # Draw face mesh
                    self.mp_drawing.draw_landmarks(
                        image=annotated_frame,
                        landmark_list=face_landmarks,
                        connections=self.mp_face_mesh.FACEMESH_CONTOURS,
                        landmark_drawing_spec=None,
                        connection_drawing_spec=self.drawing_spec
                    )
                    
                    # Draw eye centers
                    if left_eye_smoothed:
                        cx, cy = int(left_eye_smoothed[0] * w), int(left_eye_smoothed[1] * h)
                        cv2.circle(annotated_frame, (cx, cy), 5, (0, 255, 0), -1)
                    
                    if right_eye_smoothed:
                        cx, cy = int(right_eye_smoothed[0] * w), int(right_eye_smoothed[1] * h)
                        cv2.circle(annotated_frame, (cx, cy), 5, (0, 255, 0), -1)
                    
                    # Add FPS and status
                    self.frame_count += 1
                    if time.time() - self.start_time > 1.0:  # Update FPS every second
                        self.fps = self.frame_count / (time.time() - self.start_time)
                        self.frame_count = 0
                        self.start_time = time.time()
                    
                    if hasattr(self, 'fps'):
                        cv2.putText(annotated_frame, f"FPS: {self.fps:.1f}", 
                                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    cv2.putText(annotated_frame, f"Confidence: {confidence:.2f}", 
                               (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    result.annotated_frame = annotated_frame
            
            return result
            
        except Exception as e:
            print(f"Error in track_eyes: {e}")
            # Try to reinitialize on error
            self.initialize_face_mesh()
            return result
    
    def cleanup(self) -> None:
        """Clean up resources."""
        try:
            if hasattr(self, 'face_mesh') and self.face_mesh is not None:
                self.face_mesh.close()
                self.face_mesh = None
        except Exception as e:
            print(f"Error during cleanup: {e}")
    
    def __del__(self):
        """Destructor to ensure resources are released."""
        self.cleanup()
        
    # ===== BaseEyeTracker Implementation =====
    
    def set_text(self, text: str, language_data: Optional[Dict[str, Any]] = None) -> None:
        """Set the text to be tracked and optionally update language settings"""
        self.text = text
        self.words = [w for w in re.findall(r'\b\w+\b|\S', text) if w.strip()]
        self.current_word_index = 0
        self.word_start_time = time.time()
        self.language_code = language_data.get('code', 'en') if language_data else 'en'
        
        # Split into sentences (simple period-based splitting)
        self.sentences = [s.strip() for s in text.split('.') if s.strip()]
        self.current_sentence_index = 0 if self.sentences else -1
        
        # Initialize word tracking
        self.word_attention = {word: 0.0 for word in self.words}
        self.word_difficulty = {word: 0.0 for word in self.words}
        self.challenging_words = set()
    
    def get_current_word(self) -> str:
        """Get the current word being read"""
        if not self.words or self.current_word_index >= len(self.words):
            return ""
        return self.words[self.current_word_index]
    
    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Process a frame for eye tracking.
        
        Args:
            frame: Input BGR image frame
            
        Returns:
            Processed frame with annotations
        """
        # Track eyes and get results
        result = self.track_eyes(frame)
        
        # Return the annotated frame if available, otherwise return the original
        return result.annotated_frame if result and result.annotated_frame is not None else frame
    
    def get_current_sentence(self) -> str:
        """Get the current sentence being read"""
        if not self.sentences or self.current_sentence_index < 0 or self.current_sentence_index >= len(self.sentences):
            return ""
        return self.sentences[self.current_sentence_index]
    
    def get_sentences(self) -> List[str]:
        """Get all sentences"""
        return self.sentences
    
    def update_current_sentence(self) -> None:
        """Update the current sentence being displayed"""
        if not self.sentences:
            return
            
        self.current_sentence_index = (self.current_sentence_index + 1) % len(self.sentences)
        self.words = [w for w in re.findall(r'\b\w+\b|\S', self.sentences[self.current_sentence_index]) if w.strip()]
        self.current_word_index = 0
        self.word_start_time = time.time()
    
    def add_sentences(self, sentences: List[str]) -> None:
        """Add multiple sentences to the tracker"""
        if not self.sentences and not sentences:
            return
            
        self.sentences.extend(sentences)
        if self.current_sentence_index == -1 and self.sentences:
            self.current_sentence_index = 0
            self.words = [w for w in re.findall(r'\b\w+\b|\S', self.sentences[0]) if w.strip()]
    
    def get_progress(self) -> float:
        """Get reading progress (0-1)"""
        if not self.words or not self.sentences:
            return 0.0
            
        # Calculate progress within current sentence
        sentence_progress = self.current_word_index / len(self.words) if self.words else 0
        
        # Calculate overall progress
        if len(self.sentences) == 0:
            return 0.0
            
        # If we have multiple sentences, calculate progress across all sentences
        if len(self.sentences) > 1:
            sentence_progress = (self.current_sentence_index + sentence_progress) / len(self.sentences)
            
        return min(1.0, max(0.0, sentence_progress))
