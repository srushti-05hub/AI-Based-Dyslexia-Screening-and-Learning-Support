"""
Direct camera input that should work reliably
"""

import streamlit as st
import cv2
import numpy as np
import time

def direct_camera_input():
    """Direct camera input that should work"""
    st.markdown("### 📸 Direct Camera Input")
    
    # Simple camera input with clear instructions
    st.markdown("#### 🎯 Take a Photo")
    
    # Method 1: Streamlit camera input (most reliable)
    camera_image = st.camera_input(
        "📸 Click to take photo",
        key="direct_camera",
        help="Take a photo with your camera - this should work on all browsers"
    )
    
    if camera_image is not None:
        st.success("✅ Photo captured successfully!")
        st.image(camera_image, caption="Your photo", use_column_width=True)
        
        # Process the image
        try:
            img_array = np.array(camera_image)
            st.write(f"📊 Image shape: {img_array.shape}")
            
            # Face detection
            try:
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                
                # Convert to grayscale
                if len(img_array.shape) == 3:
                    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                else:
                    gray = img_array
                
                # Detect faces
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) > 0:
                    st.success(f"✅ Face detected! Found {len(faces)} face(s)")
                    
                    # Draw on image
                    result_img = img_array.copy()
                    for i, (x, y, w, h) in enumerate(faces):
                        cv2.rectangle(result_img, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(result_img, f"Face {i+1}", (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    st.image(result_img, caption="Face detection result", use_column_width=True)
                    
                    # Store in session state
                    if 'camera_results' not in st.session_state:
                        st.session_state.camera_results = []
                    
                    st.session_state.camera_results.append({
                        'timestamp': time.time(),
                        'faces': len(faces),
                        'shape': img_array.shape
                    })
                    
                else:
                    st.warning("⚠️ No faces detected - try moving closer to camera or better lighting")
                    
            except Exception as e:
                st.error(f"Face detection error: {e}")
                
        except Exception as e:
            st.error(f"Image processing error: {e}")
    
    return camera_image is not None

def show_camera_history():
    """Show camera capture history"""
    if 'camera_results' in st.session_state and st.session_state.camera_results:
        st.markdown("#### 📜 Camera History")
        
        for i, result in enumerate(st.session_state.camera_results[-5:], 1):  # Last 5 results
            time_str = time.strftime('%H:%M:%S', time.localtime(result['timestamp']))
            st.write(f"**Photo {i}:** {time_str} - {result['faces']} face(s) - Shape: {result['shape']}")

def quick_camera_test():
    """Quick camera test"""
    st.markdown("#### ⚡ Quick Camera Test")
    
    if st.button("Test Camera Now", use_container_width=True):
        st.write("Testing camera access...")
        
        # Test with OpenCV
        try:
            cap = cv2.VideoCapture(0)
            
            if cap.isOpened():
                st.success("✅ Camera opened!")
                
                # Try to capture 3 frames
                success_count = 0
                for i in range(3):
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        success_count += 1
                        if i == 0:
                            st.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), 
                                     caption=f"Frame {i+1}", use_column_width=True)
                
                if success_count > 0:
                    st.success(f"✅ Camera working! {success_count}/3 frames successful")
                else:
                    st.error("❌ Camera opened but no frames captured")
                
                cap.release()
                
            else:
                st.error("❌ Cannot open camera")
                
        except Exception as e:
            st.error(f"❌ Camera test failed: {e}")

def main_direct_camera():
    """Main direct camera page"""
    st.markdown("# 📸 Direct Camera Solution")
    
    # Main camera input
    direct_camera_input()
    
    st.markdown("---")
    
    # Quick test
    quick_camera_test()
    
    st.markdown("---")
    
    # Show history
    show_camera_history()
    
    # Troubleshooting
    with st.expander("🔧 Troubleshooting"):
        st.markdown("""
        **If camera doesn't work:**
        1. **Refresh page** (F5)
        2. **Allow camera permissions** when browser asks
        3. **Close other apps** using camera
        4. **Try different browser** (Chrome/Edge recommended)
        5. **Check physical connection** of camera
        
        **Browser permissions:**
        - Look for camera icon in address bar
        - Click "Allow" when prompted
        - Check browser settings for camera permissions
        """)

if __name__ == "__main__":
    main_direct_camera()
