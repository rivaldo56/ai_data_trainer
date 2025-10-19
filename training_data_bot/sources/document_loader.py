"""
Document Loader - The Universal File Reader

This worker specializes in reading various document formats!
Supports: TXT, MD, HTML, DOCX, CSV, JSON
"""

import asyncio
import csv
import json
from pathlib import Path
from typing import Any, Dict
from docx import Document as DocxDocument

from ..models import Document, DocumentType
from ..core.logging import get_logger
from ..core.exceptions import DocumentLoadError


class DocumentLoader:
    """
    Universal loader for text-based documents.
    
    Supports multiple formats with intelligent parsing.
    """
    
    def __init__(self):
        """Initialize the document loader."""
        self.logger = get_logger("DocumentLoader")
    
    async def load(self, file_path: Path, **kwargs) -> Document:
        """
        Load a document with format-specific handling.
        
        Args:
            file_path: Path to the document file
            **kwargs: Additional options
                - encoding (str): File encoding (default: utf-8)
        
        Returns:
            Document object with file content
        """
        if not file_path.exists():
            raise DocumentLoadError(f"File not found: {file_path}")
        
        self.logger.info(f"Loading document: {file_path}")
        
        try:
            suffix = file_path.suffix.lower()
            
            # Route to appropriate loader
            if suffix == '.docx':
                content, doc_type = await self._load_docx(file_path)
            elif suffix == '.csv':
                content, doc_type = await self._load_csv(file_path)
            elif suffix == '.json':
                content, doc_type = await self._load_json(file_path)
            else:
                content, doc_type = await self._load_text(file_path, kwargs.get('encoding', 'utf-8'))
            
            # Get file metadata
            metadata = self._get_file_metadata(file_path)
            
            return Document(
                name=file_path.name,
                content=content,
                type=doc_type,
                source=str(file_path),
                metadata=metadata
            )
        
        except Exception as e:
            self.logger.error(f"Failed to load document {file_path}: {str(e)}")
            raise DocumentLoadError(
                f"Failed to load document: {file_path}",
                details={"file": str(file_path), "error": str(e)},
                original_error=e
            )
    
    async def _load_text(self, file_path: Path, encoding: str = 'utf-8') -> tuple:
        """
        Load plain text file.
        
        Returns:
            Tuple of (content, document_type)
        """
        def read_file():
            with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                return f.read()
        
        content = await asyncio.to_thread(read_file)
        
        # Determine document type by extension
        suffix = file_path.suffix.lower()
        doc_type_map = {
            '.txt': DocumentType.TEXT,
            '.md': DocumentType.MARKDOWN,
            '.markdown': DocumentType.MARKDOWN,
            '.html': DocumentType.HTML,
            '.htm': DocumentType.HTML,
        }
        doc_type = doc_type_map.get(suffix, DocumentType.TEXT)
        
        return content, doc_type
    
    async def _load_docx(self, file_path: Path) -> tuple:
        """
        Load Word document (.docx).
        
        Returns:
            Tuple of (content, document_type)
        """
        def read_docx():
            doc = DocxDocument(file_path)
            
            # Extract all paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            # Extract text from tables
            tables_text = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        tables_text.append(row_text)
            
            # Combine all text
            content_parts = paragraphs
            if tables_text:
                content_parts.append("\n\n--- Tables ---\n")
                content_parts.extend(tables_text)
            
            return '\n\n'.join(content_parts)
        
        content = await asyncio.to_thread(read_docx)
        return content, DocumentType.DOCX
    
    async def _load_csv(self, file_path: Path) -> tuple:
        """
        Load CSV file.
        
        Returns:
            Tuple of (content, document_type)
        """
        def read_csv():
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            # Convert to formatted text
            if not rows:
                return ""
            
            # Format as table
            lines = []
            for row in rows:
                lines.append(' | '.join(str(cell) for cell in row))
            
            return '\n'.join(lines)
        
        content = await asyncio.to_thread(read_csv)
        return content, DocumentType.TEXT
    
    async def _load_json(self, file_path: Path) -> tuple:
        """
        Load JSON file.
        
        Returns:
            Tuple of (content, document_type)
        """
        def read_json():
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert to pretty-printed string
            return json.dumps(data, indent=2)
        
        content = await asyncio.to_thread(read_json)
        return content, DocumentType.TEXT
    
    def _get_file_metadata(self, file_path: Path) -> Dict[str, Any]:
        """
        Get file metadata.
        
        Args:
            file_path: Path to file
        
        Returns:
            Dictionary of metadata
        """
        stat = file_path.stat()
        return {
            'file_path': str(file_path),
            'file_name': file_path.name,
            'file_size': stat.st_size,
            'file_extension': file_path.suffix,
            'created_time': stat.st_ctime,
            'modified_time': stat.st_mtime,
        }
