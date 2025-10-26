import asyncio
import logging
import os
import re
from typing import Dict, List, Optional
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.errors import FloodWait, UserAlreadyParticipant, UserNotParticipant
import yt_dlp
from database import Database
from config import Config

logger = logging.getLogger(__name__)

class MusicPlayer:
    def __init__(self, client: Client, db: Database):
        self.client = client
        self.db = db
        self.active_chats = {}  # Store active music sessions
        self.current_songs = {}  # Store currently playing songs
        self.is_playing = {}  # Track playing status
        
    async def initialize(self):
        """Initialize music player"""
        try:
            # Ensure downloads directory exists
            os.makedirs(Config.DOWNLOAD_PATH, exist_ok=True)
            logger.info("Music player initialized")
        except Exception as e:
            logger.error(f"Error initializing music player: {e}")
    
    def extract_youtube_info(self, url: str) -> Optional[Dict]:
        """Extract YouTube video information"""
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'extractaudio': True,
                'audioformat': 'mp3',
                'outtmpl': '%(title)s.%(ext)s',
                'restrictfilenames': True,
                'noplaylist': True,
                'nocheckcertificate': True,
                'ignoreerrors': False,
                'logtostderr': False,
                'quiet': True,
                'no_warnings': True,
                'default_search': 'auto',
                'source_address': '0.0.0.0',
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'url': info.get('webpage_url', url),
                    'thumbnail': info.get('thumbnail'),
                    'uploader': info.get('uploader', 'Unknown'),
                    'views': info.get('view_count', 0)
                }
        except Exception as e:
            logger.error(f"Error extracting YouTube info: {e}")
            return None
    
    async def search_youtube(self, query: str) -> Optional[Dict]:
        """Search YouTube for videos"""
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'extractaudio': True,
                'audioformat': 'mp3',
                'outtmpl': '%(title)s.%(ext)s',
                'restrictfilenames': True,
                'noplaylist': True,
                'nocheckcertificate': True,
                'ignoreerrors': False,
                'logtostderr': False,
                'quiet': True,
                'no_warnings': True,
                'default_search': 'ytsearch',
                'source_address': '0.0.0.0',
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                search_query = f"ytsearch1:{query}"
                info = ydl.extract_info(search_query, download=False)
                
                if 'entries' in info and len(info['entries']) > 0:
                    entry = info['entries'][0]
                    return {
                        'title': entry.get('title', 'Unknown'),
                        'duration': entry.get('duration', 0),
                        'url': entry.get('webpage_url', ''),
                        'thumbnail': entry.get('thumbnail'),
                        'uploader': entry.get('uploader', 'Unknown'),
                        'views': entry.get('view_count', 0)
                    }
            
            return None
        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
            return None
    
    async def download_audio(self, url: str, chat_id: int) -> Optional[str]:
        """Download audio from YouTube"""
        try:
            file_path = os.path.join(Config.DOWNLOAD_PATH, f"{chat_id}_temp.mp3")
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'extractaudio': True,
                'audioformat': 'mp3',
                'outtmpl': file_path,
                'restrictfilenames': True,
                'noplaylist': True,
                'nocheckcertificate': True,
                'ignoreerrors': False,
                'logtostderr': False,
                'quiet': True,
                'no_warnings': True,
                'default_search': 'auto',
                'source_address': '0.0.0.0',
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            if os.path.exists(file_path):
                return file_path
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error downloading audio: {e}")
            return None
    
    async def play_song(self, chat_id: int, song_data: Dict, requested_by: int):
        """Play song in voice chat"""
        try:
            # Check if already playing
            if self.is_playing.get(chat_id, False):
                # Add to queue instead
                return await self.add_to_queue(chat_id, song_data, requested_by)
            
            # Download the audio
            file_path = await self.download_audio(song_data['url'], chat_id)
            if not file_path:
                return False
            
            # Start playing
            self.current_songs[chat_id] = {
                **song_data,
                'requested_by': requested_by,
                'file_path': file_path
            }
            self.is_playing[chat_id] = True
            
            # Here you would integrate with a voice chat library
            # For now, we'll simulate playback
            logger.info(f"Playing {song_data['title']} in {chat_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error playing song: {e}")
            return False
    
    async def add_to_queue(self, chat_id: int, song_data: Dict, requested_by: int) -> bool:
        """Add song to queue"""
        try:
            # Check queue limit
            queue = await self.db.get_queue(chat_id)
            if len(queue) >= Config.QUEUE_LIMIT:
                return False
            
            # Add to database queue
            queue_data = {
                **song_data,
                'requested_by': requested_by
            }
            
            return await self.db.add_to_queue(chat_id, queue_data)
            
        except Exception as e:
            logger.error(f"Error adding to queue: {e}")
            return False
    
    async def get_queue(self, chat_id: int) -> List[Dict]:
        """Get current queue"""
        try:
            return await self.db.get_queue(chat_id)
        except Exception as e:
            logger.error(f"Error getting queue: {e}")
            return []
    
    async def skip_song(self, chat_id: int) -> bool:
        """Skip current song"""
        try:
            if chat_id in self.is_playing:
                self.is_playing[chat_id] = False
                
                # Clean up current song file
                if chat_id in self.current_songs:
                    file_path = self.current_songs[chat_id].get('file_path')
                    if file_path and os.path.exists(file_path):
                        os.remove(file_path)
                
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error skipping song: {e}")
            return False
    
    async def pause_song(self, chat_id: int) -> bool:
        """Pause current song"""
        try:
            if chat_id in self.active_chats:
                # Here you would pause the actual audio playback
                logger.info(f"Paused song in {chat_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error pausing song: {e}")
            return False
    
    async def resume_song(self, chat_id: int) -> bool:
        """Resume current song"""
        try:
            if chat_id in self.active_chats:
                # Here you would resume the actual audio playback
                logger.info(f"Resumed song in {chat_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error resuming song: {e}")
            return False
    
    async def stop_playback(self, chat_id: int) -> bool:
        """Stop playback and clear queue"""
        try:
            # Stop current song
            if chat_id in self.is_playing:
                self.is_playing[chat_id] = False
            
            # Clear queue
            await self.db.clear_queue(chat_id)
            
            # Clean up current song file
            if chat_id in self.current_songs:
                file_path = self.current_songs[chat_id].get('file_path')
                if file_path and os.path.exists(file_path):
                    os.remove(file_path)
                del self.current_songs[chat_id]
            
            logger.info(f"Stopped playback in {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error stopping playback: {e}")
            return False
    
    def create_music_controls(self) -> InlineKeyboardMarkup:
        """Create music control buttons"""
        keyboard = [
            [
                InlineKeyboardButton("⏸️ Pause", callback_data="music_pause"),
                InlineKeyboardButton("▶️ Resume", callback_data="music_resume")
            ],
            [
                InlineKeyboardButton("⏭️ Skip", callback_data="music_skip"),
                InlineKeyboardButton("⏹️ Stop", callback_data="music_stop")
            ],
            [
                InlineKeyboardButton("📋 Queue", callback_data="music_queue"),
                InlineKeyboardButton("🔊 Volume", callback_data="music_volume")
            ]
        ]
        return InlineKeyboardMarkup(keyboard)

