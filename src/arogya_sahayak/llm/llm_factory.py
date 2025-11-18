"""
LLM Factory - Support for multiple LLM providers
Allows switching between OpenAI, Google Gemini, Anthropic Claude, Hugging Face, etc.
"""
from typing import Optional
from langchain_core.language_models import BaseChatModel
from src.arogya_sahayak.config.settings import settings
import os


def create_llm(
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
    provider: Optional[str] = None
) -> BaseChatModel:
    """
    Create an LLM instance based on provider configuration
    
    Args:
        model_name: Override model name (optional)
        temperature: Override temperature (optional)
        provider: Override provider (optional)
    
    Returns:
        BaseChatModel instance
    """
    # Get provider from env or settings
    provider = provider or os.getenv("LLM_PROVIDER", "openai").lower()
    model_name = model_name or settings.llm_model
    temperature = temperature if temperature is not None else settings.temperature
    
    if provider == "google" or provider == "gemini":
        return _create_google_llm(model_name, temperature)
    elif provider == "anthropic" or provider == "claude":
        return _create_anthropic_llm(model_name, temperature)
    elif provider == "huggingface":
        return _create_huggingface_llm(model_name, temperature)
    else:
        # Default to OpenAI
        return _create_openai_llm(model_name, temperature)


def _create_openai_llm(model_name: str, temperature: float) -> BaseChatModel:
    """Create OpenAI LLM"""
    from langchain_openai import ChatOpenAI
    
    if not settings.openai_api_key:
        raise ValueError(
            "OPENAI_API_KEY not set. Please set it in your .env file or use a different provider."
        )
    
    return ChatOpenAI(
        model=model_name,
        temperature=temperature,
        openai_api_key=settings.openai_api_key
    )


def _create_google_llm(model_name: str, temperature: float) -> BaseChatModel:
    """Create Google Gemini LLM"""
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
    except ImportError:
        raise ImportError(
            "langchain-google-genai not installed. Install it with: pip install langchain-google-genai"
        )
    
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not set. Get one from: https://aistudio.google.com/app/apikey"
        )
    
    # Map deprecated model names to supported models
    # Current supported models: gemini-2.5-flash, gemini-2.5-pro
    # Remove "models/" prefix if present (langchain handles this automatically)
    model_name_clean = model_name.replace("models/", "").strip()
    model_name_lower = model_name_clean.lower()
    
    model_mapping = {
        "gemini-pro": "gemini-2.5-flash",  # gemini-pro is deprecated
        "gemini-1.5-flash": "gemini-2.5-flash",  # gemini-1.5-flash is deprecated
        "gemini-1.5-pro": "gemini-2.5-pro",  # gemini-1.5-pro is deprecated
        "gemini": "gemini-2.5-flash",  # Default fallback
    }
    
    # Use mapped model if available
    if model_name_lower in model_mapping:
        actual_model = model_mapping[model_name_lower]
    elif "gemini-1.5" in model_name_lower:
        # Replace 1.5 with 2.5 for any 1.5 model variants
        actual_model = model_name_clean.replace("1.5", "2.5")
    elif "gemini-pro" in model_name_lower and "2.5" not in model_name_lower:
        # Old gemini-pro without version
        actual_model = "gemini-2.5-flash"
    else:
        # Use the provided model name as-is (without models/ prefix)
        actual_model = model_name_clean
    
    return ChatGoogleGenerativeAI(
        model=actual_model,
        temperature=temperature,
        google_api_key=api_key
    )


def _create_anthropic_llm(model_name: str, temperature: float) -> BaseChatModel:
    """Create Anthropic Claude LLM"""
    try:
        from langchain_anthropic import ChatAnthropic
    except ImportError:
        raise ImportError(
            "langchain-anthropic not installed. Install it with: pip install langchain-anthropic"
        )
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY not set. Get one from: https://console.anthropic.com/"
        )
    
    return ChatAnthropic(
        model=model_name,
        temperature=temperature,
        anthropic_api_key=api_key
    )


def _create_huggingface_llm(model_name: str, temperature: float) -> BaseChatModel:
    """Create Hugging Face LLM"""
    try:
        from langchain_huggingface import ChatHuggingFace
        from huggingface_hub import InferenceClient
    except ImportError:
        raise ImportError(
            "langchain-huggingface not installed. Install it with: pip install langchain-huggingface"
        )
    
    api_key = os.getenv("HUGGINGFACE_API_KEY")
    
    # Hugging Face can work without API key for some models
    client = InferenceClient(token=api_key) if api_key else InferenceClient()
    
    return ChatHuggingFace(
        model=model_name,
        temperature=temperature,
        client=client
    )


def create_embeddings(provider: Optional[str] = None, model_name: Optional[str] = None):
    """
    Create embeddings instance based on provider
    
    Args:
        provider: Embedding provider (openai, google, huggingface)
        model_name: Model name
    
    Returns:
        Embeddings instance
    """
    provider = provider or os.getenv("EMBEDDING_PROVIDER", "openai").lower()
    model_name = model_name or settings.embedding_model
    
    if provider == "google" or provider == "gemini":
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings
        except ImportError:
            raise ImportError(
                "langchain-google-genai not installed. Install it with: pip install langchain-google-genai"
            )
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY not set. Get one from: https://aistudio.google.com/app/apikey"
            )
        
        # Google embedding models: text-embedding-004, text-embedding-004-v2, etc.
        # Default to text-embedding-004 if model_name is not specified or is OpenAI model name
        if model_name and "embedding" not in model_name.lower():
            # If user specified a non-embedding model name, use Google's default
            embedding_model = "models/text-embedding-004"
        else:
            embedding_model = model_name or "models/text-embedding-004"
        
        return GoogleGenerativeAIEmbeddings(
            model=embedding_model,
            google_api_key=api_key
        )
    
    elif provider == "huggingface":
        try:
            from langchain_huggingface import HuggingFaceEmbeddings
            return HuggingFaceEmbeddings(model_name=model_name)
        except ImportError:
            raise ImportError("langchain-huggingface not installed")
    
    else:
        # Default to OpenAI
        from langchain_openai import OpenAIEmbeddings
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY not set. For embeddings, you can use: "
                "EMBEDDING_PROVIDER=google or EMBEDDING_PROVIDER=huggingface"
            )
        return OpenAIEmbeddings(
            model=model_name,
            openai_api_key=settings.openai_api_key
        )

