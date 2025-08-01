from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import openai
from config import settings
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents in the workflow"""
    
    def __init__(self, name: str, model: str = None):
        self.name = name
        self.model = model or settings.gpt35_model
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's main task"""
        pass
    
    async def call_llm(self, 
                      messages: list,
                      temperature: float = 0.7,
                      max_tokens: Optional[int] = None) -> str:
        """Call OpenAI API with the given messages"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error calling OpenAI API in {self.name}: {str(e)}")
            raise
    
    def get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        # Default implementation - can be overridden
        return f"You are {self.name}, an AI agent in an agentic workflow system."