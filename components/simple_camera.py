"""
Simple camera component that should work reliably
"""

import streamlit as st
import cv2
import numpy as np
import time

def simple_working_camera():
    """Simple camera that should work"""
    st.markdown("### 📷 Simple Camera Test")
    
    # Method 1: Streamlit's built-in camera (most reliable)
    st.markdown("#### Method 1: Browser Camera (Recommended)")
    
    camera_image = st.camera_input(
        "Take a photo",
        key="simple_camera",
        help="Click to take a photo with your camera"
    )
    
    if camera_image is not None:
        st.success("✅ Camera working! Photo captured successfully!")
        st.image(camera_image, caption="Your photo", use_column_width=True)
        
        # Convert to numpy for processing
        try:
            img_array = np.array(camera_image)
            st.write(f"Image shape: {img_array.shape}")
            
            # Simple face detection test
            try:
                # Load face classifier
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                
                # Convert to grayscale for face detection
                if len(img_array.shape) == 3:
                    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                else:
                    gray = img_array
                
                # Detect faces
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) > 0:
                    st.success(f"✅ Face detected! Found {len(faces)} face(s)")
                    
                    # Draw rectangles around faces
                    img_with_faces = img_array.copy()
                    for (x, y, w, h) in faces:
                        cv2.rectangle(img_with_faces, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(img_with_faces, "Face", (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                    
                    st.image(img_with_faces, caption="Face detection result", use_column_width=True)
                else:
                    st.warning("⚠️ No faces detected - try moving closer to camera")
                    
            except Exception as e:
                st.error(f"Face detection error: {e}")
                
        except Exception as e:
            st.error(f"Image processing error: {e}")
    
    return camera_image is not None

def opencv_camera_test():
    """Test OpenCV camera directly"""
    st.markdown("#### Method 2: OpenCV Direct Camera")
    
    if st.button("Test OpenCV Camera", use_container_width=True):
        st.write("Testing OpenCV camera access...")
        
        try:
            # Try to open camera
            cap = cv2.VideoCapture(0)
            
            if cap.isOpened():
                st.success("✅ Camera opened successfully!")
                
                # Try to read a frame
                ret, frame = cap.read()
                
                if ret and frame is not None:
                    st.success("✅ Frame captured successfully!")
                    st.write(f"Frame shape: {frame.shape}")
                    
                    # Convert BGR to RGB for display
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    st.image(frame_rgb, caption="Camera feed", use_column_width=True)
                    
                    # Test face detection
                    try:
                        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                        
                        if len(faces) > 0:
                            st.success(f"✅ Face detected! Found {len(faces)} face(s)")
                            
                            # Draw on frame
                            for (x, y, w, h) in faces:
                                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                            
                            frame_with_faces_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            st.image(frame_with_faces_rgb, caption="Face detection", use_column_width=True)
                        else:
                            st.warning("⚠️ No faces detected")
                            
                    except Exception as e:
                        st.error(f"Face detection error: {e}")
                        
                else:
                    st.error("❌ Failed to capture frame")
                
                cap.release()
                
            else:
                st.error("❌ Failed to open camera")
                
        except Exception as e:
            st.error(f"❌ Camera error: {e}")

def camera_troubleshooting():
    """Show troubleshooting steps"""
    st.markdown("#### 🔧 Troubleshooting")
    
    with st.expander("Click if camera still not working"):
        st.markdown("""
        **Quick Fixes:**
        1. **Refresh the page** - Press F5 or Ctrl+R
        2. **Restart browser** - Close and reopen browser
        3. **Try different browser** - Chrome/Edge work best
        4. **Check permissions** - Click camera icon in browser bar
        5. **Close other apps** - Zoom, Teams, Skype, etc.
        
        **Browser Permissions:**
        - **Chrome**: Settings > Privacy and security > Site settings > Camera
        - **Edge**: Settings > Privacy and security > Site permissions > Camera
        - **Firefox**: Preferences > Privacy & Security > Permissions > Camera
        
        **System Permissions:**
        - Windows: Settings > Privacy > Camera > Allow apps to access camera
        - Make sure "Camera access" is turned ON
        
        **Hardware Check:**
        - Is camera connected properly?
        - Try different USB port
        - Check camera indicator light
        - Test with another application
        """)

def show_simple_camera():
    """Main simple camera page"""
    st.markdown("# 📷 Simple Camera Test")
    
    # Show all methods
    simple_working_camera()
    st.markdown("---")
    opencv_camera_test()
    st.markdown("---")
    camera_troubleshooting()

if __name__ == "__main__":
    show_simple_camera()
