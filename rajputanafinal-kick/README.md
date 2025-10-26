# Algora - Advanced Telegram Bot

🤖 **Algora** is a powerful all-in-one Telegram bot with advanced moderation, music, and automation features.

## 🌟 Features

### 🛡️ Advanced Moderation
- User management (ban, mute, kick with durations)
- Anti-spam protection with AI detection
- CAPTCHA verification system
- Federation system for cross-group management
- Warning system with automated actions

### 🎵 Music Player
- High-quality music streaming
- YouTube integration with search
- Queue management (up to 10 songs)
- Playlist support
- Volume and quality controls

### ⚙️ Admin Controls
- Comprehensive settings panel
- Content filtering and NSFW detection
- Welcome/goodbye message system
- Logging and monitoring
- Auto-moderation tools

### 🎮 Interactive Features
- Polls and quizzes
- Games and entertainment
- Weather and translation services
- User profiles and levels
- AFK system

## 🚀 Quick Deploy

### Deploy to Heroku

1. **Click the button below to deploy:**

[![Deploy](https://www.herokucdn.com/deploy/button.svg)](https://heroku.com/deploy)

2. **Configure Environment Variables:**
   - `BOT_TOKEN`: Your bot token from @BotFather
   - `API_ID`: Your Telegram API ID
   - `API_HASH`: Your Telegram API Hash
   - `DATABASE_URL`: MongoDB connection string (optional)
   - `REDIS_URL`: Redis connection string (optional)

3. **Deploy and enjoy!**

### Manual Installation

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/algora-bot.git
cd algora-bot
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your credentials
```

4. **Run the bot:**
```bash
python main.py
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `BOT_TOKEN` | Telegram bot token | Yes |
| `API_ID` | Telegram API ID | Yes |
| `API_HASH` | Telegram API Hash | Yes |
| `DATABASE_URL` | MongoDB connection string | No |
| `REDIS_URL` | Redis connection string | No |
| `MUSIC_SESSION` | Music session string | No |

### Owner Configuration

Edit `config.py` to add your owner IDs:

```python
OWNER_IDS = [7878477646, 7813673601, 8065110619, 7059082455]
```

## 📚 Commands

### Basic Commands
- `/start` - Start the bot
- `/help` - Show help menu
- `/ping` - Check bot status

### Moderation Commands
- `/ban <user> [reason]` - Ban user
- `/mute <user> [time]` - Mute user
- `/kick <user>` - Kick user
- `/warn <user> [reason]` - Issue warning

### Music Commands
- `/play <song/URL>` - Play music
- `/pause` - Pause playback
- `/resume` - Resume playback
- `/queue` - Show queue

### Admin Commands
- `/settings` - Bot settings
- `/filter <word>` - Add filtered word
- `/antispam <on/off>` - Toggle anti-spam
- `/captcha <on/off>` - Toggle CAPTCHA

## 🔧 Customization

### Welcome Messages
Use variables in welcome messages:
- `{mention}` - User mention
- `{first_name}` - First name
- `{username}` - Username
- `{chat_title}` - Group name
- `{count}` - Member count

### Content Filtering
Add custom words to filter:
```
/filter spamword
```

### Federation System
Create federations for cross-group management:
```
/fban <user> [reason]  # Ban across federation
```

## 📊 Monitoring

- Check logs in `algora.log`
- Monitor bot statistics with `/stats`
- View group logs in configured channels

## 🔐 Security

- Owner-only commands are protected
- Sudo user system for trusted admins
- Anti-spam with AI detection
- NSFW content filtering
- CAPTCHA verification

## 🤝 Support

Join our support groups:
- [Spiciiiii](https://t.me/spiciiiii)
- [Titanzx](https://t.me/Titanzx)

## 📝 License

This project is licensed under the MIT License.

## ⚠️ Disclaimer

This bot is for educational and management purposes only. Users are responsible for how they use this bot. The developers are not responsible for any misuse of this bot.

## 🙏 Credits

- Built with [Pyrogram](https://docs.pyrogram.org/)
- Music powered by [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- Database support with MongoDB and Redis

---

**Made with ❤️ by the Algora Team**