"""Unit tests for news fetcher service."""

import pytest
from unittest.mock import Mock, patch
from app.services.news_fetcher import NewsFetcher


class TestNewsFetcher:
    """Test cases for NewsFetcher."""
    
    @pytest.fixture
    def fetcher(self) -> NewsFetcher:
        """Create a NewsFetcher instance for testing."""
        with patch.dict('os.environ', {'NEWSAPI_KEY': 'test-key'}):
            return NewsFetcher()
    
    @patch('app.services.news_fetcher.httpx.Client')
    def test_fetch_articles_sync_success(self, mock_client, fetcher: NewsFetcher) -> None:
        """Test successful article fetching."""
        # Mock HTTP response
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "ok",
            "articles": [
                {
                    "title": "Test Article 1",
                    "description": "Test description 1",
                    "url": "https://example.com/1",
                    "source": {"name": "Test Source"},
                    "publishedAt": "2025-01-01T10:00:00Z"
                },
                {
                    "title": "Test Article 2",
                    "description": "Test description 2",
                    "url": "https://example.com/2",
                    "source": {"name": "Test Source"},
                    "publishedAt": "2025-01-01T11:00:00Z"
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_client.return_value.__enter__.return_value.get.return_value = mock_response
        
        articles = fetcher.fetch_articles_sync(["technology"], max_items=2)
        
        assert len(articles) == 2
        assert articles[0]["title"] == "Test Article 1"
        assert articles[0]["topic"] == "technology"
        assert articles[1]["title"] == "Test Article 2"
    
    @patch('app.services.news_fetcher.httpx.Client')
    def test_fetch_articles_sync_api_error(self, mock_client, fetcher: NewsFetcher) -> None:
        """Test article fetching when NewsAPI returns error."""
        # Mock HTTP response with API error
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "error",
            "message": "API key invalid"
        }
        mock_response.raise_for_status.return_value = None
        mock_client.return_value.__enter__.return_value.get.return_value = mock_response
        
        articles = fetcher.fetch_articles_sync(["technology"])
        
        assert articles == []
    
    @patch('app.services.news_fetcher.httpx.Client')
    def test_fetch_articles_sync_http_error(self, mock_client, fetcher: NewsFetcher) -> None:
        """Test article fetching when HTTP request fails."""
        # Mock HTTP error
        mock_client.return_value.__enter__.return_value.get.side_effect = Exception("HTTP Error")
        
        articles = fetcher.fetch_articles_sync(["technology"])
        
        assert articles == []
    
    @patch('app.services.news_fetcher.httpx.Client')
    def test_fetch_articles_sync_multiple_topics(self, mock_client, fetcher: NewsFetcher) -> None:
        """Test fetching articles for multiple topics."""
        # Mock HTTP response
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "ok",
            "articles": [
                {
                    "title": "Test Article",
                    "description": "Test description",
                    "url": "https://example.com",
                    "source": {"name": "Test Source"},
                    "publishedAt": "2025-01-01T10:00:00Z"
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_client.return_value.__enter__.return_value.get.return_value = mock_response
        
        articles = fetcher.fetch_articles_sync(["technology", "AI"], max_items=3)
        
        # Should get articles for both topics
        assert len(articles) == 2
        assert articles[0]["topic"] == "technology"
        assert articles[1]["topic"] == "AI"
    
    @patch('app.services.news_fetcher.httpx.Client')
    def test_fetch_articles_sync_respects_max_items(self, mock_client, fetcher: NewsFetcher) -> None:
        """Test that max_items limit is respected."""
        # Mock HTTP response with many articles
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "ok",
            "articles": [
                {
                    "title": f"Test Article {i}",
                    "description": f"Test description {i}",
                    "url": f"https://example.com/{i}",
                    "source": {"name": "Test Source"},
                    "publishedAt": "2025-01-01T10:00:00Z"
                }
                for i in range(10)
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_client.return_value.__enter__.return_value.get.return_value = mock_response
        
        articles = fetcher.fetch_articles_sync(["technology"], max_items=3)
        
        assert len(articles) == 3
    
    def test_fetch_articles_empty_topics(self, fetcher: NewsFetcher) -> None:
        """Test fetching articles with empty topics list."""
        articles = fetcher.fetch_articles_sync([])
        
        assert articles == [] 