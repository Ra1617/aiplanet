"""OCR handler for image input."""
import os
from typing import Tuple, Optional
from PIL import Image
import numpy as np
from utils.config import Config

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False


class OCRHandler:
    """Handles OCR extraction from images."""
    
    def __init__(self, engine: Optional[str] = None):
        """
        Initialize OCR handler.
        
        Args:
            engine: OCR engine to use ('tesseract' or 'easyocr')
        """
        self.engine = engine or Config.OCR_ENGINE
        self.reader = None
        
        if self.engine == "easyocr" and EASYOCR_AVAILABLE:
            self.reader = easyocr.Reader(['en'])
        elif self.engine == "tesseract" and not TESSERACT_AVAILABLE:
            raise ImportError("pytesseract not installed. Install with: pip install pytesseract")
    
    def extract_text(self, image_path: str) -> Tuple[str, float]:
        """
        Extract text from image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        if self.engine == "tesseract":
            return self._extract_tesseract(image_path)
        elif self.engine == "easyocr":
            return self._extract_easyocr(image_path)
        else:
            raise ValueError(f"Unknown OCR engine: {self.engine}")
    
    def _extract_tesseract(self, image_path: str) -> Tuple[str, float]:
        """Extract text using Tesseract OCR."""
        if not TESSERACT_AVAILABLE:
            raise ImportError("pytesseract not available")
        
        image = Image.open(image_path)
        
        # Get detailed data with confidence scores
        data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
        
        text_parts = []
        confidences = []
        
        for i, word in enumerate(data['text']):
            if word.strip():
                text_parts.append(word)
                conf = float(data['conf'][i]) if data['conf'][i] != -1 else 0.0
                confidences.append(conf)
        
        text = ' '.join(text_parts)
        avg_confidence = np.mean(confidences) / 100.0 if confidences else 0.0
        
        return text, avg_confidence
    
    def _extract_easyocr(self, image_path: str) -> Tuple[str, float]:
        """Extract text using EasyOCR."""
        if not EASYOCR_AVAILABLE or self.reader is None:
            raise ImportError("easyocr not available")
        
        results = self.reader.readtext(image_path)
        
        text_parts = []
        confidences = []
        
        for (bbox, text, conf) in results:
            text_parts.append(text)
            confidences.append(conf)
        
        text = ' '.join(text_parts)
        avg_confidence = np.mean(confidences) if confidences else 0.0
        
        return text, avg_confidence
    
    def extract_from_bytes(self, image_bytes: bytes) -> Tuple[str, float]:
        """
        Extract text from image bytes.
        
        Args:
            image_bytes: Image bytes data
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        import io
        import tempfile
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp:
            tmp.write(image_bytes)
            tmp_path = tmp.name
        
        try:
            return self.extract_text(tmp_path)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

