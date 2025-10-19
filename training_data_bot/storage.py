"""
Storage Module - The Packagers

This module handles dataset export and database management.
Think of this as Ant-Man perfectly packaging everything!
"""

import json
import csv
from pathlib import Path
from typing import Optional, Dict, Any
from .models import Dataset, ExportFormat
from .core.logging import get_logger
from .core.exceptions import ExportError, DatabaseError


class DatasetExporter:
    """
    Exports datasets to various formats.
    
    This is like a packager who puts finished products in boxes
    for customers!
    """
    
    def __init__(self):
        """Initialize the dataset exporter."""
        self.logger = get_logger("DatasetExporter")
        self.logger.info("DatasetExporter initialized")
    
    async def export(
        self,
        dataset: Dataset,
        output_path: Path,
        format: ExportFormat = ExportFormat.JSONL,
        split: bool = False,
        **kwargs
    ) -> Path:
        """
        Export dataset to file.
        
        Args:
            dataset: Dataset to export
            output_path: Output file path
            format: Export format
            split: Whether to split into train/val/test
            **kwargs: Additional export options
        
        Returns:
            Path to exported file
        """
        self.logger.info(f"Exporting dataset to {output_path} (format: {format.value})")
        
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format == ExportFormat.JSONL:
                return await self._export_jsonl(dataset, output_path, split)
            elif format == ExportFormat.JSON:
                return await self._export_json(dataset, output_path, split)
            elif format == ExportFormat.CSV:
                return await self._export_csv(dataset, output_path, split)
            else:
                raise ExportError(f"Unsupported export format: {format}")
        
        except Exception as e:
            raise ExportError(
                f"Failed to export dataset",
                details={"path": str(output_path), "format": format.value},
                original_error=e
            )
    
    async def _export_jsonl(
        self,
        dataset: Dataset,
        output_path: Path,
        split: bool
    ) -> Path:
        """Export dataset as JSONL (JSON Lines)."""
        with open(output_path, 'w', encoding='utf-8') as f:
            for example in dataset.examples:
                json_obj = {
                    "id": str(example.id),
                    "input": example.input_text,
                    "output": example.output_text,
                    "task_type": example.task_type.value,
                    "quality_score": example.quality_score,
                    "metadata": example.metadata
                }
                f.write(json.dumps(json_obj) + '\n')
        
        self.logger.info(f"Exported {len(dataset.examples)} examples to JSONL")
        return output_path
    
    async def _export_json(
        self,
        dataset: Dataset,
        output_path: Path,
        split: bool
    ) -> Path:
        """Export dataset as JSON."""
        data = {
            "dataset_id": str(dataset.id),
            "name": dataset.name,
            "total_examples": len(dataset.examples),
            "metadata": dataset.metadata,
            "examples": [
                {
                    "id": str(ex.id),
                    "input": ex.input_text,
                    "output": ex.output_text,
                    "task_type": ex.task_type.value,
                    "quality_score": ex.quality_score,
                    "metadata": ex.metadata
                }
                for ex in dataset.examples
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Exported {len(dataset.examples)} examples to JSON")
        return output_path
    
    async def _export_csv(
        self,
        dataset: Dataset,
        output_path: Path,
        split: bool
    ) -> Path:
        """Export dataset as CSV."""
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow(['id', 'input', 'output', 'task_type', 'quality_score'])
            
            # Write examples
            for example in dataset.examples:
                writer.writerow([
                    str(example.id),
                    example.input_text,
                    example.output_text,
                    example.task_type.value,
                    example.quality_score
                ])
        
        self.logger.info(f"Exported {len(dataset.examples)} examples to CSV")
        return output_path


class DatabaseManager:
    """
    Manages database operations.
    
    This is like a librarian who keeps track of everything
    in storage!
    """
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize the database manager.
        
        Args:
            database_url: Optional database connection URL
        """
        self.logger = get_logger("DatabaseManager")
        self.database_url = database_url
        self.connection = None
        
        self.logger.info("DatabaseManager initialized")
    
    async def connect(self):
        """Connect to the database."""
        self.logger.info("Connecting to database...")
        # TODO: Implement actual database connection
        self.connection = "mock_connection"
    
    async def close(self):
        """Close database connection."""
        self.logger.info("Closing database connection...")
        if self.connection:
            # TODO: Implement actual connection closing
            self.connection = None
    
    async def save_document(self, document) -> bool:
        """
        Save a document to the database.
        
        Args:
            document: Document to save
        
        Returns:
            True if successful
        """
        self.logger.debug(f"Saving document: {document.id}")
        # TODO: Implement actual database save
        return True
    
    async def save_dataset(self, dataset: Dataset) -> bool:
        """
        Save a dataset to the database.
        
        Args:
            dataset: Dataset to save
        
        Returns:
            True if successful
        """
        self.logger.debug(f"Saving dataset: {dataset.id}")
        # TODO: Implement actual database save
        return True
    
    async def get_document(self, document_id: str):
        """
        Retrieve a document from the database.
        
        Args:
            document_id: ID of document to retrieve
        
        Returns:
            Document object or None
        """
        self.logger.debug(f"Retrieving document: {document_id}")
        # TODO: Implement actual database retrieval
        return None
    
    async def get_dataset(self, dataset_id: str) -> Optional[Dataset]:
        """
        Retrieve a dataset from the database.
        
        Args:
            dataset_id: ID of dataset to retrieve
        
        Returns:
            Dataset object or None
        """
        self.logger.debug(f"Retrieving dataset: {dataset_id}")
        # TODO: Implement actual database retrieval
        return None
