"""Configuration management for Gmail Draft Response Agent."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Gmail API Configuration
GMAIL_SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',  # Read emails
    'https://www.googleapis.com/auth/gmail.modify',     # Apply labels
    'https://www.googleapis.com/auth/gmail.compose'     # Create drafts
]

GMAIL_USER_EMAIL = os.getenv('GMAIL_USER_EMAIL', '')
GMAIL_CREDENTIALS_FILE = PROJECT_ROOT / 'credentials.json'
GMAIL_TOKEN_FILE = PROJECT_ROOT / 'token.json'

# Gmail Query Configuration
# Only process emails in Primary inbox (excludes Social, Promotions, Updates, Forums)
GMAIL_QUERY = 'in:inbox is:unread category:primary'

# Gemini API Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = 'gemini-2.0-flash'
GEMINI_TEMPERATURE = 0.7
GEMINI_MAX_TOKENS = 1024

# State Management
STATE_FILE = PROJECT_ROOT / 'processed_emails.json'

# Processing Configuration
PROCESS_BATCH_SIZE = int(os.getenv('PROCESS_BATCH_SIZE', '10'))
MAX_EMAILS_PER_RUN = int(os.getenv('MAX_EMAILS_PER_RUN', '50'))

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_DIR = PROJECT_ROOT / 'logs'
LOG_FILE = LOG_DIR / 'gmail_agent.log'

# Ensure log directory exists
LOG_DIR.mkdir(exist_ok=True)


def validate_config():
    """Validate that all required configuration is present."""
    errors = []

    if not GEMINI_API_KEY:
        errors.append("GEMINI_API_KEY not found in environment variables")

    if not GMAIL_USER_EMAIL:
        errors.append("GMAIL_USER_EMAIL not found in environment variables")

    if not GMAIL_CREDENTIALS_FILE.exists():
        errors.append(f"Gmail credentials file not found: {GMAIL_CREDENTIALS_FILE}")

    if errors:
        error_msg = "Configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
        raise ValueError(error_msg)

    return True


def get_config_summary():
    """Return a summary of current configuration (without sensitive data)."""
    return {
        'gmail_user': GMAIL_USER_EMAIL,
        'gemini_model': GEMINI_MODEL,
        'batch_size': PROCESS_BATCH_SIZE,
        'max_emails': MAX_EMAILS_PER_RUN,
        'log_level': LOG_LEVEL,
        'credentials_exists': GMAIL_CREDENTIALS_FILE.exists(),
        'token_exists': GMAIL_TOKEN_FILE.exists(),
    }
