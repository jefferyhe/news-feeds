# 🚀 PromptPush Deployment Guide

This guide covers multiple deployment options for your PromptPush application with multi-language support and one-time news delivery.

## 📋 Prerequisites

Before deploying, ensure you have:

1. **API Keys**:
   - OpenAI API key (GPT-3.5-turbo access)
   - NewsAPI.org API key
   - Telegram Bot Token (from @BotFather)

2. **System Requirements**:
   - Docker and Docker Compose (recommended)
   - OR Python 3.12+ for direct deployment

## 🔐 Environment Setup

1. **Copy the environment template**:
   ```bash
   cp env.example .env
   ```

2. **Edit `.env` with your API keys**:
   ```bash
   # OpenAI API Configuration
   OPENAI_API_KEY=sk-proj-your-actual-openai-key-here
   
   # NewsAPI Configuration  
   NEWSAPI_KEY=your-actual-newsapi-key-here
   
   # Telegram Bot Configuration
   TELEGRAM_BOT_TOKEN=1234567890:your-actual-telegram-bot-token-here
   
   # Database Configuration (optional)
   DATABASE_URL=sqlite:///./promptpush.db
   ```

## 🐳 Docker Deployment (Recommended)

### Option 1: Docker Compose (Easiest)

1. **Start Docker Desktop** (on Mac/Windows) or Docker daemon (on Linux)

2. **Deploy with one command**:
   ```bash
   docker-compose up -d --build
   ```

3. **Check deployment status**:
   ```bash
   docker-compose ps
   docker-compose logs -f promptpush
   ```

4. **Test the deployment**:
   ```bash
   curl http://localhost:8000/healthz
   # Should return: "ok"
   ```

### Option 2: Manual Docker Build

1. **Build the image**:
   ```bash
   docker build -t promptpush:latest .
   ```

2. **Run the container**:
   ```bash
   docker run -d \
     --name promptpush \
     -p 8000:8000 \
     --env-file .env \
     -v $(pwd)/data:/app/data \
     --restart unless-stopped \
     promptpush:latest
   ```

3. **Check logs**:
   ```bash
   docker logs -f promptpush
   ```

## 🖥️ Direct Python Deployment

### Local Development/Testing

1. **Set up virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables**:
   ```bash
   export OPENAI_API_KEY="your-key-here"
   export NEWSAPI_KEY="your-key-here" 
   export TELEGRAM_BOT_TOKEN="your-token-here"
   ```

4. **Run the application**:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

### Production Server Deployment

1. **Install system dependencies** (Ubuntu/Debian):
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv nginx
   ```

2. **Create application directory**:
   ```bash
   sudo mkdir -p /opt/promptpush
   sudo chown $USER:$USER /opt/promptpush
   cd /opt/promptpush
   ```

3. **Clone and setup application**:
   ```bash
   # Copy your application files here
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Create systemd service** (`/etc/systemd/system/promptpush.service`):
   ```ini
   [Unit]
   Description=PromptPush News Bot
   After=network.target
   
   [Service]
   Type=simple
   User=www-data
   WorkingDirectory=/opt/promptpush
   Environment=PATH=/opt/promptpush/venv/bin
   EnvironmentFile=/opt/promptpush/.env
   ExecStart=/opt/promptpush/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
   Restart=always
   RestartSec=3
   
   [Install]
   WantedBy=multi-user.target
   ```

5. **Start and enable service**:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable promptpush
   sudo systemctl start promptpush
   sudo systemctl status promptpush
   ```

## ☁️ Cloud Platform Deployment

### Railway.app (Recommended for quick deployment)

1. **Create `railway.json`**:
   ```json
   {
     "build": {
       "builder": "dockerfile"
     },
     "deploy": {
       "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
       "healthcheckPath": "/healthz"
     }
   }
   ```

2. **Deploy**:
   - Connect your GitHub repo to Railway
   - Add environment variables in Railway dashboard
   - Deploy automatically on git push

### Heroku

1. **Create `Procfile`**:
   ```
   web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

