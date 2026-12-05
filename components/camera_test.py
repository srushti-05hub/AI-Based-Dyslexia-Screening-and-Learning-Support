"""
Camera testing component for troubleshooting camera issues
"""

import cv2
import streamlit as st
import numpy as np
import time

def test_camera_access():
    """Test camera access and display diagnostic information"""
    st.markdown("### 📷 Camera Test & Diagnostics")
    
    # Test different camera configurations
    st.markdown("#### Testing Camera Access...")
    
    backends = {
        "DirectShow (CAP_DSHOW)": cv2.CAP_DSHOW,
        "Media Foundation (CAP_MSMF)": cv2.CAP_MSMF,
        "Auto-detect (CAP_ANY)": cv2.CAP_ANY
    }
    
    working_cameras = []
    
    for backend_name, backend_code in backends.items():
        st.write(f"**Testing {backend_name}**...")
        
        for cam_idx in range(3):
            try:
                cap = cv2.VideoCapture(cam_idx + backend_code)
                
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        working_cameras.append({
                            'backend': backend_name,
                            'index': cam_idx,
                            'shape': frame.shape,
                            'cap': cap
                        })
                        st.success(f"✅ Camera {cam_idx} with {backend_name} - Shape: {frame.shape}")
                        break
                    else:
                        cap.release()
                else:
                    cap.release()
            except Exception as e:
                st.error(f"❌ Camera {cam_idx} with {backend_name}: {e}")
    
    if working_cameras:
        st.markdown("#### 🎯 Working Camera(s) Found:")
        selected_camera = st.selectbox(
            "Select camera to use:",
            options=range(len(working_cameras)),
            format_func=lambda i: f"Camera {working_cameras[i]['index']} - {working_cameras[i]['backend']}"
        )
        
        if st.button("Test Selected Camera", use_container_width=True):
            camera_info = working_cameras[selected_camera]
            cap = camera_info['cap']
            
            st.markdown("#### 📹 Live Camera Feed")
            st.info(f"Using Camera {camera_info['index']} with {camera_info['backend']}")
            
            # Create placeholder for video feed
            video_placeholder = st.empty()
            
            # Test video feed for a few seconds
            for _ in range(30):  # 3 seconds at 10 FPS
                ret, frame = cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    video_placeholder.image(frame_rgb, channels="RGB", use_column_width=True)
                time.sleep(0.1)
            
            cap.release()
            st.success("Camera test completed!")
    
    else:
        st.error("❌ No working cameras found!")
        st.markdown("#### 🔧 Troubleshooting Steps:")
        st.write("1. **Check camera connections** - Make sure camera is properly connected")
        st.write("2. **Close other apps** - Close any other applications using the camera")
        st.write("3. **Check permissions** - Ensure camera permissions are granted")
        st.write("4. **Restart browser** - Try restarting your browser")
        st.write("5. **Check device manager** - Verify camera is recognized by Windows")

def show_camera_info():
    """Show detailed camera information"""
    st.markdown("#### 📊 Camera System Information")
    
    try:
        # Test basic camera access
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            # Get camera properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            backend = cap.getBackendName()
            
            st.write(f"**Resolution:** {width}x{height}")
            st.write(f"**FPS:** {fps}")
            st.write(f"**Backend:** {backend}")
            
            # Try to read a frame
            ret, frame = cap.read()
            if ret:
                st.write(f"**Frame Shape:** {frame.shape}")
                st.success("✅ Camera is working correctly")
            else:
                st.error("❌ Cannot read frames from camera")
            
            cap.release()
        else:
            st.error("❌ Cannot open camera")
    
    except Exception as e:
        st.error(f"Error checking camera: {e}")

def camera_test_page():
    """Main camera test page"""
    st.markdown("# 📷 Camera Diagnostics")
    
    tab1, tab2 = st.tabs(["🔍 Camera Test", "📊 System Info"])
    
    with tab1:
        test_camera_access()
    
    with tab2:
        show_camera_info()

if __name__ == "__main__":
    camera_test_page()
