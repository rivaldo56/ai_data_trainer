"""
Core Module - The Foundation of Our Factory

This module contains the essential building blocks:
- Configuration management (the rule book)
- Logging utilities (the diary)
- Exception handling (the alarm system)
"""

from .config import settings
from .logging import get_logger, LogContext
from .exceptions import TrainingDataBotError, ConfigurationError

__all__ = [
    "settings",
    "get_logger",
    "LogContext",
    "TrainingDataBotError",
    "ConfigurationError",
]
