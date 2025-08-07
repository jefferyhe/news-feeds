# 🚀 快速云部署指南

## 🎯 最快的部署方式：Railway.app

### 📋 准备工作（5分钟）

1. **创建GitHub仓库**
   - 访问 https://github.com/new
   - 仓库名称：`promptpush-bot`
   - 设为Public或Private（推荐Private）
   - 点击"Create repository"

2. **推送代码到GitHub**
   ```bash
   git remote add origin https://github.com/您的用户名/promptpush-bot.git
   git branch -M main
   git push -u origin main
   ```

### 🚀 部署到Railway（5分钟）

1. **注册Railway账户**
   - 访问 https://railway.app
   - 点击"Login with GitHub"
   - 授权Railway访问您的GitHub

2. **创建新项目**
   - 点击"New Project"
   - 选择"Deploy from GitHub repo"
   - 选择您的`promptpush-bot`仓库
   - Railway会自动检测Dockerfile

3. **配置环境变量**
   在Variables选项卡中添加：
   ```
   OPENAI_API_KEY=sk-proj-您的OpenAI密钥
   NEWSAPI_KEY=您的NewsAPI密钥
   TELEGRAM_BOT_TOKEN=您的Telegram机器人令牌
   DATABASE_URL=sqlite:///./promptpush.db
   ```

4. **等待部署完成**
   - 部署通常需要2-5分钟
   - 在Deployments选项卡查看进度
   - 部署成功后会显示绿色✅

5. **获取您的应用URL**
   - 在Settings选项卡中找到"Public Domain"
   - 您的应用将在类似：`https://promptpush-production-xxxx.up.railway.app`

### ✅ 测试部署

```bash
# 替换为您的真实URL
curl https://your-app-name.railway.app/healthz
# 应该返回: "ok"
```

## 🤖 Telegram Bot测试

1. 在Telegram中搜索您的bot：`@您的Bot用户名`
2. 发送：`/start`
3. 发送：`help` 或 `帮助`
4. 发送：`每天早上8点推送科技新闻，3条`
5. 发送：`send news` 或 `发送新闻`

## 🎉 完成！

您的PromptPush现在已经在云端运行！

**您的用户现在可以：**
- 🗣️ 用自然语言设置新闻偏好
- ⚡ 随时请求即时新闻推送
- 🌐 使用中文或英文与机器人交互
- 📊 查看当前设置状态
- 🔄 随时修改新闻偏好

**访问地址：**
- API: `https://your-app-name.railway.app`
- Telegram Bot: `@您的Bot用户名`

## 🔧 管理您的部署

### 查看日志
- Railway控制台 → Logs选项卡

### 更新代码
```bash
git add .
git commit -m "更新功能"
git push
# Railway会自动重新部署
```

### 监控状态
- Railway控制台 → Metrics选项卡

## 💡 下一步

1. **分享您的Bot** - 告诉朋友们您的bot用户名
2. **监控使用情况** - 在Railway控制台查看访问统计
3. **升级功能** - 根据用户反馈添加新功能
4. **扩展部署** - 考虑添加数据库、缓存等

## 🆘 需要帮助？

如果遇到问题：
1. 检查Railway的Logs选项卡
2. 确认所有环境变量都正确设置
3. 测试健康检查端点：`/healthz`
4. 查看详细的`CLOUD_DEPLOYMENT.md`指南

恭喜！您的AI新闻机器人现在已经在云端为全世界用户服务了！🌍🤖 