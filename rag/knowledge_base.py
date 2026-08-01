"""Knowledge base management for RAG."""
import os
import json
from pathlib import Path
from typing import List, Dict, Optional
from utils.config import Config


class KnowledgeBase:
    """Manages math knowledge base content."""
    
    def __init__(self, kb_dir: Optional[str] = None):
        """
        Initialize knowledge base.
        
        Args:
            kb_dir: Directory containing knowledge base files
        """
        self.kb_dir = Path(kb_dir or Config.KNOWLEDGE_BASE_DIR)
        self.kb_dir.mkdir(exist_ok=True)
    
    def load_chunks(self) -> List[Dict[str, str]]:
        """
        Load all knowledge base chunks.
        
        Returns:
            List of chunks with 'text', 'category', and 'metadata' fields
        """
        chunks = []
        
        # Load from JSON files if they exist
        json_files = list(self.kb_dir.glob("*.json"))
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        chunks.extend(data)
                    elif isinstance(data, dict) and 'chunks' in data:
                        chunks.extend(data['chunks'])
            except Exception as e:
                print(f"Warning: Could not load {json_file}: {e}")
        
        # If no JSON files, create default knowledge base
        if not chunks:
            chunks = self._create_default_kb()
            self._save_default_kb(chunks)
        
        return chunks
    
    def _create_default_kb(self) -> List[Dict[str, str]]:
        """Create default math knowledge base."""
        chunks = [
            # Algebra
            {
                "text": "Quadratic formula: For ax² + bx + c = 0, the solutions are x = (-b ± √(b² - 4ac)) / 2a. The discriminant is b² - 4ac. If discriminant > 0, two real roots; if = 0, one real root; if < 0, two complex roots.",
                "category": "algebra",
                "metadata": {"topic": "quadratic_equations", "type": "formula"}
            },
            {
                "text": "Arithmetic progression (AP): nth term = a + (n-1)d, where a is first term, d is common difference. Sum of first n terms: S_n = n/2 * (2a + (n-1)d) = n/2 * (first_term + last_term).",
                "category": "algebra",
                "metadata": {"topic": "sequences", "type": "formula"}
            },
            {
                "text": "Geometric progression (GP): nth term = ar^(n-1), where a is first term, r is common ratio. Sum of first n terms: S_n = a(1-r^n)/(1-r) for r ≠ 1. Sum to infinity: S_∞ = a/(1-r) for |r| < 1.",
                "category": "algebra",
                "metadata": {"topic": "sequences", "type": "formula"}
            },
            {
                "text": "Binomial theorem: (a+b)^n = Σ(k=0 to n) C(n,k) * a^(n-k) * b^k, where C(n,k) = n!/(k!(n-k)!) is the binomial coefficient.",
                "category": "algebra",
                "metadata": {"topic": "binomial", "type": "formula"}
            },
            
            # Probability
            {
                "text": "Basic probability: P(A) = (number of favorable outcomes) / (total number of outcomes). P(A') = 1 - P(A). P(A ∪ B) = P(A) + P(B) - P(A ∩ B). P(A ∩ B) = P(A) * P(B) if A and B are independent.",
                "category": "probability",
                "metadata": {"topic": "basic_probability", "type": "formula"}
            },
            {
                "text": "Conditional probability: P(A|B) = P(A ∩ B) / P(B). Bayes' theorem: P(A|B) = P(B|A) * P(A) / P(B).",
                "category": "probability",
                "metadata": {"topic": "conditional_probability", "type": "formula"}
            },
            {
                "text": "Binomial distribution: For n trials with success probability p, P(X=k) = C(n,k) * p^k * (1-p)^(n-k). Mean = np, Variance = np(1-p).",
                "category": "probability",
                "metadata": {"topic": "distributions", "type": "formula"}
            },
            
            # Calculus
            {
                "text": "Limit properties: lim(x→a)[f(x) ± g(x)] = lim(x→a)f(x) ± lim(x→a)g(x). lim(x→a)[f(x) * g(x)] = lim(x→a)f(x) * lim(x→a)g(x). L'Hôpital's rule: If lim f(x)/g(x) is 0/0 or ∞/∞, then lim f(x)/g(x) = lim f'(x)/g'(x).",
                "category": "calculus",
                "metadata": {"topic": "limits", "type": "formula"}
            },
            {
                "text": "Derivative rules: d/dx(x^n) = nx^(n-1). d/dx(e^x) = e^x. d/dx(ln x) = 1/x. d/dx(sin x) = cos x. d/dx(cos x) = -sin x. Product rule: (fg)' = f'g + fg'. Quotient rule: (f/g)' = (f'g - fg')/g². Chain rule: (f(g(x)))' = f'(g(x)) * g'(x).",
                "category": "calculus",
                "metadata": {"topic": "derivatives", "type": "formula"}
            },
            {
                "text": "Optimization: To find maximum/minimum of f(x): 1) Find critical points where f'(x) = 0 or f'(x) is undefined. 2) Use second derivative test: if f''(x) > 0, local minimum; if f''(x) < 0, local maximum. 3) Check endpoints if domain is bounded.",
                "category": "calculus",
                "metadata": {"topic": "optimization", "type": "method"}
            },
            
            # Linear Algebra
            {
                "text": "Matrix operations: Matrix multiplication AB is valid if columns of A = rows of B. (AB)^T = B^T A^T. Determinant of 2x2: |a b; c d| = ad - bc. For 3x3, use expansion by minors or Sarrus rule.",
                "category": "linear_algebra",
                "metadata": {"topic": "matrices", "type": "formula"}
            },
            {
                "text": "System of linear equations: ax + by = c, dx + ey = f. Solution using determinants: x = (ce - bf)/(ae - bd), y = (af - cd)/(ae - bd), provided ae - bd ≠ 0. If determinant = 0, system may be inconsistent or have infinite solutions.",
                "category": "linear_algebra",
                "metadata": {"topic": "systems", "type": "method"}
            },
        ]
        return chunks
    
    def _save_default_kb(self, chunks: List[Dict[str, str]]):
        """Save default knowledge base to file."""
        kb_file = self.kb_dir / "default_kb.json"
        with open(kb_file, 'w', encoding='utf-8') as f:
            json.dump({"chunks": chunks}, f, indent=2, ensure_ascii=False)

