import asyncio
import logging
import os
import sys
from pyrogram import Client, filters, idle
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import FloodWait, UserNotParticipant
import traceback

from config import Config
from database import Database
from moderation import Moderation
from music import MusicPlayer
from antiflood import AntiFlood
from captcha import CaptchaSystem
from welcome import WelcomeSystem
from federation import FederationSystem
from filters import ContentFilter
from nsfw import NSFWDetector
from sudo import SudoManager
from help import HelpSystem

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("algora.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Initialize bot
Config.ensure_directories()

app = Client(
    "AlgoraBot",
    api_id=Config.API_ID,
    api_hash=Config.API_HASH,
    bot_token=Config.BOT_TOKEN,
    plugins=dict(root="plugins")
)

# Initialize systems
db = Database()
moderation = Moderation(app, db)
music = MusicPlayer(app, db)
antiflood = AntiFlood(db)
captcha = CaptchaSystem(app, db)
welcome = WelcomeSystem(app, db)
federation = FederationSystem(db)
content_filter = ContentFilter(db)
nsfw = NSFWDetector()
sudo_manager = SudoManager(db)
help_system = HelpSystem()

async def initialize_systems():
    """Initialize all bot systems"""
    try:
        await db.initialize()
        await music.initialize()
        logger.info("All systems initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize systems: {e}")
        raise

@app.on_message(filters.command("start") & filters.private)
async def start_command(client: Client, message: Message):
    """Start command handler"""
    try:
        user = message.from_user
        
        # Create inline keyboard with help button and group links
        keyboard = [
            [InlineKeyboardButton("🎵 Music Player", callback_data="music_help")],
            [InlineKeyboardButton("🛡️ Moderation", callback_data="mod_help")],
            [InlineKeyboardButton("⚙️ Bot Settings", callback_data="settings_help")],
            [InlineKeyboardButton("📚 All Features", callback_data="full_help")],
        ]
        
        # Add group links
        for name, link in Config.GROUP_LINKS:
            keyboard.append([InlineKeyboardButton(f"🔗 {name}", url=link)])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        welcome_text = f"""
🤖 **Welcome to {Config.BOT_NAME}**

I'm a powerful all-in-one Telegram bot with advanced moderation, music, and automation features.

**What I can do:**
• 🛡️ Advanced moderation and anti-spam
• 🎵 High-quality music player
• 🎯 Content filtering and NSFW detection
• 🤝 Federation system
• 📊 Analytics and logging
• 🎮 Interactive games and polls

Click the buttons below to explore my features!
        """
        
        await message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode="markdown")
        
    except Exception as e:
        logger.error(f"Error in start command: {e}")

@app.on_message(filters.command("help") | filters.command("help"))
async def help_command(client: Client, message: Message):
    """Help command handler"""
    try:
        help_text = help_system.get_main_help()
        
        keyboard = [
            [InlineKeyboardButton("🛡️ Moderation", callback_data="mod_help")],
            [InlineKeyboardButton("🎵 Music", callback_data="music_help")],
            [InlineKeyboardButton("⚙️ Admin", callback_data="admin_help")],
            [InlineKeyboardButton("🎮 Fun", callback_data="fun_help")],
            [InlineKeyboardButton("📚 All Commands", callback_data="all_help")]
        ]
        
        await message.reply_text(help_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="markdown")
    except Exception as e:
        logger.error(f"Error in help command: {e}")

@app.on_callback_query()
async def handle_callbacks(client: Client, callback_query: CallbackQuery):
    """Handle all callback queries"""
    try:
        data = callback_query.data
        
        if data == "music_help":
            await callback_query.message.edit_text(
                help_system.get_music_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        elif data == "mod_help":
            await callback_query.message.edit_text(
                help_system.get_moderation_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        elif data == "admin_help":
            await callback_query.message.edit_text(
                help_system.get_admin_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        elif data == "fun_help":
            await callback_query.message.edit_text(
                help_system.get_fun_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        elif data == "all_help":
            await callback_query.message.edit_text(
                help_system.get_full_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        elif data == "back_help":
            await callback_query.message.edit_text(
                help_system.get_main_help(),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🛡️ Moderation", callback_data="mod_help")],
                    [InlineKeyboardButton("🎵 Music", callback_data="music_help")],
                    [InlineKeyboardButton("⚙️ Admin", callback_data="admin_help")],
                    [InlineKeyboardButton("🎮 Fun", callback_data="fun_help")],
                    [InlineKeyboardButton("📚 All Commands", callback_data="all_help")]
                ]),
                parse_mode="markdown"
            )
        elif data == "settings_help":
            await callback_query.message.edit_text(
                help_system.get_settings_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        elif data == "full_help":
            await callback_query.message.edit_text(
                help_system.get_full_help(),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_help")]]),
                parse_mode="markdown"
            )
        
        await callback_query.answer()
        
    except Exception as e:
        logger.error(f"Error handling callback: {e}")
        await callback_query.answer("An error occurred!")

@app.on_message(filters.command("ping"))
async def ping_command(client: Client, message: Message):
    """Ping command to check bot responsiveness"""
    try:
        start_time = asyncio.get_event_loop().time()
        await message.reply_text("🚀 Pinging...")
        end_time = asyncio.get_event_loop().time()
        
        ping_time = round((end_time - start_time) * 1000, 2)
        await message.reply_text(f"🏓 Pong! Response time: {ping_time}ms")
        
    except Exception as e:
        logger.error(f"Error in ping command: {e}")

@app.on_message(filters.new_chat_members)
async def welcome_new_members(client: Client, message: Message):
    """Welcome new members"""
    try:
        await welcome.handle_new_members(message)
    except Exception as e:
        logger.error(f"Error welcoming new members: {e}")

@app.on_message(filters.left_chat_member)
async def goodbye_members(client: Client, message: Message):
    """Handle members leaving"""
    try:
        await welcome.handle_member_leave(message)
    except Exception as e:
        logger.error(f"Error handling member leave: {e}")

@app.on_message(filters.group & ~filters.private)
async def handle_group_messages(client: Client, message: Message):
    """Handle group messages for anti-spam and filtering"""
    try:
        # Check anti-flood
        if await antiflood.is_flooding(message.from_user.id, message.chat.id):
            await moderation.silent_action(message, "mute", duration=300)
            return
        
        # Check content filters
        if await content_filter.should_filter(message):
            await message.delete()
            return
        
        # Check NSFW content
        if message.photo or message.video:
            nsfw_score = await nsfw.check_media(message)
            if nsfw_score > Config.NSFW_DETECTION_THRESHOLD:
                await message.delete()
                await message.reply_text("⚠️ NSFW content detected and removed!")
                return
        
        # Check for spam
        spam_score = await antiflood.calculate_spam_score(message)
        if spam_score > Config.SPAM_DETECTION_LIMIT:
            await moderation.auto_moderate(message)
            return
            
    except Exception as e:
        logger.error(f"Error handling group message: {e}")

async def main():
    """Main function to start the bot"""
    try:
        await initialize_systems()
        await app.start()
        logger.info(f"{Config.BOT_NAME} started successfully!")
        
        # Keep the bot running
        await idle()
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        traceback.print_exc()
    finally:
        await app.stop()

if __name__ == "__main__":
    # Run the bot
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())