"""
Embeddings Service - Generate and manage vector embeddings

Supports:
- OpenAI Embeddings
- Sentence Transformers (local)
- Custom embedding models
"""

import logging
from typing import List, Optional, Union
from functools import lru_cache
import numpy as np
from django.conf import settings
from decouple import config

logger = logging.getLogger(__name__)


class EmbeddingsService:
    """
    Service for generating and managing embeddings
    
    Usage:
        embeddings = EmbeddingsService()
        vector = embeddings.embed("This is a text to embed")
        vectors = embeddings.embed_many(["Text 1", "Text 2"])
    """
    
    def __init__(self, model: Optional[str] = None):
        self.model = model or config('DEFAULT_EMBEDDING_MODEL', default='text-embedding-3-small')
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize embedding provider"""
        provider = config('DEFAULT_AI_PROVIDER', default='openai')
        
        if provider == 'openai':
            self._init_openai()
        elif provider == 'ollama':
            self._init_ollama()
        else:
            # Default to OpenAI
            self._init_openai()
    
    def _init_openai(self):
        """Initialize OpenAI embeddings"""
        try:
            from openai import OpenAI
            api_key = config('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set in environment")
            self.client = OpenAI(api_key=api_key)
            logger.info(f"OpenAI embeddings initialized with model: {self.model}")
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")
    
    def _init_ollama(self):
        """Initialize Ollama embeddings"""
        try:
            import ollama
            self.client = ollama.Client(host=config('OLLAMA_URL', default='http://localhost:11434'))
            self.model = config('OLLAMA_EMBEDDING_MODEL', default='nomic-embed-text')
            logger.info(f"Ollama embeddings initialized with model: {self.model}")
        except ImportError:
            raise ImportError("Ollama package not installed. Run: pip install ollama")
    
    def embed(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Text to embed
        
        Returns:
            Vector embedding as list of floats
        """
        try:
            provider = config('DEFAULT_AI_PROVIDER', default='openai')
            
            if provider == 'openai':
                response = self.client.embeddings.create(
                    model=self.model,
                    input=text,
                    encoding_format="float"
                )
                return response.data[0].embedding
            elif provider == 'ollama':
                response = self.client.embeddings(
                    model=self.model,
                    prompt=text
                )
                return response['embedding']
            else:
                raise ValueError(f"Unsupported provider: {provider}")
                
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    def embed_many(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of texts to embed
        
        Returns:
            List of vector embeddings
        """
        if not texts:
            return []
        
        try:
            provider = config('DEFAULT_AI_PROVIDER', default='openai')
            
            if provider == 'openai':
                response = self.client.embeddings.create(
                    model=self.model,
                    input=texts,
                    encoding_format="float"
                )
                return [data.embedding for data in response.data]
            elif provider == 'ollama':
                embeddings = []
                for text in texts:
                    response = self.client.embeddings(
                        model=self.model,
                        prompt=text
                    )
                    embeddings.append(response['embedding'])
                return embeddings
            else:
                raise ValueError(f"Unsupported provider: {provider}")
                
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings"""
        # This could be cached or configured
        if 'text-embedding-3-small' in self.model:
            return 1536
        elif 'text-embedding-3-large' in self.model:
            return 3072
        else:
            return 1536  # Default


@lru_cache(maxsize=1)
def get_embeddings_service() -> EmbeddingsService:
    """Get singleton embeddings service instance"""
    return EmbeddingsService()