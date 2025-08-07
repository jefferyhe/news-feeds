"""Service for summarizing news articles using OpenAI."""

import logging
from typing import List, Dict, Any, Optional
from openai import OpenAI
import os
from datetime import datetime
import pytz

logger = logging.getLogger(__name__)

SUMMARIZATION_PROMPT = """
You are a news summarizer. Create a concise, engaging summary of the provided news articles.

Requirements:
- Keep the summary under 200 words
- Include the most important headlines and key points
- Maintain a neutral, informative tone
- Group related stories together
- Include source attribution when relevant
- Make it engaging and easy to read
- Format for plain text display (NO markdown, NO HTML)
- Use clear section headers with emojis
- Number articles clearly
- DO NOT use any HTML tags like <b>, <i>, <strong>, etc.
- DO NOT use markdown formatting like **bold** or *italic*

Format the summary as a well-structured digest with clear sections using only plain text and emojis. Use simple formatting like "Article 1:", "Key Point:", etc.
"""


class Summarizer:
    """Summarize news articles using OpenAI GPT-3.5-turbo."""
    
    def __init__(self) -> None:
        """Initialize the summarizer."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=api_key)
    
    def summarize(self, articles: List[Dict[str, Any]], user_language: str = 'en') -> Optional[str]:
        """
        Summarize a list of news articles.
        
        Args:
            articles: List of article dictionaries with title, description, url, source
            user_language: User's preferred language ('en' or 'zh')
            
        Returns:
            Summarized text with timestamp or None if summarization fails
        """
        if not articles:
            logger.warning("No articles provided for summarization")
            return None
        
        try:
            # Prepare articles text
            articles_text = self._format_articles_for_summarization(articles)
            
            # Adjust prompt based on language
            language_instruction = ""
            if user_language == 'zh':
                language_instruction = "\n\nIMPORTANT: Respond in Chinese (Simplified Chinese characters)."
            else:
                language_instruction = "\n\nIMPORTANT: Respond in English."
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": SUMMARIZATION_PROMPT + language_instruction},
                    {"role": "user", "content": f"Please summarize these news articles:\n\n{articles_text}"}
                ],
                temperature=0.3,
                max_tokens=400
            )
            
            summary = response.choices[0].message.content
            if not summary:
                logger.error("Empty summary response from OpenAI")
                return None
            
            # Add timestamp and format for Telegram
            formatted_summary = self._format_for_telegram(summary.strip(), user_language)
            return formatted_summary
            
        except Exception as e:
            logger.error(f"Error summarizing articles: {e}")
            return None
    
    def _format_for_telegram(self, summary: str, user_language: str = 'en') -> str:
        """
        Format the summary for Telegram display with timestamp.
        
        Args:
            summary: Raw summary text
            user_language: User's preferred language
            
        Returns:
            Formatted summary with timestamp
        """
        # Get current timestamp
        timezone = pytz.timezone('UTC')
        current_time = datetime.now(timezone)
        
        if user_language == 'zh':
            timestamp = current_time.strftime('%Y年%m月%d日 %H:%M UTC')
            header = f"📰 新闻摘要\n⏰ {timestamp}\n"
            footer = "\n" + "="*30 + "\n📱 PromptPush 为您推送"
        else:
            timestamp = current_time.strftime('%Y-%m-%d %H:%M UTC')
            header = f"📰 News Digest\n⏰ {timestamp}\n"
            footer = "\n" + "="*30 + "\n📱 Powered by PromptPush"
        
        # Remove any remaining markdown formatting
        clean_summary = self._remove_markdown(summary)
        
        return header + "\n" + clean_summary + footer
    
    def _remove_markdown(self, text: str) -> str:
        """
        Remove markdown and HTML formatting from text for plain text display.
        
        Args:
            text: Text that may contain markdown or HTML
            
        Returns:
            Clean text without markdown or HTML
        """
        import re
        
        # Remove HTML tags first
        text = re.sub(r'<[^>]+>', '', text)  # Remove any HTML tags
        
        # Remove bold and italic formatting
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # **bold**
        text = re.sub(r'\*(.*?)\*', r'\1', text)      # *italic*
        text = re.sub(r'__(.*?)__', r'\1', text)      # __bold__
        text = re.sub(r'_(.*?)_', r'\1', text)        # _italic_
        
        # Remove links formatting but keep the text
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # [text](url)
        
        # Remove code formatting
        text = re.sub(r'`([^`]+)`', r'\1', text)      # `code`
        text = re.sub(r'```[^`]*```', '', text)       # ```code blocks```
        
        # Clean up any double spaces
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def _format_articles_for_summarization(self, articles: List[Dict[str, Any]]) -> str:
        """
        Format articles for summarization prompt.
        
        Args:
            articles: List of article dictionaries
            
        Returns:
            Formatted string for summarization
        """
        formatted_articles = []
        
        for i, article in enumerate(articles, 1):
            title = article.get("title", "").strip()
            description = article.get("description", "").strip()
            source = article.get("source", "").strip()
            url = article.get("url", "").strip()
            published_at = article.get("publishedAt", "").strip()
            
            article_text = f"Article {i}:\n"
            article_text += f"Title: {title}\n"
            
            if description:
                article_text += f"Description: {description}\n"
            
            if source:
                article_text += f"Source: {source}\n"
            
            if published_at:
                article_text += f"Published: {published_at}\n"
            
            if url:
                article_text += f"URL: {url}\n"
            
            article_text += "-" * 50
            formatted_articles.append(article_text)
        
        return "\n\n".join(formatted_articles) 