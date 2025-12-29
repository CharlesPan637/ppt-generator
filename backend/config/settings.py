"""
Configuration settings for PPT Generator.
Following 12-factor app methodology.

Learning Note:
- Environment variables keep sensitive data out of code
- Makes app configurable without code changes
- Security best practice for API keys
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# ============================================================================
# API Configuration
# ============================================================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY not found in environment variables. "
        "Please create a .env file with your OpenAI API key."
    )
elif "placeholder" in OPENAI_API_KEY.lower():
    import warnings
    warnings.warn(
        "Using placeholder OpenAI API key. "
        "Replace with your actual key to use AI features.",
        UserWarning
    )

# ============================================================================
# Model Configuration
# ============================================================================

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
OPENAI_MODEL_FAST = os.getenv("OPENAI_MODEL_FAST", "gpt-3.5-turbo")

# ============================================================================
# Upload Configuration
# ============================================================================

MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
SUPPORTED_FILE_TYPES = [".docx", ".pptx"]

# ============================================================================
# PPT Generation Configuration
# ============================================================================

DEFAULT_TEMPLATE = os.getenv("DEFAULT_TEMPLATE", "clean_modern")
DEFAULT_COLOR_SCHEME = os.getenv("DEFAULT_COLOR_SCHEME", "blue_professional")
MAX_SLIDES_PER_PRESENTATION = int(os.getenv("MAX_SLIDES_PER_PRESENTATION", "50"))

# ============================================================================
# Storage Configuration
# ============================================================================

UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
OUTPUT_DIR = PROJECT_ROOT / "data" / "outputs"
TEMP_DIR = PROJECT_ROOT / "data" / "temp"
TEMPLATE_DIR = PROJECT_ROOT / "data" / "templates"

# ============================================================================
# AI Prompt Configuration
# ============================================================================

# Maximum tokens for various operations
MAX_ANALYSIS_TOKENS = int(os.getenv("MAX_ANALYSIS_TOKENS", "2000"))
MAX_PLAN_TOKENS = int(os.getenv("MAX_PLAN_TOKENS", "3000"))
MAX_CONTENT_TOKENS = int(os.getenv("MAX_CONTENT_TOKENS", "1500"))

# Temperature settings
TEMPERATURE_ANALYSIS = float(os.getenv("TEMPERATURE_ANALYSIS", "0.3"))   # Low for consistent analysis
TEMPERATURE_PLANNING = float(os.getenv("TEMPERATURE_PLANNING", "0.5"))   # Medium for creative planning
TEMPERATURE_CONTENT = float(os.getenv("TEMPERATURE_CONTENT", "0.7"))     # Higher for engaging content

# ============================================================================
# Server Configuration
# ============================================================================

BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

# CORS configuration
ALLOWED_ORIGINS = [
    FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://164.92.70.241:5174",
    "http://164.92.70.241:5173",
    "*",  # Allow all origins for development
]


def ensure_directories():
    """Create necessary directories if they don't exist."""
    for directory in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR, TEMPLATE_DIR]:
        Path(directory).mkdir(parents=True, exist_ok=True)


# Create directories on import
ensure_directories()