# Music command handlers
async def handle_play_command(client: Client, message: Message, music_player: MusicPlayer):
    """Handle /play command"""
    try:
        if len(message.command) < 2:
            await message.reply_text("❌ Please provide a song name or YouTube URL!")
            return
        
        query = " ".join(message.command[1:])
        chat_id = message.chat.id
        user_id = message.from_user.id
        
        # Check if user is in voice chat
        try:
            user = await client.get_chat_member(chat_id, user_id)
            if not user or not hasattr(user, 'voice') or not user.voice:
                await message.reply_text("❌ You need to be in a voice chat to use this command!")
                return
        except Exception:
            await message.reply_text("❌ You need to be in a voice chat to use this command!")
            return
        
        # Search or extract song info
        song_data = None
        
        if query.startswith(('http://', 'https://')):
            # YouTube URL
            song_data = music_player.extract_youtube_info(query)
        else:
            # Search query
            song_data = await music_player.search_youtube(query)
        
        if not song_data:
            await message.reply_text("❌ Could not find the song!")
            return
        
        # Play or queue the song
        success = await music_player.play_song(chat_id, song_data, user_id)
        
        if success:
            duration_text = f"{song_data['duration']//60}:{song_data['duration']%60:02d}" if song_data['duration'] else "Unknown"
            
            response_text = f"""
🎵 **Now Playing**

📋 **Title:** {song_data['title']}
⏱️ **Duration:** {duration_text}
👤 **Requested by:** {message.from_user.mention}
            """
            
            if song_data.get('thumbnail'):
                await message.reply_photo(
                    song_data['thumbnail'],
                    caption=response_text,
                    reply_markup=music_player.create_music_controls()
                )
            else:
                await message.reply_text(
                    response_text,
                    reply_markup=music_player.create_music_controls()
                )
        else:
            # Add to queue
            success = await music_player.add_to_queue(chat_id, song_data, user_id)
            if success:
                await message.reply_text(f"✅ Added to queue: {song_data['title']}")
            else:
                await message.reply_text("❌ Queue is full!")
    
    except Exception as e:
        logger.error(f"Error in play command: {e}")
        await message.reply_text("❌ An error occurred while processing your request!")

