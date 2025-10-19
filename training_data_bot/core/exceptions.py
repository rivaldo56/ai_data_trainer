"""
Exceptions Module - The Alarm System

This module defines all the custom exceptions for our robot factory.
Think of these as different types of alarms that go off when something goes wrong!
"""

from typing import Optional, Dict, Any


class TrainingDataBotError(Exception):
    """
    Base exception for all Training Data Bot errors.
    
    This is the main alarm - all other alarms are based on this one.
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        """
        Initialize the error.
        
        Args:
            message: Human-readable error message
            details: Additional details about the error
            original_error: The original exception that caused this error
        """
        self.message = message
        self.details = details or {}
        self.original_error = original_error
        
        # Build full error message
        full_message = message
        if details:
            full_message += f" | Details: {details}"
        if original_error:
            full_message += f" | Caused by: {str(original_error)}"
        
        super().__init__(full_message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary for logging/serialization."""
        return {
            "error_type": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
            "original_error": str(self.original_error) if self.original_error else None
        }


class ConfigurationError(TrainingDataBotError):
    """
    Raised when there's a problem with configuration.
    
    Like when the factory rules are missing or wrong!
    
    Example:
        >>> raise ConfigurationError("Missing API key", details={"key": "OPENAI_API_KEY"})
    """
    pass


class DocumentLoadError(TrainingDataBotError):
    """
    Raised when document loading fails.
    
    Like when we can't read a book because it's damaged or missing!
    
    Example:
        >>> raise DocumentLoadError("Failed to load PDF", details={"file": "essay.pdf"})
    """
    pass


class ProcessingError(TrainingDataBotError):
    """
    Raised when document processing fails.
    
    Like when a worker can't complete their task!
    
    Example:
        >>> raise ProcessingError("Failed to generate QA pairs", details={"chunk_id": 123})
    """
    pass


class AIClientError(TrainingDataBotError):
    """
    Raised when AI client operations fail.
    
    Like when the AI brain isn't responding or gives bad answers!
    
    Example:
        >>> raise AIClientError("OpenAI API timeout", details={"model": "gpt-3.5-turbo"})
    """
    pass


class QualityError(TrainingDataBotError):
    """
    Raised when quality evaluation fails.
    
    Like when the quality inspector finds something wrong!
    
    Example:
        >>> raise QualityError("Quality score below threshold", details={"score": 0.3})
    """
    pass


class ExportError(TrainingDataBotError):
    """
    Raised when dataset export fails.
    
    Like when we can't package the final product!
    
    Example:
        >>> raise ExportError("Failed to write file", details={"path": "output.jsonl"})
    """
    pass


class ValidationError(TrainingDataBotError):
    """
    Raised when data validation fails.
    
    Like when something doesn't meet the required format or rules!
    
    Example:
        >>> raise ValidationError("Invalid task type", details={"task": "unknown"})
    """
    pass


class DatabaseError(TrainingDataBotError):
    """
    Raised when database operations fail.
    
    Like when we can't save or retrieve data from storage!
    
    Example:
        >>> raise DatabaseError("Connection failed", details={"host": "localhost"})
    """
    pass


class NetworkError(TrainingDataBotError):
    """
    Raised when network operations fail.
    
    Like when the internet detective can't reach a website!
    
    Example:
        >>> raise NetworkError("Failed to fetch URL", details={"url": "https://example.com"})
    """
    pass


# Convenience function for error handling
def handle_error(
    error: Exception,
    logger,
    message: str,
    error_class: type = TrainingDataBotError,
    **details
) -> TrainingDataBotError:
    """
    Handle an error by logging it and converting to a TrainingDataBotError.
    
    This is a helper function to make error handling easier!
    
    Args:
        error: The original exception
        logger: Logger to use for logging
        message: Human-readable error message
        error_class: Which error class to use
        **details: Additional details to include
    
    Returns:
        A TrainingDataBotError (or subclass) instance
    
    Example:
        >>> try:
        ...     risky_operation()
        ... except Exception as e:
        ...     raise handle_error(e, logger, "Operation failed", error_class=ProcessingError)
    """
    logger.error(f"{message}: {str(error)}")
    return error_class(message, details=details, original_error=error)
