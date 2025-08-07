"""Database models for PromptPush MVP."""

import json
from datetime import datetime
from typing import List, Optional
from sqlmodel import Field, SQLModel, Column
from sqlalchemy import Text


class Preferences(SQLModel, table=True):
    """User preferences for news push notifications."""
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    telegram_id: str = Field(index=True)
    topics_json: str = Field(sa_column=Column(Text), default="[]")
    frequency: str = Field()  # "every_minute", "hourly", "daily", "weekly"
    trigger_time: str = Field()  # "HH:MM" format
    max_items: int = Field(default=5)
    language: str = Field(default="en")  # "en" for English, "zh" for Chinese
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    @property
    def topics(self) -> List[str]:
        """Get topics as a list."""
        try:
            return json.loads(self.topics_json)
        except (json.JSONDecodeError, TypeError):
            return []
    
    @topics.setter
    def topics(self, value: List[str]) -> None:
        """Set topics from a list."""
        self.topics_json = json.dumps(value)


class PromptRequest(SQLModel):
    """Request model for setting preferences via natural language."""
    
    user_id: str
    telegram_id: str
    prompt: str


class PromptResponse(SQLModel):
    """Response model for prompt parsing."""
    
    success: bool
    message: str
    preferences: Optional[Preferences] = None 