"""
Utility functions for AI services
"""

import re
import json
import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime

# Optional import - fallback to token estimation if not available
try:
    import tiktoken
    HAS_TIKTOKEN = True
except ImportError:
    HAS_TIKTOKEN = False


def sanitize_input(text: str) -> str:
    """
    Sanitize text input for AI processing
    
    Args:
        text: Input text
    
    Returns:
        Sanitized text
    """
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters that might cause issues
    text = re.sub(r'[^\w\s.,!?-]', '', text)
    
    # Trim
    return text.strip()


def count_tokens(text: str, model: str = "gpt-4") -> int:
    """
    Count tokens in text using tiktoken
    
    Args:
        text: Input text
        model: Model name
    
    Returns:
        Number of tokens
    """
    if HAS_TIKTOKEN:
        try:
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        except Exception:
            # Fallback to rough estimation if tiktoken fails
            return len(text.split()) * 1.3
    else:
        # Fallback to rough estimation if tiktoken not installed
        return len(text.split()) * 1.3


def estimate_cost(
    prompt: str,
    model: str = "gpt-4-turbo-preview",
    max_tokens: int = 2000,
    response_tokens: Optional[int] = None
) -> Dict[str, float]:
    """
    Estimate cost for AI request
    
    Args:
        prompt: User prompt
        model: Model name
        max_tokens: Max tokens to generate
        response_tokens: Actual response tokens (if known)
    
    Returns:
        Dict with cost breakdown
    """
    # Pricing per 1000 tokens (approximate)
    pricing = {
        "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-3.5-turbo": {"input": 0.001, "output": 0.002},
        "claude-3-opus-20240229": {"input": 0.015, "output": 0.075},
        "claude-3-sonnet-20240229": {"input": 0.003, "output": 0.015},
        "claude-3-haiku-20240307": {"input": 0.00025, "output": 0.00125},
        "gemini-1.5-pro": {"input": 0.005, "output": 0.015},
        "gemini-1.5-flash": {"input": 0.00025, "output": 0.00075},
        "deepseek-chat": {"input": 0.0002, "output": 0.001},
    }
    
    # Get pricing for model
    if model in pricing:
        price = pricing[model]
    else:
        # Default pricing
        price = {"input": 0.01, "output": 0.03}
    
    # Count tokens
    input_tokens = count_tokens(prompt)
    
    # Estimate output tokens
    if response_tokens:
        output_tokens = response_tokens
    else:
        output_tokens = max_tokens
    
    # Calculate cost
    input_cost = (input_tokens / 1000) * price["input"]
    output_cost = (output_tokens / 1000) * price["output"]
    
    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_cost": input_cost,
        "output_cost": output_cost,
        "total_cost": input_cost + output_cost
    }


def truncate_text(text: str, max_tokens: int = 4000) -> str:
    """
    Truncate text to maximum tokens
    
    Args:
        text: Input text
        max_tokens: Maximum tokens
    
    Returns:
        Truncated text
    """
    try:
        encoding = tiktoken.encoding_for_model("gpt-4")
        tokens = encoding.encode(text)
        
        if len(tokens) <= max_tokens:
            return text
        
        # Truncate tokens
        truncated_tokens = tokens[:max_tokens]
        return encoding.decode(truncated_tokens)
    except Exception:
        # Fallback to character-based truncation
        if len(text) > max_tokens * 4:
            return text[:max_tokens * 4] + "..."
        return text


def generate_id() -> str:
    """Generate a unique ID for documents"""
    import uuid
    return str(uuid.uuid4())


def generate_hash(text: str) -> str:
    """Generate SHA-256 hash of text"""
    return hashlib.sha256(text.encode()).hexdigest()


def safe_json_parse(json_str: str) -> Optional[Dict]:
    """Safely parse JSON string"""
    try:
        return json.loads(json_str)
    except Exception:
        return None


def extract_json_from_text(text: str) -> Optional[Dict]:
    """
    Extract JSON from text (handles Markdown code blocks)
    
    Args:
        text: Text containing JSON
    
    Returns:
        Parsed JSON dict or None
    """
    # Try to find JSON in code block
    json_pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    match = re.search(json_pattern, text)
    
    if match:
        json_str = match.group(1)
    else:
        # Try to find JSON directly
        json_pattern = r'\{[\s\S]*\}'
        match = re.search(json_pattern, text)
        if match:
            json_str = match.group()
        else:
            return None
    
    return safe_json_parse(json_str)


def format_date(dt: datetime) -> str:
    """Format datetime for AI prompts"""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def safe_llm_response(response: str) -> str:
    """
    Sanitize LLM response for display
    
    Args:
        response: Raw response
    
    Returns:
        Sanitized response
    """
    # Remove excessive newlines
    response = re.sub(r'\n{3,}', '\n\n', response)
    
    # Remove leading/trailing whitespace
    response = response.strip()
    
    return response


def is_json_response(text: str) -> bool:
    """Check if text is valid JSON"""
    try:
        json.loads(text)
        return True
    except Exception:
        return False


def merge_metadata(metadata: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge multiple metadata dictionaries
    
    Args:
        metadata: List of metadata dicts
    
    Returns:
        Merged metadata
    """
    merged = {}
    
    for meta in metadata:
        for key, value in meta.items():
            if key not in merged:
                merged[key] = value
            elif isinstance(merged[key], list):
                if value not in merged[key]:
                    merged[key].append(value)
            elif merged[key] != value:
                if not isinstance(merged[key], list):
                    merged[key] = [merged[key], value]
                elif value not in merged[key]:
                    merged[key].append(value)
    
    return merged


def chunk_text_advanced(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
    separators: List[str] = None
) -> List[str]:
    """
    Advanced text chunking with multiple separators
    
    Args:
        text: Input text
        chunk_size: Max chunk size
        overlap: Overlap size
        separators: List of separators in priority order
    
    Returns:
        List of text chunks
    """
    if separators is None:
        separators = ['\n\n', '\n', '.', ' ', '']
    
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = min(start + chunk_size, len(text))
        
        if end < len(text):
            # Try each separator
            for sep in separators:
                if sep == '':
                    # Default to space
                    sep = ' '
                
                pos = text.rfind(sep, start, end)
                if pos > start + chunk_size // 2:
                    end = pos + len(sep)
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
    
    return chunks