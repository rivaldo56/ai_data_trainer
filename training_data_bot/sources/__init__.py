"""
Sources Module - The Document Reading Department

This module handles loading documents from various sources.
Think of this as the team that reads all the books and papers!
"""

from .pdf_loader import PDFLoader
from .web_loader import WebLoader
from .document_loader import DocumentLoader
from .unified_loader import UnifiedLoader

__all__ = [
    "PDFLoader",
    "WebLoader",
    "DocumentLoader",
    "UnifiedLoader",
]
