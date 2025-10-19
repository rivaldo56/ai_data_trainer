"""
Pytest configuration and fixtures
"""

import pytest
import asyncio
from pathlib import Path


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_text():
    """Sample text for testing"""
    return """
    Machine learning is a subset of artificial intelligence that focuses on 
    developing systems that can learn and improve from experience without being 
    explicitly programmed. It uses algorithms to parse data, learn from it, 
    and make predictions or decisions.
    """


@pytest.fixture
def sample_document():
    """Sample document for testing"""
    from training_data_bot.models import Document, DocumentType
    
    return Document(
        name="test_doc.txt",
        content="This is a test document with some content.",
        type=DocumentType.TEXT,
        source="test_source",
        metadata={"test": True}
    )


@pytest.fixture
def temp_dir(tmp_path):
    """Create temporary directory for tests"""
    return tmp_path


@pytest.fixture
def sample_pdf_path(temp_dir):
    """Create a sample PDF file path"""
    pdf_path = temp_dir / "test.pdf"
    # Note: This is just a path, actual PDF creation would require pypdf or similar
    return pdf_path


@pytest.fixture
def mock_api_key(monkeypatch):
    """Mock API key for testing"""
    monkeypatch.setenv("GEMINI_API_KEY", "test_api_key_12345")
    return "test_api_key_12345"
