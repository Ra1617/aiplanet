"""ASR handler for audio input."""
import os
import tempfile
import sys
from typing import Tuple, Optional
from utils.config import Config

WHISPER_AVAILABLE = False
whisper = None

try:
    # Try importing openai-whisper (the correct package)
    # First, check if there's a conflicting module and handle it
    if 'whisper' in sys.modules:
        # Remove any existing whisper module that might be wrong
        existing = sys.modules['whisper']
        # Check if it's the wrong one by looking for expected attributes
        if not hasattr(existing, 'load_model'):
            # This is likely a wrong/conflicting module, remove it
            del sys.modules['whisper']
    
    # Now try to import the correct whisper
    import whisper as whisper_module
    
    # Verify it's the correct package by checking for load_model function
    if hasattr(whisper_module, 'load_model'):
        whisper = whisper_module
        WHISPER_AVAILABLE = True
    else:
        WHISPER_AVAILABLE = False
except (ImportError, TypeError, AttributeError, ValueError) as e:
    # If import fails, whisper is not available
    WHISPER_AVAILABLE = False
    whisper = None


class ASRHandler:
    """Handles ASR extraction from audio."""
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize ASR handler.
        
        Args:
            model_name: Whisper model name (tiny, base, small, medium, large)
        """
        self.model_name = model_name or Config.ASR_MODEL
        self.model = None
        
        if WHISPER_AVAILABLE:
            try:
                self.model = whisper.load_model(self.model_name)
            except Exception as e:
                print(f"Warning: Could not load Whisper model: {e}")
    
    def extract_text(self, audio_path: str) -> Tuple[str, float]:
        """
        Extract text from audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Tuple of (transcribed_text, confidence_score)
        """
        if not WHISPER_AVAILABLE or self.model is None:
            raise ImportError("Whisper not available. Install with: pip install openai-whisper")
        
        result = self.model.transcribe(audio_path)
        
        text = result["text"].strip()
        # Whisper doesn't provide explicit confidence, but we can use language_prob
        # For now, use a default confidence or try to extract from segments
        confidence = 0.9  # Default
        
        if "segments" in result and result["segments"]:
            # Average no_speech_prob (lower is better)
            no_speech_probs = [seg.get("no_speech_prob", 0.5) for seg in result["segments"]]
            avg_no_speech = sum(no_speech_probs) / len(no_speech_probs) if no_speech_probs else 0.5
            confidence = 1.0 - avg_no_speech
        
        return text, confidence
    
    def extract_from_bytes(self, audio_bytes: bytes, file_extension: str = ".wav") -> Tuple[str, float]:
        """
        Extract text from audio bytes.
        
        Args:
            audio_bytes: Audio bytes data
            file_extension: File extension (e.g., '.wav', '.mp3')
            
        Returns:
            Tuple of (transcribed_text, confidence_score)
        """
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        
        try:
            return self.extract_text(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

