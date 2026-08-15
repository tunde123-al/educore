"""
LLM Service - Unified Interface for Multiple Providers

Supports:
- OpenAI (GPT-4, GPT-3.5)
- Anthropic Claude
- Google Gemini
- DeepSeek
- Ollama (Local LLM)

Configuration via .env:
    DEFAULT_AI_PROVIDER=openai|anthropic|google|deepseek|ollama
    OPENAI_API_KEY=sk-...
    ANTHROPIC_API_KEY=sk-ant-...
    GOOGLE_API_KEY=...
    DEEPSEEK_API_KEY=...
    OLLAMA_URL=http://localhost:11434
"""

import os
import logging
from typing import Optional, Dict, Any, List
from functools import lru_cache  # Add this import
from functools import lru_cache
from dataclasses import dataclass
from django.conf import settings
from decouple import config

logger = logging.getLogger(__name__)


@dataclass
class AIResponse:
    """Structured response from AI provider"""
    text: str
    model: str
    provider: str
    tokens_used: Optional[int] = None
    cost: Optional[float] = None
    raw_response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class LLMService:
    """
    Unified LLM Service with provider abstraction
    
    Usage:
        llm = LLMService()
        response = llm.generate(
            prompt="What is 2+2?",
            temperature=0.7,
            max_tokens=100
        )
        print(response.text)
    """
    
    def __init__(self, provider: Optional[str] = None):
        self.provider = provider or config('DEFAULT_AI_PROVIDER', default='openai')
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the appropriate LLM provider"""
        if self.provider == 'openai':
            self._init_openai()
        elif self.provider == 'anthropic':
            self._init_anthropic()
        elif self.provider == 'google':
            self._init_google()
        elif self.provider == 'deepseek':
            self._init_deepseek()
        elif self.provider == 'ollama':
            self._init_ollama()
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def _init_openai(self):
        """Initialize OpenAI provider"""
        try:
            from openai import OpenAI
            api_key = config('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set in environment")
            self.client = OpenAI(api_key=api_key)
            self.model = config('DEFAULT_AI_MODEL', default='gpt-4-turbo-preview')
            logger.info(f"OpenAI initialized with model: {self.model}")
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")
    
    def _init_anthropic(self):
        """Initialize Anthropic Claude provider"""
        try:
            import anthropic
            api_key = config('ANTHROPIC_API_KEY')
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not set in environment")
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = config('DEFAULT_AI_MODEL', default='claude-3-opus-20240229')
            logger.info(f"Anthropic initialized with model: {self.model}")
        except ImportError:
            raise ImportError("Anthropic package not installed. Run: pip install anthropic")
    
    def _init_google(self):
        """Initialize Google Gemini provider"""
        try:
            import google.generativeai as genai
            api_key = config('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not set in environment")
            genai.configure(api_key=api_key)
            self.client = genai
            self.model = config('DEFAULT_AI_MODEL', default='gemini-1.5-pro')
            logger.info(f"Google Gemini initialized with model: {self.model}")
        except ImportError:
            raise ImportError("Google Generative AI package not installed. Run: pip install google-generativeai")
    
    def _init_deepseek(self):
        """Initialize DeepSeek provider"""
        try:
            from openai import OpenAI
            api_key = config('DEEPSEEK_API_KEY')
            if not api_key:
                raise ValueError("DEEPSEEK_API_KEY not set in environment")
            self.client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com/v1"
            )
            self.model = config('DEFAULT_AI_MODEL', default='deepseek-chat')
            logger.info(f"DeepSeek initialized with model: {self.model}")
        except ImportError:
            raise ImportError("OpenAI package required for DeepSeek. Run: pip install openai")
    
    def _init_ollama(self):
        """Initialize Ollama (local LLM) provider"""
        try:
            import ollama
            self.ollama_url = config('OLLAMA_URL', default='http://localhost:11434')
            self.client = ollama.Client(host=self.ollama_url)
            self.model = config('DEFAULT_AI_MODEL', default='llama2')
            logger.info(f"Ollama initialized with model: {self.model}")
        except ImportError:
            raise ImportError("Ollama package not installed. Run: pip install ollama")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> AIResponse:
        """
        Generate a response from the AI provider
        
        Args:
            prompt: User prompt
            system_prompt: System instruction (optional)
            temperature: Creativity (0-1)
            max_tokens: Maximum response length
            **kwargs: Provider-specific arguments
        
        Returns:
            AIResponse: Structured response object
        """
        try:
            if self.provider == 'openai':
                return self._generate_openai(prompt, system_prompt, temperature, max_tokens, **kwargs)
            elif self.provider == 'anthropic':
                return self._generate_anthropic(prompt, system_prompt, temperature, max_tokens, **kwargs)
            elif self.provider == 'google':
                return self._generate_google(prompt, system_prompt, temperature, max_tokens, **kwargs)
            elif self.provider == 'deepseek':
                return self._generate_deepseek(prompt, system_prompt, temperature, max_tokens, **kwargs)
            elif self.provider == 'ollama':
                return self._generate_ollama(prompt, system_prompt, temperature, max_tokens, **kwargs)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return AIResponse(
                text="",
                model=self.model,
                provider=self.provider,
                error=str(e)
            )
    
    def _generate_openai(self, prompt, system_prompt, temperature, max_tokens, **kwargs):
        """Generate using OpenAI"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        
        return AIResponse(
            text=response.choices[0].message.content,
            model=self.model,
            provider=self.provider,
            tokens_used=response.usage.total_tokens,
            cost=self._estimate_openai_cost(response),
            raw_response=response
        )
    
    def _generate_anthropic(self, prompt, system_prompt, temperature, max_tokens, **kwargs):
        """Generate using Anthropic Claude"""
        try:
            response = self.client.messages.create(
                model=self.model,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            
            return AIResponse(
                text=response.content[0].text,
                model=self.model,
                provider=self.provider,
                tokens_used=response.usage.input_tokens + response.usage.output_tokens,
                raw_response=response
            )
        except Exception as e:
            logger.error(f"Anthropic error: {e}")
            raise
    
    def _generate_google(self, prompt, system_prompt, temperature, max_tokens, **kwargs):
        """Generate using Google Gemini"""
        try:
            model = self.client.GenerativeModel(
                self.model,
                system_instruction=system_prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                    **kwargs
                }
            )
            response = model.generate_content(prompt)
            
            return AIResponse(
                text=response.text,
                model=self.model,
                provider=self.provider,
                raw_response=response
            )
        except Exception as e:
            logger.error(f"Google Gemini error: {e}")
            raise
    
    def _generate_deepseek(self, prompt, system_prompt, temperature, max_tokens, **kwargs):
        """Generate using DeepSeek"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        
        return AIResponse(
            text=response.choices[0].message.content,
            model=self.model,
            provider=self.provider,
            tokens_used=response.usage.total_tokens,
            raw_response=response
        )
    
    def _generate_ollama(self, prompt, system_prompt, temperature, max_tokens, **kwargs):
        """Generate using Ollama"""
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt} if system_prompt else {},
                    {"role": "user", "content": prompt}
                ],
                options={
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    **kwargs
                }
            )
            
            return AIResponse(
                text=response['message']['content'],
                model=self.model,
                provider=self.provider,
                raw_response=response
            )
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            raise
    
    def _estimate_openai_cost(self, response) -> float:
        """Estimate cost for OpenAI response"""
        # Simplified cost calculation
        # Actual pricing depends on model
        input_cost_per_1k = 0.01  # Approximate
        output_cost_per_1k = 0.03  # Approximate
        
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        
        cost = (input_tokens / 1000 * input_cost_per_1k) + \
               (output_tokens / 1000 * output_cost_per_1k)
        return cost
    
    def generate_stream(self, prompt: str, **kwargs):
        """
        Generate a streaming response from the AI provider
        
        Args:
            prompt: User prompt
            **kwargs: Additional arguments
        
        Yields:
            Chunks of the response
        """
        try:
            if self.provider == 'openai':
                return self._stream_openai(prompt, **kwargs)
            elif self.provider == 'anthropic':
                return self._stream_anthropic(prompt, **kwargs)
            elif self.provider == 'ollama':
                return self._stream_ollama(prompt, **kwargs)
            else:
                # Fallback to non-streaming
                response = self.generate(prompt, **kwargs)
                yield response.text
        except Exception as e:
            logger.error(f"Error generating stream: {str(e)}")
            yield f"Error: {str(e)}"
    
    def _stream_openai(self, prompt, **kwargs):
        """Stream from OpenAI"""
        messages = [{"role": "user", "content": prompt}]
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
            **kwargs
        )
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def _stream_anthropic(self, prompt, **kwargs):
        """Stream from Anthropic"""
        with self.client.messages.stream(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=kwargs.get('max_tokens', 2000),
            temperature=kwargs.get('temperature', 0.7)
        ) as stream:
            for text in stream.text_stream:
                yield text
    
    def _stream_ollama(self, prompt, **kwargs):
        """Stream from Ollama"""
        response = self.client.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
            options={
                "temperature": kwargs.get('temperature', 0.7),
                "num_predict": kwargs.get('max_tokens', 2000)
            }
        )
        for chunk in response:
            if 'message' in chunk and 'content' in chunk['message']:
                yield chunk['message']['content']


@lru_cache(maxsize=1)
def get_llm_provider() -> str:
    """Get the default AI provider from environment"""
    return config('DEFAULT_AI_PROVIDER', default='openai')


def get_llm_service(provider: Optional[str] = None) -> LLMService:
    """
    Factory function to get LLM service instance
    
    Args:
        provider: Optional provider override
        
    Returns:
        LLMService instance
    """
    return LLMService(provider=provider)