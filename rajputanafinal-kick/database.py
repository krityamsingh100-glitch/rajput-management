import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import motor.motor_asyncio
from pymongo import MongoClient
import redis.asyncio as redis
from config import Config

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.client = None
        self.db = None
        self.redis_client = None
        
    async def initialize(self):
        """Initialize database connections"""
        try:
            # Initialize MongoDB
            self.client = motor.motor_asyncio.AsyncIOMotorClient(Config.DATABASE_URL)
            self.db = self.client.algora
            
            # Initialize Redis
            self.redis_client = await redis.from_url(Config.REDIS_URL)
            
            # Create indexes
            await self.create_indexes()
            
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    async def create_indexes(self):
        """Create database indexes"""
        try:
            # Users collection indexes
            await self.db.users.create_index("user_id", unique=True)
            await self.db.users.create_index("username")
            
            # Groups collection indexes
            await self.db.groups.create_index("chat_id", unique=True)
            
            # Bans collection indexes
            await self.db.bans.create_index(["user_id", "chat_id"])
            await self.db.bans.create_index("expires_at", expireAfterSeconds=0)
            
            # Mutes collection indexes
            await self.db.mutes.create_index(["user_id", "chat_id"])
            await self.db.mutes.create_index("expires_at", expireAfterSeconds=0)
            
            # Federation collection indexes
            await self.db.federation_bans.create_index("user_id")
            await self.db.federation_bans.create_index("fed_id")
            
            # Music queue indexes
            await self.db.music_queue.create_index("chat_id")
            
            logger.info("Database indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
    
    # User Management
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user data"""
        return await self.db.users.find_one({"user_id": user_id})
    
    async def update_user(self, user_id: int, data: Dict) -> bool:
        """Update user data"""
        try:
            result = await self.db.users.update_one(
                {"user_id": user_id},
                {"$set": data},
                upsert=True
            )
            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return False
    
    async def add_sudo_user(self, user_id: int) -> bool:
        """Add user to sudo list"""
        try:
            await self.db.sudo_users.update_one(
                {"user_id": user_id},
                {"$set": {"added_at": datetime.utcnow()}},
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"Error adding sudo user {user_id}: {e}")
            return False
    
    async def remove_sudo_user(self, user_id: int) -> bool:
        """Remove user from sudo list"""
        try:
            result = await self.db.sudo_users.delete_one({"user_id": user_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error removing sudo user {user_id}: {e}")
            return False
    
    async def is_sudo_user(self, user_id: int) -> bool:
        """Check if user is sudo"""
        if user_id in Config.OWNER_IDS:
            return True
        
        try:
            user = await self.db.sudo_users.find_one({"user_id": user_id})
            return user is not None
        except Exception as e:
            logger.error(f"Error checking sudo status for {user_id}: {e}")
            return False
    
    # Group Management
    async def get_group(self, chat_id: int) -> Optional[Dict]:
        """Get group data"""
        return await self.db.groups.find_one({"chat_id": chat_id})
    
    async def update_group(self, chat_id: int, data: Dict) -> bool:
        """Update group settings"""
        try:
            result = await self.db.groups.update_one(
                {"chat_id": chat_id},
                {"$set": data},
                upsert=True
            )
            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            logger.error(f"Error updating group {chat_id}: {e}")
            return False
    
    # Moderation Actions
    async def ban_user(self, user_id: int, chat_id: int, reason: str = None, duration: int = None) -> bool:
        """Ban user from group"""
        try:
            ban_data = {
                "user_id": user_id,
                "chat_id": chat_id,
                "reason": reason,
                "banned_at": datetime.utcnow(),
                "banned_by": None  # Will be set by caller
            }
            
            if duration:
                ban_data["expires_at"] = datetime.utcnow() + timedelta(seconds=duration)
            
            result = await self.db.bans.insert_one(ban_data)
            return result.inserted_id is not None
        except Exception as e:
            logger.error(f"Error banning user {user_id} in {chat_id}: {e}")
            return False
    
    async def unban_user(self, user_id: int, chat_id: int) -> bool:
        """Unban user from group"""
        try:
            result = await self.db.bans.delete_one({"user_id": user_id, "chat_id": chat_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error unbanning user {user_id} in {chat_id}: {e}")
            return False
    
    async def is_user_banned(self, user_id: int, chat_id: int) -> bool:
        """Check if user is banned"""
        try:
            ban = await self.db.bans.find_one({"user_id": user_id, "chat_id": chat_id})
            return ban is not None
        except Exception as e:
            logger.error(f"Error checking ban status for {user_id} in {chat_id}: {e}")
            return False
    
    async def mute_user(self, user_id: int, chat_id: int, reason: str = None, duration: int = None) -> bool:
        """Mute user in group"""
        try:
            mute_data = {
                "user_id": user_id,
                "chat_id": chat_id,
                "reason": reason,
                "muted_at": datetime.utcnow(),
                "muted_by": None  # Will be set by caller
            }
            
            if duration:
                mute_data["expires_at"] = datetime.utcnow() + timedelta(seconds=duration)
            
            result = await self.db.mutes.insert_one(mute_data)
            return result.inserted_id is not None
        except Exception as e:
            logger.error(f"Error muting user {user_id} in {chat_id}: {e}")
            return False
    
    async def unmute_user(self, user_id: int, chat_id: int) -> bool:
        """Unmute user in group"""
        try:
            result = await self.db.mutes.delete_one({"user_id": user_id, "chat_id": chat_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error unmuting user {user_id} in {chat_id}: {e}")
            return False
    
    async def is_user_muted(self, user_id: int, chat_id: int) -> bool:
        """Check if user is muted"""
        try:
            mute = await self.db.mutes.find_one({"user_id": user_id, "chat_id": chat_id})
            return mute is not None
        except Exception as e:
            logger.error(f"Error checking mute status for {user_id} in {chat_id}: {e}")
            return False
    
    # Federation Management
    async def create_federation(self, fed_id: str, owner_id: int, name: str) -> bool:
        """Create new federation"""
        try:
            fed_data = {
                "fed_id": fed_id,
                "owner_id": owner_id,
                "name": name,
                "created_at": datetime.utcnow(),
                "groups": [],
                "admins": []
            }
            
            result = await self.db.federations.insert_one(fed_data)
            return result.inserted_id is not None
        except Exception as e:
            logger.error(f"Error creating federation {fed_id}: {e}")
            return False
    
    async def add_fed_ban(self, user_id: int, fed_id: str, reason: str = None) -> bool:
        """Ban user across federation"""
        try:
            ban_data = {
                "user_id": user_id,
                "fed_id": fed_id,
                "reason": reason,
                "banned_at": datetime.utcnow(),
                "banned_by": None
            }
            
            result = await self.db.federation_bans.insert_one(ban_data)
            return result.inserted_id is not None
        except Exception as e:
            logger.error(f"Error adding federation ban for {user_id} in {fed_id}: {e}")
            return False
    
    async def remove_fed_ban(self, user_id: int, fed_id: str) -> bool:
        """Remove federation ban"""
        try:
            result = await self.db.federation_bans.delete_one({"user_id": user_id, "fed_id": fed_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error removing federation ban for {user_id} in {fed_id}: {e}")
            return False
    
    # Music Queue Management
    async def add_to_queue(self, chat_id: int, song_data: Dict) -> bool:
        """Add song to music queue"""
        try:
            queue_data = {
                "chat_id": chat_id,
                "title": song_data.get("title"),
                "url": song_data.get("url"),
                "duration": song_data.get("duration"),
                "requested_by": song_data.get("requested_by"),
                "added_at": datetime.utcnow()
            }
            
            result = await self.db.music_queue.insert_one(queue_data)
            return result.inserted_id is not None
        except Exception as e:
            logger.error(f"Error adding to queue in {chat_id}: {e}")
            return False
    
    async def get_queue(self, chat_id: int) -> List[Dict]:
        """Get music queue for chat"""
        try:
            cursor = self.db.music_queue.find({"chat_id": chat_id}).sort("added_at", 1)
            return await cursor.to_list(length=None)
        except Exception as e:
            logger.error(f"Error getting queue for {chat_id}: {e}")
            return []
    
    async def clear_queue(self, chat_id: int) -> bool:
        """Clear music queue"""
        try:
            result = await self.db.music_queue.delete_many({"chat_id": chat_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error clearing queue for {chat_id}: {e}")
            return False
    
    # Redis Caching
    async def cache_set(self, key: str, value: str, ttl: int = 3600) -> bool:
        """Set cache value"""
        try:
            await self.redis_client.setex(key, ttl, value)
            return True
        except Exception as e:
            logger.error(f"Error setting cache key {key}: {e}")
            return False
    
    async def cache_get(self, key: str) -> Optional[str]:
        """Get cache value"""
        try:
            value = await self.redis_client.get(key)
            return value.decode('utf-8') if value else None
        except Exception as e:
            logger.error(f"Error getting cache key {key}: {e}")
            return None
    
    async def cache_delete(self, key: str) -> bool:
        """Delete cache key"""
        try:
            result = await self.redis_client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Error deleting cache key {key}: {e}")
            return False
    
    # Statistics
    async def increment_stat(self, stat_name: str, value: int = 1) -> bool:
        """Increment bot statistics"""
        try:
            result = await self.db.stats.update_one(
                {"name": stat_name},
                {"$inc": {"value": value}},
                upsert=True
            )
            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            logger.error(f"Error incrementing stat {stat_name}: {e}")
            return False
    
    async def get_stat(self, stat_name: str) -> int:
        """Get bot statistic"""
        try:
            stat = await self.db.stats.find_one({"name": stat_name})
            return stat.get("value", 0) if stat else 0
        except Exception as e:
            logger.error(f"Error getting stat {stat_name}: {e}")
            return 0
    
    async def close(self):
        """Close database connections"""
        try:
            if self.client:
                self.client.close()
            if self.redis_client:
                await self.redis_client.close()
            logger.info("Database connections closed")
        except Exception as e:
            logger.error(f"Error closing database connections: {e}")