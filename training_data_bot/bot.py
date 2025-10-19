"""
Main Training Data Bot Class

This is the FACTORY MANAGER - the heart of our robot factory!
It coordinates all the workers and makes sure everything runs smoothly.
"""

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
from uuid import UUID
from enum import Enum

# Core utilities - The manager's toolbox
from .core.config import settings
from .core.logging import get_logger, LogContext
from .core.exceptions import TrainingDataBotError, ConfigurationError

# Component imports - Hiring all the workers
from .sources import UnifiedLoader          # The document reader boss
from .decodo import DecodoClient            # The internet detective
from .ai import AIClient                    # The AI brain
from .tasks import TaskManager              # The work organizer
from .preprocessing import TextPreprocessor # The text cleaner
from .evaluation import QualityEvaluator    # The quality inspector
from .storage import DatasetExporter, DatabaseManager  # The packagers

# Data models
from .models import Document, Dataset, ProcessingJob, DocumentType, TaskType, ExportFormat, QualityReport


class TrainingDataBot:
    """
    Main Training Data Bot class - The Factory Manager!
    
    This class provides a high-level interface for:
    - Loading documents from various sources (files, websites, folders)
    - Processing text with task templates
    - Quality assessment and filtering
    - Dataset creation and export
    
    Think of this as the manager of a robot factory that creates
    training data for AI computers!
    
    Example:
        >>> async with TrainingDataBot() as bot:
        ...     documents = await bot.load_documents(["essay.pdf"])
        ...     dataset = await bot.process_documents(documents)
        ...     await bot.export_dataset(dataset, "output.jsonl")
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Training Data Bot - The manager moves in!
        
        Args:
            config: Optional configuration overrides (custom rules for the factory)
        """
        # Get a notebook to write down everything
        self.logger = get_logger("training_data_bot")
        
        # Read the factory rules
        self.config = config or {}
        
        # Hire all the workers
        self._init_components()
        
        # Announce we're ready!
        self.logger.info("Training Data Bot initialized successfully")
    
    def _init_components(self):
        """
        Initialize all bot components - Hiring all the workers!
        
        This is like the first day of school when the principal
        hires all the teachers and staff.
        """
        try:
            # Hire the document reading team
            self.loader = UnifiedLoader()
            
            # Hire the internet detective
            self.decodo_client = DecodoClient()
            
            # Hire the AI brain
            self.ai_client = AIClient()
            
            # Hire the work organizer
            self.task_manager = TaskManager()
            
            # Hire the text cleaner
            self.preprocessor = TextPreprocessor()
            
            # Hire the quality inspector
            self.evaluator = QualityEvaluator()
            
            # Hire the packager
            self.exporter = DatasetExporter()
            
            # Hire the database manager
            self.db_manager = DatabaseManager()
            
            # Create memory boxes (state management)
            self.documents: Dict[UUID, Document] = {}      # Filing cabinet for homework
            self.datasets: Dict[UUID, Dataset] = {}        # Trophy case for completed projects
            self.jobs: Dict[UUID, ProcessingJob] = {}      # To-do list for all work
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            error_msg = f"Failed to initialize bot components: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg, details={"error": str(e)})
    
    # ========================================================================
    # SUPERPOWER #1: Document Loading
    # ========================================================================
    
    async def load_documents(
        self,
        sources: Union[str, Path, List[Union[str, Path]]],
        doc_types: Optional[List[DocumentType]] = None,
        **kwargs
    ) -> List[Document]:
        """
        Load documents from various sources - Reading books from anywhere!
        
        This superpower lets the bot read:
        - Single files (PDF, TXT, DOCX, etc.)
        - Multiple files at once
        - Entire folders full of documents
        - Websites (URLs)
        
        Args:
            sources: File path(s), folder path(s), or URL(s) to load
            doc_types: Optional filter for specific document types
            **kwargs: Additional loading options
        
        Returns:
            List of loaded Document objects
        
        Example:
            >>> documents = await bot.load_documents(["essay.pdf", "homework.txt"])
            >>> documents = await bot.load_documents("my_folder/")
            >>> documents = await bot.load_documents("https://example.com/article")
        """
        self.logger.info(f"Loading documents from sources: {sources}")
        
        # Make sure sources is a list (even if user gives us just one)
        if isinstance(sources, (str, Path)):
            sources = [sources]
        
        documents = []
        
        for source in sources:
            try:
                source_path = Path(source) if not str(source).startswith(('http://', 'https://')) else source
                
                # Check if it's a folder
                if isinstance(source_path, Path) and source_path.is_dir():
                    self.logger.info(f"Loading directory: {source_path}")
                    dir_docs = await self.loader.load_directory(source_path, doc_types=doc_types, **kwargs)
                    documents.extend(dir_docs)
                else:
                    # Single file or URL
                    self.logger.info(f"Loading single source: {source}")
                    doc = await self.loader.load_single(source, **kwargs)
                    documents.append(doc)
                
            except Exception as e:
                self.logger.error(f"Failed to load source {source}: {str(e)}")
                raise TrainingDataBotError(f"Document loading failed for {source}", details={"error": str(e)})
        
        # Store documents in our filing cabinet
        for doc in documents:
            self.documents[doc.id] = doc
        
        self.logger.info(f"Successfully loaded {len(documents)} documents")
        return documents
    
    # ========================================================================
    # SUPERPOWER #2: Document Processing
    # ========================================================================
    
    async def process_documents(
        self,
        documents: Optional[List[Document]] = None,
        task_types: Optional[List[TaskType]] = None,
        quality_filter: bool = True,
        **kwargs
    ) -> Dataset:
        """
        Process documents to create training data - The magic happens here!
        
        This is where the bot:
        1. Takes your documents
        2. Cuts them into chunks
        3. Uses AI to create training examples
        4. Checks quality
        5. Packages everything into a dataset
        
        Args:
            documents: Documents to process (uses all loaded docs if None)
            task_types: Types of tasks to generate (QA, Classification, etc.)
            quality_filter: Whether to filter out low-quality examples
            **kwargs: Additional processing options
        
        Returns:
            A Dataset containing all the training examples
        
        Example:
            >>> dataset = await bot.process_documents(
            ...     documents=my_docs,
            ...     task_types=[TaskType.QA, TaskType.SUMMARIZATION]
            ... )
        """
        # Use all loaded documents if none specified
        if documents is None:
            documents = list(self.documents.values())
        
        if not documents:
            raise TrainingDataBotError("No documents to process")
        
        self.logger.info(f"Processing {len(documents)} documents")
        
        # Use default task types if none specified
        if task_types is None:
            task_types = [TaskType.QA, TaskType.CLASSIFICATION, TaskType.SUMMARIZATION]
        
        # Create a new processing job
        job = ProcessingJob(
            documents=documents,
            task_types=task_types,
            config=kwargs
        )
        self.jobs[job.id] = job
        
        all_examples = []
        
        # Process each document
        for doc in documents:
            self.logger.info(f"Processing document: {doc.name}")
            
            # Step 1: Clean and chunk the text
            chunks = await self.preprocessor.process(doc.content, **kwargs)
            
            # Step 2: Generate training examples for each task type
            for task_type in task_types:
                for chunk in chunks:
                    try:
                        # Ask AI to create a training example
                        example = await self.task_manager.generate_example(
                            text=chunk,
                            task_type=task_type,
                            ai_client=self.ai_client
                        )
                        
                        # Step 3: Check quality if enabled
                        if quality_filter:
                            quality_score = await self.evaluator.evaluate_example(example)
                            if quality_score.is_acceptable:
                                all_examples.append(example)
                            else:
                                self.logger.debug(f"Filtered out low-quality example: {quality_score.reason}")
                        else:
                            all_examples.append(example)
                    
                    except Exception as e:
                        self.logger.warning(f"Failed to generate example: {str(e)}")
                        continue
        
        # Step 4: Package everything into a dataset
        dataset = Dataset(
            examples=all_examples,
            metadata={
                "source_documents": len(documents),
                "task_types": [t.value for t in task_types],
                "total_examples": len(all_examples)
            }
        )
        
        # Store in trophy case
        self.datasets[dataset.id] = dataset
        
        self.logger.info(f"Processing complete! Created {len(all_examples)} training examples")
        return dataset
    
    # ========================================================================
    # SUPERPOWER #3: Quality Evaluation
    # ========================================================================
    
    async def evaluate_dataset(
        self,
        dataset: Dataset,
        detailed_report: bool = True
    ) -> QualityReport:
        """
        Evaluate the quality of a dataset - The quality inspector at work!
        
        Args:
            dataset: The dataset to evaluate
            detailed_report: Whether to include detailed metrics
        
        Returns:
            A QualityReport with scores and recommendations
        """
        self.logger.info(f"Evaluating dataset: {dataset.id}")
        
        report = await self.evaluator.evaluate_dataset(
            dataset,
            detailed=detailed_report
        )
        
        self.logger.info(f"Dataset quality score: {report.overall_score:.2f}")
        return report
    
    # ========================================================================
    # SUPERPOWER #4: Export Dataset
    # ========================================================================
    
    async def export_dataset(
        self,
        dataset: Dataset,
        output_path: Union[str, Path],
        format: ExportFormat = ExportFormat.JSONL,
        split_data: bool = True,
        **kwargs
    ) -> Path:
        """
        Export dataset to file - Packaging the final product!
        
        Args:
            dataset: The dataset to export
            output_path: Where to save the file
            format: Export format (JSONL, JSON, CSV, etc.)
            split_data: Whether to split into train/val/test sets
            **kwargs: Additional export options
        
        Returns:
            Path to the exported file
        
        Example:
            >>> await bot.export_dataset(dataset, "training_data.jsonl")
        """
        self.logger.info(f"Exporting dataset to: {output_path}")
        
        output_path = Path(output_path)
        
        result_path = await self.exporter.export(
            dataset=dataset,
            output_path=output_path,
            format=format,
            split=split_data,
            **kwargs
        )
        
        self.logger.info(f"Dataset exported successfully to: {result_path}")
        return result_path
    
    # ========================================================================
    # The Manager's Dashboard - Statistics and Reports
    # ========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the bot's work - The manager's report card!
        
        Returns:
            Dictionary with statistics about documents, datasets, and jobs
        """
        return {
            "documents": {
                "total": len(self.documents),
                "by_type": self._count_by_attribute(self.documents.values(), "type"),
                "total_size": sum(doc.size for doc in self.documents.values())
            },
            "datasets": {
                "total": len(self.datasets),
                "total_examples": sum(len(ds.examples) for ds in self.datasets.values()),
                "by_task_type": self._count_examples_by_task_type()
            },
            "jobs": {
                "total": len(self.jobs),
                "by_status": self._count_by_attribute(self.jobs.values(), "status"),
                "active": len([j for j in self.jobs.values() if j.is_active])
            }
        }
    
    def _count_by_attribute(self, items, attribute: str) -> Dict[str, int]:
        """Helper method to count items by attribute."""
        counts = {}
        for item in items:
            value = getattr(item, attribute, "unknown")
            counts[str(value)] = counts.get(str(value), 0) + 1
        return counts
    
    def _count_examples_by_task_type(self) -> Dict[str, int]:
        """Count training examples by task type."""
        counts = {}
        for dataset in self.datasets.values():
            for example in dataset.examples:
                task_type = str(example.task_type)
                counts[task_type] = counts.get(task_type, 0) + 1
        return counts
    
    # ========================================================================
    # Cleanup and Resource Management
    # ========================================================================
    
    async def cleanup(self):
        """
        Cleanup resources and close connections - Closing down the factory!
        
        This is like turning off all the lights and locking the doors
        when the factory closes for the day.
        """
        self.logger.info("Starting bot cleanup...")
        
        try:
            # Close database connections
            await self.db_manager.close()
            
            # Close API clients
            if hasattr(self.decodo_client, 'close'):
                await self.decodo_client.close()
            
            if hasattr(self.ai_client, 'close'):
                await self.ai_client.close()
            
            self.logger.info("Bot cleanup completed successfully")
        
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")
    
    # Magic context manager methods
    async def __aenter__(self):
        """Enter async context - Opening the factory doors!"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Exit async context - Automatically clean up when done!"""
        await self.cleanup()
    
    # ========================================================================
    # The Express Lane - Quick Process
    # ========================================================================
    
    async def quick_process(
        self,
        source: Union[str, Path],
        output_path: Union[str, Path],
        task_types: Optional[List[TaskType]] = None,
        export_format: ExportFormat = ExportFormat.JSONL
    ) -> Dataset:
        """
        One-click magic - Load, process, and export in one go!
        
        This is the express lane for when you want everything done quickly.
        
        Args:
            source: Input file, folder, or URL
            output_path: Where to save the result
            task_types: Types of tasks to generate
            export_format: Output format
        
        Returns:
            The created dataset
        
        Example:
            >>> dataset = await bot.quick_process("essay.pdf", "training_data.jsonl")
        """
        self.logger.info("Starting quick process...")
        
        # Step 1: Load
        documents = await self.load_documents([source])
        
        # Step 2: Process
        dataset = await self.process_documents(
            documents=documents,
            task_types=task_types
        )
        
        # Step 3: Export
        await self.export_dataset(
            dataset=dataset,
            output_path=output_path,
            format=export_format
        )
        
        self.logger.info("Quick process completed!")
        return dataset
