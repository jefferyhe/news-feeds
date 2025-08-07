"""Unit tests for summarizer service."""

import pytest
from unittest.mock import Mock, patch
from app.services.summarizer import Summarizer


class TestSummarizer:
    """Test cases for Summarizer."""
    
    @pytest.fixture
    def summarizer(self) -> Summarizer:
        """Create a Summarizer instance for testing."""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            return Summarizer()
    
    @patch('app.services.summarizer.OpenAI')
    def test_summarize_success(self, mock_openai, summarizer: Summarizer) -> None:
        """Test successful article summarization."""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "This is a test summary of the news articles."
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        articles = [
            {
                "title": "Test Article 1",
                "description": "Test description 1",
                "url": "https://example.com/1",
                "source": "Test Source",
                "published_at": "2025-01-01T10:00:00Z"
            },
            {
                "title": "Test Article 2",
                "description": "Test description 2",
                "url": "https://example.com/2",
                "source": "Test Source",
                "published_at": "2025-01-01T11:00:00Z"
            }
        ]
        
        summary = summarizer.summarize(articles)
        
        assert summary == "This is a test summary of the news articles."
    
    @patch('app.services.summarizer.OpenAI')
    def test_summarize_empty_articles(self, mock_openai, summarizer: Summarizer) -> None:
        """Test summarization with empty articles list."""
        summary = summarizer.summarize([])
        
        assert summary is None
    
    @patch('app.services.summarizer.OpenAI')
    def test_summarize_api_error(self, mock_openai, summarizer: Summarizer) -> None:
        """Test summarization when OpenAI API fails."""
        # Mock OpenAI API error
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")
        
        articles = [
            {
                "title": "Test Article",
                "description": "Test description",
                "url": "https://example.com",
                "source": "Test Source",
                "published_at": "2025-01-01T10:00:00Z"
            }
        ]
        
        summary = summarizer.summarize(articles)
        
        assert summary is None
    
    @patch('app.services.summarizer.OpenAI')
    def test_summarize_empty_response(self, mock_openai, summarizer: Summarizer) -> None:
        """Test summarization when OpenAI returns empty response."""
        # Mock OpenAI response with empty content
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = None
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        articles = [
            {
                "title": "Test Article",
                "description": "Test description",
                "url": "https://example.com",
                "source": "Test Source",
                "published_at": "2025-01-01T10:00:00Z"
            }
        ]
        
        summary = summarizer.summarize(articles)
        
        assert summary is None
    
    def test_format_articles_for_summarization(self, summarizer: Summarizer) -> None:
        """Test formatting articles for summarization prompt."""
        articles = [
            {
                "title": "Test Article 1",
                "description": "Test description 1",
                "url": "https://example.com/1",
                "source": "Test Source 1",
                "published_at": "2025-01-01T10:00:00Z"
            },
            {
                "title": "Test Article 2",
                "description": "",
                "url": "https://example.com/2",
                "source": "",
                "published_at": "2025-01-01T11:00:00Z"
            }
        ]
        
        formatted = summarizer._format_articles_for_summarization(articles)
        
        assert "Article 1:" in formatted
        assert "Title: Test Article 1" in formatted
        assert "Description: Test description 1" in formatted
        assert "Source: Test Source 1" in formatted
        assert "URL: https://example.com/1" in formatted
        assert "Article 2:" in formatted
        assert "Title: Test Article 2" in formatted
        assert "Description:" not in formatted  # Empty description should be skipped
        assert "Source:" not in formatted  # Empty source should be skipped 