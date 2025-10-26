# Algora Bot Deployment Guide

## 🚀 Deployment Options

### Option 1: Heroku (Recommended)

#### One-Click Deploy

[![Deploy to Heroku](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy)

#### Manual Heroku Deployment

1. **Create Heroku Account**
   - Sign up at [heroku.com](https://heroku.com)
   - Install Heroku CLI

2. **Prepare Your Code**
   ```bash
   git clone https://github.com/yourusername/algora-bot.git
   cd algora-bot
   ```

3. **Create Heroku App**
   ```bash
   heroku create your-bot-name
   ```

4. **Set Environment Variables**
   ```bash
   heroku config:set BOT_TOKEN=your_bot_token
   heroku config:set API_ID=your_api_id
   heroku config:set API_HASH=your_api_hash
   heroku config:set DATABASE_URL=mongodb://...
   heroku config:set REDIS_URL=redis://...
   ```

5. **Deploy**
   ```bash
   git add .
   git commit -m "Initial deployment"
   git push heroku main
   ```

6. **Scale Worker**
   ```bash
   heroku ps:scale worker=1
   ```

### Option 2: VPS/Dedicated Server

#### Requirements
- Python 3.8+
- MongoDB (optional)
- Redis (optional)
- FFmpeg

#### Installation Steps

1. **Update System**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Install Dependencies**
   ```bash
   sudo apt install python3 python3-pip ffmpeg wget curl -y
   ```

3. **Install MongoDB (Optional)**
   ```bash
   wget -qO - https://www.mongodb.org/static/pgp/server-5.0.asc | sudo apt-key add -
   echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/5.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-5.0.list
   sudo apt update
   sudo apt install mongodb-org -y
   sudo systemctl start mongod
   sudo systemctl enable mongod
   ```

4. **Install Redis (Optional)**
   ```bash
   sudo apt install redis-server -y
   sudo systemctl start redis
   sudo systemctl enable redis
   ```

5. **Setup Bot**
   ```bash
   git clone https://github.com/yourusername/algora-bot.git
   cd algora-bot
   pip3 install -r requirements.txt
   ```

6. **Configure Environment**
   ```bash
   cp .env.example .env
   nano .env  # Edit with your credentials
   ```

7. **Run Bot**
   ```bash
   python3 main.py
   ```

8. **Setup as Service (Optional)**
   ```bash
   sudo nano /etc/systemd/system/algora-bot.service
   ```

   Add:
   ```ini
   [Unit]
   Description=Algora Telegram Bot
   After=network.target

   [Service]
   Type=simple
   User=ubuntu
   WorkingDirectory=/home/ubuntu/algora-bot
   ExecStart=/usr/bin/python3 main.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

   ```bash
   sudo systemctl enable algora-bot
   sudo systemctl start algora-bot
   ```

### Option 3: Railway

1. **Connect Repository**
   - Go to [railway.app](https://railway.app)
   - Connect your GitHub repository

2. **Configure Variables**
   - Add environment variables in Railway dashboard

3. **Deploy**
   - Railway will auto-deploy on push

### Option 4: Replit

1. **Import Repository**
   - Go to [replit.com](https://replit.com)
   - Import from GitHub

2. **Configure Secrets**
   - Add environment variables in Replit secrets

3. **Run**
   - Click "Run" button

## 🔧 Configuration

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `BOT_TOKEN` | Bot token from @BotFather | `123456:ABC-DEF1234...` |
| `API_ID` | Telegram API ID | `12345678` |
| `API_HASH` | Telegram API Hash | `a3406de171...` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | MongoDB connection | `mongodb://localhost:27017/algora` |
| `REDIS_URL` | Redis connection | `redis://localhost:6379` |
| `MUSIC_SESSION` | Music session string | `` |
| `PORT` | Webhook port | `8080` |

### Owner Configuration

Edit `config.py` and add your owner IDs:

```python
OWNER_IDS = [7878477646, 7813673601, 8065110619, 7059082455]
```

## 📋 Post-Deployment

### 1. Add Bot to Groups
- Add @AlgoraBot to your groups
- Make it admin with necessary permissions

### 2. Configure Settings
- Use `/settings` to configure bot
- Set welcome messages
- Configure anti-spam settings

### 3. Test Features
- Test moderation commands
- Try music playback
- Check CAPTCHA system

## 🔍 Monitoring

### Heroku Logs
```bash
heroku logs --tail
```

### VPS Logs
```bash
tail -f algora.log
```

### System Service
```bash
sudo systemctl status algora-bot
sudo journalctl -u algora-bot -f
```

## 🛠️ Troubleshooting

### Common Issues

1. **Bot Not Responding**
   - Check bot token
   - Verify API credentials
   - Check logs for errors

2. **Music Not Playing**
   - Ensure FFmpeg is installed
   - Check voice chat permissions
   - Verify YouTube is accessible

3. **Database Connection**
   - Check MongoDB status
   - Verify connection string
   - Check firewall settings

4. **Permission Errors**
   - Ensure bot has admin rights
   - Check group permissions
   - Verify bot is not restricted

### Getting Help

- Join support groups: [Spiciiiii](https://t.me/spiciiiii), [Titanzx](https://t.me/Titanzx)
- Check logs for error messages
- Review configuration settings

## 🔐 Security Best Practices

1. **Keep Tokens Secure**
   - Never share bot tokens
   - Use environment variables
   - Rotate tokens regularly

2. **Limit Permissions**
   - Only give necessary permissions
   - Review admin list regularly
   - Use sudo system carefully

3. **Monitor Usage**
   - Check logs regularly
   - Monitor resource usage
   - Update dependencies

4. **Backup Data**
   - Regular database backups
   - Export configurations
   - Keep source code updated

## 📊 Scaling

### Heroku Scaling
```bash
# Scale workers
heroku ps:scale worker=2

# Scale dyno size
heroku ps:resize worker=standard-2x
```

### VPS Optimization
- Use process managers (PM2, systemd)
- Implement caching
- Use reverse proxy (nginx)
- Monitor resources

## 🎉 Congratulations!

Your Algora bot is now deployed and ready to use! 🚀

Don't forget to:
- ⭐ Star the repository
- 🐛 Report bugs
- 💡 Suggest features
- 📢 Share with friends

---

**Happy botting! 🤖**