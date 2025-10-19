"""
Unified Loader - The Document Reading Boss

This is the supervisor who decides which worker should handle each document!
"""

from pathlib import Path
from typing import List, Optional, Union
from ..models import Document, DocumentType
from ..core.logging import get_logger
from ..core.exceptions import DocumentLoadError


class UnifiedLoader:
    """
    Unified document loader that handles all document types.
    
    This is like a smart receptionist who knows which specialist
    to send each document to!
    """
    
    def __init__(self):
        """Initialize the unified loader."""
        self.logger = get_logger("UnifiedLoader")
        self.logger.info("UnifiedLoader initialized")
    
    async def load_single(
        self,
        source: Union[str, Path],
        **kwargs
    ) -> Document:
        """
        Load a single document from any source.
        
        Args:
            source: File path or URL
            **kwargs: Additional loading options
        
        Returns:
            Loaded Document object
        """
        self.logger.info(f"Loading single source: {source}")
        
        # Determine document type and load accordingly
        source_str = str(source)
        
        if source_str.startswith(('http://', 'https://')):
            # It's a web URL
            from .web_loader import WebLoader
            loader = WebLoader()
            return await loader.load(source_str, **kwargs)
        
        # It's a file
        path = Path(source)
        if not path.exists():
            raise DocumentLoadError(f"File not found: {path}")
        
        # Determine file type by extension
        suffix = path.suffix.lower()
        
        if suffix == '.pdf':
            from .pdf_loader import PDFLoader
            loader = PDFLoader()
            return await loader.load(path, **kwargs)
        else:
            # Default to text loader
            from .document_loader import DocumentLoader
            loader = DocumentLoader()
            return await loader.load(path, **kwargs)
    
    async def load_directory(
        self,
        directory: Path,
        doc_types: Optional[List[DocumentType]] = None,
        recursive: bool = True,
        **kwargs
    ) -> List[Document]:
        """
        Load all documents from a directory.
        
        Args:
            directory: Directory path
            doc_types: Optional filter for document types
            recursive: Whether to search subdirectories
            **kwargs: Additional loading options
        
        Returns:
            List of loaded Documents
        """
        self.logger.info(f"Loading directory: {directory}")
        
        documents = []
        pattern = "**/*" if recursive else "*"
        
        for file_path in directory.glob(pattern):
            if file_path.is_file():
                try:
                    doc = await self.load_single(file_path, **kwargs)
                    
                    # Filter by document type if specified
                    if doc_types is None or doc.type in doc_types:
                        documents.append(doc)
                
                except Exception as e:
                    self.logger.warning(f"Failed to load {file_path}: {str(e)}")
                    continue
        
        self.logger.info(f"Loaded {len(documents)} documents from directory")
        return documents