async def handle_queue_command(client: Client, message: Message, music_player: MusicPlayer):
    """Handle /queue command"""
    try:
        chat_id = message.chat.id
        queue = await music_player.get_queue(chat_id)
        
        if not queue:
            await message.reply_text("📋 Queue is empty!")
            return
        
        queue_text = "📋 **Current Queue**\n\n"
        
        for i, song in enumerate(queue, 1):
            duration_text = f"{song['duration']//60}:{song['duration']%60:02d}" if song.get('duration') else "Unknown"
            queue_text += f"{i}. {song['title']} ({duration_text})\n"
        
        await message.reply_text(queue_text)
    
    except Exception as e:
        logger.error(f"Error in queue command: {e}")
        await message.reply_text("❌ An error occurred!")

async def handle_skip_command(client: Client, message: Message, music_player: MusicPlayer):
    """Handle /skip command"""
    try:
        chat_id = message.chat.id
        
        # Check if user is admin or song requester
        # (Add permission checks here)
        
        success = await music_player.skip_song(chat_id)
        
        if success:
            await message.reply_text("⏭️ Skipped current song!")
        else:
            await message.reply_text("❌ No song is currently playing!")
    
    except Exception as e:
        logger.error(f"Error in skip command: {e}")
        await message.reply_text("❌ An error occurred!")

async def handle_pause_command(client: Client, message: Message, music_player: MusicPlayer):
    """Handle /pause command"""
    try:
        chat_id = message.chat.id
        success = await music_player.pause_song(chat_id)
        
        if success:
            await message.reply_text("⏸️ Paused current song!")
        else:
            await message.reply_text("❌ No song is currently playing!")
    
    except Exception as e:
        logger.error(f"Error in pause command: {e}")
        await message.reply_text("❌ An error occurred!")

async def handle_resume_command(client: Client, message: Message, music_player: MusicPlayer):
    """Handle /resume command"""
    try:
        chat_id = message.chat.id
        success = await music_player.resume_song(chat_id)
        
        if success:
            await message.reply_text("▶️ Resumed playback!")
        else:
            await message.reply_text("❌ No song is paused!")
    
    except Exception as e:
        logger.error(f"Error in resume command: {e}")
        await message.reply_text("❌ An error occurred!")

async def handle_stop_command(client: Client, message: Message, music_player: MusicPlayer):
    """Handle /stop command"""
    try:
        chat_id = message.chat.id
        success = await music_player.stop_playback(chat_id)
        
        if success:
            await message.reply_text("⏹️ Stopped playback and cleared queue!")
        else:
            await message.reply_text("❌ No active playback!")
    
    except Exception as e:
        logger.error(f"Error in stop command: {e}")
        await message.reply_text("❌ An error occurred!")

async def handle_music_callbacks(client: Client, callback_query: CallbackQuery, music_player: MusicPlayer):
    """Handle music control callbacks"""
    try:
        chat_id = callback_query.message.chat.id
        user_id = callback_query.from_user.id
        data = callback_query.data
        
        # Check if user is in voice chat
        try:
            user = await client.get_chat_member(chat_id, user_id)
            if not user or not hasattr(user, 'voice') or not user.voice:
                await callback_query.answer("❌ You need to be in voice chat!", show_alert=True)
                return
        except Exception:
            await callback_query.answer("❌ You need to be in voice chat!", show_alert=True)
            return
        
        if data == "music_pause":
            success = await music_player.pause_song(chat_id)
            await callback_query.answer("⏸️ Paused" if success else "❌ Failed")
        
        elif data == "music_resume":
            success = await music_player.resume_song(chat_id)
            await callback_query.answer("▶️ Resumed" if success else "❌ Failed")
        
        elif data == "music_skip":
            success = await music_player.skip_song(chat_id)
            await callback_query.answer("⏭️ Skipped" if success else "❌ Failed")
        
        elif data == "music_stop":
            success = await music_player.stop_playback(chat_id)
            await callback_query.answer("⏹️ Stopped" if success else "❌ Failed")
        
        elif data == "music_queue":
            queue = await music_player.get_queue(chat_id)
            queue_text = f"📋 Queue has {len(queue)} songs" if queue else "📋 Queue is empty"
            await callback_query.answer(queue_text, show_alert=True)
        
        elif data == "music_volume":
            await callback_query.answer("🔊 Volume controls coming soon!", show_alert=True)
    
    except Exception as e:
        logger.error(f"Error handling music callback: {e}")
        await callback_query.answer("❌ An error occurred!")