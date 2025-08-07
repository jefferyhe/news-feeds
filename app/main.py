"""Main FastAPI application for PromptPush MVP."""

import logging
from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from app.database import create_db_and_tables, get_session, engine
from app.models import PromptRequest, PromptResponse, Preferences
from app.services.telegram_push import TelegramPush
from app.services.prompt_parser import PromptParser
from app.services.news_fetcher import NewsFetcher
from app.services.summarizer import Summarizer
from app.scheduler import NewsScheduler, stop_scheduler
import asyncio
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="PromptPush MVP",
    description="News push preferences via natural language",
    version="0.1.0"
)

# Initialize services
prompt_parser = PromptParser()
telegram_push = TelegramPush()
scheduler = NewsScheduler()


# Background task to process Telegram messages
async def process_telegram_messages():
    """Background task to process incoming Telegram messages"""
    last_update_id = 0
    
    while True:
        try:
            # Get updates from Telegram
            updates = telegram_push.get_updates(offset=last_update_id + 1)
            
            for update in updates:
                last_update_id = max(last_update_id, update.get('update_id', 0))
                
                # Check if update contains a message
                if 'message' in update:
                    message = update['message']
                    chat_id = str(message['chat']['id'])
                    user_id = message['from'].get('username', chat_id)
                    message_text = message.get('text', '')
                    
                    logger.info(f"Received message from {user_id} ({chat_id}): {message_text}")
                    
                    # Detect user language
                    user_language = telegram_push._detect_language(message_text)
                    
                    # Process the message
                    if message_text.strip().lower() not in ['/start', 'start', 'hello', 'hi', '你好', '开始', 'help', 'h', '帮助', '帮助我', '帮助一下', 'status', '状态', '当前设置', 'current', 'settings', '设置']:
                        # Try to parse as preference update using existing prompt parser
                        try:
                            # Get session properly
                            with Session(engine) as session:
                                parsed_data = prompt_parser.parse_prompt(message_text)
                                
                                if parsed_data:
                                    # Create or update preferences
                                    existing = session.exec(
                                        select(Preferences).where(Preferences.telegram_id == chat_id)
                                    ).first()
                                    
                                    if existing:
                                        # Update existing
                                        existing.topics = parsed_data["topics"]
                                        existing.frequency = parsed_data["frequency"] 
                                        existing.trigger_time = parsed_data["trigger_time"]
                                        existing.max_items = parsed_data["max_items"]
                                        existing.language = user_language  # Save detected language
                                        existing.updated_at = datetime.utcnow()
                                        
                                        if user_language == 'zh':
                                            response_msg = "✅ 偏好已更新成功！\n\n"
                                        else:
                                            response_msg = "✅ Preferences Updated Successfully!\n\n"
                                    else:
                                        # Create new
                                        preferences = Preferences(
                                            user_id=user_id,
                                            telegram_id=chat_id,
                                            frequency=parsed_data["frequency"],
                                            trigger_time=parsed_data["trigger_time"], 
                                            max_items=parsed_data["max_items"],
                                            language=user_language  # Save detected language
                                        )
                                        preferences.topics = parsed_data["topics"]
                                        session.add(preferences)
                                        
                                        if user_language == 'zh':
                                            response_msg = "🎉 偏好设置成功！\n\n"
                                        else:
                                            response_msg = "🎉 Preferences Set Successfully!\n\n"
                                    
                                    session.commit()
                                    
                                    # Send confirmation message in user's language
                                    if user_language == 'zh':
                                        response_msg += f"话题: {', '.join(parsed_data['topics'])}\n"
                                        response_msg += f"频率: {parsed_data['frequency']}\n"
                                        response_msg += f"时间: {parsed_data['trigger_time']}\n"
                                        response_msg += f"数量: {parsed_data['max_items']}条\n\n"
                                        response_msg += "你很快就会收到第一条新闻推送！"
                                    else:
                                        response_msg += f"Topics: {', '.join(parsed_data['topics'])}\n"
                                        response_msg += f"Frequency: {parsed_data['frequency']}\n"
                                        response_msg += f"Time: {parsed_data['trigger_time']}\n"
                                        response_msg += f"Count: {parsed_data['max_items']} articles\n\n"
                                        response_msg += "You'll receive your first news push soon!"
                                    
                                    telegram_push.push(chat_id, response_msg)
                                else:
                                    if user_language == 'zh':
                                        error_msg = "❌ 抱歉，我无法理解你的偏好设置。请尝试更清晰的描述，例如：\n\n\"每天早上8点推送科技新闻，最多3条\""
                                    else:
                                        error_msg = "❌ Sorry, I couldn't understand your preference settings. Please try a clearer description, for example:\n\n\"Daily tech news at 8am, maximum 3 articles\""
                                    telegram_push.push(chat_id, error_msg)
                                    
                        except Exception as e:
                            logger.error(f"Error processing preference update: {e}")
                            if user_language == 'zh':
                                error_msg = "❌ 处理偏好时出错，请稍后重试。"
                            else:
                                error_msg = "❌ Error processing preferences, please try again later."
                            telegram_push.push(chat_id, error_msg)
                    else:
                        # Handle command messages
                        response_msg = telegram_push.process_user_message(message_text, chat_id, user_id)
                        telegram_push.push(chat_id, response_msg)
                        
        except Exception as e:
            logger.error(f"Error in message processing task: {e}")
            
        # Wait before checking for new messages  
        await asyncio.sleep(5)  # Check every 5 seconds

