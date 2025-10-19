"""
Text Preprocessor - The Text Cleaner

This module handles text preprocessing and chunking.
Think of this as The Hulk smashing messy text into clean, organized pieces!
"""

from typing import List, Optional
from .models import TextChunk
from .core.logging import get_logger
from .core.config import settings


class TextPreprocessor:
    """
    Preprocesses and chunks text for processing.
    
    This is like a worker who cleans up messy text and cuts it
    into perfect bite-sized pieces!
    """
    
    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None
    ):
        """
        Initialize the text preprocessor.
        
        Args:
            chunk_size: Size of each text chunk
            chunk_overlap: Overlap between chunks
        """
        self.logger = get_logger("TextPreprocessor")
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        
        self.logger.info(
            f"TextPreprocessor initialized (chunk_size={self.chunk_size}, "
            f"overlap={self.chunk_overlap})"
        )
    
    async def process(self, text: str, **kwargs) -> List[str]:
        """
        Process text and split into chunks.
        
        Args:
            text: Input text to process
            **kwargs: Additional processing options
        
        Returns:
            List of text chunks
        """
        self.logger.debug(f"Processing text (length: {len(text)})")
        
        # Step 1: Clean the text
        cleaned_text = self._clean_text(text)
        
        # Step 2: Split into chunks
        chunks = self._chunk_text(cleaned_text)
        
        self.logger.info(f"Created {len(chunks)} chunks from text")
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Raw text
        
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters if needed
        # TODO: Add more cleaning rules as needed
        
        return text
    
    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
        
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            # Calculate end position
            end = start + self.chunk_size
            
            # If this is not the last chunk, try to break at a sentence
            if end < text_length:
                # Look for sentence endings near the chunk boundary
                for i in range(end, max(start, end - 100), -1):
                    if text[i] in '.!?\n':
                        end = i + 1
                        break
            
            # Extract chunk
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move to next chunk with overlap
            start = end - self.chunk_overlap
            
            # Prevent infinite loop
            if start <= end - self.chunk_size:
                start = end
        
        return chunks
    
    def create_chunk_objects(
        self,
        text: str,
        document_id,
        **kwargs
    ) -> List[TextChunk]:
        """
        Create TextChunk objects from text.
        
        Args:
            text: Text to chunk
            document_id: ID of source document
            **kwargs: Additional metadata
        
        Returns:
            List of TextChunk objects
        """
        chunks = self._chunk_text(text)
        chunk_objects = []
        
        current_pos = 0
        for i, chunk_text in enumerate(chunks):
            # Find the chunk in the original text
            start_index = text.find(chunk_text, current_pos)
            end_index = start_index + len(chunk_text)
            
            chunk_obj = TextChunk(
                document_id=document_id,
                text=chunk_text,
                start_char=start_index,
                end_char=end_index,
                chunk_index=i,
                metadata=kwargs
            )
            chunk_objects.append(chunk_obj)
            
            current_pos = start_index + 1
        
        return chunk_objects
