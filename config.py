import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"
KB_DIR = BASE_DIR / "knowledge_base"

# Ensure dirs exist
DATA_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)
KB_DIR.mkdir(exist_ok=True)

# Database
DB_PATH = DATA_DIR / "relay.db"

# LLM Configuration
LLM_MODEL = "gemma3:4b" # or "mistral", "llama3", etc.
EMBEDDING_MODEL = "all-minilm"

# Git (Optional auto-sync)
AUTO_SYNC_GIT = True
