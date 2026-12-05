from __future__ import annotations

import cv2
import numpy as np
import time
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from dataclasses import dataclass, field
from typing import Optional, Tuple, List, Deque, Dict, Any, Callable
from collections import deque
import matplotlib.cm as cm

@dataclass
class EyeMetrics:
    blinks_per_minute: Optional[float] = None
    fixation_variability: Optional[float] = None  # rough proxy
    saccade_rate: Optional[float] = None
    tracking_quality: float = 0.0  # 0.0 to 1.0, indicates quality of tracking
    timestamp: float = 0.0  # When these metrics were calculated

class EyeTrackingSession:
    def __init__(self, max_positions: int = 200, frame_size: Tuple[int, int] = (640, 480)):
        self.positions: Deque[Tuple[float, float]] = deque(maxlen=max_positions)
        self.timestamps: Deque[float] = deque(maxlen=max_positions)
        self.start_time: float = 0.0
        self.is_active: bool = False
        self.last_metrics: Optional[EyeMetrics] = None
        self.frame_size = frame_size
        self.heatmap = np.zeros((frame_size[1], frame_size[0]), dtype=np.float32)
        self.heatmap_alpha = 0.3
        self.heatmap_intensity = 10
        self.heatmap_radius = 30
        self.heatmap_sigma = 25
        self.heatmap_cmap = cv2.COLORMAP_JET
        self.on_heatmap_update: List[Callable[[np.ndarray], None]] = []
        self._last_heatmap_update = 0
        self.heatmap_update_interval = 0.5  # seconds
        
    def start(self) -> None:
        """Start a new tracking session"""
        self.positions.clear()
        self.timestamps.clear()
        self.start_time = time.time()
        self.is_active = True
        self.last_metrics = None
    
    def stop(self) -> None:
        """Stop the current tracking session"""
        self.is_active = False
    
    def add_position(self, x: float, y: float) -> None:
        """Add a new eye position to the tracking session and update heatmap"""
        if self.is_active:
            self.positions.append((x, y))
            self.timestamps.append(time.time())
            
            # Only update heatmap at specified intervals to improve performance
            current_time = time.time()
            if current_time - self._last_heatmap_update > self.heatmap_update_interval:
                self._update_heatmap(x, y)
                self._last_heatmap_update = current_time
    
    def _update_heatmap(self, x: float, y: float) -> None:
        """Update the heatmap with a new gaze point"""
        # Create a blank image for the current point
        point_img = np.zeros((self.frame_size[1], self.frame_size[0]), dtype=np.float32)
        
        # Draw a circle at the gaze point
        cv2.circle(point_img, (int(x), int(y)), self.heatmap_radius, 1.0, -1)
        
        # Add to the heatmap with decay
        self.heatmap = cv2.addWeighted(self.heatmap, 0.95, point_img, 0.05, 0)
        
        # Apply Gaussian blur for smoothness
        self.heatmap = gaussian_filter(self.heatmap, sigma=self.heatmap_sigma)
        
        # Notify any listeners that the heatmap has been updated
        self._notify_heatmap_update()
    
    def _notify_heatmap_update(self) -> None:
        """Notify all registered callbacks that the heatmap has been updated"""
        heatmap_colored = self.get_colored_heatmap()
        for callback in self.on_heatmap_update:
            try:
                callback(heatmap_colored)
            except Exception as e:
                print(f"Error in heatmap update callback: {e}")
    
    def get_colored_heatmap(self, alpha: float = None) -> np.ndarray:
        """Get the current heatmap as a colored image"""
        if alpha is None:
            alpha = self.heatmap_alpha
            
        # Normalize heatmap
        if np.max(self.heatmap) > 0:
            heatmap_norm = cv2.normalize(self.heatmap, None, 0, 255, cv2.NORM_MINMAX)
        else:
            heatmap_norm = np.zeros_like(self.heatmap, dtype=np.uint8)
            
        # Apply colormap
        heatmap_colored = cv2.applyColorMap(heatmap_norm.astype(np.uint8), self.heatmap_cmap)
        
        # Convert to RGB (OpenCV uses BGR by default)
        heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB)
        
        return heatmap_colored
    
    def get_heatmap_overlay(self, frame: np.ndarray, alpha: float = None) -> np.ndarray:
        """Overlay the heatmap on a frame"""
        if alpha is None:
            alpha = self.heatmap_alpha
            
        heatmap_colored = self.get_colored_heatmap(alpha)
        
        # Ensure both images have the same size and type
        if frame.shape[:2] != heatmap_colored.shape[:2]:
            heatmap_colored = cv2.resize(heatmap_colored, (frame.shape[1], frame.shape[0]))
        
        # Blend the heatmap with the frame
        return cv2.addWeighted(frame, 1 - alpha, heatmap_colored, alpha, 0)
    
    def clear_heatmap(self) -> None:
        """Reset the heatmap"""
        self.heatmap = np.zeros((self.frame_size[1], self.frame_size[0]), dtype=np.float32)
        self._notify_heatmap_update()
    
    def set_heatmap_alpha(self, alpha: float) -> None:
        """Set the opacity of the heatmap overlay"""
        self.heatmap_alpha = max(0.0, min(1.0, alpha))
    
    def set_heatmap_sigma(self, sigma: float) -> None:
        """Set the sigma value for Gaussian blur"""
        self.heatmap_sigma = max(1.0, min(50.0, sigma))
    
    def set_heatmap_cmap(self, cmap_name: str) -> None:
        """Set the colormap for the heatmap"""
        # Convert common colormap names to OpenCV colormap constants
        cmap_mapping = {
            'jet': cv2.COLORMAP_JET,
            'hot': cv2.COLORMAP_HOT,
            'cool': cv2.COLORMAP_COOL,
            'spring': cv2.COLORMAP_SPRING,
            'summer': cv2.COLORMAP_SUMMER,
            'autumn': cv2.COLORMAP_AUTUMN,
            'winter': cv2.COLORMAP_WINTER,
            'bone': cv2.COLORMAP_BONE,
            'rainbow': cv2.COLORMAP_RAINBOW,
            'ocean': cv2.COLORMAP_OCEAN,
            'terrain': cv2.COLORMAP_TURBO
        }
        self.heatmap_cmap = cmap_mapping.get(cmap_name.lower(), cv2.COLORMAP_JET)
    
    def has_data(self) -> bool:
        """Check if there is any eye tracking data available"""
        return len(self.positions) > 0
            
    def get_metrics(self) -> EyeMetrics:
        """Calculate and return current eye tracking metrics"""
        if not self.has_data():
            return EyeMetrics()
            
        # Calculate basic metrics
        current_time = time.time()
        duration = current_time - self.start_time if self.start_time > 0 else 1.0
        
        # Calculate movement metrics
        if len(self.positions) > 1:
            # Calculate average speed (pixels per second)
            total_distance = 0.0
            for i in range(1, len(self.positions)):
                x1, y1 = self.positions[i-1]
                x2, y2 = self.positions[i]
                dx, dy = x2 - x1, y2 - y1
                total_distance += (dx*dx + dy*dy) ** 0.5
            
            avg_speed = total_distance / (len(self.positions) - 1)
            
            # Estimate blinks (sudden large movements or missing data)
            blink_threshold = 0.1  # Threshold for detecting blinks
            blinks = sum(1 for i in range(1, len(self.positions)) 
                        if ((self.positions[i][0] - self.positions[i-1][0])**2 + 
                            (self.positions[i][1] - self.positions[i-1][1])**2) > blink_threshold)
            
            # Calculate fixation variability (how much the eyes are moving around)
            if len(self.positions) > 10:
                recent_positions = list(self.positions)[-10:]
                x_vals = [p[0] for p in recent_positions]
                y_vals = [p[1] for p in recent_positions]
                x_range = max(x_vals) - min(x_vals) if x_vals else 0
                y_range = max(y_vals) - min(y_vals) if y_vals else 0
                fixation_var = (x_range + y_range) / 2.0
            else:
                fixation_var = 0.5  # Default value
                
            # Calculate saccade rate (rapid eye movements)
            saccade_threshold = 0.05
            saccades = sum(1 for i in range(1, len(self.positions)) 
                          if ((self.positions[i][0] - self.positions[i-1][0])**2 + 
                              (self.positions[i][1] - self.positions[i-1][1])**2) > saccade_threshold)
            
            # Calculate tracking quality (0.0 to 1.0)
            quality = min(1.0, len(self.positions) / 100.0)  # More points = better quality
            
            metrics = EyeMetrics(
                blinks_per_minute=(blinks / duration) * 60 if duration > 0 else 0,
                fixation_variability=min(1.0, max(0.0, fixation_var)),
                saccade_rate=(saccades / duration) if duration > 0 else 0,
                tracking_quality=quality,
                timestamp=current_time
            )
            self.last_metrics = metrics
            return metrics
        
        return EyeMetrics()

