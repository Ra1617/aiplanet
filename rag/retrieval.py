"""RAG retrieval system."""
import os
import numpy as np
from typing import List, Dict, Tuple, Optional, Any
from pathlib import Path
import pickle

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

try:
    import chromadb
    from chromadb.config import Settings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False

from .knowledge_base import KnowledgeBase
from .embeddings import EmbeddingModel
from utils.config import Config


class RAGRetriever:
    """RAG retriever using FAISS or Chroma."""
    
    def __init__(self, use_chroma: bool = False):
        """
        Initialize RAG retriever.
        
        Args:
            use_chroma: Whether to use ChromaDB (otherwise uses FAISS)
        """
        self.use_chroma = use_chroma and CHROMA_AVAILABLE
        self.kb = KnowledgeBase()
        self.embedder = EmbeddingModel()
        self.index = None
        self.chunks = []
        self.metadata = []
        
        if self.use_chroma:
            self._init_chroma()
        else:
            self._init_faiss()
    
    def _init_faiss(self):
        """Initialize FAISS index."""
        if not FAISS_AVAILABLE:
            print("Warning: FAISS not available, falling back to simple retrieval")
            return
        
        # Load chunks
        self.chunks = self.kb.load_chunks()
        
        if not self.chunks:
            return
        
        # Generate embeddings
        texts = [chunk["text"] for chunk in self.chunks]
        embeddings = self.embedder.embed(texts)
        
        # Create FAISS index
        dimension = len(embeddings[0])
        self.index = faiss.IndexFlatL2(dimension)
        
        # Convert to numpy array and normalize
        embeddings_array = np.array(embeddings).astype('float32')
        faiss.normalize_L2(embeddings_array)
        
        # Add to index
        self.index.add(embeddings_array)
        
        # Store metadata
        self.metadata = [chunk.get("metadata", {}) for chunk in self.chunks]
    
    def _init_chroma(self):
        """Initialize ChromaDB."""
        if not CHROMA_AVAILABLE:
            self._init_faiss()
            return
        
        try:
            # Try new API first
            client = chromadb.PersistentClient(path=Config.CHROMA_DB_PATH)
        except:
            # Fall back to old API
            client = chromadb.Client(Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=Config.CHROMA_DB_PATH
            ))
        
        collection_name = "math_knowledge_base"
        
        try:
            self.collection = client.get_collection(collection_name)
            print(f"Loaded existing ChromaDB collection: {collection_name}")
        except:
            # Create new collection
            self.collection = client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            
            # Load chunks
            chunks_data = self.kb.load_chunks()
            
            if chunks_data:
                texts = [chunk["text"] for chunk in chunks_data]
                metadatas = [chunk.get("metadata", {}) for chunk in chunks_data]
                ids = [f"chunk_{i}" for i in range(len(texts))]
                
                # ChromaDB will generate embeddings automatically, but we can also use our embedder
                self.collection.add(
                    documents=texts,
                    metadatas=metadatas,
                    ids=ids
                )
                print(f"Created ChromaDB collection with {len(texts)} chunks")
    
    def retrieve(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: Query text
            top_k: Number of results to return
            
        Returns:
            List of retrieved chunks with similarity scores
        """
        top_k = top_k or Config.RAG_TOP_K
        
        if self.use_chroma and CHROMA_AVAILABLE:
            return self._retrieve_chroma(query, top_k)
        elif self.index is not None and FAISS_AVAILABLE:
            return self._retrieve_faiss(query, top_k)
        else:
            # Fallback: simple keyword matching
            return self._retrieve_simple(query, top_k)
    
    def _retrieve_faiss(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Retrieve using FAISS."""
        # Generate query embedding
        query_embedding = self.embedder.embed_query(query)
        query_vector = np.array([query_embedding]).astype('float32')
        faiss.normalize_L2(query_vector)
        
        # Search
        distances, indices = self.index.search(query_vector, min(top_k, len(self.chunks)))
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.chunks):
                # Convert L2 distance to similarity (cosine similarity since vectors are normalized)
                similarity = 1 - distances[0][i] / 2  # Normalize L2 distance to [0,1]
                
                if similarity >= Config.RAG_SIMILARITY_THRESHOLD:
                    results.append({
                        "text": self.chunks[idx]["text"],
                        "category": self.chunks[idx].get("category", "unknown"),
                        "metadata": self.metadata[idx],
                        "similarity": float(similarity)
                    })
        
        return results
    
    def _retrieve_chroma(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Retrieve using ChromaDB."""
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        retrieved = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                retrieved.append({
                    "text": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "category": results['metadatas'][0][i].get('category', 'unknown') if results['metadatas'] else 'unknown',
                    "similarity": 1.0 - results['distances'][0][i] if results['distances'] else 0.0
                })
        
        return retrieved
    
    def _retrieve_simple(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Simple keyword-based retrieval fallback."""
        query_words = set(query.lower().split())
        
        chunks_data = self.kb.load_chunks()
        scores = []
        
        for chunk in chunks_data:
            chunk_text = chunk["text"].lower()
            chunk_words = set(chunk_text.split())
            
            # Simple Jaccard similarity
            intersection = len(query_words & chunk_words)
            union = len(query_words | chunk_words)
            similarity = intersection / union if union > 0 else 0.0
            
            scores.append((similarity, chunk))
        
        # Sort by similarity and return top_k
        scores.sort(reverse=True, key=lambda x: x[0])
        
        results = []
        for similarity, chunk in scores[:top_k]:
            if similarity >= Config.RAG_SIMILARITY_THRESHOLD:
                results.append({
                    "text": chunk["text"],
                    "category": chunk.get("category", "unknown"),
                    "metadata": chunk.get("metadata", {}),
                    "similarity": similarity
                })
        
        return results

