
"""
LLM integration module for FloatChat.
Provides multi-provider access to OpenAI, Anthropic with MCP and advanced orchestration.
"""

from .groq_client import GroqClient, LLMResponse, OceanographicPromptEngineering

__all__ = [
    'GroqClient',
    'LLMResponse',
    'OceanographicPromptEngineering',
]
