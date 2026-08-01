"""Solver agent for solving math problems."""
import json
import sympy
from typing import Dict, Any, Optional, List
from .base import BaseAgent, AgentResult, AgentStatus

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from utils.config import Config


class SolverAgent(BaseAgent):
    """Solves math problems using RAG context and Python tools."""
    
    def __init__(self, llm_model: Optional[str] = None):
        """Initialize solver agent."""
        super().__init__("SolverAgent", llm_model or Config.LLM_MODEL)
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        else:
            raise ImportError("OpenAI package required")
    
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Solve the math problem.
        
        Args:
            input_data: Dictionary with 'problem_text', 'rag_context', 'problem_type', etc.
            
        Returns:
            AgentResult with solution
        """
        problem_text = input_data.get("problem_text", "")
        rag_context = input_data.get("rag_context", [])
        problem_type = input_data.get("problem_type", "unknown")
        
        if not problem_text:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={},
                error="No problem text provided",
                confidence=0.0
            )
        
        # Check if we have sufficient context
        if not rag_context or len(rag_context) == 0:
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data={
                    "answer": "Insufficient context: I don't have enough relevant knowledge to solve this problem accurately.",
                    "solution_steps": [],
                    "method": "none",
                    "sufficient_context": False
                },
                confidence=0.0,
                metadata={"rag_context_count": 0}
            )
        
        # Format RAG context
        context_text = "\n\n".join([ctx.get("text", "") for ctx in rag_context[:3]])
        
        try:
            solution = self._solve_with_llm(problem_text, context_text, problem_type)
            
            # Try to verify with symbolic computation if applicable
            try:
                numerical_answer = self._extract_numerical_answer(solution.get("answer", ""))
                solution["numerical_answer"] = numerical_answer
            except:
                pass
            
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data=solution,
                confidence=solution.get("confidence", 0.8),
                metadata={"rag_context_count": len(rag_context)}
            )
        
        except Exception as e:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={
                    "answer": f"Error solving problem: {str(e)}",
                    "solution_steps": [],
                    "method": "error"
                },
                confidence=0.0,
                error=str(e)
            )
    
    def _solve_with_llm(self, problem: str, context: str, problem_type: str) -> Dict[str, Any]:
        """Solve problem using LLM with RAG context."""
        prompt = f"""You are an expert math tutor solving JEE-level problems.

Relevant knowledge context:
{context}

Problem type: {problem_type}

Problem to solve:
{problem}

Provide a solution with:
- answer: The final answer (clearly stated)
- solution_steps: List of step-by-step solution steps
- method: The method/approach used
- formulas_used: List of formulas or identities used
- confidence: Your confidence in this solution (0-1)

Use the provided knowledge context to ensure correctness. If the context is insufficient, clearly state that.

Output JSON format only."""

        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are an expert math tutor. Solve problems step-by-step. Respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            solution = json.loads(result_text)
            
            return solution
        
        except Exception as e:
            raise e
    
    def _extract_numerical_answer(self, answer_text: str) -> Optional[float]:
        """Try to extract numerical answer for verification."""
        import re
        
        # Try to find numbers in the answer
        numbers = re.findall(r'-?\d+\.?\d*', answer_text)
        if numbers:
            try:
                # Return the last number found (likely the final answer)
                return float(numbers[-1])
            except:
                pass
        
        return None

