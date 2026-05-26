import os
from pathlib import Path

_env_path = Path(__file__).parent / ".env"
if _env_path.exists():
    for _line in _env_path.read_text().splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _, _v = _line.partition("=")
            os.environ[_k.strip()] = _v.strip()

class Config:
    # API Keys for Multiple LLM Providers
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
    
    PORT = int(os.getenv("PORT", 5000))
    HOST = os.getenv("HOST", "0.0.0.0")
    
    # OpenAI Model Configuration
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

    # Groq Model Configuration
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    
    # Hugging Face Model Configuration
    HUGGINGFACE_MODEL = os.getenv("HUGGINGFACE_MODEL", "mistralai/Mixtral-8x7B-Instruct-v0.1")
    
    # Fallback Configuration
    ENABLE_FALLBACK = os.getenv("ENABLE_FALLBACK", "true").lower() == "true"
    PRIMARY_PROVIDER = os.getenv("PRIMARY_PROVIDER", "openai")  # openai, groq, huggingface
    
    # DOM Service Configuration
    PAGE_TIMEOUT = int(os.getenv("PAGE_TIMEOUT", 30000))  # 30 seconds
    MAX_HTML_LENGTH = int(os.getenv("MAX_HTML_LENGTH", 15000))  # Character limit for LLM
