"""
Data Models - The Blueprints (Pydantic V2)

This module defines all the data structures used in our robot factory.
Think of these as the blueprints that describe what everything looks like!

Uses Pydantic V2 for validation, serialization, and type safety.
"""

from datetime import datetime
from enum import Enum
from typing import List, Dict, Any, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator, computed_field


# ============================================================================
# Enums - The Categories
# ============================================================================

class DocumentType(Enum):
    """Types of documents we can process."""
    PDF = "pdf"
    TEXT = "text"
    DOCX = "docx"
    HTML = "html"
    MARKDOWN = "markdown"
    WEB = "web"
    UNKNOWN = "unknown"


class TaskType(Enum):
    """Types of training tasks we can generate."""
    QA = "qa"                          # Question-Answer pairs
    CLASSIFICATION = "classification"   # Text classification
    SUMMARIZATION = "summarization"     # Text summarization
    TRANSLATION = "translation"         # Language translation
    SENTIMENT = "sentiment"             # Sentiment analysis


class ExportFormat(Enum):
    """Formats for exporting datasets."""
    JSONL = "jsonl"  # JSON Lines (one JSON per line)
    JSON = "json"    # Standard JSON
    CSV = "csv"      # Comma-separated values
    PARQUET = "parquet"  # Apache Parquet


class JobStatus(Enum):
    """Status of processing jobs."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ============================================================================
# Core Data Models (Pydantic)
# ============================================================================

class Document(BaseModel):
    """
    Represents a document to be processed.
    
    Like a book or paper that needs to be read!
    """
    id: UUID = Field(default_factory=uuid4)
    name: str = ""
    content: str = ""
    type: DocumentType = DocumentType.UNKNOWN
    source: str = ""
    size: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    
    @field_validator('size', mode='before')
    @classmethod
    def calculate_size(cls, v, info):
        """Calculate size if not provided."""
        if v == 0 and 'content' in info.data:
            return len(info.data['content'])
        return v
    
    class Config:
        arbitrary_types_allowed = True
        use_enum_values = False


class TrainingExample(BaseModel):
    """
    Represents a single training example.
    
    Like one homework problem with its answer!
    """
    id: UUID = Field(default_factory=uuid4)
    task_type: TaskType = TaskType.QA
    input_text: str = ""
    output_text: str = ""
    metadata: Dict[str, Any] = Field(default_factory=dict)
    quality_score: float = Field(default=0.0, ge=0.0, le=1.0)
    source_document_id: Optional[UUID] = None
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        arbitrary_types_allowed = True
        use_enum_values = False


class Dataset(BaseModel):
    """
    Represents a collection of training examples.
    
    Like a complete homework assignment with many problems!
    """
    id: UUID = Field(default_factory=uuid4)
    name: str = ""
    examples: List[TrainingExample] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    
    def __len__(self):
        """Return number of examples."""
        return len(self.examples)
    
    def add_example(self, example: TrainingExample):
        """Add an example to the dataset."""
        self.examples.append(example)
    
    def filter_by_quality(self, min_score: float) -> "Dataset":
        """Create a new dataset with only high-quality examples."""
        filtered_examples = [
            ex for ex in self.examples 
            if ex.quality_score >= min_score
        ]
        return Dataset(
            name=f"{self.name}_filtered",
            examples=filtered_examples,
            metadata={**self.metadata, "filtered": True, "min_score": min_score}
        )
    
    class Config:
        arbitrary_types_allowed = True
        use_enum_values = False


class ProcessingJob(BaseModel):
    """
    Represents a document processing job.
    
    Like a work order for the factory!
    """
    id: UUID = Field(default_factory=uuid4)
    documents: List[Document] = Field(default_factory=list)
    task_types: List[TaskType] = Field(default_factory=list)
    status: JobStatus = JobStatus.PENDING
    config: Dict[str, Any] = Field(default_factory=dict)
    progress: float = Field(default=0.0, ge=0.0, le=1.0)
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    @computed_field
    @property
    def is_active(self) -> bool:
        """Check if job is currently active."""
        return self.status in [JobStatus.PENDING, JobStatus.RUNNING]
    
    @computed_field
    @property
    def duration(self) -> Optional[float]:
        """Get job duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None
    
    class Config:
        arbitrary_types_allowed = True
        use_enum_values = False


class QualityMetrics(BaseModel):
    """
    Metrics for evaluating quality of a training example.
    
    Like a report card for homework!
    """
    overall_score: float = Field(default=0.0, ge=0.0, le=1.0)
    relevance_score: float = Field(default=0.0, ge=0.0, le=1.0)
    coherence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    completeness_score: float = Field(default=0.0, ge=0.0, le=1.0)
    is_acceptable: bool = False
    reason: str = ""
    details: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        arbitrary_types_allowed = True


class QualityReport(BaseModel):
    """
    Comprehensive quality report for a dataset.
    
    Like a full report card for all homework!
    """
    dataset_id: UUID = Field(default_factory=uuid4)
    overall_score: float = Field(default=0.0, ge=0.0, le=1.0)
    total_examples: int = Field(default=0, ge=0)
    acceptable_examples: int = Field(default=0, ge=0)
    metrics_by_task: Dict[str, QualityMetrics] = Field(default_factory=dict)
    recommendations: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    
    @computed_field
    @property
    def acceptance_rate(self) -> float:
        """Calculate percentage of acceptable examples."""
        if self.total_examples == 0:
            return 0.0
        return self.acceptable_examples / self.total_examples
    
    @computed_field
    @property
    def passed(self) -> bool:
        """Check if quality report passed minimum threshold."""
        from .core.config import settings
        return self.overall_score >= settings.min_quality_score
    
    class Config:
        arbitrary_types_allowed = True
        use_enum_values = False


class TextChunk(BaseModel):
    """
    Represents a chunk of text from a document.
    
    Like one paragraph or section from a book!
    """
    id: UUID = Field(default_factory=uuid4)
    text: str = ""
    document_id: UUID = Field(default_factory=uuid4)
    chunk_index: int = Field(default=0, ge=0)
    start_char: int = Field(default=0, ge=0)
    end_char: int = Field(default=0, ge=0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @field_validator('end_char')
    @classmethod
    def validate_end_char(cls, v, info):
        """Ensure end_char is greater than or equal to start_char."""
        if 'start_char' in info.data and v < info.data['start_char']:
            raise ValueError("end_char must be >= start_char")
        return v
    
    class Config:
        arbitrary_types_allowed = True
