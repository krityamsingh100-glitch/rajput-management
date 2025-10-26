import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from pyrogram import Client
from pyrogram.types import Message, ChatPermissions, User
from pyrogram.errors import UserAdminInvalid, ChatAdminRequired, FloodWait, UserNotParticipant
from database import Database
from config import Config

logger = logging.getLogger(__name__)

class Moderation:
    def __init__(self, client: Client, db: Database):
        self.client = client
        self.db = db
        
    async def is_user_admin(self, chat_id: int, user_id: int) -> bool:
        """Check if user is admin in chat"""
        try:
            member = await self.client.get_chat_member(chat_id, user_id)
            return member.status in ["administrator", "creator"]
        except Exception:
            return False
    
    async def has_permission(self, chat_id: int, user_id: int, permission: str) -> bool:
        """Check if user has specific permission"""
        try:
            member = await self.client.get_chat_member(chat_id, user_id)
            if member.status == "creator":
                return True
            if member.status == "administrator":
                return getattr(member, permission, False)
            return False
        except Exception:
            return False
    
    async def ban_user(self, message: Message, user_id: int, reason: str = None, duration: int = None, silent: bool = False):
        """Ban user from group"""
        try:
            chat_id = message.chat.id
            
            # Check permissions
            if not await self.has_permission(chat_id, message.from_user.id, "can_restrict_members"):
                if not silent:
                    await message.reply_text("❌ You don't have permission to ban users!")
                return False
            
            # Check if target is admin/owner
            if await self.is_user_admin(chat_id, user_id):
                if not silent:
                    await message.reply_text("❌ Cannot ban an administrator!")
                return False
            
            # Ban the user
            if duration:
                until_date = datetime.utcnow() + timedelta(seconds=duration)
                await self.client.ban_chat_member(chat_id, user_id, until_date=until_date)
            else:
                await self.client.ban_chat_member(chat_id, user_id)
            
            # Save to database
            await self.db.ban_user(user_id, chat_id, reason, duration)
            
            if not silent:
                ban_text = f"🚫 **Banned** {user_id}"
                if reason:
                    ban_text += f"\n📄 **Reason:** {reason}"
                if duration:
                    ban_text += f"\n⏱️ **Duration:** {duration} seconds"
                ban_text += f"\n👤 **Banned by:** {message.from_user.mention}"
                
                await message.reply_text(ban_text)
            
            # Delete command message if silent
            if silent:
                try:
                    await message.delete()
                except Exception:
                    pass
            
            return True
            
        except ChatAdminRequired:
            if not silent:
                await message.reply_text("❌ I need admin permissions to ban users!")
            return False
        except UserAdminInvalid:
            if not silent:
                await message.reply_text("❌ Cannot ban this user!")
            return False
        except FloodWait as e:
            await asyncio.sleep(e.value)
            return await self.ban_user(message, user_id, reason, duration, silent)
        except Exception as e:
            logger.error(f"Error banning user {user_id}: {e}")
            if not silent:
                await message.reply_text("❌ Failed to ban user!")
            return False
    
    async def unban_user(self, message: Message, user_id: int, silent: bool = False):
        """Unban user from group"""
        try:
            chat_id = message.chat.id
            
            # Check permissions
            if not await self.has_permission(chat_id, message.from_user.id, "can_restrict_members"):
                if not silent:
                    await message.reply_text("❌ You don't have permission to unban users!")
                return False
            
            # Unban the user
            await self.client.unban_chat_member(chat_id, user_id)
            
            # Remove from database
            await self.db.unban_user(user_id, chat_id)
            
            if not silent:
                await message.reply_text(f"✅ **Unbanned** {user_id}")
            
            return True
            
        except ChatAdminRequired:
            if not silent:
                await message.reply_text("❌ I need admin permissions to unban users!")
            return False
        except Exception as e:
            logger.error(f"Error unbanning user {user_id}: {e}")
            if not silent:
                await message.reply_text("❌ Failed to unban user!")
            return False
    
    async def mute_user(self, message: Message, user_id: int, reason: str = None, duration: int = None, silent: bool = False):
        """Mute user in group"""
        try:
            chat_id = message.chat.id
            
            # Check permissions
            if not await self.has_permission(chat_id, message.from_user.id, "can_restrict_members"):
                if not silent:
                    await message.reply_text("❌ You don't have permission to mute users!")
                return False
            
            # Check if target is admin/owner
            if await self.is_user_admin(chat_id, user_id):
                if not silent:
                    await message.reply_text("❌ Cannot mute an administrator!")
                return False
            
            # Mute the user
            permissions = ChatPermissions(
                can_send_messages=False,
                can_send_media_messages=False,
                can_send_other_messages=False,
                can_add_web_page_previews=False
            )
            
            if duration:
                until_date = datetime.utcnow() + timedelta(seconds=duration)
                await self.client.restrict_chat_member(chat_id, user_id, permissions, until_date=until_date)
            else:
                await self.client.restrict_chat_member(chat_id, user_id, permissions)
            
            # Save to database
            await self.db.mute_user(user_id, chat_id, reason, duration)
            
            if not silent:
                mute_text = f"🔇 **Muted** {user_id}"
                if reason:
                    mute_text += f"\n📄 **Reason:** {reason}"
                if duration:
                    mute_text += f"\n⏱️ **Duration:** {duration} seconds"
                mute_text += f"\n👤 **Muted by:** {message.from_user.mention}"
                
                await message.reply_text(mute_text)
            
            # Delete command message if silent
            if silent:
                try:
                    await message.delete()
                except Exception:
                    pass
            
            return True
            
        except ChatAdminRequired:
            if not silent:
                await message.reply_text("❌ I need admin permissions to mute users!")
            return False
        except UserAdminInvalid:
            if not silent:
                await message.reply_text("❌ Cannot mute this user!")
            return False
        except FloodWait as e:
            await asyncio.sleep(e.value)
            return await self.mute_user(message, user_id, reason, duration, silent)
        except Exception as e:
            logger.error(f"Error muting user {user_id}: {e}")
            if not silent:
                await message.reply_text("❌ Failed to mute user!")
            return False
    
    async def unmute_user(self, message: Message, user_id: int, silent: bool = False):
        """Unmute user in group"""
        try:
            chat_id = message.chat.id
            
            # Check permissions
            if not await self.has_permission(chat_id, message.from_user.id, "can_restrict_members"):
                if not silent:
                    await message.reply_text("❌ You don't have permission to unmute users!")
                return False
            
            # Unmute the user
            permissions = ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
            
            await self.client.restrict_chat_member(chat_id, user_id, permissions)
            
            # Remove from database
            await self.db.unmute_user(user_id, chat_id)
            
            if not silent:
                await message.reply_text(f"✅ **Unmuted** {user_id}")
            
            return True
            
        except ChatAdminRequired:
            if not silent:
                await message.reply_text("❌ I need admin permissions to unmute users!")
            return False
        except Exception as e:
            logger.error(f"Error unmuting user {user_id}: {e}")
            if not silent:
                await message.reply_text("❌ Failed to unmute user!")
            return False
    
    async def kick_user(self, message: Message, user_id: int, reason: str = None, silent: bool = False):
        """Kick user from group"""
        try:
            chat_id = message.chat.id
            
            # Check permissions
            if not await self.has_permission(chat_id, message.from_user.id, "can_restrict_members"):
                if not silent:
                    await message.reply_text("❌ You don't have permission to kick users!")
                return False
            
            # Check if target is admin/owner
            if await self.is_user_admin(chat_id, user_id):
                if not silent:
                    await message.reply_text("❌ Cannot kick an administrator!")
                return False
            
            # Kick the user (ban and immediately unban)
            await self.client.ban_chat_member(chat_id, user_id)
            await asyncio.sleep(1)
            await self.client.unban_chat_member(chat_id, user_id)
            
            if not silent:
                kick_text = f"👢 **Kicked** {user_id}"
                if reason:
                    kick_text += f"\n📄 **Reason:** {reason}"
                kick_text += f"\n👤 **Kicked by:** {message.from_user.mention}"
                
                await message.reply_text(kick_text)
            
            # Delete command message if silent
            if silent:
                try:
                    await message.delete()
                except Exception:
                    pass
            
            return True
            
        except ChatAdminRequired:
            if not silent:
                await message.reply_text("❌ I need admin permissions to kick users!")
            return False
        except UserAdminInvalid:
            if not silent:
                await message.reply_text("❌ Cannot kick this user!")
            return False
        except FloodWait as e:
            await asyncio.sleep(e.value)
            return await self.kick_user(message, user_id, reason, silent)
        except Exception as e:
            logger.error(f"Error kicking user {user_id}: {e}")
            if not silent:
                await message.reply_text("❌ Failed to kick user!")
            return False
    
    async def delete_message_action(self, message: Message, action: str, user_id: int = None):
        """Delete message and perform action (dban, dmute, dkick)"""
        try:
            # Delete the target message first
            await message.delete()
            
            if action == "ban":
                return await self.ban_user(message, user_id, "Automated deletion", silent=True)
            elif action == "mute":
                return await self.mute_user(message, user_id, "Automated deletion", silent=True)
            elif action == "kick":
                return await self.kick_user(message, user_id, "Automated deletion", silent=True)
            
            return True
            
        except Exception as e:
            logger.error(f"Error in delete_message_action: {e}")
            return False
    
    async def silent_action(self, message: Message, action: str, user_id: int = None, **kwargs):
        """Perform silent moderation action"""
        try:
            # Delete the command message
            await message.delete()
            
            if action == "ban":
                return await self.ban_user(message, user_id, silent=True, **kwargs)
            elif action == "mute":
                return await self.mute_user(message, user_id, silent=True, **kwargs)
            elif action == "kick":
                return await self.kick_user(message, user_id, silent=True, **kwargs)
            
            return True
            
        except Exception as e:
            logger.error(f"Error in silent_action: {e}")
            return False
    
    async def auto_moderate(self, message: Message):
        """Auto-moderate based on spam score"""
        try:
            # Mute user for spam
            await self.mute_user(message, message.from_user.id, "Automated spam detection", duration=3600, silent=True)
            
            # Delete the spam message
            await message.delete()
            
            logger.info(f"Auto-moderated user {message.from_user.id} for spam")
            
        except Exception as e:
            logger.error(f"Error in auto_moderate: {e}")
    
    async def get_user_warnings(self, user_id: int, chat_id: int) -> int:
        """Get user warning count"""
        try:
            warnings = await self.db.db.user_warnings.find_one({
                "user_id": user_id,
                "chat_id": chat_id
            })
            return warnings.get("count", 0) if warnings else 0
        except Exception as e:
            logger.error(f"Error getting warnings for {user_id}: {e}")
            return 0
    
    async def add_warning(self, user_id: int, chat_id: int, reason: str = None) -> int:
        """Add warning to user"""
        try:
            result = await self.db.db.user_warnings.update_one(
                {"user_id": user_id, "chat_id": chat_id},
                {
                    "$inc": {"count": 1},
                    "$set": {"last_warned": datetime.utcnow()},
                    "$push": {"reasons": reason} if reason else {"$push": {"reasons": "No reason provided"}}
                },
                upsert=True
            )
            
            # Get current warning count
            warnings = await self.get_user_warnings(user_id, chat_id)
            return warnings
            
        except Exception as e:
            logger.error(f"Error adding warning to {user_id}: {e}")
            return 0
    
    async def reset_warnings(self, user_id: int, chat_id: int) -> bool:
        """Reset user warnings"""
        try:
            result = await self.db.db.user_warnings.delete_one({
                "user_id": user_id,
                "chat_id": chat_id
            })
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error resetting warnings for {user_id}: {e}")
            return False
    
    async def restrict_user_permissions(self, message: Message, user_id: int, permissions: ChatPermissions, duration: int = None):
        """Restrict user permissions"""
        try:
            chat_id = message.chat.id
            
            # Check permissions
            if not await self.has_permission(chat_id, message.from_user.id, "can_restrict_members"):
                await message.reply_text("❌ You don't have permission to restrict users!")
                return False
            
            # Check if target is admin/owner
            if await self.is_user_admin(chat_id, user_id):
                await message.reply_text("❌ Cannot restrict an administrator!")
                return False
            
            # Apply restrictions
            if duration:
                until_date = datetime.utcnow() + timedelta(seconds=duration)
                await self.client.restrict_chat_member(chat_id, user_id, permissions, until_date=until_date)
            else:
                await self.client.restrict_chat_member(chat_id, user_id, permissions)
            
            await message.reply_text(f"✅ **Restricted permissions** for {user_id}")
            return True
            
        except ChatAdminRequired:
            await message.reply_text("❌ I need admin permissions to restrict users!")
            return False
        except Exception as e:
            logger.error(f"Error restricting permissions for {user_id}: {e}")
            await message.reply_text("❌ Failed to restrict permissions!")
            return False