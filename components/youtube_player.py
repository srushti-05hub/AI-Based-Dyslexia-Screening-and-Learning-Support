import streamlit as st
from pytube import YouTube
import re

def extract_video_id(url):
    """Extract YouTube video ID from URL"""
    pattern = r'(?:youtube\.com\/(?:[^\/\n\s]+\/\S+\/|(?:v|e(?:mbed)?)\/|\S*?[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})'
    match = re.search(pattern, url)
    return match.group(1) if match else None

class YouTubePlayer:
    def __init__(self):
        self.suggested_videos = {
            "👶 Beginner": [
                ("Basic Words", "https://www.youtube.com/watch?v=dQw4w9WgXcQ"),
                ("Simple Stories", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            ],
            "🧒 Intermediate": [
                ("Daily Conversations", "https://www.youtube.com/watch?v=dQw4w9WgXcQ"),
                ("Educational Content", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            ],
            "🧠 Advanced": [
                ("Documentaries", "https://www.youtube.com/watch?v=dQw4w9WgXcQ"),
                ("News Reports", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            ]
        }
    
    def display_player(self, url, height=400):
        """Display YouTube video player"""
        try:
            video_id = extract_video_id(url)
            if video_id:
                st.video(f"https://www.youtube.com/watch?v={video_id}")
                return True
            else:
                st.warning("Please enter a valid YouTube URL")
                return False
        except Exception as e:
            st.error(f"Error loading YouTube video: {str(e)}")
            return False
    
    def show_suggestions(self, level):
        """Display suggested videos based on level"""
        st.markdown("### 🎯 Suggested Videos")
        for title, url in self.suggested_videos[level]:
            if st.button(f"▶️ {title}", key=f"suggest_{title}"):
                return url
        return None
