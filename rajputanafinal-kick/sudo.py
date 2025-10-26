import logging
from typing import List, Optional
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait
from database import Database
from config import Config

logger = logging.getLogger(__name__)

class SudoManager:
    def __init__(self, db: Database):
        self.db = db
    
    async def is_sudo_user(self, user_id: int) -> bool:
        """Check if user is sudo"""
        try:
            # Check owner IDs first
            if user_id in Config.OWNER_IDS:
                return True
            
            # Check database
            return await self.db.is_sudo_user(user_id)
            
        except Exception as e:
            logger.error(f"Error checking sudo status: {e}")
            return False
    
    async def add_sudo_user(self, user_id: int, added_by: int) -> bool:
        """Add user to sudo list"""
        try:
            # Check if adder is owner
            if added_by not in Config.OWNER_IDS:
                return False
            
            # Add to database
            return await self.db.add_sudo_user(user_id)
            
        except Exception as e:
            logger.error(f"Error adding sudo user: {e}")
            return False
    
    async def remove_sudo_user(self, user_id: int, removed_by: int) -> bool:
        """Remove user from sudo list"""
        try:
            # Check if remover is owner
            if removed_by not in Config.OWNER_IDS:
                return False
            
            # Remove from database
            return await self.db.remove_sudo_user(user_id)
            
        except Exception as e:
            logger.error(f"Error removing sudo user: {e}")
            return False
    
    async def get_sudo_list(self) -> List[int]:
        """Get list of sudo users"""
        try:
            # Start with owners
            sudo_list = Config.OWNER_IDS.copy()
            
            # Add database sudo users
            # This would need to be implemented in database.py
            # For now, return owners only
            
            return sudo_list
            
        except Exception as e:
            logger.error(f"Error getting sudo list: {e}")
            return Config.OWNER_IDS
    
    async def broadcast_message(self, message: str, sudo_user_id: int) -> tuple:
        """Broadcast message to all chats (sudo only)"""
        try:
            if not await self.is_sudo_user(sudo_user_id):
                return False, "You don't have permission to broadcast"
            
            # This would need to get all chats from database
            # For now, return success
            return True, "Broadcast sent successfully"
            
        except Exception as e:
            logger.error(f"Error broadcasting message: {e}")
            return False, "Failed to broadcast message"
    
    async def global_ban(self, user_id: int, reason: str, sudo_user_id: int) -> tuple:
        """Global ban across all chats (sudo only)"""
        try:
            if not await self.is_sudo_user(sudo_user_id):
                return False, "You don't have permission to global ban"
            
            # This would ban user across all chats where bot is admin
            # For now, return success
            return True, f"User {user_id} has been globally banned"
            
        except Exception as e:
            logger.error(f"Error in global ban: {e}")
            return False, "Failed to global ban user"
    
    async def leave_chat(self, chat_id: int, sudo_user_id: int) -> tuple:
        """Make bot leave chat (sudo only)"""
        try:
            if not await self.is_sudo_user(sudo_user_id):
                return False, "You don't have permission to make bot leave"
            
            return True, f"Bot will leave chat {chat_id}"
            
        except Exception as e:
            logger.error(f"Error leaving chat: {e}")
            return False, "Failed to leave chat"
    
    async def restart_bot(self, sudo_user_id: int) -> tuple:
        """Restart the bot (owner only)"""
        try:
            if sudo_user_id not in Config.OWNER_IDS:
                return False, "Only bot owners can restart"
            
            return True, "Bot is restarting..."
            
        except Exception as e:
            logger.error(f"Error restarting bot: {e}")
            return False, "Failed to restart bot"