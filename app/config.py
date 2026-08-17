"""
Central configuration for the Study Quiz Assistant.

All settings are read from environment variables, loaded from a local
.env file (see .env.example). Nothing here talks to the network directly;
this module only decides *which* provider/model to use.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Load variables from a .env file sitting next to this project, if present.
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Which LLM backend to use: "openai" (paid), "groq" (free tier), or "ollama" (local, free).
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").strip().lower()

# --- OpenAI (paid) ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# --- Groq (generous free tier, no local install needed) ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

# --- Ollama (fully local, free, no API key, requires Ollama running) ---
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# --- App behaviour ---
DEFAULT_NUM_QUESTIONS = int(os.getenv("DEFAULT_NUM_QUESTIONS", "5"))
MIN_QUESTIONS = 3
MAX_QUESTIONS = 10

DEFAULT_DOC_PATH = BASE_DIR / "data" / "sample_docs" / "PromptEngineering.pdf"
DEFAULT_DOC_TOPIC = "Prompt Engineering for Agents"

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
