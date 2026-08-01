"""Configuration management for the AI Math Mentor."""
import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()


class Config:
    """Application configuration."""
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
    
    # OCR
    OCR_ENGINE: str = os.getenv("OCR_ENGINE", "tesseract")
    OCR_CONFIDENCE_THRESHOLD: float = float(os.getenv("OCR_CONFIDENCE_THRESHOLD", "0.7"))
    
    # ASR
    ASR_MODEL: str = os.getenv("ASR_MODEL", "base")
    ASR_CONFIDENCE_THRESHOLD: float = float(os.getenv("ASR_CONFIDENCE_THRESHOLD", "0.7"))
    
    # RAG
    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "5"))
    RAG_SIMILARITY_THRESHOLD: float = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.7"))
    
    # Verification
    VERIFIER_CONFIDENCE_THRESHOLD: float = float(os.getenv("VERIFIER_CONFIDENCE_THRESHOLD", "0.8"))
    
    # Memory
    MEMORY_SIMILARITY_THRESHOLD: float = float(os.getenv("MEMORY_SIMILARITY_THRESHOLD", "0.8"))
    
    # Paths
    KNOWLEDGE_BASE_DIR: str = "knowledge_base"
    DATA_DIR: str = "data"
    MEMORY_DB_PATH: str = os.path.join(DATA_DIR, "memory.db")
    CHROMA_DB_PATH: str = "chroma_db"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration."""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment variables")
        return True

