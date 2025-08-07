"""Service for fetching news articles from NewsAPI."""

import logging
from typing import List, Dict, Any, Optional
import httpx
import os
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class NewsFetcher:
    """Fetch news articles from NewsAPI."""
    
    def __init__(self) -> None:
        """Initialize the news fetcher."""
        api_key = os.getenv("NEWSAPI_KEY")
        if not api_key:
            raise ValueError("NEWSAPI_KEY environment variable is required")
        
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2"
    
    def fetch_articles(self, topics: List[str], max_items: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch news articles for given topics.
        
        Args:
            topics: List of news topics to search for
            max_items: Maximum number of articles to return
            
        Returns:
            List of article dictionaries
        """
        articles = []
        
        for topic in topics:
            try:
                topic_articles = self._fetch_topic_articles(topic, max_items)
                articles.extend(topic_articles)
                
                # Limit total articles
                if len(articles) >= max_items:
                    articles = articles[:max_items]
                    break
                    
            except Exception as e:
                logger.error(f"Error fetching articles for topic '{topic}': {e}")
                continue
        
        return articles[:max_items]
    
    def _fetch_topic_articles(self, topic: str, max_items: int) -> List[Dict[str, Any]]:
        """
        Fetch articles for a specific topic.
        
        Args:
            topic: News topic to search for
            max_items: Maximum number of articles to return
            
        Returns:
            List of article dictionaries
        """
        # Calculate date range (last 7 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        params = {
            "q": topic,
            "apiKey": self.api_key,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": min(max_items, 20),  # API limit
            "from": start_date.strftime("%Y-%m-%d"),
            "to": end_date.strftime("%Y-%m-%d")
        }
        
        with httpx.Client() as client:
            response = client.get(f"{self.base_url}/everything", params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("status") != "ok":
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []
            
            articles = data.get("articles", [])
            
            # Process articles
            processed_articles = []
            for article in articles:
                processed_article = {
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "source": article.get("source", {}).get("name", ""),
                    "published_at": article.get("publishedAt", ""),
                    "topic": topic
                }
                processed_articles.append(processed_article)
            
            return processed_articles[:max_items]
    
    def fetch_articles_sync(self, topics: List[str], max_items: int = 5) -> List[Dict[str, Any]]:
        """
        Synchronous version of fetch_articles for use in scheduler.
        
        Args:
            topics: List of news topics to search for
            max_items: Maximum number of articles to return
            
        Returns:
            List of article dictionaries
        """
        articles = []
        
        for topic in topics:
            try:
                topic_articles = self._fetch_topic_articles_sync(topic, max_items)
                articles.extend(topic_articles)
                
                # Limit total articles
                if len(articles) >= max_items:
                    articles = articles[:max_items]
                    break
                    
            except Exception as e:
                logger.error(f"Error fetching articles for topic '{topic}': {e}")
                continue
        
        return articles[:max_items]
    
    def _fetch_topic_articles_sync(self, topic: str, max_items: int) -> List[Dict[str, Any]]:
        """
        Synchronous version of _fetch_topic_articles.
        
        Args:
            topic: News topic to search for
            max_items: Maximum number of articles to return
            
        Returns:
            List of article dictionaries
        """
        # Calculate date range (last 7 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        params = {
            "q": topic,
            "apiKey": self.api_key,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": min(max_items, 20),  # API limit
            "from": start_date.strftime("%Y-%m-%d"),
            "to": end_date.strftime("%Y-%m-%d")
        }
        
        with httpx.Client() as client:
            response = client.get(f"{self.base_url}/everything", params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get("status") != "ok":
                logger.error(f"NewsAPI error: {data.get('message', 'Unknown error')}")
                return []
            
            articles = data.get("articles", [])
            
            # Process articles
            processed_articles = []
            for article in articles:
                processed_article = {
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "source": article.get("source", {}).get("name", ""),
                    "published_at": article.get("publishedAt", ""),
                    "topic": topic
                }
                processed_articles.append(processed_article)
            
            return processed_articles[:max_items] 