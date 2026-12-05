"""
Comprehensive camera diagnostics and browser-based camera fallback
"""

import cv2
import streamlit as st
import numpy as np
import time
import subprocess
import platform

def check_system_cameras():
    """Check all available system cameras"""
    st.markdown("### 🔍 System Camera Scan")
    
    cameras = []
    
    # Try different methods to detect cameras
    if platform.system() == "Windows":
        # Windows: Use PowerShell to get camera devices
        try:
            result = subprocess.run(
                ["powershell", "-Command", "Get-PnpDevice -Class Camera | Select-Object FriendlyName"],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                camera_names = result.stdout.strip().split('\n')
                for i, name in enumerate(camera_names):
                    if name.strip():
                        cameras.append({"index": i, "name": name.strip(), "method": "PowerShell"})
        except Exception as e:
            st.warning(f"PowerShell camera scan failed: {e}")
    
    # OpenCV detection
    st.write("**OpenCV Camera Detection:**")
    for i in range(5):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                # Get camera properties
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                backend = cap.getBackendName()
                
                cameras.append({
                    "index": i, 
                    "name": f"Camera {i} ({backend})", 
                    "method": "OpenCV",
                    "resolution": f"{width}x{height}",
                    "backend": backend
                })
                st.success(f"✅ Camera {i}: {width}x{height} - {backend}")
            else:
                st.error(f"❌ Camera {i}: Not available")
            cap.release()
        except Exception as e:
            st.error(f"❌ Camera {i}: Error - {e}")
    
    return cameras

def test_camera_comprehensive(camera_index):
    """Comprehensive camera testing"""
    st.markdown(f"### 📹 Testing Camera {camera_index}")
    
    # Test different backends
    backends = [
        ("DirectShow", cv2.CAP_DSHOW),
        ("Media Foundation", cv2.CAP_MSMF),
        ("Auto-detect", cv2.CAP_ANY),
        ("V4L2", cv2.CAP_V4L2),
        ("FireWire", cv2.CAP_IEEE1394)
    ]
    
    working_configs = []
    
    for backend_name, backend_code in backends:
        st.write(f"**Testing {backend_name} backend...**")
        
        try:
            cap = cv2.VideoCapture(camera_index + backend_code)
            
            if not cap.isOpened():
                st.error(f"❌ Cannot open camera")
                continue
            
            # Test frame capture
            success_count = 0
            total_tests = 10
            
            for i in range(total_tests):
                ret, frame = cap.read()
                if ret and frame is not None:
                    success_count += 1
                    
                    if i == 0:  # Show first successful frame
                        st.image(
                            cv2.cvtColor(frame, cv2.COLOR_BGR2RGB),
                            channels="RGB",
                            caption=f"First frame from {backend_name}",
                            width=300
                        )
                else:
                    st.warning(f"Frame {i+1} failed")
            
            success_rate = (success_count / total_tests) * 100
            
            if success_rate >= 50:  # At least 50% success rate
                working_configs.append({
                    "backend": backend_name,
                    "code": backend_code,
                    "success_rate": success_rate,
                    "resolution": f"{frame.shape[1]}x{frame.shape[0]}" if success_count > 0 else "Unknown"
                })
                st.success(f"✅ {backend_name}: {success_rate:.1f}% success rate")
            else:
                st.error(f"❌ {backend_name}: {success_rate:.1f}% success rate")
            
            cap.release()
            
        except Exception as e:
            st.error(f"❌ {backend_name}: Exception - {e}")
    
    return working_configs

def browser_camera_fallback():
    """Browser-based camera using Streamlit's built-in camera"""
    st.markdown("### 🌐 Browser Camera Fallback")
    
    st.info("Using browser's native camera access (recommended if OpenCV fails)")
    
    # Use Streamlit's camera input
    camera_image = st.camera_input(
        "📷 Take a photo or enable continuous capture",
        key="browser_camera",
        help="This uses your browser's camera access instead of OpenCV"
    )
    
    if camera_image is not None:
        st.success("✅ Camera image captured successfully!")
        
        # Convert to numpy array for processing
        try:
            # Convert Streamlit image to OpenCV format
            np_array = np.array(camera_image)
            
            if len(np_array.shape) == 3:
                # RGB to BGR for OpenCV
                frame_bgr = cv2.cvtColor(np_array, cv2.COLOR_RGB2BGR)
                st.image(
                    cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB),
                    channels="RGB",
                    caption="Converted to OpenCV format",
                    use_column_width=True
                )
                
                # Test eye detection on the captured image
                try:
                    from services.simple_eye_tracker import SimpleEyeTracker
                    tracker = SimpleEyeTracker()
                    result = tracker.track_eyes(frame_bgr)
                    
                    if result.is_valid():
                        st.success("✅ Eye detection successful!")
                        if result.annotated_frame is not None:
                            st.image(
                                cv2.cvtColor(result.annotated_frame, cv2.COLOR_BGR2RGB),
                                channels="RGB",
                                caption="Eye detection result",
                                use_column_width=True
                            )
                    else:
                        st.warning("⚠️ No eyes detected in the image")
                
                except Exception as e:
                    st.error(f"Eye detection failed: {e}")
            
        except Exception as e:
            st.error(f"Image processing failed: {e}")
    
    return camera_image is not None

