from __future__ import annotations

import cv2
import numpy as np
import math
import time
from typing import List, Optional, Tuple, Deque, Dict, Any, Union
from collections import deque
from dataclasses import dataclass

# Constants for heatmap generation
HEATMAP_POINT_RADIUS = 15  # Reduced from 20
HEATMAP_SIGMA = 10.0  # Reduced from 15.0 for faster falloff
HEATMAP_ALPHA = 0.7
HEATMAP_COLORMAP = cv2.COLORMAP_JET
MAX_GAZE_POINTS = 1000  # Maximum number of gaze points to process
GAZE_POINT_SKIP = 2  # Process every Nth point when we have many points

@dataclass
class GazePoint:
    """Represents a single gaze point with position, timestamp, and confidence."""
    x: float  # Normalized x coordinate (0-1)
    y: float  # Normalized y coordinate (0-1)
    timestamp: float  # Unix timestamp
    confidence: float = 1.0  # 0.0 to 1.0
    source: str = "tracker"  # Source of the data (e.g., 'left_eye', 'right_eye', 'combined')

def track_eye_from_frame(frame: np.ndarray) -> Optional[Tuple[float, float]]:
    """
    Basic eye center detection from frame using simple computer vision techniques.
    
    Args:
        frame: Input BGR image frame
        
    Returns:
        Normalized (x, y) coordinates of the eye center, or None if not found
    """
    if frame is None or frame.size == 0:
        return None
        
    try:
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply histogram equalization to improve contrast
        gray = cv2.equalizeHist(gray)
        
        # Apply Gaussian blur to reduce noise
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Use adaptive thresholding to handle different lighting conditions
        thresh = cv2.adaptiveThreshold(
            gray, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
            
        # Filter contours by area and aspect ratio to find potential eye regions
        valid_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if 50 < area < 10000:  # Filter by reasonable eye area
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                if 0.2 < aspect_ratio < 1.8:  # Eyes are roughly circular/oval
                    valid_contours.append(contour)
        
        if not valid_contours:
            return None
            
        # Find the largest valid contour (likely the most prominent eye)
        largest_contour = max(valid_contours, key=cv2.contourArea)
        
        # Calculate the center of the contour
        M = cv2.moments(largest_contour)
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
            
            # Return normalized coordinates (0-1)
            return (cx / frame.shape[1], cy / frame.shape[0])
            
    except Exception as e:
        print(f"Error in track_eye_from_frame: {e}")
        
    return None

# Cache for heatmap data
_heatmap_cache = {
    'gaze_points_hash': None,
    'heatmap': None,
    'width': None,
    'height': None
}

def _hash_gaze_points(gaze_points: List[Union[Tuple[float, float], GazePoint]]) -> int:
    """Generate a simple hash for the gaze points to detect changes."""
    if not gaze_points:
        return 0
    return hash(tuple((p.x, p.y) if hasattr(p, 'x') else p for p in gaze_points[-100:]))  # Only hash recent points

def generate_heatmap_data(
    gaze_points: List[Union[Tuple[float, float], GazePoint]], 
    width: int = 400,  # Reduced default resolution
    height: int = 300,  # Reduced default resolution
    decay_factor: float = 0.95,
    time_weighted: bool = True
) -> np.ndarray:
    """
    Generate a heatmap from gaze points with optimizations for better performance.
    
    Args:
        gaze_points: List of gaze points (either as tuples or GazePoint objects)
        width: Width of the output heatmap (lower for better performance)
        height: Height of the output heatmap (lower for better performance)
        decay_factor: Decay factor for older points (0-1, higher = slower decay)
        time_weighted: Whether to apply time-based weighting to points
        
    Returns:
        Heatmap as a 2D numpy array
    """
    # Check cache first
    points_hash = _hash_gaze_points(gaze_points)
    if (_heatmap_cache['gaze_points_hash'] == points_hash and 
        _heatmap_cache['width'] == width and 
        _heatmap_cache['height'] == height):
        return _heatmap_cache['heatmap'].copy()
    
    heatmap = np.zeros((height, width), dtype=np.float32)
    
    if not gaze_points:
        return heatmap
    
    # Limit the number of points to process for performance
    if len(gaze_points) > MAX_GAZE_POINTS:
        # Take every Nth point to reduce processing load
        gaze_points = gaze_points[::GAZE_POINT_SKIP]
    
    # Get current time for time-based weighting
    current_time = time.time() if time_weighted else 0
    
    # Pre-calculate Gaussian kernel for faster computation
    kernel_radius = HEATMAP_POINT_RADIUS
    kernel_size = kernel_radius * 2 + 1
    y, x = np.ogrid[-kernel_radius:kernel_radius+1, -kernel_radius:kernel_radius+1]
    gaussian_kernel = np.exp(-(x**2 + y**2) / (2 * HEATMAP_SIGMA**2))
    
    # Process each gaze point
    for point in gaze_points:
        # Extract position and optional metadata
        if isinstance(point, GazePoint):
            x, y = point.x, point.y
            confidence = point.confidence
            time_diff = current_time - point.timestamp if time_weighted else 0
            time_weight = math.exp(-time_diff * (1.0 - decay_factor))
            weight = confidence * time_weight if time_weighted else confidence
        else:
            # Simple tuple format (x, y)
            x, y = point
            weight = 1.0
            
        # Skip invalid points
        if not (0 <= x <= 1 and 0 <= y <= 1):
            continue
            
        # Convert to pixel coordinates
        px = int(x * width)
        py = int(y * height)
        
        # Skip points outside the image
        if not (0 <= px < width and 0 <= py < height):
            continue
        
        # Calculate the region of interest
        y_start = max(0, py - kernel_radius)
        y_end = min(height, py + kernel_radius + 1)
        x_start = max(0, px - kernel_radius)
        x_end = min(width, px + kernel_radius + 1)
        
        # Calculate kernel boundaries
        k_y_start = kernel_radius - (py - y_start)
        k_y_end = kernel_radius + (y_end - py)
        k_x_start = kernel_radius - (px - x_start)
        k_x_end = kernel_radius + (x_end - px)
        
        # Apply the Gaussian kernel to the heatmap
        heatmap[y_start:y_end, x_start:x_end] += weight * gaussian_kernel[
            k_y_start:k_y_end,
            k_x_start:k_x_end
        ]
    
    # Normalize the heatmap
    max_val = np.max(heatmap)
    if max_val > 1e-6:  # Avoid division by very small numbers
        heatmap = heatmap / max_val
    
    # Update cache
    _heatmap_cache.update({
        'gaze_points_hash': points_hash,
        'heatmap': heatmap.copy(),
        'width': width,
        'height': height
    })
    
    return heatmap

def apply_colormap(heatmap: np.ndarray, colormap: int = HEATMAP_COLORMAP) -> np.ndarray:
    """
    Apply a colormap to a single-channel heatmap.
    
    Args:
        heatmap: Single-channel heatmap (0-1)
        colormap: OpenCV colormap to use (e.g., cv2.COLORMAP_JET)
        
    Returns:
        Colorized heatmap as a BGR image
    """
    # Ensure the heatmap is in the correct range (0-255, uint8)
    heatmap_8u = (heatmap * 255).astype(np.uint8)
    
    # Apply the colormap
    colored = cv2.applyColorMap(heatmap_8u, colormap)
    
    return colored

def overlay_heatmap(background: np.ndarray, heatmap: np.ndarray, alpha: float = HEATMAP_ALPHA) -> np.ndarray:
    """
    Overlay a heatmap on top of a background image with optimizations.
    
    Args:
        background: Background BGR image
        heatmap: Single-channel heatmap (0-1)
        alpha: Opacity of the heatmap (0-1)
        
    Returns:
        Combined image with heatmap overlay
    """
    if background is None or background.size == 0 or heatmap is None or heatmap.size == 0:
        return background if background is not None else np.zeros((100, 100, 3), dtype=np.uint8)
    
    # Ensure heatmap is the same size as background
    if heatmap.shape[:2] != background.shape[:2]:
        # Use area interpolation for downscaling (faster than default)
        interp = cv2.INTER_AREA if (heatmap.shape[0] > background.shape[0] or 
                                   heatmap.shape[1] > background.shape[1]) else cv2.INTER_LINEAR
        heatmap = cv2.resize(heatmap, (background.shape[1], background.shape[0]), interpolation=interp)
    
    # Convert heatmap to color
    heatmap_colored = apply_colormap(heatmap)
    
    # Blend with the background
    result = cv2.addWeighted(background, 1 - alpha, heatmap_colored, alpha, 0)
    
    return result

def smooth_gaze_points(
    points: List[Tuple[float, float]], 
    window_size: int = 5
) -> List[Tuple[float, float]]:
    """
    Apply a simple moving average to smooth gaze points.
    
    Args:
        points: List of (x, y) gaze points
        window_size: Size of the smoothing window
        
    Returns:
        Smoothed list of gaze points
    """
    if not points or window_size < 2:
        return points
    
    window_size = min(window_size, len(points))
    half_window = window_size // 2
    
    smoothed = []
    for i in range(len(points)):
        # Get the window of points to average
        start = max(0, i - half_window)
        end = min(len(points), i + half_window + 1)
        window = points[start:end]
        
        # Calculate average
        avg_x = sum(p[0] for p in window) / len(window)
        avg_y = sum(p[1] for p in window) / len(window)
        smoothed.append((avg_x, avg_y))
    
    return smoothed

def calculate_fixations(
    gaze_points: List[Tuple[float, float]], 
    duration_threshold: float = 0.1,  # seconds
    distance_threshold: float = 0.05,  # normalized distance
    sample_rate: float = 30.0  # samples per second
) -> List[Dict[str, Any]]:
    """
    Identify fixations from a sequence of gaze points.
    
    Args:
        gaze_points: List of (x, y) gaze points with timestamps
        duration_threshold: Minimum duration (in seconds) to be considered a fixation
        distance_threshold: Maximum distance (normalized 0-1) between points in a fixation
        sample_rate: Sample rate of the eye tracker (samples per second)
        
    Returns:
        List of fixation dictionaries with 'x', 'y', 'duration', and 'start_time' keys
    """
    if not gaze_points:
        return []
    
    fixations = []
    current_fixation = None
    
    for i, (x, y) in enumerate(gaze_points):
        if current_fixation is None:
            # Start a new fixation
            current_fixation = {
                'x': x,
                'y': y,
                'start_index': i,
                'points': [(x, y)]
            }
        else:
            # Check if current point is close enough to the fixation centroid
            centroid_x = sum(p[0] for p in current_fixation['points']) / len(current_fixation['points'])
            centroid_y = sum(p[1] for p in current_fixation['points']) / len(current_fixation['points'])
            distance = ((x - centroid_x)**2 + (y - centroid_y)**2)**0.5
            
            if distance <= distance_threshold:
                # Add point to current fixation
                current_fixation['points'].append((x, y))
            else:
                # End current fixation if it meets duration threshold
                duration = len(current_fixation['points']) / sample_rate
                if duration >= duration_threshold:
                    # Calculate final centroid
                    fix_x = sum(p[0] for p in current_fixation['points']) / len(current_fixation['points'])
                    fix_y = sum(p[1] for p in current_fixation['points']) / len(current_fixation['points'])
                    fixations.append({
                        'x': fix_x,
                        'y': fix_y,
                        'duration': duration,
                        'start_time': current_fixation['start_index'] / sample_rate,
                        'points': current_fixation['points']
                    })
                
                # Start a new fixation
                current_fixation = {
                    'x': x,
                    'y': y,
                    'start_index': i,
                    'points': [(x, y)]
                }
    
    # Add the last fixation if it meets the duration threshold
    if current_fixation and len(current_fixation['points']) / sample_rate >= duration_threshold:
        fix_x = sum(p[0] for p in current_fixation['points']) / len(current_fixation['points'])
        fix_y = sum(p[1] for p in current_fixation['points']) / len(current_fixation['points'])
        fixations.append({
            'x': fix_x,
            'y': fix_y,
            'duration': len(current_fixation['points']) / sample_rate,
            'start_time': current_fixation['start_index'] / sample_rate,
            'points': current_fixation['points']
        })
    
    return fixations
