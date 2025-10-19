"""
Tests for Pydantic Models
"""

import pytest
from uuid import UUID
from training_data_bot.models import (
    Document, DocumentType, TrainingExample, TaskType,
    Dataset, QualityMetrics, QualityReport, TextChunk
)


class TestDocument:
    """Test Document model"""
    
    def test_document_creation(self):
        """Test creating a document"""
        doc = Document(
            name="test.txt",
            content="Hello world",
            type=DocumentType.TEXT,
            source="test_source"
        )
        
        assert doc.name == "test.txt"
        assert doc.content == "Hello world"
        assert doc.type == DocumentType.TEXT
        assert isinstance(doc.id, UUID)
    
    def test_document_size_calculation(self):
        """Test automatic size calculation"""
        doc = Document(
            name="test.txt",
            content="Hello world"
        )
        
        assert doc.size == len("Hello world")
    
    def test_document_validation(self):
        """Test document validates fields"""
        doc = Document(name="test.txt", content="test")
        
        # Should have valid UUID
        assert isinstance(doc.id, UUID)
        # Should have timestamp
        assert doc.created_at is not None


class TestTrainingExample:
    """Test TrainingExample model"""
    
    def test_example_creation(self):
        """Test creating a training example"""
        example = TrainingExample(
            task_type=TaskType.QA,
            input_text="What is AI?",
            output_text="Artificial Intelligence is...",
            quality_score=0.85
        )
        
        assert example.task_type == TaskType.QA
        assert example.input_text == "What is AI?"
        assert example.quality_score == 0.85
    
    def test_quality_score_validation(self):
        """Test quality score must be between 0 and 1"""
        # Valid score
        example = TrainingExample(
            input_text="test",
            output_text="test",
            quality_score=0.5
        )
        assert example.quality_score == 0.5
        
        # Invalid score should be caught by Pydantic
        with pytest.raises(Exception):  # Pydantic ValidationError
            TrainingExample(
                input_text="test",
                output_text="test",
                quality_score=1.5  # Invalid: > 1.0
            )


class TestDataset:
    """Test Dataset model"""
    
    def test_dataset_creation(self):
        """Test creating a dataset"""
        dataset = Dataset(
            name="test_dataset",
            examples=[]
        )
        
        assert dataset.name == "test_dataset"
        assert len(dataset) == 0
    
    def test_dataset_add_example(self):
        """Test adding examples to dataset"""
        dataset = Dataset(name="test")
        
        example = TrainingExample(
            input_text="test",
            output_text="test"
        )
        
        dataset.add_example(example)
        assert len(dataset) == 1
    
    def test_dataset_filter_by_quality(self):
        """Test filtering dataset by quality"""
        dataset = Dataset(name="test")
        
        # Add examples with different quality scores
        dataset.add_example(TrainingExample(
            input_text="test1",
            output_text="test1",
            quality_score=0.9
        ))
        dataset.add_example(TrainingExample(
            input_text="test2",
            output_text="test2",
            quality_score=0.5
        ))
        
        # Filter by quality
        filtered = dataset.filter_by_quality(min_score=0.7)
        assert len(filtered) == 1


class TestQualityMetrics:
    """Test QualityMetrics model"""
    
    def test_metrics_creation(self):
        """Test creating quality metrics"""
        metrics = QualityMetrics(
            overall_score=0.85,
            relevance_score=0.9,
            coherence_score=0.8,
            completeness_score=0.85,
            is_acceptable=True
        )
        
        assert metrics.overall_score == 0.85
        assert metrics.is_acceptable is True
    
    def test_metrics_validation(self):
        """Test metrics validates scores"""
        # All scores should be between 0 and 1
        with pytest.raises(Exception):
            QualityMetrics(overall_score=1.5)


class TestQualityReport:
    """Test QualityReport model"""
    
    def test_report_creation(self):
        """Test creating quality report"""
        report = QualityReport(
            overall_score=0.85,
            total_examples=100,
            acceptable_examples=85
        )
        
        assert report.overall_score == 0.85
        assert report.total_examples == 100
    
    def test_acceptance_rate(self):
        """Test acceptance rate calculation"""
        report = QualityReport(
            total_examples=100,
            acceptable_examples=75
        )
        
        assert report.acceptance_rate == 0.75
    
    def test_passed_property(self):
        """Test passed property"""
        # High score should pass
        report1 = QualityReport(overall_score=0.9)
        assert report1.passed is True
        
        # Low score should fail
        report2 = QualityReport(overall_score=0.5)
        assert report2.passed is False


class TestTextChunk:
    """Test TextChunk model"""
    
    def test_chunk_creation(self):
        """Test creating text chunk"""
        chunk = TextChunk(
            text="This is a chunk",
            chunk_index=0,
            start_char=0,
            end_char=15
        )
        
        assert chunk.text == "This is a chunk"
        assert chunk.chunk_index == 0
    
    def test_chunk_validation(self):
        """Test chunk validates end_char >= start_char"""
        # Valid chunk
        chunk = TextChunk(
            text="test",
            start_char=0,
            end_char=4
        )
        assert chunk.end_char == 4
        
        # Invalid chunk (end < start)
        with pytest.raises(Exception):
            TextChunk(
                text="test",
                start_char=10,
                end_char=5
            )
