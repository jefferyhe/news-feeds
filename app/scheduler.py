"""Scheduler for running news push jobs at specified times."""

import logging
from datetime import datetime
from typing import List
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlmodel import Session, select
from app.database import engine
from app.models import Preferences
from app.services.news_fetcher import NewsFetcher
from app.services.summarizer import Summarizer
from app.services.telegram_push import TelegramPush

logger = logging.getLogger(__name__)


class NewsScheduler:
    """Schedule and execute news push jobs."""
    
    def __init__(self) -> None:
        """Initialize the scheduler."""
        self.scheduler = BackgroundScheduler()
        self.news_fetcher = NewsFetcher()
        self.summarizer = Summarizer()
        self.telegram_push = TelegramPush()
        
    def start(self) -> None:
        """Start the scheduler."""
        if not self.scheduler.running:
            self.scheduler.start()
            
            # Add the job that runs every minute
            self.scheduler.add_job(
                self._check_and_send_news,
                CronTrigger(minute="*"),
                id="news_checker",
                name="Check and send news every minute"
            )
            
            logger.info("News scheduler started")
    
    def stop(self) -> None:
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            logger.info("News scheduler shutdown")
    
    def _check_and_send_news(self) -> None:
        """Check for preferences that should trigger now and send news."""
        try:
            current_time = datetime.now()
            current_time_str = current_time.strftime("%H:%M")
            current_weekday = current_time.strftime("%A").lower()
            
            with Session(engine) as session:
                # Get all preferences
                statement = select(Preferences)
                preferences = session.exec(statement).all()
                
                for preference in preferences:
                    if self._should_send_now(preference, current_time_str, current_weekday):
                        self._send_news_for_preference(preference)
                        
        except Exception as e:
            logger.error(f"Error in news check job: {e}")
    
    def _should_send_now(self, preference: Preferences, current_time: str, current_weekday: str) -> bool:
        """
        Check if news should be sent for this preference at the current time.
        
        Args:
            preference: User preference
            current_time: Current time in HH:MM format
            current_weekday: Current weekday name
            
        Returns:
            True if news should be sent now
        """
        # Check frequency
        if preference.frequency == "every_minute":
            # Send every minute regardless of trigger_time
            return True
        elif preference.frequency == "hourly":
            # Send every hour at the specified minute (e.g., XX:00, XX:15, etc.)
            target_minute = preference.trigger_time.split(":")[1]
            current_minute = current_time.split(":")[1]
            return target_minute == current_minute
        elif preference.frequency == "daily":
            # Check if time matches exactly
            return preference.trigger_time == current_time
        elif preference.frequency == "weekly":
            # For weekly, check time matches (could add day logic later)
            return preference.trigger_time == current_time
        
        return False
    
    def _send_news_for_preference(self, preference: Preferences) -> None:
        """
        Send news for a specific preference.
        
        Args:
            preference: User preference to send news for
        """
        try:
            logger.info(f"Sending news for user {preference.user_id}")
            
            # Fetch articles
            articles = self.news_fetcher.fetch_articles_sync(
                topics=preference.topics,
                max_items=preference.max_items
            )
            
            if not articles:
                logger.warning(f"No articles found for user {preference.user_id}")
                return
            
            # Summarize articles with user's language preference
            summary = self.summarizer.summarize(articles, preference.language)
            
            if not summary:
                logger.error(f"Failed to summarize articles for user {preference.user_id}")
                return
            
            # Send via Telegram (summary is already formatted with timestamp)
            success = self.telegram_push.push(preference.telegram_id, summary)
            
            if success:
                logger.info(f"News sent successfully to user {preference.user_id}")
            else:
                logger.error(f"Failed to send news to user {preference.user_id}")
                
        except Exception as e:
            logger.error(f"Error sending news for user {preference.user_id}: {e}")
    
    def _format_news_message(self, summary: str, frequency: str) -> str:
        """
        Format the news message for Telegram.
        [DEPRECATED: Now handled by summarizer with timestamps]
        
        Args:
            summary: News summary text
            frequency: Frequency of the digest
            
        Returns:
            Formatted message
        """
        # This method is now deprecated as formatting is handled by the summarizer
        return summary
    
    def shutdown(self) -> None:
        """Shutdown the scheduler."""
        self.scheduler.shutdown()
        logger.info("News scheduler shutdown")


# Global scheduler instance
scheduler: NewsScheduler = None


def start_scheduler() -> None:
    """Start the global scheduler instance."""
    global scheduler
    if scheduler is None:
        scheduler = NewsScheduler()


def stop_scheduler() -> None:
    """Stop the global scheduler instance."""
    global scheduler
    if scheduler is not None:
        scheduler.shutdown()
        scheduler = None 