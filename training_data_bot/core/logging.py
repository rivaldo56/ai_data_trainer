"""
Logging Module - The Factory Diary

This module handles all the logging - writing down everything that happens
in our robot factory so we can track what's going on!
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
from contextlib import contextmanager


class ColoredFormatter(logging.Formatter):
    """
    Colored log formatter for pretty console output.
    Makes logs easier to read with colors!
    """
    
    # Color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    def format(self, record):
        """Format log record with colors."""
        log_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        
        # Add color to level name
        record.levelname = f"{log_color}{record.levelname}{reset}"
        
        return super().format(record)


def setup_logger(
    name: str,
    level: str = "INFO",
    log_file: Optional[Path] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Set up a logger with console and optional file output.
    
    Args:
        name: Name of the logger
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file to write logs to
        format_string: Custom format string
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Default format
    if format_string is None:
        format_string = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_formatter = ColoredFormatter(format_string, datefmt="%Y-%m-%d %H:%M:%S")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(format_string, datefmt="%Y-%m-%d %H:%M:%S")
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "training_data_bot") -> logging.Logger:
    """
    Get or create a logger instance.
    
    This is like getting a notebook to write down what's happening.
    
    Args:
        name: Name of the logger
    
    Returns:
        Logger instance
    
    Example:
        >>> logger = get_logger("my_module")
        >>> logger.info("Starting process...")
        >>> logger.error("Something went wrong!")
    """
    logger = logging.getLogger(name)
    
    # If logger doesn't have handlers, set it up
    if not logger.handlers:
        from .config import settings
        setup_logger(
            name=name,
            level=settings.log_level,
            log_file=settings.log_file
        )
    
    return logger


@contextmanager
def LogContext(logger: logging.Logger, message: str, level: str = "INFO"):
    """
    Context manager for logging entry and exit of operations.
    
    This is like writing "Started doing X" and "Finished doing X" automatically!
    
    Args:
        logger: Logger instance to use
        message: Description of the operation
        level: Log level to use
    
    Example:
        >>> logger = get_logger()
        >>> with LogContext(logger, "Processing documents"):
        ...     # Do some work
        ...     process_documents()
    """
    log_func = getattr(logger, level.lower())
    start_time = datetime.now()
    
    log_func(f"Starting: {message}")
    
    try:
        yield
    except Exception as e:
        logger.error(f"Failed: {message} - {str(e)}")
        raise
    finally:
        duration = (datetime.now() - start_time).total_seconds()
        log_func(f"Completed: {message} (took {duration:.2f}s)")


class LoggerMixin:
    """
    Mixin class to add logging capabilities to any class.
    
    Just inherit from this class and you automatically get a logger!
    """
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        if not hasattr(self, '_logger'):
            self._logger = get_logger(self.__class__.__name__)
        return self._logger
