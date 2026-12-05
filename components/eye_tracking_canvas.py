import streamlit as st
import cv2
import numpy as np
from typing import Optional, Tuple, Callable, Any, Dict
from dataclasses import dataclass
import time

@dataclass
class CanvasConfig:
    """Configuration for the eye tracking canvas"""
    width: int = 800
    height: int = 600
    show_heatmap: bool = True
    heatmap_alpha: float = 0.3
    show_gaze_point: bool = True
    gaze_point_radius: int = 10
    gaze_point_color: Tuple[int, int, int] = (0, 255, 0)  # Green
    show_metrics: bool = True
    metrics_position: str = "top_right"  # or "top_left", "bottom_left", "bottom_right"
    show_controls: bool = True

class EyeTrackingCanvas:
    """A Streamlit component for displaying eye tracking with heatmap visualization"""
    
    def __init__(self, config: Optional[CanvasConfig] = None):
        """Initialize the eye tracking canvas"""
        self.config = config or CanvasConfig()
        self.placeholder = st.empty()
        self.last_frame = None
        self.last_heatmap = None
        self.metrics = {}
        
    def update_frame(self, frame: np.ndarray, heatmap: Optional[np.ndarray] = None, 
                    gaze_point: Optional[Tuple[int, int]] = None, 
                    metrics: Optional[Dict[str, Any]] = None) -> None:
        """
        Update the canvas with a new frame and optional heatmap/gaze point
        
        Args:
            frame: The video frame to display (BGR format)
            heatmap: Optional heatmap to overlay on the frame
            gaze_point: Optional (x, y) coordinates of the current gaze point
            metrics: Optional dictionary of metrics to display
        """
        self.last_frame = frame.copy()
        display_frame = frame.copy()
        
        # Convert to RGB for display
        display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
        
        # Apply heatmap if enabled and available
        if self.config.show_heatmap and heatmap is not None:
            self.last_heatmap = heatmap
            # Resize heatmap to match frame if needed
            if heatmap.shape[:2] != display_frame.shape[:2]:
                heatmap = cv2.resize(heatmap, (display_frame.shape[1], display_frame.shape[0]))
            display_frame = cv2.addWeighted(display_frame, 1 - self.config.heatmap_alpha, 
                                          heatmap, self.config.heatmap_alpha, 0)
        
        # Draw gaze point if enabled and available
        if self.config.show_gaze_point and gaze_point is not None:
            x, y = int(gaze_point[0]), int(gaze_point[1])
            cv2.circle(display_frame, (x, y), self.config.gaze_point_radius, 
                      self.config.gaze_point_color, -1)
        
        # Add metrics overlay if enabled
        if self.config.show_metrics and metrics:
            self.metrics = metrics
            display_frame = self._add_metrics_overlay(display_frame)
        
        # Display the frame
        self.placeholder.image(display_frame, use_column_width=True, 
                             channels="RGB", output_format="JPEG")
    
    def _add_metrics_overlay(self, frame: np.ndarray) -> np.ndarray:
        """Add metrics text overlay to the frame"""
        if not self.metrics:
            return frame
        
        # Determine text position based on config
        h, w = frame.shape[:2]
        if "top" in self.config.metrics_position:
            y = 30
            line_height = 30
        else:  # bottom
            y = h - 10 - (len(self.metrics) * 25)
            line_height = 25
            
        if "left" in self.config.metrics_position:
            x = 10
            align = 'left'
        else:  # right
            x = w - 10
            align = 'right'
        
        # Add each metric
        for i, (key, value) in enumerate(self.metrics.items()):
            text = f"{key}: {value}"
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)[0]
            
            if align == 'right':
                text_x = x - text_size[0]
            else:  # left
                text_x = x
                
            text_y = y + (i * line_height)
            
            # Draw background for better readability
            cv2.rectangle(frame, 
                         (text_x - 5, text_y - text_size[1] - 5),
                         (text_x + text_size[0] + 5, text_y + 5),
                         (0, 0, 0), -1)
            
            # Draw text
            cv2.putText(frame, text, (text_x, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        
        return frame
    
    def show_controls(self) -> None:
        """Display controls for the canvas"""
        if not self.config.show_controls:
            return
            
        with st.sidebar:
            st.subheader("Canvas Settings")
            
            # Heatmap settings
            st.markdown("### Heatmap")
            self.config.show_heatmap = st.checkbox("Show Heatmap", value=self.config.show_heatmap)
            
            if self.config.show_heatmap:
                self.config.heatmap_alpha = st.slider("Heatmap Opacity", 0.0, 1.0, 
                                                    self.config.heatmap_alpha, 0.05)
                
                # Colormap selection
                cmap_options = ["jet", "hot", "cool", "spring", "summer", 
                              "autumn", "winter", "bone", "rainbow", "ocean", "terrain"]
                selected_cmap = st.selectbox("Heatmap Color", cmap_options, 
                                           index=cmap_options.index("jet"))
                
                # Update colormap if changed
                if hasattr(self, 'tracking_session'):
                    self.tracking_session.set_heatmap_cmap(selected_cmap)
            
            # Gaze point settings
            st.markdown("### Gaze Point")
            self.config.show_gaze_point = st.checkbox("Show Gaze Point", 
                                                    value=self.config.show_gaze_point)
            
            if self.config.show_gaze_point:
                # Color picker for gaze point
                color_rgb = st.color_picker("Gaze Point Color", 
                                          "#%02x%02x%02x" % self.config.gaze_point_color,
                                          key="gaze_point_color")
                
                # Convert hex to BGR
                color_rgb = tuple(int(color_rgb[i:i+2], 16) for i in (1, 3, 5))
                self.config.gaze_point_color = (color_rgb[2], color_rgb[1], color_rgb[0])  # RGB to BGR
                
                self.config.gaze_point_radius = st.slider("Gaze Point Size", 1, 30, 
                                                         self.config.gaze_point_radius)
            
            # Metrics settings
            st.markdown("### Metrics")
            self.config.show_metrics = st.checkbox("Show Metrics", 
                                                 value=self.config.show_metrics)
            
            if self.config.show_metrics:
                self.config.metrics_position = st.selectbox(
                    "Metrics Position",
                    ["top_right", "top_left", "bottom_right", "bottom_left"],
                    index=["top_right", "top_left", "bottom_right", "bottom_left"].index(
                        self.config.metrics_position)
                )
    
    def clear(self) -> None:
        """Clear the canvas"""
        self.placeholder.empty()
        self.last_frame = None
        self.last_heatmap = None
