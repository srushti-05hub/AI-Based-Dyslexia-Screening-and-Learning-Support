from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseEyeTracker(ABC):
    """
    Abstract base class defining the interface for all eye trackers.
    All eye tracker implementations should inherit from this class.
    """
    
    @abstractmethod
    def set_text(self, text: str, language_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Set the text to be tracked and optionally update language settings.
        
        Args:
            text: The text to be displayed and tracked
            language_data: Dictionary containing language information with 'code' as the language code
        """
        pass
    
    @abstractmethod
    def get_current_word(self) -> str:
        """Get the current word being read"""
        pass
    
    @abstractmethod
    def process_frame(self, frame):
        """Process a video frame for eye tracking"""
        pass
    
    @abstractmethod
    def get_current_sentence(self) -> str:
        """Get the current sentence being read"""
        pass
    
    @abstractmethod
    def get_sentences(self) -> List[str]:
        """Get all sentences"""
        pass
    
    @abstractmethod
    def update_current_sentence(self) -> None:
        """Update the current sentence being displayed"""
        pass
    
    @abstractmethod
    def add_sentences(self, sentences: List[str]) -> None:
        """Add multiple sentences to the tracker"""
        pass
    
    @abstractmethod
    def get_progress(self) -> float:
        """Get reading progress (0-1)"""
        pass