@app.on_event("startup")
async def startup_event() -> None:
    """Initialize database and start scheduler on startup."""
    create_db_and_tables()
    scheduler.start()
    
    # Start the message processing task
    asyncio.create_task(process_telegram_messages())
    
    logger.info("Application started")


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Stop scheduler on shutdown."""
    stop_scheduler()
    logger.info("Application shutdown")


@app.get("/healthz")
async def health_check() -> str:
    """Health check endpoint."""
    return "ok"


@app.post("/prompt", response_model=PromptResponse)
async def set_preferences(
    request: PromptRequest,
    session: Session = Depends(get_session)
) -> PromptResponse:
    """
    Set user preferences via natural language prompt.
    
    Args:
        request: User request with prompt
        session: Database session
        
    Returns:
        Response with success status and parsed preferences
    """
    try:
        # Parse the natural language prompt
        parsed_data = prompt_parser.parse_prompt(request.prompt)
        
        if not parsed_data:
            return PromptResponse(
                success=False,
                message="Failed to parse prompt. Please try a different description."
            )
        
        # Check if user already has preferences
        existing = session.exec(
            select(Preferences).where(Preferences.user_id == request.user_id)
        ).first()
        
        if existing:
            # Update existing preferences
            existing.topics = parsed_data["topics"]
            existing.frequency = parsed_data["frequency"]
            existing.trigger_time = parsed_data["trigger_time"]
            existing.max_items = parsed_data["max_items"]
            session.add(existing)
            session.commit()
            session.refresh(existing)
            preferences = existing
            message = "Preferences updated successfully"
        else:
            # Create new preferences within the session context
            preferences = Preferences(
                user_id=request.user_id,
                telegram_id=request.telegram_id,
                frequency=parsed_data["frequency"],
                trigger_time=parsed_data["trigger_time"],
                max_items=parsed_data["max_items"]
            )
            # Set topics using the property setter
            preferences.topics = parsed_data["topics"]
            
            session.add(preferences)
            session.commit()
            session.refresh(preferences)
            message = "Preferences created successfully"
        
        return PromptResponse(
            success=True,
            message=message,
            preferences=preferences
        )
        
    except Exception as e:
        logger.error(f"Error setting preferences: {e}")
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal server error while processing preferences"
        )

@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Clean up resources on shutdown."""
    scheduler.stop()
    logger.info("Application shutdown") 