"""Embedding model for RAG."""
from typing import List, Optional
from utils.config import Config

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


class EmbeddingModel:
    """Handles text embeddings for RAG."""
    
    def __init__(self, model_name: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize embedding model.
        
        Args:
            model_name: Embedding model name
            api_key: OpenAI API key
        """
        self.model_name = model_name or Config.EMBEDDING_MODEL
        self.api_key = api_key or Config.OPENAI_API_KEY
        
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=self.api_key)
        else:
            raise ImportError("openai package not installed")
    
    def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for texts.
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        if not OPENAI_AVAILABLE:
            raise ImportError("OpenAI not available")
        
        response = self.client.embeddings.create(
            model=self.model_name,
            input=texts
        )
        
        return [item.embedding for item in response.data]
    
    def embed_query(self, text: str) -> List[float]:
        """
        Generate embedding for a single query.
        
        Args:
            text: Query text
            
        Returns:
            Embedding vector
        """
        return self.embed([text])[0]

