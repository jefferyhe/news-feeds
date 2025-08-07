# PromptPush MVP

A FastAPI backend that lets users set news-push preferences via natural language and receives daily/weekly digests on Telegram. **Now with interactive Telegram bot support and multi-language capabilities!**

## ✨ Features

- **🌐 Multi-Language Support**: Automatically detects user language (English/Chinese) and responds accordingly
- **⏰ Timestamped News**: All news digests include precise timestamps (UTC) for transparency
- **📱 Telegram-Optimized Formatting**: Clean, readable news format optimized for Telegram (no markdown rendering issues)
- **⚡ One-Time News Delivery**: Get instant news on-demand with simple commands like "send news"
- **Natural Language Processing**: Set news preferences using simple sentences in English or Chinese
- **Interactive Telegram Bot**: Direct conversation with the bot to manage preferences
- **Status Inquiry**: Check current preferences with simple commands
- **Automated News Fetching**: Get articles from NewsAPI.org
- **AI Summarization**: GPT-3.5-turbo powered article summarization (≤200 words)
- **Telegram Integration**: Push notifications via Telegram Bot API
- **Flexible Scheduling**: Multiple frequency options (every minute, hourly, daily, weekly)
- **SQLite Database**: Local data storage with SQLModel ORM
- **Docker Support**: Single container deployment

## 🆕 Recent Updates

### Language & Formatting Improvements
- **🌐 Smart Language Detection**: Automatically detects if users write in Chinese or English
- **📅 Timestamp Integration**: Every news digest shows exact delivery time (UTC format)
- **🎨 Clean Telegram Formatting**: Removed markdown to ensure proper display in Telegram
- **🔧 Bilingual Responses**: All bot responses match the user's input language
- **💾 Language Persistence**: User language preference is saved and used for future news summaries

### Enhanced User Experience
- **📊 Improved Status Display**: More detailed preference information with timestamps
- **🔄 Better Error Messages**: Clearer error messages in user's preferred language
- **⚡ Faster Response Times**: Optimized message processing and formatting

## 💬 Telegram Bot Usage

### 🚀 Getting Started

1. **Find the Bot**: Search for `@PromptPushBot` on Telegram
2. **Start Conversation**: Send `/start` to begin
3. **Set Preferences**: Send your news preferences in natural language

### 📋 Bot Commands

| Command | English | Chinese | Description |
|---------|---------|---------|-------------|
| Start | `/start`, `hello`, `hi` | `/start`, `你好`, `开始` | Welcome message and setup guide |
| Help | `help`, `h` | `帮助`, `帮助我` | Detailed usage instructions |
| Status | `status`, `current`, `settings` | `状态`, `当前设置`, `设置` | View current preferences |
| **Instant News** | `send news`, `get news`, `news now` | `发送新闻`, `推送新闻`, `给我新闻` | **Get immediate news delivery** |

### 🗣 Natural Language Examples

**English Examples:**
- "Daily tech news at 8am, maximum 3 articles"
- "Weekly AI and finance news at 6pm"
- "Hourly stock market updates, 5 articles max"
- "Every minute crypto news, 2 articles"

**Chinese Examples:**
- "每天早上8点推送科技新闻，最多3条"
- "每周下午6点推送AI和金融新闻"
- "每小时推送股市更新，最多5条"
- "每分钟推送加密货币新闻，2条"

### ⚡ One-Time News Examples

**English Commands:**
- "Send news" - Get instant news based on your preferences
- "Give me news" - Immediate news delivery
- "Fetch news based on my current topics" - Contextual request
- "News now" - Quick instant delivery

**Chinese Commands:**
- "发送新闻" - 根据偏好立即获取新闻
- "给我新闻" - 即时新闻推送
- "根据我的偏好发送新闻" - 基于设置的推送
- "立即新闻" - 快速即时推送

### 📊 Status Response Example

**English Response:**
```
📊 Current Push Settings

📰 News Topics:
technology, business, AI

⏰ Push Frequency: Hourly

🕐 Push Time: 09:00

🔢 Article Count: 4 articles

📅 Created: 2025-08-06 15:14
📝 Updated: 2025-08-06 15:14

💬 Modify Settings:
Send new preferences to override current settings, for example:
"Daily financial news at 6pm, 5 articles"

❓ Need help? Send "help"
```

**Chinese Response:**
```
📊 当前推送设置

📰 新闻话题:
technology, business, AI

⏰ 推送频率: 每小时

🕐 推送时间: 09:00

🔢 文章数量: 4条

📅 创建时间: 2025-08-06 15:14
📝 更新时间: 2025-08-06 15:14

�� 修改设置:
直接发送新的偏好即可覆盖现有设置，例如：
"每天下午6点推送财经新闻，5条"

❓ 需要帮助？发送 "help"
```

### 📰 News Digest Format

**English News Example:**
```
📰 News Digest
⏰ 2025-08-06 15:30 UTC

🔹 AI Developments:
OpenAI releases new GPT-4 update with improved reasoning capabilities for developers and enterprises.

🔹 Tech Industry News:
Microsoft announces major cloud infrastructure expansion across Asia-Pacific region.

🔹 Market Updates:
Technology stocks show strong performance amid AI investment surge.

==============================
📱 Powered by PromptPush
```

**Chinese News Example:**
```
📰 新闻摘要
⏰ 2025年08月06日 15:30 UTC

🔹 AI发展动态:
OpenAI发布新的GPT-4更新，为开发者和企业提供改进的推理能力。

🔹 科技行业新闻:
微软宣布在亚太地区大规模扩展云基础设施。

🔹 市场更新:
在AI投资激增的推动下，科技股表现强劲。

==============================
📱 PromptPush 为您推送
```

## 🏗 Tech Stack

