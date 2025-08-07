"""Service for sending push notifications via Telegram Bot API."""

import logging
from typing import Optional, List, Dict, Any
import httpx
import os
import re
from sqlmodel import Session, select
from app.database import engine
from app.models import Preferences

logger = logging.getLogger(__name__)


class TelegramPush:
    """Send push notifications via Telegram Bot API."""
    
    def __init__(self) -> None:
        """Initialize the Telegram push service."""
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not self.bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
        
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def _detect_language(self, text: str) -> str:
        """
        Detect if text is Chinese or English.
        
        Args:
            text: Text to analyze
            
        Returns:
            'zh' for Chinese, 'en' for English (default)
        """
        # Count Chinese characters (simplified and traditional)
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
        total_chars = len(re.sub(r'\s+', '', text))
        
        # If more than 30% are Chinese characters, consider it Chinese
        if total_chars > 0 and (chinese_chars / total_chars) > 0.3:
            return 'zh'
        return 'en'

    def push(self, telegram_id: str, message: str) -> bool:
        """
        Send a push notification via Telegram.
        
        Args:
            telegram_id: Telegram chat ID
            message: Message to send
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            logger.info(f"Sending to chat_id: {telegram_id}")
            logger.info(f"Message length: {len(message)}")
            logger.info(f"Message preview: {message[:200]}...")

            payload = {
                "chat_id": telegram_id,
                "text": message
                # parse_mode omitted for plain text (default)
            }

            with httpx.Client() as client:
                response = client.post(f"{self.base_url}/sendMessage", json=payload)
                logger.info(f"Telegram response status: {response.status_code}")
                
                if response.status_code != 200:
                    logger.error(f"Telegram API error: {response.json().get('description', 'Unknown error')}")
                    logger.error(f"Full response: {response.text}")
                    if "chat not found" in response.text:
                        logger.error(f"HINT: User {telegram_id} hasn't started a conversation with the bot yet. They need to send /start to the bot first.")
                    return False
                
                result = response.json()
                if result.get("ok"):
                    logger.info(f"Message sent successfully to {telegram_id}")
                    return True
                else:
                    logger.error(f"Telegram API error: {result.get('description', 'Unknown error')}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False

    async def push_async(self, telegram_id: str, message: str) -> bool:
        """
        Send a push notification via Telegram asynchronously.
        
        Args:
            telegram_id: Telegram chat ID
            message: Message to send
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            payload = {
                "chat_id": telegram_id,
                "text": message
                # parse_mode omitted for plain text (default)
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(f"{self.base_url}/sendMessage", json=payload)
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("ok"):
                        logger.info(f"Message sent successfully to {telegram_id}")
                        return True
                    else:
                        logger.error(f"Telegram API error: {result.get('description', 'Unknown error')}")
                        return False
                else:
                    logger.error(f"Telegram API error: {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False 

    def get_updates(self, offset: Optional[int] = None) -> List[dict]:
        """
        Get updates from Telegram to process incoming messages.
        
        Args:
            offset: Offset for getting updates
            
        Returns:
            List of update objects
        """
        try:
            params = {}
            if offset:
                params['offset'] = offset
                
            with httpx.Client() as client:
                response = client.get(f"{self.base_url}/getUpdates", params=params)
                response.raise_for_status()
                
                result = response.json()
                if result.get("ok"):
                    return result.get("result", [])
                else:
                    logger.error(f"Failed to get updates: {result.get('description', 'Unknown error')}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting Telegram updates: {e}")
            return []
    
    def get_user_preferences_status(self, chat_id: str, user_id: str, user_language: str = 'en') -> str:
        """
        Get user's current news preferences and return formatted status.
        
        Args:
            chat_id: Telegram chat ID
            user_id: User ID in our system
            user_language: User's preferred language ('en' or 'zh')
            
        Returns:
            Formatted status message with current preferences
        """
        try:
            with Session(engine) as session:
                # Try to find preferences by telegram_id first, then by user_id
                preferences = session.exec(
                    select(Preferences).where(Preferences.telegram_id == chat_id)
                ).first()
                
                if not preferences:
                    preferences = session.exec(
                        select(Preferences).where(Preferences.user_id == user_id)
                    ).first()
                
                if not preferences:
                    if user_language == 'zh':
                        return """📊 当前状态

❌ 暂无设置
你还没有设置任何新闻推送偏好。

💡 开始使用:
发送你的偏好，例如：
• "每天早上8点推送科技新闻，最多3条"
• "每周推送AI和股票新闻"

需要帮助？发送 "help" 查看详细说明。"""
                    else:
                        return """📊 Current Status

❌ No Settings Found
You haven't set up any news push preferences yet.

💡 Get Started:
Send your preferences, for example:
• "Daily tech news at 8am, maximum 3 articles"
• "Weekly AI and stock news"

Need help? Send "help" for detailed instructions."""

                # Format the preferences
                topics_list = preferences.topics if preferences.topics else (["未设置"] if user_language == 'zh' else ["Not set"])
                
                if user_language == 'zh':
                    frequency_display = {
                        "every_minute": "每分钟",
                        "hourly": "每小时",
                        "daily": "每天",
                        "weekly": "每周"
                    }.get(preferences.frequency, preferences.frequency)
                    
                    status_msg = f"""📊 当前推送设置

📰 新闻话题:
{', '.join(topics_list)}

⏰ 推送频率: {frequency_display}

🕐 推送时间: {preferences.trigger_time}

🔢 文章数量: {preferences.max_items}条

📅 创建时间: {preferences.created_at.strftime('%Y-%m-%d %H:%M')}
📝 更新时间: {preferences.updated_at.strftime('%Y-%m-%d %H:%M')}

💬 修改设置:
直接发送新的偏好即可覆盖现有设置，例如：
"每天下午6点推送财经新闻，5条"

❓ 需要帮助？发送 "help" """
                else:
                    frequency_display = {
                        "every_minute": "Every Minute",
                        "hourly": "Hourly",
                        "daily": "Daily",
                        "weekly": "Weekly"
                    }.get(preferences.frequency, preferences.frequency)
                    
                    status_msg = f"""📊 Current Push Settings

📰 News Topics:
{', '.join(topics_list)}

⏰ Push Frequency: {frequency_display}

🕐 Push Time: {preferences.trigger_time}

🔢 Article Count: {preferences.max_items} articles

📅 Created: {preferences.created_at.strftime('%Y-%m-%d %H:%M')}
📝 Updated: {preferences.updated_at.strftime('%Y-%m-%d %H:%M')}

💬 Modify Settings:
Send new preferences to override current settings, for example:
"Daily financial news at 6pm, 5 articles"

❓ Need help? Send "help" """
                
                return status_msg
                
        except Exception as e:
            logger.error(f"Error getting user preferences: {e}")
            if user_language == 'zh':
                return f"""❌ 查询出错

无法获取当前设置，请稍后重试。

错误信息: {str(e)}

💡 替代方案:
你可以直接发送新的偏好设置来配置推送。"""
            else:
                return f"""❌ Query Error

Unable to get current settings, please try again later.

Error info: {str(e)}

💡 Alternative:
You can directly send new preference settings to configure push notifications."""

    def process_user_message(self, message_text: str, chat_id: str, user_id: str) -> str:
        """
        Process incoming user message and return a response.
        
        Args:
            message_text: The message text from user
            chat_id: Telegram chat ID
            user_id: User ID in our system
            
        Returns:
            Response message to send back
        """
        # Detect user language
        user_language = self._detect_language(message_text)
        message_lower = message_text.strip().lower()
        
        # Start/welcome commands
        if message_lower in ['/start', 'start', 'hello', 'hi', '你好', '开始']:
            if user_language == 'zh':
                return """🤖 欢迎使用 PromptPush！

我可以帮你设置个性化的新闻推送。

💬 使用方法:
直接发送你的偏好，例如：
• "每天早上8点推送科技新闻，最多3条"
• "每周推送AI和股票新闻"
• "每小时推送金融新闻"

⚡ 即时新闻:
设置偏好后，可以随时发送 "发送新闻" 获得立即推送

🔧 修改偏好:
随时发送新的偏好即可覆盖旧设置

❓ 获取帮助:
发送 "help" 或 "帮助" 查看更多信息"""
            else:
                return """🤖 Welcome to PromptPush!

I can help you set up personalized news push notifications.

💬 How to Use:
Send your preferences directly, for example:
• "Daily tech news at 8am, maximum 3 articles"
• "Weekly AI and stock news"
• "Hourly financial news"

⚡ Instant News:
After setting preferences, send "send news" anytime for immediate delivery

🔧 Modify Preferences:
Send new preferences anytime to override current settings

❓ Get Help:
Send "help" for more information"""

        # Help commands
        elif message_lower in ['help', 'h', '帮助', '帮助我', '帮助一下']:
            if user_language == 'zh':
                return """🆘 PromptPush 帮助

支持的频率:
• 每分钟 (every minute)
• 每小时 (hourly) 
• 每天 (daily)
• 每周 (weekly)

示例命令:
• "每天早上9点推送AI新闻，5条"
• "每周推送科技和金融新闻"
• "每小时推送股票新闻，最多3条"

即时新闻推送:
发送以下任一命令获得立即新闻推送：
• "发送新闻" 或 "推送新闻"
• "给我新闻" 或 "来个新闻"  
• "根据我的偏好发送新闻"
• "立即新闻" 或 "即时新闻"

查看当前设置:
发送以下任一命令查看你的推送偏好：
• "status" 或 "状态"
• "current" 或 "当前设置"
• "settings" 或 "设置"

修改设置:
直接发送新的偏好即可覆盖现有设置

重新开始:
发送 "/start" 查看欢迎信息"""
            else:
                return """🆘 PromptPush Help

Supported Frequencies:
• Every minute
• Hourly 
• Daily
• Weekly

Example Commands:
• "Daily AI news at 9am, 5 articles"
• "Weekly tech and finance news"
• "Hourly stock news, maximum 3 articles"

Instant News Delivery:
Send any of these commands for immediate news push:
• "Send news" or "Get news"
• "Give me news" or "Fetch news"
• "Send news based on my preferences"
• "Instant news" or "News now"

View Current Settings:
Send any of these commands to check your preferences:
• "status"
• "current"
• "settings"

Modify Settings:
Send new preferences directly to override current settings

Start Over:
Send "/start" to see welcome message"""

        # Status commands
        elif message_lower in ['status', '状态', '当前设置', 'current', 'settings', '设置']:
            return self.get_user_preferences_status(chat_id, user_id, user_language)
        
        # One-time news request detection
        elif self._is_onetime_news_request(message_text, user_language):
            return self._handle_onetime_news_request(chat_id, user_id, user_language)
            
        else:
            # Default processing message
            if user_language == 'zh':
                return f"""🔄 正在处理你的偏好...

你发送了: "{message_text}"

我会尝试解析并更新你的推送设置。如果需要帮助，发送 "help"。"""
            else:
                return f"""🔄 Processing your preferences...

You sent: "{message_text}"

I will try to parse and update your push settings. If you need help, send "help".""" 

    def _is_onetime_news_request(self, message_text: str, user_language: str) -> bool:
        """
        Check if the message is requesting a one-time news delivery.
        
        Args:
            message_text: The user's message
            user_language: Detected user language
            
        Returns:
            True if this is a one-time news request
        """
        message_lower = message_text.strip().lower()
        
        # First, exclude messages that are clearly preference settings
        frequency_keywords = ['daily', 'weekly', 'hourly', 'every', 'minute', 'hour', 'day', 'week',
                            '每天', '每周', '每小时', '每分钟', '小时', '天', '周', 'at', 'am', 'pm']
        
        # If message contains frequency keywords, it's likely a preference setting, not a one-time request
        if any(freq in message_lower for freq in frequency_keywords):
            return False
        
        # English patterns for one-time requests
        english_patterns = [
            'send news', 'get news', 'fetch news', 'give me news', 'show me news',
            'one time news', 'onetime news', 'instant news', 'immediate news',
            'news now', 'current news', 'latest news', 'manual news',
            'send me news', 'send me a news', 'get me news', 'fetch me news',
            'based on my', 'based my current', 'using my preferences',
            'according to my', 'with my topics', 'my current topics'
        ]
        
        # Chinese patterns  
        chinese_patterns = [
            '发送新闻', '获取新闻', '推送新闻', '给我新闻', '来个新闻',
            '立即新闻', '即时新闻', '现在新闻', '当前新闻', '最新新闻',
            '手动新闻', '一次性新闻', '临时新闻', '马上新闻',
            '根据我的', '按照我的', '基于我的偏好', '用我的设置',
            '我的话题', '我的偏好', '当前设置'
        ]
        
        # Check for specific patterns
        patterns_to_check = english_patterns if user_language == 'en' else chinese_patterns
        
        return any(pattern in message_lower for pattern in patterns_to_check)
    
    def _handle_onetime_news_request(self, chat_id: str, user_id: str, user_language: str) -> str:
        """
        Handle a one-time news request by triggering immediate news delivery.
        
        Args:
            chat_id: Telegram chat ID
            user_id: User ID in our system  
            user_language: User's preferred language
            
        Returns:
            Response message about the one-time news request
        """
        try:
            from app.database import engine
            from app.models import Preferences
            from sqlmodel import Session, select
            
            # Get user preferences
            with Session(engine) as session:
                preferences = session.exec(
                    select(Preferences).where(Preferences.telegram_id == chat_id)
                ).first()
                
                if not preferences:
                    preferences = session.exec(
                        select(Preferences).where(Preferences.user_id == user_id)
                    ).first()
                
                if not preferences:
                    # No preferences set up
                    if user_language == 'zh':
                        return """❌ 无法发送新闻

你还没有设置任何新闻偏好。请先设置你的新闻偏好，例如：
"每天推送科技新闻，3条"

设置完成后，你就可以说 "发送新闻" 来获得即时新闻推送了！"""
                    else:
                        return """❌ Cannot Send News

You haven't set up any news preferences yet. Please set your preferences first, for example:
"Daily tech news, 3 articles"

Once set up, you can say "send news" to get instant news delivery!"""
                
                # Trigger immediate news delivery
                self._deliver_onetime_news(preferences, user_language)
                
                # Return confirmation message
                topics_list = ', '.join(preferences.topics) if preferences.topics else (
                    '未设置' if user_language == 'zh' else 'Not set'
                )
                
                if user_language == 'zh':
                    return f"""📰 正在发送即时新闻！

📋 话题: {topics_list}
🔢 数量: {preferences.max_items}条
⚡ 状态: 正在获取最新新闻并生成摘要...

你很快就会收到新闻推送！"""
                else:
                    return f"""📰 Sending Instant News!

📋 Topics: {topics_list}
🔢 Count: {preferences.max_items} articles
⚡ Status: Fetching latest news and generating summary...

You'll receive your news push shortly!"""
                    
        except Exception as e:
            logger.error(f"Error handling one-time news request: {e}")
            if user_language == 'zh':
                return "❌ 处理新闻请求时出错，请稍后重试。"
            else:
                return "❌ Error processing news request, please try again later."
    
    def _deliver_onetime_news(self, preferences: 'Preferences', user_language: str) -> None:
        """
        Actually deliver the one-time news by fetching and sending articles.
        
        Args:
            preferences: User preferences object
            user_language: User's preferred language
        """
        try:
            from app.services.news_fetcher import NewsFetcher
            from app.services.summarizer import Summarizer
            
            # Fetch news articles
            news_fetcher = NewsFetcher()
            articles = news_fetcher.fetch_articles_sync(
                topics=preferences.topics,
                max_items=preferences.max_items
            )
            
            if not articles:
                logger.warning(f"No articles found for one-time request for user {preferences.user_id}")
                error_msg = "抱歉，暂时没有找到相关新闻。" if user_language == 'zh' else "Sorry, no relevant news found at the moment."
                self.push(preferences.telegram_id, f"📰 {error_msg}")
                return
            
            # Summarize articles
            summarizer = Summarizer()
            summary = summarizer.summarize(articles, user_language)
            
            if not summary:
                logger.error(f"Failed to summarize articles for one-time request for user {preferences.user_id}")
                error_msg = "生成新闻摘要时出错。" if user_language == 'zh' else "Error generating news summary."
                self.push(preferences.telegram_id, f"📰 {error_msg}")
                return
            
            # Add one-time delivery header
            if user_language == 'zh':
                onetime_header = "🚀 即时新闻推送\n" + "="*20 + "\n"
            else:
                onetime_header = "🚀 Instant News Delivery\n" + "="*20 + "\n"
            
            final_message = onetime_header + summary
            
            # Send the news
            success = self.push(preferences.telegram_id, final_message)
            
            if success:
                logger.info(f"One-time news delivered successfully to user {preferences.user_id}")
            else:
                logger.error(f"Failed to deliver one-time news to user {preferences.user_id}")
                
        except Exception as e:
            logger.error(f"Error delivering one-time news: {e}")
            error_msg = "发送新闻时出错。" if user_language == 'zh' else "Error sending news."
            self.push(preferences.telegram_id, f"📰 {error_msg}") 