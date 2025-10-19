"""
PDF Loader - The PDF Reading Specialist

This worker specializes in reading PDF files using PyMuPDF and pdfplumber!
"""

import asyncio
from pathlib import Path
from typing import Optional
import fitz  # PyMuPDF
import pdfplumber

from ..models import Document, DocumentType
from ..core.logging import get_logger
from ..core.exceptions import DocumentLoadError


class PDFLoader:
    """
    Loader for PDF documents with dual extraction methods.
    
    Uses PyMuPDF (fitz) for fast extraction and pdfplumber for tables.
    """
    
    def __init__(self, extract_tables: bool = True):
        """
        Initialize the PDF loader.
        
        Args:
            extract_tables: Whether to extract tables from PDFs
        """
        self.logger = get_logger("PDFLoader")
        self.extract_tables = extract_tables
    
    async def load(self, file_path: Path, **kwargs) -> Document:
        """
        Load a PDF document with full text extraction.
        
        Args:
            file_path: Path to the PDF file
            **kwargs: Additional options
                - extract_images (bool): Extract text from images
                - page_range (tuple): (start, end) page numbers to extract
        
        Returns:
            Document object with extracted text and metadata
        """
        if not file_path.exists():
            raise DocumentLoadError(f"PDF file not found: {file_path}")
        
        self.logger.info(f"Loading PDF: {file_path}")
        
        try:
            # Extract using PyMuPDF (faster, better layout)
            content = await self._extract_with_pymupdf(file_path, **kwargs)
            
            # Extract tables if enabled
            tables = []
            if self.extract_tables:
                tables = await self._extract_tables(file_path)
            
            # Get PDF metadata
            metadata = await self._get_pdf_metadata(file_path)
            metadata["tables_count"] = len(tables)
            if tables:
                metadata["tables"] = tables
            
            return Document(
                name=file_path.name,
                content=content,
                type=DocumentType.PDF,
                source=str(file_path),
                metadata=metadata
            )
        
        except Exception as e:
            self.logger.error(f"Failed to load PDF {file_path}: {str(e)}")
            raise DocumentLoadError(
                f"Failed to load PDF: {file_path}",
                details={"file": str(file_path), "error": str(e)},
                original_error=e
            )
    
    async def _extract_with_pymupdf(
        self, 
        file_path: Path, 
        page_range: Optional[tuple] = None,
        **kwargs
    ) -> str:
        """
        Extract text using PyMuPDF (fitz).
        
        Args:
            file_path: Path to PDF
            page_range: Optional (start, end) page numbers
        
        Returns:
            Extracted text
        """
        def extract():
            doc = fitz.open(file_path)
            text_parts = []
            
            start_page = page_range[0] if page_range else 0
            end_page = page_range[1] if page_range else doc.page_count
            
            for page_num in range(start_page, min(end_page, doc.page_count)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"\n--- Page {page_num + 1} ---\n{text}")
            
            doc.close()
            return "\n".join(text_parts)
        
        return await asyncio.to_thread(extract)
    
    async def _extract_tables(self, file_path: Path) -> list:
        """
        Extract tables from PDF using pdfplumber.
        
        Args:
            file_path: Path to PDF
        
        Returns:
            List of tables (each table is a list of rows)
        """
        def extract():
            tables = []
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    for table in page_tables:
                        if table:
                            tables.append({
                                "page": page_num + 1,
                                "data": table
                            })
            return tables
        
        try:
            return await asyncio.to_thread(extract)
        except Exception as e:
            self.logger.warning(f"Failed to extract tables: {e}")
            return []
    
    async def _get_pdf_metadata(self, file_path: Path) -> dict:
        """
        Get PDF metadata.
        
        Args:
            file_path: Path to PDF
        
        Returns:
            Dictionary of metadata
        """
        def get_metadata():
            doc = fitz.open(file_path)
            metadata = {
                "file_path": str(file_path),
                "file_size": file_path.stat().st_size,
                "page_count": doc.page_count,
                "title": doc.metadata.get("title", ""),
                "author": doc.metadata.get("author", ""),
                "subject": doc.metadata.get("subject", ""),
                "keywords": doc.metadata.get("keywords", ""),
                "creator": doc.metadata.get("creator", ""),
                "producer": doc.metadata.get("producer", ""),
                "creation_date": doc.metadata.get("creationDate", ""),
                "modification_date": doc.metadata.get("modDate", ""),
            }
            doc.close()
            return metadata
        
        return await asyncio.to_thread(get_metadata)
