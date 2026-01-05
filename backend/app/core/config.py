"""
Konfigurationshantering
Läser miljövariabler och applikationsinställningar
"""

from pydantic_settings import BaseSettings
from typing import List
from pathlib import Path


class Settings(BaseSettings):
    """Applikationsinställningar"""

    # Applikation
    APP_NAME: str = "Remissanalys"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # API
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Databas
    DATABASE_URL: str
    DATABASE_ECHO: bool = False

    # Anthropic API
    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL: str = "claude-sonnet-4-5-20250929"
    ANTHROPIC_MAX_TOKENS: int = 4096
    ANTHROPIC_TEMPERATURE: float = 0.3

    # PDF Processing
    PDF_MAX_SIZE_MB: int = 50
    PDF_PROCESSING_TIMEOUT: int = 120  # seconds
    TESSERACT_PATH: str = "/usr/bin/tesseract"
    OCR_LANGUAGE: str = "swe"

    # Filsökvägar
    DATA_DIR: Path = Path("./data")
    RAW_PDFS_DIR: Path = Path("./data/raw_pdfs")
    PROCESSED_DIR: Path = Path("./data/processed")
    GOLD_STANDARD_DIR: Path = Path("./data/gold_standard")

    # Analysversion
    DEFAULT_ANALYSIS_VERSION: str = "1.0"
    DEFAULT_PROMPT_VERSION: str = "1.0"

    # LLM Inställningar
    LLM_REQUEST_TIMEOUT: int = 120
    LLM_MAX_RETRIES: int = 3
    LLM_BATCH_SIZE: int = 5

    # Kvalitetssäkring
    VALIDATION_THRESHOLD: float = 0.85
    MIN_CONFIDENCE_LEVEL: str = "Medel"

    # Verksamhetsområdesanalys
    ENABLE_VERKSAMHETSOMRADE_ANALYSIS: bool = True
    KEYWORD_MATCH_THRESHOLD: int = 10  # Minsta poäng för att vara relevant
    AUTO_IDENTIFY_VERKSAMHETSOMRADEN: bool = True
    STRATEGISKA_PRIORITERINGAR: List[str] = [
        "Grön omställning",
        "Civilt försvar",
        "Demokrati"
    ]

    # Perspektivanalys
    ENABLE_ENHANCED_RELEVANCE: bool = True  # Förbättrad relevansgrad med verksamhetsområdeskontext
    SUGGEST_MISSING_PERSPECTIVES: bool = True  # Föreslå saknade perspektiv

    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Skapa datakatalog om de inte finns
        self.DATA_DIR.mkdir(exist_ok=True)
        self.RAW_PDFS_DIR.mkdir(exist_ok=True, parents=True)
        self.PROCESSED_DIR.mkdir(exist_ok=True, parents=True)
        self.GOLD_STANDARD_DIR.mkdir(exist_ok=True, parents=True)


# Singleton settings instans
settings = Settings()
