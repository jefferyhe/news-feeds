#!/bin/bash

# PromptPush Deployment Script
# This script helps deploy PromptPush using Docker

set -e

echo "🚀 PromptPush Deployment Script"
echo "================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found."
    echo "📝 Creating .env from template..."
    cp env.example .env
    echo "✅ .env file created. Please edit it with your API keys before continuing."
    echo "📋 Required environment variables:"
    echo "   - OPENAI_API_KEY"
    echo "   - NEWSAPI_KEY"
    echo "   - TELEGRAM_BOT_TOKEN"
    echo ""
    echo "🔧 Edit .env file and run this script again."
    exit 1
fi

# Check if required environment variables are set
source .env
if [ -z "$OPENAI_API_KEY" ] || [ -z "$NEWSAPI_KEY" ] || [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    echo "❌ Required environment variables are not set in .env file."
    echo "📋 Please ensure these are configured:"
    echo "   - OPENAI_API_KEY"
    echo "   - NEWSAPI_KEY" 
    echo "   - TELEGRAM_BOT_TOKEN"
    exit 1
fi

echo "✅ Environment variables configured"

# Create data directory if it doesn't exist
mkdir -p data

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down 2>/dev/null || true

# Build and start the application
echo "🔨 Building and starting PromptPush..."
docker-compose up -d --build

# Wait for application to start
echo "⏳ Waiting for application to start..."
sleep 10

# Health check
echo "🏥 Performing health check..."
if curl -f http://localhost:8000/healthz > /dev/null 2>&1; then
    echo "✅ PromptPush is running successfully!"
    echo ""
    echo "🎉 Deployment Complete!"
    echo "========================"
    echo "📱 Your bot is now live and ready to use!"
    echo ""
    echo "🔧 Useful commands:"
    echo "   • Check logs: docker-compose logs -f promptpush"
    echo "   • Stop app:   docker-compose down"
    echo "   • Restart:    docker-compose restart"
    echo ""
    echo "📊 API Health: http://localhost:8000/healthz"
    echo "📋 To manage your bot, send '/start' to @PromptPushBot on Telegram"
    echo ""
    echo "💡 Features available:"
    echo "   • Set preferences: 'Daily tech news at 8am, 3 articles'"
    echo "   • Instant news: 'send news'"
    echo "   • Check status: 'status'"
    echo "   • Get help: 'help'"
    echo "   • Multi-language support (English/Chinese)"
else
    echo "❌ Health check failed. Please check the logs:"
    echo "   docker-compose logs promptpush"
    exit 1
fi 