def estimate_from_webcam_available() -> bool:
    """Check if webcam and required libraries are available"""
    try:
        import cv2
        # Check if camera is available
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return False
        cap.release()
        
        # Check if either MediaPipe or simple tracker is available
        try:
            import importlib
            importlib.import_module('mediapipe')
            return True
        except ImportError:
            # Check if simple eye tracker is available
            try:
                importlib.import_module('services.simple_eye_tracker')
                return True
            except ImportError:
                return False
    except Exception as e:
        print(f"Webcam check failed: {e}")
        return False

def compute_mock_metrics(text_length: int, time_seconds: float) -> EyeMetrics:
    """Generate mock metrics for testing/demo purposes"""
    if time_seconds <= 0:
        return EyeMetrics()
        
    # Base metrics on text length and time
    words = max(1, text_length // 5)
    base = words / (time_seconds / 60.0)  # words per minute
    
    # Generate realistic-looking metrics
    blinks = max(8.0, min(22.0, 12.0 + (20.0 - min(20.0, base)) * 0.3))
    fixation_var = max(0.1, min(1.0, 0.6 - (min(200.0, base) / 400.0)))
    saccade = max(1.0, min(5.0, 2.0 + (base / 80.0)))
    
    # Add some randomness to make it look more natural
    import random
    blinks *= random.uniform(0.9, 1.1)
    fixation_var *= random.uniform(0.9, 1.1)
    saccade *= random.uniform(0.9, 1.1)
    
    return EyeMetrics(
        blinks_per_minute=blinks,
        fixation_variability=fixation_var,
        saccade_rate=saccade,
        tracking_quality=0.8,  # Mock quality
        timestamp=time.time()
    )