def show_troubleshooting_steps():
    """Show detailed troubleshooting steps"""
    st.markdown("### 🔧 Troubleshooting Steps")
    
    with st.expander("📋 Step-by-Step Troubleshooting"):
        st.markdown("""
        **1. Check Physical Connections:**
        - Ensure camera is properly connected via USB or built-in
        - Try different USB ports if external camera
        - Check camera indicator light (if available)
        
        **2. Check Software Conflicts:**
        - Close Zoom, Teams, Skype, Discord, etc.
        - Close browser tabs using camera
        - Restart browser completely
        
        **3. Check Permissions:**
        - Windows: Settings > Privacy > Camera > Allow apps to access camera
        - Browser: Click camera icon in address bar > Allow
        - Restart browser after changing permissions
        
        **4. Try Different Browser:**
        - Chrome/Edge usually work best
        - Firefox may have different permission model
        - Try incognito/private mode
        
        **5. System-level Checks:**
        - Device Manager > Cameras > Check for errors
        - Update camera drivers
        - Windows Update for camera drivers
        
        **6. Advanced Options:**
        - Restart computer
        - Try different camera if multiple available
        - Use external USB camera instead of built-in
        """)

def comprehensive_camera_diagnostic():
    """Main diagnostic page"""
    st.markdown("# 📷 Comprehensive Camera Diagnostics")
    
    # Check system cameras
    cameras = check_system_cameras()
    
    if cameras:
        st.markdown("### 🎯 Select Camera to Test")
        selected_camera = st.selectbox(
            "Choose camera:",
            options=range(len(cameras)),
            format_func=lambda i: f"Camera {cameras[i]['index']}: {cameras[i]['name']}"
        )
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            if st.button("🔍 Test Selected Camera", use_container_width=True):
                working_configs = test_camera_comprehensive(cameras[selected_camera]['index'])
                
                if working_configs:
                    st.success(f"Found {len(working_configs)} working configurations!")
                    for config in working_configs:
                        st.write(f"✅ {config['backend']}: {config['success_rate']:.1f}% - {config['resolution']}")
                else:
                    st.error("No working configurations found for this camera")
        
        with col2:
            if st.button("🌐 Try Browser Camera", use_container_width=True):
                browser_camera_fallback()
    
    else:
        st.error("❌ No cameras detected by OpenCV")
        st.info("Trying browser camera fallback...")
        browser_camera_fallback()
    
    # Show troubleshooting steps
    show_troubleshooting_steps()

if __name__ == "__main__":
    comprehensive_camera_diagnostic()
