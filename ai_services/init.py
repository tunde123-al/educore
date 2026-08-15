"""
AI Services Layer for EduCore

This module provides a unified interface for AI capabilities:
- LLM integration (OpenAI, Claude, Gemini, DeepSeek, Ollama)
- Prompt management
- Embeddings and vector search
- Document processing
- Utility functions

Usage:
    from ai_services import LLMService, PromptManager, EmbeddingsService
    
    llm = LLMService()
    response = llm.generate("Hello, how are you?")
"""

from .llm import LLMService, get_llm_provider
from .prompt_manager import PromptManager
from .embeddings import EmbeddingsService
from .vector_search import VectorSearchService
from .document_loader import DocumentLoader
from .utils import (
    sanitize_input,
    count_tokens,
    estimate_cost,
    truncate_text,
)

__all__ = [
    'LLMService',
    'get_llm_provider',
    'PromptManager',
    'EmbeddingsService',
    'VectorSearchService',
    'DocumentLoader',
    'sanitize_input',
    'count_tokens',
    'estimate_cost',
    'truncate_text',
]