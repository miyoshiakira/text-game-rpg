import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "gemma3")
GAME_LANGUAGE = os.getenv("GAME_LANGUAGE", "ja")
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")
