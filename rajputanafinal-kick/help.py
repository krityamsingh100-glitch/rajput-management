class HelpSystem:
    def __init__(self):
        self.bot_name = "Algora"
        
    def get_main_help(self) -> str:
        """Get main help message"""
        return f"""
🤖 **Welcome to {self.bot_name} Help System**

I'm a powerful all-in-one Telegram bot with advanced features.

**Main Categories:**

🛡️ **Moderation Tools**
Advanced user management, anti-spam, and content filtering

🎵 **Music Player** 
High-quality music streaming with YouTube integration

⚙️ **Admin Controls**
Group management, settings, and automation features

🎮 **Fun & Interactive**
Games, polls, and entertainment features

📚 **All Commands**
Complete list of available commands

**Quick Start:**
• Add me to your group as admin
• Use /settings to configure
• Explore features with the buttons below

**Need Help?** 
Join our support groups for assistance!
        """
    
    def get_moderation_help(self) -> str:
        """Get moderation help"""
        return """
🛡️ **Moderation Commands**

**User Management:**
• `/ban <user> [reason]` - Ban user permanently
• `/tban <user> <time> [reason]` - Temporary ban
• `/mute <user> [reason]` - Mute user permanently  
• `/tmute <user> <time> [reason]` - Temporary mute
• `/kick <user> [reason]` - Kick user from group
• `/unban <user>` - Unban user
• `/unmute <user>` - Unmute user

**Silent Actions:**
• `/sban <user> [reason]` - Silent ban (no announcement)
• `/smute <user> [reason]` - Silent mute
• `/skick <user> [reason]` - Silent kick

**Delete & Action:**
• `/dban <user> [reason]` - Delete message + ban
• `/dmute <user> [reason]` - Delete message + mute  
• `/dkick <user> [reason]` - Delete message + kick

**User Information:**
• `/whois <user>` - Get user details
• `/warn <user> [reason]` - Issue warning
• `/warnings <user>` - Check user warnings
• `/resetwarn <user>` - Reset user warnings

**Permissions:**
• `/restrict <user>` - Restrict user permissions
• `/unrestrict <user>` - Remove restrictions

**Examples:**
• `/ban @username Spamming`
• `/tban 123456789 1h Repeated violations`
• `/mute @username 30m Cool down period`
        """
    
    def get_music_help(self) -> str:
        """Get music player help"""
        return """
🎵 **Music Player Commands**

**Playback Control:**
• `/play <song/URL>` - Play song or add to queue
• `/pause` - Pause current song
• `/resume` - Resume playback
• `/skip` - Skip current song
• `/stop` - Stop playback and clear queue

**Queue Management:**
• `/queue` - Show current queue
• `/clearqueue` - Clear the queue
• `/shuffle` - Shuffle queue
• `/loop` - Toggle loop mode

**Volume & Quality:**
• `/volume <1-200>` - Set volume level
• `/quality <low/medium/high>` - Set audio quality

**Playlist Features:**
• `/playlist` - Show saved playlists
• `/saveplaylist <name>` - Save current queue as playlist
• `/loadplaylist <name>` - Load playlist
• `/deleteplaylist <name>` - Delete playlist

**Search & Discovery:**
• `/search <query>` - Search for songs
• `/lyrics <song>` - Get song lyrics
• `/spotify <query>` - Search Spotify

**Examples:**
• `/play never gonna give you up`
• `/play https://youtube.com/watch?v=dQw4w9WgXcQ`
• `/volume 150`
• `/queue`

**Note:** You must be in a voice chat to use music commands!
        """
    
    def get_admin_help(self) -> str:
        """Get admin control help"""
        return """
⚙️ **Admin Control Commands**

**Group Settings:**
• `/settings` - Open settings panel
• `/setlang <language>` - Set bot language
• `/timezone <zone>` - Set group timezone
• `/prefix <symbol>` - Change command prefix

**Content Filtering:**
• `/filter <word>` - Add word to filter
• `/unfilter <word>` - Remove filtered word
• `/filters` - List active filters
• `/nsfw <on/off>` - Toggle NSFW detection

**Anti-Spam:**
• `/antispam <on/off>` - Toggle anti-spam
• `/captcha <on/off>` - Enable/disable captcha
• `/cas <on/off>` - Toggle CAS integration

**Welcome System:**
• `/setwelcome <text>` - Set welcome message
• `/setgoodbye <text>` - Set goodbye message
• `/welcome <on/off>` - Toggle welcome messages

**Logging:**
• `/logchannel <channel>` - Set log channel
• `/loglevel <level>` - Set logging level
• `/exportlogs` - Export chat logs

**Automation:**
• `/autodel <time>` - Auto-delete messages
• `/slowmode <time>` - Set slow mode
• `/raidmode <on/off>` - Toggle raid protection

**Federation:**
• `/fban <user> [reason]` - Federation ban
• `/unfban <user>` - Remove federation ban
• `/joinfed <fed_id>` - Join federation

**Examples:**
• `/setwelcome Welcome {mention} to {chat}!`
• `/filter spam`
• `/autodel 1h`
        """
    
    def get_fun_help(self) -> str:
        """Get fun and interactive help"""
        return """
🎮 **Fun & Interactive Commands**

**Games:**
• `/game` - Start a game session
• `/trivia` - Play trivia quiz
• `/hangman` - Play hangman
• `/rps` - Rock, paper, scissors

**Polls & Voting:**
• `/poll <question>` - Create poll
• `/quiz <question>` - Create quiz
• `/vote <option>` - Vote in poll
• `/results` - Show poll results

**Entertainment:**
• `/joke` - Get a random joke
• `/fact` - Get interesting fact
• `/meme` - Get random meme
• `/quote` - Inspirational quote

**Utilities:**
• `/weather <city>` - Check weather
• `/time <timezone>` - Show time
• `/calc <expression>` - Calculator
• `/translate <text>` - Translate text

**Social:**
• `/afk <reason>` - Set AFK status
• `/profile` - Show your profile
• `/level` - Check user level
• `/leaderboard` - Show top users

**Random:**
• `/roll <sides>` - Roll dice
• `/flip` - Flip coin
• `/choose <options>` - Random choice
• `/8ball <question>` - Magic 8-ball

**Examples:**
• `/poll "Best programming language?" Python, JavaScript, Java`
• `/weather London`
• `/translate Hello world to Spanish`
        """
    
    def get_settings_help(self) -> str:
        """Get settings help"""
        return """
⚙️ **Bot Settings**

**Configuration Panel:**
• `/settings` - Open main settings menu
• `/config` - Show current configuration

**Language & Region:**
• `/setlang en` - English
• `/setlang es` - Spanish  
• `/setlang fr` - French
• `/setlang de` - German
• `/setlang ru` - Russian
• `/setlang zh` - Chinese

**Time Zones:**
• `/timezone UTC` - UTC
• `/timezone EST` - Eastern Time
• `/timezone PST` - Pacific Time
• `/timezone CET` - Central European Time

**Command Prefix:**
• `/prefix !` - Use ! instead of /
• `/prefix .` - Use . instead of /
• `/prefix /` - Default prefix

**Privacy Settings:**
• `/privacy` - Privacy settings
• `/datacollection` - Data collection settings
• `/exportdata` - Export your data

**Notification Settings:**
• `/notifications` - Notification preferences
• `/mentions` - Mention settings
• `/sounds` - Sound preferences

**Advanced:**
• `/reset` - Reset all settings
• `/backup` - Backup configuration
• `/restore` - Restore from backup

**Note:** Some settings require admin permissions!
        """
    
    def get_full_help(self) -> str:
        """Get complete command list"""
        return f"""
📚 **Complete Command List - {self.bot_name}**

**🔰 BASIC COMMANDS**
• `/start` - Start the bot
• `/help` - Show help menu  
• `/ping` - Check bot status
• `/info` - Bot information
• `/stats` - Bot statistics

**🛡️ MODERATION**
• `/ban`, `/tban`, `/unban` - Ban management
• `/mute`, `/tmute`, `/unmute` - Mute management  
• `/kick` - Remove user
• `/warn`, `/warnings`, `/resetwarn` - Warning system
• `/restrict`, `/unrestrict` - Permission management
• `/dban`, `/dmute`, `/dkick` - Delete + action
• `/sban`, `/smute`, `/skick` - Silent actions

**🎵 MUSIC PLAYER**
• `/play`, `/pause`, `/resume`, `/skip`, `/stop`
• `/queue`, `/clearqueue`, `/shuffle`, `/loop`
• `/volume`, `/quality`
• `/playlist`, `/saveplaylist`, `/loadplaylist`
• `/search`, `/lyrics`, `/spotify`

**⚙️ ADMIN CONTROLS**
• `/settings`, `/config`
• `/setlang`, `/timezone`, `/prefix`
• `/filter`, `/unfilter`, `/filters`
• `/antispam`, `/captcha`, `/cas`
• `/setwelcome`, `/setgoodbye`, `/welcome`
• `/logchannel`, `/loglevel`, `/exportlogs`
• `/autodel`, `/slowmode`, `/raidmode`

**🎮 FUN COMMANDS**
• `/game`, `/trivia`, `/hangman`, `/rps`
• `/poll`, `/quiz`, `/vote`, `/results`
• `/joke`, `/fact`, `/meme`, `/quote`
• `/weather`, `/time`, `/calc`, `/translate`
• `/afk`, `/profile`, `/level`, `/leaderboard`
• `/roll`, `/flip`, `/choose`, `/8ball`

**🤖 FEDERATION**
• `/fban`, `/unfban`, `/joinfed`
• `/fedinfo`, `/fedadmins`, `/leavefed`

**📊 UTILITIES**
• `/report`, `/admin` - Report issues
• `/rules` - Show group rules
• `/notes`, `/save`, `/get` - Note system
• `/afk` - Away from keyboard

**🔧 SUDO COMMANDS** (Owner only)
• `/addsudo`, `/delsudo`, `/sudolist`
• `/broadcast`, `/gbroadcast`
• `/leavechat`, `/joinchat`
• `/restart`, `/update`, `/shell`

**Type** `/help <category>` **for detailed information!**
        """
    
    def get_command_description(self, command: str) -> str:
        """Get description for specific command"""
        command_descriptions = {
            "ban": "Ban a user from the group",
            "mute": "Mute a user in the group", 
            "kick": "Kick a user from the group",
            "play": "Play a song or add to queue",
            "pause": "Pause current song",
            "settings": "Open bot settings panel",
            "warn": "Issue a warning to user",
            "filter": "Add a word to filter list",
            "fban": "Ban user across federation",
            "afk": "Set away from keyboard status"
        }
        
        return command_descriptions.get(command.lower(), "Command description not available")
    
    def get_command_syntax(self, command: str) -> str:
        """Get syntax for specific command"""
        command_syntax = {
            "ban": "/ban <username/id> [reason]",
            "mute": "/mute <username/id> [reason]", 
            "play": "/play <song name/URL>",
            "tban": "/tban <username/id> <time> [reason]",
            "tmute": "/tmute <username/id> <time> [reason]",
            "filter": "/filter <word to filter>",
            "setwelcome": "/setwelcome <welcome message>",
            "poll": "/poll <question> <option1> <option2> ...",
            "weather": "/weather <city name>"
        }
        
        return command_syntax.get(command.lower(), f"/{command}")
    
    def search_commands(self, query: str) -> list:
        """Search for commands matching query"""
        all_commands = [
            "start", "help", "ping", "ban", "tban", "unban", "mute", "tmute", "unmute",
            "kick", "warn", "warnings", "resetwarn", "restrict", "unrestrict",
            "play", "pause", "resume", "skip", "stop", "queue", "volume",
            "settings", "filter", "unfilter", "antispam", "captcha", "fban",
            "poll", "quiz", "joke", "weather", "afk", "profile"
        ]
        
        query = query.lower()
        return [cmd for cmd in all_commands if query in cmd]
    
    def get_feature_list(self) -> list:
        """Get list of all bot features"""
        return [
            "Advanced Moderation System",
            "Anti-Spam Protection", 
            "CAPTCHA Verification",
            "Music Player with YouTube",
            "Welcome/Goodbye Messages",
            "Federation System",
            "Content Filtering",
            "NSFW Detection",
            "Polls and Quizzes",
            "Weather Information",
            "Translation Services",
            "AFK System",
            "User Profiles",
            "Logging System",
            "Auto-moderation",
            "Custom Commands",
            "Backup System",
            "Multi-language Support"
        ]