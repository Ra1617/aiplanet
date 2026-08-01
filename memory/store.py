"""Memory store for problem history and learning."""
import sqlite3
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

from utils.config import Config
from rag.embeddings import EmbeddingModel


class MemoryStore:
    """SQLite-based memory store for problems and solutions."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize memory store.
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = Path(db_path or Config.MEMORY_DB_PATH)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.embedder = EmbeddingModel()
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Problems table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS problems (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_input TEXT NOT NULL,
                parsed_problem TEXT NOT NULL,
                problem_text TEXT NOT NULL,
                problem_type TEXT,
                embedding TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Solutions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS solutions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                answer TEXT NOT NULL,
                solution_steps TEXT NOT NULL,
                method TEXT,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (problem_id) REFERENCES problems(id)
            )
        """)
        
        # RAG context table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rag_contexts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_id INTEGER NOT NULL,
                context_text TEXT NOT NULL,
                similarity REAL,
                FOREIGN KEY (problem_id) REFERENCES problems(id)
            )
        """)
        
        # Verifications table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS verifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                solution_id INTEGER NOT NULL,
                is_correct BOOLEAN NOT NULL,
                confidence REAL,
                issues TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (solution_id) REFERENCES solutions(id)
            )
        """)
        
        # User feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                solution_id INTEGER NOT NULL,
                is_correct BOOLEAN NOT NULL,
                comment TEXT,
                correction TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (solution_id) REFERENCES solutions(id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def store_problem(
        self,
        original_input: str,
        parsed_problem: Dict[str, Any],
        problem_text: str,
        problem_type: Optional[str] = None
    ) -> int:
        """
        Store a problem in memory.
        
        Returns:
            Problem ID
        """
        # Generate embedding
        embedding = self.embedder.embed_query(problem_text)
        embedding_json = json.dumps(embedding)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO problems (original_input, parsed_problem, problem_text, problem_type, embedding)
            VALUES (?, ?, ?, ?, ?)
        """, (
            original_input,
            json.dumps(parsed_problem),
            problem_text,
            problem_type,
            embedding_json
        ))
        
        problem_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return problem_id
    
    def store_solution(
        self,
        problem_id: int,
        answer: str,
        solution_steps: List[str],
        method: Optional[str] = None,
        confidence: float = 0.0
    ) -> int:
        """
        Store a solution.
        
        Returns:
            Solution ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO solutions (problem_id, answer, solution_steps, method, confidence)
            VALUES (?, ?, ?, ?, ?)
        """, (
            problem_id,
            answer,
            json.dumps(solution_steps),
            method,
            confidence
        ))
        
        solution_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return solution_id
    
    def store_rag_context(self, problem_id: int, rag_contexts: List[Dict[str, Any]]):
        """Store RAG contexts for a problem."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for ctx in rag_contexts:
            cursor.execute("""
                INSERT INTO rag_contexts (problem_id, context_text, similarity)
                VALUES (?, ?, ?)
            """, (
                problem_id,
                ctx.get("text", ""),
                ctx.get("similarity", 0.0)
            ))
        
        conn.commit()
        conn.close()
    
    def store_verification(
        self,
        solution_id: int,
        is_correct: bool,
        confidence: float,
        issues: Optional[List[str]] = None
    ):
        """Store verification result."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO verifications (solution_id, is_correct, confidence, issues)
            VALUES (?, ?, ?, ?)
        """, (
            solution_id,
            is_correct,
            confidence,
            json.dumps(issues) if issues else None
        ))
        
        conn.commit()
        conn.close()
    
    def store_feedback(
        self,
        solution_id: int,
        is_correct: bool,
        comment: Optional[str] = None,
        correction: Optional[str] = None
    ):
        """Store user feedback."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO user_feedback (solution_id, is_correct, comment, correction)
            VALUES (?, ?, ?, ?)
        """, (solution_id, is_correct, comment, correction))
        
        conn.commit()
        conn.close()
    
    def find_similar_problems(
        self,
        problem_text: str,
        top_k: int = 3,
        threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Find similar past problems.
        
        Returns:
            List of similar problems with their solutions
        """
        threshold = threshold or Config.MEMORY_SIMILARITY_THRESHOLD
        
        # Generate query embedding
        query_embedding = self.embedder.embed_query(problem_text)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all problems
        cursor.execute("SELECT id, problem_text, embedding, problem_type FROM problems")
        problems = cursor.fetchall()
        
        # Calculate similarities (simple cosine similarity)
        import numpy as np
        
        similarities = []
        for problem_id, stored_text, embedding_json, problem_type in problems:
            try:
                stored_embedding = json.loads(embedding_json)
                
                # Cosine similarity
                query_vec = np.array(query_embedding)
                stored_vec = np.array(stored_embedding)
                
                similarity = np.dot(query_vec, stored_vec) / (
                    np.linalg.norm(query_vec) * np.linalg.norm(stored_vec)
                )
                
                if similarity >= threshold:
                    similarities.append((similarity, problem_id, stored_text, problem_type))
            except:
                continue
        
        # Sort by similarity
        similarities.sort(reverse=True, key=lambda x: x[0])
        
        # Get top_k similar problems with their solutions
        results = []
        for similarity, problem_id, stored_text, problem_type in similarities[:top_k]:
            # Get solution
            cursor.execute("""
                SELECT id, answer, solution_steps, method, confidence
                FROM solutions
                WHERE problem_id = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (problem_id,))
            
            sol = cursor.fetchone()
            if sol:
                solution_id, answer, steps_json, method, confidence = sol
                results.append({
                    "similarity": float(similarity),
                    "problem_text": stored_text,
                    "problem_type": problem_type,
                    "answer": answer,
                    "solution_steps": json.loads(steps_json) if steps_json else [],
                    "method": method,
                    "confidence": confidence
                })
        
        conn.close()
        return results

