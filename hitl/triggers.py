"""HITL trigger conditions."""
from enum import Enum
from typing import Dict, Any, List, Optional
from utils.config import Config


class HITLTrigger(Enum):
    """Types of HITL triggers."""
    LOW_OCR_CONFIDENCE = "low_ocr_confidence"
    LOW_ASR_CONFIDENCE = "low_asr_confidence"
    PARSER_NEEDS_CLARIFICATION = "parser_needs_clarification"
    LOW_VERIFIER_CONFIDENCE = "low_verifier_confidence"
    USER_REQUEST = "user_request"


def check_hitl_triggers(
    ocr_confidence: Optional[float] = None,
    asr_confidence: Optional[float] = None,
    parser_result: Optional[Dict[str, Any]] = None,
    verifier_result: Optional[Dict[str, Any]] = None,
    user_requested: bool = False
) -> List[HITLTrigger]:
    """
    Check if any HITL triggers are activated.
    
    Args:
        ocr_confidence: OCR confidence score
        asr_confidence: ASR confidence score
        parser_result: Result from parser agent
        verifier_result: Result from verifier agent
        user_requested: Whether user explicitly requested review
        
    Returns:
        List of activated triggers
    """
    triggers = []
    
    # Check OCR confidence
    if ocr_confidence is not None and ocr_confidence < Config.OCR_CONFIDENCE_THRESHOLD:
        triggers.append(HITLTrigger.LOW_OCR_CONFIDENCE)
    
    # Check ASR confidence
    if asr_confidence is not None and asr_confidence < Config.ASR_CONFIDENCE_THRESHOLD:
        triggers.append(HITLTrigger.LOW_ASR_CONFIDENCE)
    
    # Check parser needs clarification
    if parser_result and parser_result.get("needs_clarification", False):
        triggers.append(HITLTrigger.PARSER_NEEDS_CLARIFICATION)
    
    # Check verifier confidence
    if verifier_result:
        verifier_confidence = verifier_result.get("confidence", 0.0)
        if verifier_confidence < Config.VERIFIER_CONFIDENCE_THRESHOLD:
            triggers.append(HITLTrigger.LOW_VERIFIER_CONFIDENCE)
    
    # Check user request
    if user_requested:
        triggers.append(HITLTrigger.USER_REQUEST)
    
    return triggers

