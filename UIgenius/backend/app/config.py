import os
from dotenv import load_dotenv

# Load .env file from the backend directory
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

class BaseConfig:
    JSON_SORT_KEYS = False
    PROPAGATE_EXCEPTIONS = True

class DevelopmentConfig(BaseConfig):
    DEBUG = True
    # Example: you can set a default provider name
    DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "gemini")
    # You can pass in API keys via headers or env vars
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or None
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or None
