"""
Configuration settings for the PDF Translation Agent.
Load from environment variables and .env file.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application configuration."""

    # API Configuration
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # PDF Processing
    PDF_MAX_PAGES = int(os.getenv("PDF_MAX_PAGES", "50"))
    PDF_DPI = int(os.getenv("PDF_DPI", "300"))
    
    # Translation Model
    TRANSLATION_MODEL = os.getenv("TRANSLATION_MODEL", "claude-sonnet-4-20250514")
    TRANSLATION_TEMPERATURE = float(os.getenv("TRANSLATION_TEMPERATURE", "0.3"))
    CONTEXT_WINDOW_SIZE = int(os.getenv("CONTEXT_WINDOW_SIZE", "200"))
    
    # Output Settings
    OUTPUT_FORMAT = os.getenv("OUTPUT_FORMAT", "pdf")  # pdf or txt
    OUTPUT_QUALITY = os.getenv("OUTPUT_QUALITY", "high")  # high or standard
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Technical Terms Cache
    TERMINOLOGY_GLOSSARY_PATH = "config/glossary.json"


settings = Settings()
