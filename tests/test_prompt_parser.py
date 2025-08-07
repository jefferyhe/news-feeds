"""Unit tests for prompt parser service."""

import pytest
from unittest.mock import Mock, patch
from app.services.prompt_parser import PromptParser


class TestPromptParser:
    """Test cases for PromptParser."""
    
    @pytest.fixture
    def parser(self) -> PromptParser:
        """Create a PromptParser instance for testing."""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            return PromptParser()
    
    @patch('app.services.prompt_parser.OpenAI')
    def test_parse_prompt_success(self, mock_openai, parser: PromptParser) -> None:
        """Test successful prompt parsing."""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "topics": ["technology", "AI"],
            "frequency": "daily",
            "trigger_time": "09:00",
            "max_items": 5
        }
        '''
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        result = parser.parse_prompt("Send me daily tech news at 9am")
        
        assert result is not None
        assert result["topics"] == ["technology", "AI"]
        assert result["frequency"] == "daily"
        assert result["trigger_time"] == "09:00"
        assert result["max_items"] == 5
    
    @patch('app.services.prompt_parser.OpenAI')
    def test_parse_prompt_invalid_json(self, mock_openai, parser: PromptParser) -> None:
        """Test prompt parsing with invalid JSON response."""
        # Mock OpenAI response with invalid JSON
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "This is not JSON"
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        result = parser.parse_prompt("Send me tech news")
        
        assert result is None
    
    @patch('app.services.prompt_parser.OpenAI')
    def test_parse_prompt_missing_fields(self, mock_openai, parser: PromptParser) -> None:
        """Test prompt parsing with missing required fields."""
        # Mock OpenAI response with missing fields
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "topics": ["technology"],
            "frequency": "daily"
        }
        '''
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        result = parser.parse_prompt("Send me tech news")
        
        assert result is None
    
    @patch('app.services.prompt_parser.OpenAI')
    def test_parse_prompt_api_error(self, mock_openai, parser: PromptParser) -> None:
        """Test prompt parsing when OpenAI API fails."""
        # Mock OpenAI API error
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")
        
        result = parser.parse_prompt("Send me tech news")
        
        assert result is None
    
    @patch('app.services.prompt_parser.OpenAI')
    def test_create_preferences_success(self, mock_openai, parser: PromptParser) -> None:
        """Test creating preferences object from prompt."""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = '''
        {
            "topics": ["technology", "AI"],
            "frequency": "daily",
            "trigger_time": "09:00",
            "max_items": 5
        }
        '''
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        preferences = parser.create_preferences(
            user_id="user123",
            telegram_id="chat456",
            prompt="Send me daily tech news at 9am"
        )
        
        assert preferences is not None
        assert preferences.user_id == "user123"
        assert preferences.telegram_id == "chat456"
        assert preferences.topics == ["technology", "AI"]
        assert preferences.frequency == "daily"
        assert preferences.trigger_time == "09:00"
        assert preferences.max_items == 5
    
    @patch('app.services.prompt_parser.OpenAI')
    def test_create_preferences_parse_failure(self, mock_openai, parser: PromptParser) -> None:
        """Test creating preferences when parsing fails."""
        # Mock OpenAI API error
        mock_openai.return_value.chat.completions.create.side_effect = Exception("API Error")
        
        preferences = parser.create_preferences(
            user_id="user123",
            telegram_id="chat456",
            prompt="Send me tech news"
        )
        
        assert preferences is None 