2. **Deploy**:
   ```bash
   heroku create your-app-name
   heroku config:set OPENAI_API_KEY="your-key"
   heroku config:set NEWSAPI_KEY="your-key"
   heroku config:set TELEGRAM_BOT_TOKEN="your-token"
   git push heroku main
   ```

### DigitalOcean App Platform

1. **Create `app.yaml`**:
   ```yaml
   name: promptpush
   services:
   - name: web
     source_dir: /
     github:
       repo: your-username/promptpush
       branch: main
     run_command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
     environment_slug: python
     instance_count: 1
     instance_size_slug: basic-xxs
     envs:
     - key: OPENAI_API_KEY
       scope: RUN_TIME
       value: your-key-here
     - key: NEWSAPI_KEY
       scope: RUN_TIME
       value: your-key-here
     - key: TELEGRAM_BOT_TOKEN
       scope: RUN_TIME
       value: your-token-here
     http_port: 8000
     health_check:
       http_path: /healthz
   ```

## 🔍 Deployment Verification

### Health Checks

1. **API Health**:
   ```bash
   curl http://your-domain:8000/healthz
   # Expected: "ok"
   ```

2. **Database Check**:
   ```bash
   curl -X POST http://your-domain:8000/prompt \
     -H "Content-Type: application/json" \
     -d '{
       "user_id": "test_user",
       "telegram_id": "123456789", 
       "prompt": "Daily tech news at 9am, 3 articles"
     }'
   ```

3. **Telegram Bot Test**:
   - Send `/start` to your bot
   - Send `help` to verify responses
   - Send `send news` to test one-time delivery

### Monitoring Logs

**Docker**:
```bash
docker-compose logs -f promptpush
```

**Systemd**:
```bash
sudo journalctl -u promptpush -f
```

**Cloud Platforms**: Check their respective dashboard logs

## 🛠️ Troubleshooting

### Common Issues

1. **Bot not responding**:
   - Verify `TELEGRAM_BOT_TOKEN` is correct
   - Ensure bot is started with /start command
   - Check logs for Telegram API errors

2. **No news delivery**:
   - Verify `NEWSAPI_KEY` and `OPENAI_API_KEY`
   - Check API quotas/limits
   - Verify scheduler is running in logs

3. **Database errors**:
   - Ensure write permissions for SQLite file
   - Check disk space
   - Verify `DATABASE_URL` format

4. **Memory/Performance issues**:
   - Monitor resource usage
   - Consider upgrading instance size
   - Check for memory leaks in logs

## 🔒 Security Considerations

1. **Environment Variables**:
   - Never commit `.env` to version control
   - Use secure methods to inject secrets in production
   - Rotate API keys periodically

2. **Network Security**:
   - Use HTTPS in production
   - Consider firewall rules
   - Implement rate limiting if needed

3. **Database Security**:
   - Backup database regularly
   - Consider PostgreSQL for production
   - Implement proper access controls

## 📈 Scaling Considerations

### Single Instance Limits
- ~1000 users with current SQLite setup
- NewsAPI: 1000 requests/day (free tier)
- OpenAI: Based on your plan limits

### Scale-Up Options
1. **Database**: Migrate to PostgreSQL
2. **Caching**: Add Redis for better performance
3. **Load Balancing**: Multiple app instances
4. **Queue System**: Celery for background tasks

## 🎉 Deployment Complete!

After successful deployment, your PromptPush bot will be live with:

- ✅ **Multi-language support** (English/Chinese)
- ✅ **One-time news delivery** ("send news" commands)
- ✅ **Scheduled news pushes** (daily/weekly/hourly)
- ✅ **Interactive bot commands** (help, status, preferences)
- ✅ **Timestamped news digests**
- ✅ **Clean Telegram formatting**

Your users can now:
1. Set preferences: "Daily tech news at 8am, 3 articles"
2. Get instant news: "send news"
3. Check status: "status"
4. Get help: "help"

All in both English and Chinese! 🌐

## 📞 Support

For deployment issues:
1. Check logs first
2. Verify environment variables
3. Test health endpoints
4. Review this guide for troubleshooting steps 