- **Backend**: Python 3.12 + FastAPI 0.111
- **Database**: SQLite with SQLModel ORM
- **Scheduling**: APScheduler 3.10 for automated news delivery
- **APIs**: NewsAPI.org + OpenAI GPT-3.5-turbo + Telegram Bot API
- **Language Support**: Automatic Chinese/English detection and response
- **Containerization**: Docker + Docker Compose
- **Development**: Poetry + Ruff + MyPy for code quality

## 📡 API Endpoints

### 🔍 Health Check
```bash
GET /healthz
```
**Response:** `"ok"`

### 📝 Set News Preferences
```bash
POST /prompt
Content-Type: application/json

{
  "user_id": "your_username",
  "telegram_id": "your_telegram_id", 
  "prompt": "Daily AI news at 9am, 5 articles max"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Preferences created successfully",
  "preferences": {
    "id": 1,
    "user_id": "your_username",
    "telegram_id": "your_telegram_id",
    "topics": ["artificial intelligence", "machine learning"],
    "frequency": "daily",
    "trigger_time": "09:00",
    "max_items": 5,
    "language": "en",
    "created_at": "2025-08-06T15:14:32",
    "updated_at": "2025-08-06T15:14:32"
  }
}
```

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Docker & Docker Compose
- API Keys: OpenAI, NewsAPI.org, Telegram Bot

### 1. Clone & Setup
```bash
git clone <repository>
cd news-feeds
cp .env.example .env
# Edit .env with your API keys
```

### 2. Environment Variables
```bash
# .env file
OPENAI_API_KEY=your_openai_api_key
NEWSAPI_KEY=your_newsapi_key  
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
DATABASE_URL=sqlite:///./promptpush.db
```

### 3. Run with Docker
```bash
docker-compose up --build
```

### 4. Test the Application
```bash
# Health check
curl http://localhost:8000/healthz

# Set preferences
curl -X POST "http://localhost:8000/prompt" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "testuser",
    "telegram_id": "your_telegram_id",
    "prompt": "Daily tech news at 8am, 3 articles"
  }'
```

### 5. Start Telegram Conversation
1. Search for your bot: `@YourBotName`
2. Send `/start` to initialize
3. Send your preferences: `"Daily AI news at 9am, 5 articles"`

## 📋 Supported Frequencies

| Frequency | English | Chinese | Trigger Behavior |
|-----------|---------|---------|------------------|
| Every Minute | `every minute` | `每分钟` | Sends every minute |
| Hourly | `hourly` | `每小时` | Sends at specified minute (:XX) |
| Daily | `daily` | `每天` | Sends at specified time (HH:MM) |
| Weekly | `weekly` | `每周` | Sends weekly at specified time |

## 🛟 Troubleshooting

### Bot Not Responding
1. **Check Bot Status**: Ensure your bot token is valid
2. **Start Conversation**: Send `/start` to initialize chat
3. **Check Logs**: Review Docker logs for errors

### No News Received
1. **Verify Preferences**: Send `status` to check current settings
2. **Check Timing**: Ensure trigger time has passed
3. **API Quotas**: Verify NewsAPI.org limits

### Language Issues
- **Detection**: Bot automatically detects language from your input
- **Switching**: Send new messages in your preferred language
- **Persistence**: Language preference is saved per user

### Docker Issues
```bash
# View logs
docker-compose logs promptpush

# Restart services
docker-compose restart

# Rebuild after changes
docker-compose up --build
```

### Database Issues
```bash
# Check preferences
sqlite3 promptpush.db "SELECT * FROM preferences;"

# Reset database
rm promptpush.db
docker-compose up --build
```

## 🧪 Testing

### Run Unit Tests
```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest tests/ -v

# With coverage
poetry run pytest tests/ --cov=app --cov-report=html
```

### Lint Code
```bash
# Format code
poetry run ruff check app/ --fix

# Type checking  
poetry run mypy app/
```

## 📁 Project Structure

```
news-feeds/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application & Telegram bot
│   ├── models.py               # SQLModel database models
│   ├── database.py             # Database configuration
│   ├── scheduler.py            # APScheduler for automated delivery
│   └── services/
│       ├── __init__.py
│       ├── prompt_parser.py    # OpenAI prompt parsing
│       ├── news_fetcher.py     # NewsAPI.org integration
│       ├── summarizer.py       # GPT-3.5 summarization + formatting
│       └── telegram_push.py    # Telegram Bot API + language detection
├── tests/                      # Unit tests
├── .env.example               # Environment variables template
├── docker-compose.yml         # Docker orchestration
├── Dockerfile                 # Container definition
├── pyproject.toml            # Poetry dependencies
├── requirements.txt          # Docker dependencies
└── README.md                 # This file
```

## 🔧 Configuration

### Environment Variables
| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for prompt parsing & summarization | `sk-...` |
| `NEWSAPI_KEY` | NewsAPI.org key for fetching articles | `abc123...` |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot API token | `123456:ABC...` |
| `DATABASE_URL` | SQLite database path | `sqlite:///./promptpush.db` |

### News Sources
- **Provider**: NewsAPI.org
- **Languages**: English (auto-detected)
- **Regions**: Global coverage
- **Update Frequency**: Real-time via NewsAPI

### AI Models
- **Prompt Parsing**: OpenAI GPT-3.5-turbo
- **Summarization**: OpenAI GPT-3.5-turbo
- **Language Detection**: Rule-based Chinese character analysis
- **Response Generation**: Template-based with language switching

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m "Add amazing feature"`
4. Push branch: `git push origin feature/amazing-feature`
5. Open Pull Request

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Email**: your-email@example.com

---

Built with ❤️ using FastAPI, OpenAI, and Telegram Bot API 