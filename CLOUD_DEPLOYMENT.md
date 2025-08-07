# ☁️ PromptPush云平台部署指南

本指南将帮助您将PromptPush部署到各种云平台。

## 🌟 推荐选择：Railway.app

### 为什么选择Railway.app？
- ✅ **完全免费开始** - 每月$5免费额度
- ✅ **零配置部署** - 连接GitHub自动部署
- ✅ **支持Docker** - 使用我们现有的Dockerfile
- ✅ **简单易用** - 几分钟内完成部署
- ✅ **自动HTTPS** - 免费SSL证书
- ✅ **全球CDN** - 快速访问

## 🚀 Railway.app 部署步骤

### 第1步：准备代码
1. **确保代码推送到GitHub**
   ```bash
   git add .
   git commit -m "准备云部署"
   git push origin main
   ```

### 第2步：注册Railway账户
1. 访问 https://railway.app
2. 使用GitHub账户登录
3. 授权Railway访问您的GitHub仓库

### 第3步：创建新项目
1. 点击 "New Project"
2. 选择 "Deploy from GitHub repo"
3. 选择您的 `news-feeds` 仓库
4. Railway会自动检测到Dockerfile

### 第4步：配置环境变量
在Railway控制台中添加以下环境变量：

```
OPENAI_API_KEY=sk-proj-您的OpenAI密钥
NEWSAPI_KEY=您的NewsAPI密钥
TELEGRAM_BOT_TOKEN=您的Telegram机器人令牌
DATABASE_URL=sqlite:///./promptpush.db
```

### 第5步：部署
1. Railway会自动开始部署
2. 等待构建完成（通常2-5分钟）
3. 部署完成后，您会得到一个公共URL

### 第6步：测试部署
```bash
# 替换为您的Railway URL
curl https://your-app-name.railway.app/healthz
```

## 🔧 Heroku 部署（备选方案）

### 第1步：安装Heroku CLI
```bash
# macOS
brew tap heroku/brew && brew install heroku

# 或从 https://devcenter.heroku.com/articles/heroku-cli 下载
```

### 第2步：登录并创建应用
```bash
heroku login
heroku create your-promptpush-app
```

### 第3步：设置环境变量
```bash
heroku config:set OPENAI_API_KEY="您的OpenAI密钥"
heroku config:set NEWSAPI_KEY="您的NewsAPI密钥"
heroku config:set TELEGRAM_BOT_TOKEN="您的Telegram令牌"
heroku config:set DATABASE_URL="sqlite:///./promptpush.db"
```

### 第4步：部署
```bash
git push heroku main
```

### 第5步：启用免费容器
```bash
heroku ps:scale web=1
```

## 🌊 DigitalOcean App Platform

### 第1步：创建账户
1. 访问 https://cloud.digitalocean.com/apps
2. 注册或登录账户

### 第2步：创建新应用
1. 点击 "Create App"
2. 选择GitHub作为源
3. 选择您的仓库和分支

### 第3步：配置应用
- **名称**: `promptpush`
- **区域**: 选择离您最近的区域
- **计划**: 选择Basic ($5/月)

### 第4步：添加环境变量
在环境变量部分添加：
- `OPENAI_API_KEY`
- `NEWSAPI_KEY`
- `TELEGRAM_BOT_TOKEN`
- `DATABASE_URL`

### 第5步：部署
点击"Create Resources"开始部署

## 🚀 Google Cloud Run (高级选项)

### 第1步：启用Cloud Run
```bash
gcloud services enable run.googleapis.com
```

### 第2步：构建容器
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/promptpush
```

### 第3步：部署
```bash
gcloud run deploy --image gcr.io/PROJECT_ID/promptpush \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY="您的密钥",NEWSAPI_KEY="您的密钥",TELEGRAM_BOT_TOKEN="您的令牌"
```

## 📋 部署后验证清单

### ✅ API健康检查
```bash
curl https://your-domain/healthz
# 应该返回: "ok"
```

### ✅ 测试Telegram Bot
1. 在Telegram中找到您的bot
2. 发送 `/start`
3. 发送 `help`
4. 发送 `send news`

### ✅ 测试API端点
```bash
curl -X POST "https://your-domain/prompt" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "telegram_id": "123456789",
    "prompt": "每天早上8点推送科技新闻，3条"
  }'
```

## 🔍 监控和日志

### Railway.app
- 在控制台中查看"Deployments"选项卡
- 实时日志在"Logs"选项卡

### Heroku
```bash
heroku logs --tail
```

### DigitalOcean
- 在App控制台中查看"Runtime Logs"

## 💡 性能优化建议

### 1. 数据库升级
对于生产环境，考虑升级到PostgreSQL：
```bash
# Railway会自动提供PostgreSQL插件
# Heroku: heroku addons:create heroku-postgresql:hobby-dev
```

### 2. 缓存优化
考虑添加Redis缓存（适用于高流量）

### 3. 监控设置
- 设置健康检查监控
- 配置错误日志告警
- 监控API使用情况

## 🔒 安全最佳实践

### 1. 环境变量安全
- ❌ 永远不要将API密钥提交到代码库
- ✅ 使用平台提供的环境变量功能
- ✅ 定期轮换API密钥

### 2. 访问控制
- 考虑添加API密钥认证
- 实施速率限制
- 启用HTTPS（大多数平台自动提供）

### 3. 数据安全
- 定期备份数据库
- 加密敏感数据
- 监控异常访问

## 💰 成本估算

### Railway.app
- **免费层**: $5/月免费额度
- **专业层**: $20/月（通常足够）

### Heroku
- **免费层**: 已停止提供
- **基础层**: $7/月

### DigitalOcean
- **基础层**: $5/月
- **专业层**: $12/月

### Google Cloud Run
- **按使用付费**: 通常<$5/月（低流量）

## 🎯 推荐路径

### 🥇 初学者/测试
**Railway.app** - 最简单，免费开始

### 🥈 中级用户
**Heroku** - 成熟稳定，丰富插件

### 🥉 高级用户
**DigitalOcean** - 高性能，自定义选项多

## 🆘 故障排除

### 常见问题

1. **部署失败**
   - 检查Dockerfile语法
   - 验证环境变量设置
   - 查看构建日志

2. **API不响应**
   - 检查健康检查端点
   - 验证端口配置（使用$PORT）
   - 查看应用日志

3. **Telegram Bot无响应**
   - 验证TELEGRAM_BOT_TOKEN
   - 检查网络访问权限
   - 确认webhook设置

4. **数据库错误**
   - 检查DATABASE_URL格式
   - 验证文件写入权限
   - 考虑升级到PostgreSQL

## 🎉 部署成功！

部署完成后，您的PromptPush将在云端运行，具备：

- 🌍 **全球访问** - 任何地方都能访问
- 🔄 **自动扩展** - 根据流量自动调整
- 🛡️ **安全可靠** - 平台级安全保护
- 📊 **监控告警** - 实时状态监控
- 🔧 **简单维护** - 一键更新部署

您的多语言新闻机器人现在可以为全世界用户服务了！🚀 