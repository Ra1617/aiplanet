"""Verifier agent for checking solution correctness."""
import json
from typing import Dict, Any, Optional
from .base import BaseAgent, AgentResult, AgentStatus

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from utils.config import Config


class VerifierAgent(BaseAgent):
    """Verifies solution correctness and checks domain constraints."""
    
    def __init__(self, llm_model: Optional[str] = None):
        """Initialize verifier agent."""
        super().__init__("VerifierAgent", llm_model or Config.LLM_MODEL)
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        else:
            raise ImportError("OpenAI package required")
    
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Verify solution correctness.
        
        Args:
            input_data: Dictionary with 'problem_text', 'solution', etc.
            
        Returns:
            AgentResult with verification result
        """
        problem_text = input_data.get("problem_text", "")
        solution = input_data.get("solution", {})
        answer = solution.get("answer", "")
        solution_steps = solution.get("solution_steps", [])
        
        if not problem_text or not answer:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={},
                error="Missing problem or solution",
                confidence=0.0
            )
        
        try:
            verification = self._verify_with_llm(problem_text, answer, solution_steps)
            
            confidence = verification.get("confidence", 0.5)
            
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data=verification,
                confidence=confidence,
                metadata={"threshold": Config.VERIFIER_CONFIDENCE_THRESHOLD}
            )
        
        except Exception as e:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={
                    "is_correct": False,
                    "confidence": 0.0,
                    "issues": [f"Verification error: {str(e)}"],
                    "domain_constraints_met": False
                },
                confidence=0.0,
                error=str(e)
            )
    
    def _verify_with_llm(self, problem: str, answer: str, steps: list) -> Dict[str, Any]:
        """Verify solution using LLM."""
        steps_text = "\n".join([f"Step {i+1}: {step}" for i, step in enumerate(steps)])
        
        prompt = f"""Verify if this math solution is correct.

Problem:
{problem}

Solution steps:
{steps_text}

Final answer: {answer}

Check:
1. Mathematical correctness of each step
2. Domain constraints (e.g., division by zero, negative square roots, undefined operations)
3. Final answer accuracy
4. Any logical errors

Output JSON with:
- is_correct: boolean
- confidence: confidence in verification (0-1)
- issues: list of any issues found (empty if correct)
- domain_constraints_met: boolean
- verification_notes: brief explanation

Respond with ONLY valid JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are a math solution verifier. Be thorough and precise. Respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            verification = json.loads(result_text)
            
            return verification
        
        except Exception as e:
            raise e

