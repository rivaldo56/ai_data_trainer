"""
Configuration Module - The Factory Rule Book

This module manages all the settings and rules for how the factory operates.
Think of it as the instruction manual for the entire robot factory!
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class Settings:
    """
    Main configuration settings for the Training Data Bot.
    
    This is like the rule book that tells all the workers how to do their jobs.
    """
    
    # API Keys and Credentials
    gemini_api_key: Optional[str] = field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))
    openai_api_key: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))  # Legacy support
    decodo_api_key: Optional[str] = field(default_factory=lambda: os.getenv("DECODO_API_KEY"))
    
    # Processing Settings
    chunk_size: int = 1000  # How big each text chunk should be
    chunk_overlap: int = 200  # How much chunks overlap
    max_workers: int = 5  # How many workers can work at the same time
    
    # Quality Settings
    min_quality_score: float = 0.7  # Minimum quality score (0-1)
    enable_quality_filter: bool = True  # Whether to filter low-quality examples
    
    # Storage Settings
    output_dir: Path = Path("./output")  # Where to save results
    cache_dir: Path = Path("./.cache")  # Where to store temporary files
    database_url: Optional[str] = field(default_factory=lambda: os.getenv("DATABASE_URL"))
    
    # Logging Settings
    log_level: str = "INFO"  # How detailed the logs should be
    log_file: Optional[Path] = None  # Where to save logs (None = console only)
    
    # AI Model Settings
    default_model: str = "gemini-2.0-flash-exp"  # Which AI model to use (Gemini 2.5 Flash)
    temperature: float = 0.7  # How creative the AI should be (0-1)
    max_tokens: int = 2048  # Maximum length of AI responses
    calls_per_minute: int = 60  # Rate limit for API calls
    
    # Task Settings
    default_task_types: list = field(default_factory=lambda: ["qa", "classification", "summarization"])
    
    def __post_init__(self):
        """Create necessary directories after initialization."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary."""
        return {
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "max_workers": self.max_workers,
            "min_quality_score": self.min_quality_score,
            "enable_quality_filter": self.enable_quality_filter,
            "output_dir": str(self.output_dir),
            "cache_dir": str(self.cache_dir),
            "log_level": self.log_level,
            "default_model": self.default_model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
    
    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> "Settings":
        """Create settings from dictionary."""
        return cls(**config)


# Global settings instance - The main rule book everyone uses
settings = Settings()


def update_settings(**kwargs):
    """
    Update global settings.
    
    Example:
        >>> update_settings(chunk_size=500, max_workers=10)
    """
    global settings
    for key, value in kwargs.items():
        if hasattr(settings, key):
            setattr(settings, key, value)
        else:
            raise ValueError(f"Unknown setting: {key}")


def get_settings() -> Settings:
    """Get the current settings."""
    return settings
