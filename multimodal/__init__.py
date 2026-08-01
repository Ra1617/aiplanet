"""Multimodal input handlers."""
from .ocr import OCRHandler

# Import ASR with error handling (may have conflicts with whisper module)
__all__ = ["OCRHandler", "ASRHandler"]

try:
    from .asr import ASRHandler
except (ImportError, TypeError, AttributeError, ValueError):
    # ASR not available due to import conflicts
    ASRHandler = None

