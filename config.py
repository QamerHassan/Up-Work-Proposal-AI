"""
Configuration module for Upwork Proposal AI.
Handles paths, environment variables, provider settings, and defaults.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
DATABASE_DIR = BASE_DIR / "database"
TRAINING_DIR = BASE_DIR / "training"
MODELS_DIR = BASE_DIR / "models"

# Ensure all essential directories exist
for folder in [DATA_DIR, OUTPUT_DIR, DATABASE_DIR, TRAINING_DIR, MODELS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "upwork_ai.db"

# Load .env if present
ENV_PATH = BASE_DIR / ".env"
if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
else:
    load_dotenv()

# AI Provider Settings
AI_PROVIDER = os.getenv("AI_PROVIDER", "offline")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:latest")

HF_MODEL_NAME = os.getenv("HF_MODEL_NAME", "meta-llama/Llama-3.2-1B-Instruct")

DEFAULT_TEMPERATURE = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1000"))

# Retrieval Settings
RETRIEVAL_TOP_K = int(os.getenv("RETRIEVAL_TOP_K", "3"))
EMBEDDING_METHOD = os.getenv("EMBEDDING_METHOD", "tfidf")

# UI Choices
SUPPORTED_TONES = ["Professional", "Friendly", "Technical", "Concise"]
SUPPORTED_LENGTHS = ["Short", "Medium", "Detailed"]
SUPPORTED_CATEGORIES = [
    "Python",
    "AI / Machine Learning",
    "SQL / Database",
    "Web Development",
    "Data Science / Analytics",
    "API / Backend",
    "Automation & Scraping",
    "General Freelancing",
]

# Hardware Helper
def get_hardware_info() -> dict:
    """Returns information about available compute resources (CPU/CUDA)."""
    info = {
        "cuda_available": False,
        "device_name": "CPU",
        "gpu_memory_gb": 0.0,
        "cpu_count": os.cpu_count() or 1,
    }
    try:
        import torch
        if torch.cuda.is_available():
            info["cuda_available"] = True
            info["device_name"] = torch.cuda.get_device_name(0)
            info["gpu_memory_gb"] = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 2)
    except ImportError:
        pass
    return info
