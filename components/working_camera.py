"""
Working camera component that fixes black feed issue
"""

import streamlit as st
import cv2
import numpy as np
import time

def working_camera_solution():
    """Camera solution that should work and fix black feed"""
    st.markdown("### 📷 Working Camera Solution")
    
    # Method 1: Streamlit camera input (most reliable)
    st.markdown("#### 🌐 Browser Camera (Should Work)")
    
    camera_image = st.camera_input(
        "📸 Click to enable camera",
        key="working_camera_input",
        help="This uses browser's native camera - should work even if OpenCV fails"
    )
    
    if camera_image is not None:
        st.success("✅ Camera working! Image captured successfully!")
        st.image(camera_image, caption="Your camera image", use_column_width=True)
        
        # Process the image
        try:
            img_array = np.array(camera_image)
            st.write(f"✅ Image shape: {img_array.shape}")
            
            # Simple face detection
            try:
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                
                if len(img_array.shape) == 3:
                    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                else:
                    gray = img_array
                
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) > 0:
                    st.success(f"✅ Face detected! Found {len(faces)} face(s)")
                    
                    # Draw on image
                    img_with_faces = img_array.copy()
                    for (x, y, w, h) in faces:
                        cv2.rectangle(img_with_faces, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(img_with_faces, "Face", (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                    
                    st.image(img_with_faces, caption="Face detection result", use_column_width=True)
                    
                    # Add to session state for tracking
                    if 'detected_faces' not in st.session_state:
                        st.session_state.detected_faces = []
                    
                    st.session_state.detected_faces.append({
                        'timestamp': time.time(),
                        'face_count': len(faces),
                        'image_shape': img_array.shape
                    })
                    
                    st.success(f"📊 Total faces detected so far: {len(st.session_state.detected_faces)}")
                    
                else:
                    st.warning("⚠️ No faces detected - try moving closer to camera or better lighting")
                    
            except Exception as e:
                st.error(f"Face detection error: {e}")
                
        except Exception as e:
            st.error(f"Image processing error: {e}")
    
    return camera_image is not None

def test_opencv_direct():
    """Test OpenCV camera directly with better error handling"""
    st.markdown("#### 🔧 OpenCV Direct Test")
    
    if st.button("Test OpenCV Camera", use_container_width=True):
        st.write("Testing OpenCV camera access...")
        
        # Try different camera indices
        working_camera = None
        
        for cam_idx in [0, 1, 2]:
            try:
                st.write(f"Testing camera {cam_idx}...")
                cap = cv2.VideoCapture(cam_idx)
                
                if cap.isOpened():
                    st.success(f"✅ Camera {cam_idx} opened!")
                    
                    # Test multiple frame reads
                    success_count = 0
                    for i in range(5):
                        ret, frame = cap.read()
                        if ret and frame is not None:
                            success_count += 1
                            if i == 0:
                                st.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), 
                                         caption=f"Camera {cam_idx} - Frame {i+1}", 
                                         use_column_width=True)
                    
                    if success_count > 0:
                        st.success(f"✅ Camera {cam_idx} working! {success_count}/5 frames successful")
                        working_camera = cam_idx
                        cap.release()
                        break
                    else:
                        st.error(f"❌ Camera {cam_idx}: No frames captured")
                        cap.release()
                        
                else:
                    st.error(f"❌ Camera {cam_idx}: Cannot open")
                    
            except Exception as e:
                st.error(f"❌ Camera {cam_idx}: Error - {e}")
        
        if working_camera is not None:
            st.success(f"🎯 Use Camera {working_camera} for tracking")
            st.session_state.working_camera_index = working_camera
        else:
            st.error("❌ No working cameras found")

def show_camera_status():
    """Show current camera status and diagnostics"""
    st.markdown("#### 📊 Camera Status")
    
    # Show session state info
    if 'detected_faces' in st.session_state:
        st.write(f"**Faces detected:** {len(st.session_state.detected_faces)}")
        
        if st.session_state.detected_faces:
            latest = st.session_state.detected_faces[-1]
            st.write(f"**Last detection:** {time.strftime('%H:%M:%S', time.localtime(latest['timestamp']))}")
            st.write(f"**Last image shape:** {latest['image_shape']}")
    
    if 'working_camera_index' in st.session_state:
        st.write(f"**Working camera index:** {st.session_state.working_camera_index}")
    else:
        st.write("**Working camera index:** Not determined")

def camera_troubleshooting():
    """Quick troubleshooting guide"""
    with st.expander("🔧 Quick Troubleshooting"):
        st.markdown("""
        **If camera shows black screen:**
        1. **Refresh page** (F5)
        2. **Click camera icon** in browser address bar
        3. **Allow camera access** when prompted
        4. **Close other apps** using camera
        5. **Try different browser** (Chrome/Edge recommended)
        
        **Browser permissions:**
        - Chrome: Settings > Privacy > Camera > Allow
        - Edge: Settings > Permissions > Camera > Allow
        - Firefox: Preferences > Privacy > Permissions > Camera
        
        **System permissions:**
        - Windows: Settings > Privacy > Camera > On
        - Check Device Manager for camera status
        """)

def main_working_camera():
    """Main working camera page"""
    st.markdown("# 📷 Working Camera Solution")
    
    # Show camera status
    show_camera_status()
    
    st.markdown("---")
    
    # Show working camera solution
    working_camera_solution()
    
    st.markdown("---")
    
    # Show OpenCV test
    test_opencv_direct()
    
    st.markdown("---")
    
    # Show troubleshooting
    camera_troubleshooting()

if __name__ == "__main__":
    main_working_camera()
