"""
Tests for Gemini AI Client
"""

import pytest
from unittest.mock import AsyncMock, Mock, patch
from training_data_bot.ai import AIClient, RateLimiter, TokenCounter
from training_data_bot.core.exceptions import AIClientError


@pytest.fixture
def mock_gemini():
    """Mock Gemini API"""
    with patch('training_data_bot.ai.genai') as mock:
        yield mock


@pytest.fixture
async def ai_client():
    """Create AI client for testing"""
    with patch.dict('os.environ', {'GEMINI_API_KEY': 'test_key'}):
        from training_data_bot.ai import AIClient
        client = AIClient(api_key='test_key', model='gemini-2.0-flash-exp')
        yield client
        await client.close()


class TestRateLimiter:
    """Test rate limiter"""
    
    @pytest.mark.asyncio
    async def test_rate_limiter_allows_calls(self):
        """Test that rate limiter allows calls within limit"""
        limiter = RateLimiter(calls_per_minute=60)
        
        # Should allow first call
        await limiter.acquire()
        assert len(limiter.calls) == 1
    
    @pytest.mark.asyncio
    async def test_rate_limiter_tracks_calls(self):
        """Test that rate limiter tracks multiple calls"""
        limiter = RateLimiter(calls_per_minute=60)
        
        # Make multiple calls
        for _ in range(5):
            await limiter.acquire()
        
        assert len(limiter.calls) == 5


class TestTokenCounter:
    """Test token counter"""
    
    def test_token_counter_initialization(self):
        """Test counter starts at zero"""
        counter = TokenCounter()
        assert counter.total_input_tokens == 0
        assert counter.total_output_tokens == 0
        assert counter.total_calls == 0
    
    def test_token_counter_adds_usage(self):
        """Test adding token usage"""
        counter = TokenCounter()
        counter.add_usage(100, 50)
        
        assert counter.total_input_tokens == 100
        assert counter.total_output_tokens == 50
        assert counter.total_calls == 1
    
    def test_token_counter_get_stats(self):
        """Test getting statistics"""
        counter = TokenCounter()
        counter.add_usage(100, 50)
        counter.add_usage(200, 100)
        
        stats = counter.get_stats()
        assert stats['total_calls'] == 2
        assert stats['total_input_tokens'] == 300
        assert stats['total_output_tokens'] == 150
        assert stats['total_tokens'] == 450


class TestAIClient:
    """Test AI Client"""
    
    @pytest.mark.asyncio
    async def test_client_initialization(self, mock_gemini):
        """Test client initializes correctly"""
        client = AIClient(api_key='test_key', model='gemini-2.0-flash-exp')
        
        assert client.api_key == 'test_key'
        assert client.model_name == 'gemini-2.0-flash-exp'
        assert client.rate_limiter is not None
        assert client.token_counter is not None
    
    @pytest.mark.asyncio
    async def test_client_requires_api_key(self, mock_gemini):
        """Test that client requires API key"""
        with pytest.raises(AIClientError):
            AIClient(api_key=None)
    
    @pytest.mark.asyncio
    async def test_generate_completion_validates_input(self, mock_gemini):
        """Test that empty prompts are rejected"""
        client = AIClient(api_key='test_key')
        
        with pytest.raises(AIClientError):
            await client.generate_completion("")
    
    @pytest.mark.asyncio
    async def test_usage_stats(self, mock_gemini):
        """Test getting usage statistics"""
        client = AIClient(api_key='test_key')
        
        # Add some usage
        client.token_counter.add_usage(100, 50)
        
        stats = client.get_usage_stats()
        assert stats['total_calls'] == 1
        assert stats['total_tokens'] == 150
    
    @pytest.mark.asyncio
    async def test_reset_usage_stats(self, mock_gemini):
        """Test resetting usage statistics"""
        client = AIClient(api_key='test_key')
        
        # Add usage
        client.token_counter.add_usage(100, 50)
        
        # Reset
        client.reset_usage_stats()
        
        stats = client.get_usage_stats()
        assert stats['total_calls'] == 0
        assert stats['total_tokens'] == 0
