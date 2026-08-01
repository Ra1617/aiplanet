"""Base agent class for all agents."""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class AgentStatus(Enum):
    """Agent execution status."""
    SUCCESS = "success"
    ERROR = "error"
    NEEDS_INPUT = "needs_input"


@dataclass
class AgentResult:
    """Result from an agent execution."""
    status: AgentStatus
    data: Dict[str, Any]
    confidence: float = 0.0
    error: Optional[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(self, name: str, llm_model: Optional[str] = None):
        """
        Initialize the agent.
        
        Args:
            name: Agent name
            llm_model: LLM model to use (optional)
        """
        self.name = name
        self.llm_model = llm_model
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process input and return result.
        
        Args:
            input_data: Input data dictionary
            
        Returns:
            AgentResult with status, data, and metadata
        """
        pass
    
    def _create_result(
        self,
        status: AgentStatus,
        data: Dict[str, Any],
        confidence: float = 1.0,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AgentResult:
        """Helper to create AgentResult."""
        return AgentResult(
            status=status,
            data=data,
            confidence=confidence,
            error=error,
            metadata=metadata or {}
        )

