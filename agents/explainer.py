"""Explainer agent for generating student-friendly explanations."""
import json
from typing import Dict, Any, Optional
from .base import BaseAgent, AgentResult, AgentStatus

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from utils.config import Config


class ExplainerAgent(BaseAgent):
    """Generates step-by-step student-friendly explanations."""
    
    def __init__(self, llm_model: Optional[str] = None):
        """Initialize explainer agent."""
        super().__init__("ExplainerAgent", llm_model or Config.LLM_MODEL)
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        else:
            raise ImportError("OpenAI package required")
    
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Generate student-friendly explanation.
        
        Args:
            input_data: Dictionary with 'problem_text', 'solution', etc.
            
        Returns:
            AgentResult with explanation
        """
        problem_text = input_data.get("problem_text", "")
        solution = input_data.get("solution", {})
        solution_steps = solution.get("solution_steps", [])
        answer = solution.get("answer", "")
        
        if not problem_text or not solution_steps:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={},
                error="Missing problem or solution steps",
                confidence=0.0
            )
        
        try:
            explanation = self._explain_with_llm(problem_text, solution_steps, answer)
            
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data=explanation,
                confidence=1.0  # Explanation confidence is high if generated
            )
        
        except Exception as e:
            # Fallback: format steps as explanation
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data={
                    "explanation_text": "\n\n".join([f"Step {i+1}: {step}" for i, step in enumerate(solution_steps)]),
                    "key_concepts": [],
                    "tips": []
                },
                confidence=0.7,
                metadata={"error": str(e)}
            )
    
    def _explain_with_llm(self, problem: str, steps: list, answer: str) -> Dict[str, Any]:
        """Generate explanation using LLM."""
        steps_text = "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)])
        
        prompt = f"""Create a student-friendly explanation for this math solution.

Problem:
{problem}

Solution steps:
{steps_text}

Final answer: {answer}

Provide:
- explanation_text: A clear, step-by-step explanation suitable for JEE students
- key_concepts: List of important concepts used
- tips: List of helpful tips or common pitfalls to avoid
- why_it_works: Brief explanation of why this approach works

Make it educational and easy to understand.

Output JSON format only."""

        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are a patient math tutor explaining solutions to students. Respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            explanation = json.loads(result_text)
            
            return explanation
        
        except Exception as e:
            raise e

