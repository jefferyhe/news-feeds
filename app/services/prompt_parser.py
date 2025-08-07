"""Service for parsing natural language prompts into structured preferences."""

import json
import logging
from typing import Dict, Any, Optional
from openai import OpenAI
import os
from app.models import Preferences

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
You are a news preference parser. Convert natural language requests into structured JSON format.

Input: A natural language sentence describing news preferences
Output: JSON with the following structure:
{
    "topics": ["topic1", "topic2"],
    "frequency": "every_minute" or "hourly" or "daily" or "weekly",
    "trigger_time": "HH:MM" (24-hour format),
    "max_items": number (1-10)
}

Rules:
- ALWAYS extract at least one topic from the prompt - be generous in topic extraction
- Topics can be: technology, AI, politics, sports, business, science, health, entertainment, world news, etc.
- If user mentions "tech", include both "technology" and any specific tech topics
- If user mentions "AI", include "artificial intelligence", "machine learning", "AI"
- Determine frequency from words like "every minute", "hourly", "daily", "every day", "weekly", "every week"
- Extract time from phrases like "at 9am", "9:00", "morning" (08:00), "evening" (18:00)
- Default to "daily" and "09:00" if not specified
- Default max_items to 5 if not specified
- NEVER return empty topics array - always extract something relevant

Examples:
- "tech news" → ["technology", "AI", "software"]
- "business updates" → ["business", "finance", "economy"]
- "world news" → ["world news", "politics", "international"]
"""


class PromptParser:
    """Parse natural language prompts into structured preferences."""
    
    def __init__(self) -> None:
        """Initialize the prompt parser."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = OpenAI(api_key=api_key)
    
    def parse_prompt(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Parse a natural language prompt into structured preferences.
        
        Args:
            prompt: Natural language description of news preferences
            
        Returns:
            Dictionary with parsed preferences or None if parsing fails
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            if not content:
                logger.error("Empty response from OpenAI")
                return None
            
            # Extract JSON from response
            try:
                # Find JSON in the response
                start_idx = content.find('{')
                end_idx = content.rfind('}') + 1
                if start_idx == -1 or end_idx == 0:
                    logger.error("No JSON found in response")
                    return None
                
                json_str = content[start_idx:end_idx]
                parsed = json.loads(json_str)
                
                # Validate required fields
                required_fields = ["topics", "frequency", "trigger_time", "max_items"]
                for field in required_fields:
                    if field not in parsed:
                        logger.error(f"Missing required field: {field}")
                        return None
                
                return parsed
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON: {e}")
                return None
                
        except Exception as e:
            logger.error(f"Error parsing prompt: {e}")
            return None
    
    def create_preferences(self, user_id: str, telegram_id: str, prompt: str) -> Optional[Preferences]:
        """
        Create Preferences object from natural language prompt.
        
        Args:
            user_id: User identifier
            telegram_id: Telegram chat ID
            prompt: Natural language description
            
        Returns:
            Preferences object or None if parsing fails
        """
        parsed = self.parse_prompt(prompt)
        if not parsed:
            return None
        
        # Create preferences and explicitly set topics using the property setter
        preferences = Preferences(
            user_id=user_id,
            telegram_id=telegram_id,
            frequency=parsed["frequency"],
            trigger_time=parsed["trigger_time"],
            max_items=parsed["max_items"]
        )
        
        # Set topics using the property setter to ensure JSON conversion
        preferences.topics = parsed["topics"]
        
        return preferences 