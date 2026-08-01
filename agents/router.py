"""Intent router agent for problem classification."""
import json
from typing import Dict, Any, Optional
from .base import BaseAgent, AgentResult, AgentStatus

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from utils.config import Config


class IntentRouterAgent(BaseAgent):
    """Routes problems to appropriate solver strategies."""
    
    def __init__(self, llm_model: Optional[str] = None):
        """Initialize router agent."""
        super().__init__("IntentRouterAgent", llm_model or Config.LLM_MODEL)
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        else:
            raise ImportError("OpenAI package required")
    
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Classify problem and select solver strategy.
        
        Args:
            input_data: Dictionary with 'problem_text' from parser
            
        Returns:
            AgentResult with problem type and strategy
        """
        problem_text = input_data.get("problem_text", "")
        parser_hint = input_data.get("problem_type_hint", "unknown")
        
        if not problem_text:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={},
                error="No problem text provided",
                confidence=0.0
            )
        
        try:
            classification = self._classify_with_llm(problem_text, parser_hint)
            
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data=classification,
                confidence=classification.get("confidence", 0.8),
                metadata={"parser_hint": parser_hint}
            )
        
        except Exception as e:
            # Fallback classification
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data={
                    "problem_type": parser_hint if parser_hint != "unknown" else "algebra",
                    "solver_strategy": "general",
                    "subcategory": "unknown",
                    "confidence": 0.6
                },
                confidence=0.6,
                metadata={"error": str(e)}
            )
    
    def _classify_with_llm(self, problem_text: str, hint: str) -> Dict[str, Any]:
        """Classify problem using LLM."""
        prompt = f"""Classify this math problem and determine the best solving strategy.

Problem: {problem_text}
Parser hint: {hint}

Output JSON with:
- problem_type: one of 'algebra', 'probability', 'calculus', 'linear_algebra', 'mixed'
- solver_strategy: 'formula_based', 'computation_based', 'proof_based', 'general'
- subcategory: specific subcategory (e.g., 'quadratic_equations', 'limits', 'matrix_operations')
- required_concepts: list of key concepts needed
- confidence: confidence score 0-1

Respond with ONLY valid JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are a math problem classifier. Respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            classification = json.loads(result_text)
            
            return classification
        
        except Exception as e:
            raise e

