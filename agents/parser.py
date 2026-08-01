"""Parser agent for cleaning and structuring input."""
import json
import re
from typing import Dict, Any, Optional
from .base import BaseAgent, AgentResult, AgentStatus

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from utils.config import Config


class ParserAgent(BaseAgent):
    """Parses and cleans OCR/ASR text, detects ambiguity."""
    
    def __init__(self, llm_model: Optional[str] = None):
        """Initialize parser agent."""
        super().__init__("ParserAgent", llm_model or Config.LLM_MODEL)
        if OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        else:
            raise ImportError("OpenAI package required")
    
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Parse and clean input text.
        
        Args:
            input_data: Dictionary with 'text' key containing raw text
            
        Returns:
            AgentResult with parsed structure
        """
        raw_text = input_data.get("text", "").strip()
        
        if not raw_text:
            return self._create_result(
                status=AgentStatus.ERROR,
                data={},
                error="No text provided",
                confidence=0.0
            )
        
        # Clean text
        cleaned_text = self._clean_text(raw_text)
        
        # Use LLM to structure and detect ambiguity
        try:
            structured = self._structure_with_llm(cleaned_text)
            
            # Check if clarification is needed
            needs_clarification = structured.get("needs_clarification", False)
            
            if needs_clarification:
                return self._create_result(
                    status=AgentStatus.NEEDS_INPUT,
                    data=structured,
                    confidence=structured.get("confidence", 0.5),
                    metadata={"raw_text": raw_text, "cleaned_text": cleaned_text}
                )
            
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data=structured,
                confidence=structured.get("confidence", 0.9),
                metadata={"raw_text": raw_text, "cleaned_text": cleaned_text}
            )
        
        except Exception as e:
            # Fallback to simple parsing
            return self._create_result(
                status=AgentStatus.SUCCESS,
                data={
                    "problem_text": cleaned_text,
                    "needs_clarification": False,
                    "ambiguities": [],
                    "confidence": 0.7
                },
                confidence=0.7,
                metadata={"raw_text": raw_text, "cleaned_text": cleaned_text, "error": str(e)}
            )
    
    def _clean_text(self, text: str) -> str:
        """Clean OCR/ASR text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common OCR errors (common math symbols)
        replacements = {
            '×': '*',
            '÷': '/',
            '≤': '<=',
            '≥': '>=',
            '≠': '!=',
            '²': '^2',
            '³': '^3',
            'π': 'pi',
            '∞': 'infinity',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Remove non-ASCII characters that might be OCR errors (but keep math symbols)
        text = re.sub(r'[^\x00-\x7F\u00A0-\uFFFF]', '', text)
        
        return text.strip()
    
    def _structure_with_llm(self, text: str) -> Dict[str, Any]:
        """Use LLM to structure the problem and detect ambiguity."""
        prompt = f"""Parse the following math problem and extract structured information. 
Output JSON with these fields:
- problem_text: cleaned problem statement
- needs_clarification: boolean indicating if problem is ambiguous or unclear
- ambiguities: list of any ambiguities found
- detected_variables: list of variables mentioned
- detected_operations: list of mathematical operations
- problem_type_hint: one of 'algebra', 'probability', 'calculus', 'linear_algebra', 'unknown'
- confidence: confidence score 0-1

Math problem:
{text}

Respond with ONLY valid JSON, no additional text."""

        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are a math problem parser. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            structured = json.loads(result_text)
            
            return structured
        
        except Exception as e:
            # Fallback structure
            return {
                "problem_text": text,
                "needs_clarification": False,
                "ambiguities": [],
                "detected_variables": [],
                "detected_operations": [],
                "problem_type_hint": "unknown",
                "confidence": 0.7
            }

