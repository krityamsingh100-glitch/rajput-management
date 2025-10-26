import asyncio
import logging
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import re
import requests
from database import Database
from config import Config

logger = logging.getLogger(__name__)

class AntiFlood:
    def __init__(self, db: Database):
        self.db = db
        
        # Message tracking
        self.user_messages = defaultdict(lambda: deque(maxlen=Config.FLOOD_CONTROL_LIMIT))
        self.user_text_history = defaultdict(lambda: deque(maxlen=10))
        self.user_media_history = defaultdict(lambda: deque(maxlen=10))
        
        # Spam detection patterns
        self.spam_patterns = [
            r'(.)\1{4,}',  # Repeated characters (aaaaa)
            r'[A-Z]{5,}',  # Excessive caps (HELLO)
            r'(.)\s*\1\s*\1\s*\1',  # Repeated words
            r'https?://[^\s]+',  # URLs
            r'@[^\s]+',  # Mentions
        ]
        
        self.spam_regexes = [re.compile(pattern, re.IGNORECASE) for pattern in self.spam_patterns]
        
        # CAS (Combot Anti-Spam) integration
        self.cas_api_url = Config.CAS_API_URL
    
    async def is_flooding(self, user_id: int, chat_id: int) -> bool:
        """Check if user is flooding messages"""
        try:
            current_time = time.time()
            user_key = f"{user_id}_{chat_id}"
            
            # Get user's recent messages
            recent_messages = self.user_messages[user_key]
            recent_messages.append(current_time)
            
            # Check if user sent too many messages in short time
            if len(recent_messages) >= 5:  # 5 messages
                time_diff = current_time - recent_messages[0]
                if time_diff < 5:  # In less than 5 seconds
                    logger.info(f"Flood detected for user {user_id} in chat {chat_id}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking flood for user {user_id}: {e}")
            return False
    
    async def calculate_spam_score(self, message) -> float:
        """Calculate spam score for a message (0-10)"""
        try:
            score = 0.0
            text = message.text or message.caption or ""
            user_id = message.from_user.id
            
            # Text-based spam detection
            if text:
                # Check for excessive caps
                caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
                if caps_ratio > 0.7:  # More than 70% caps
                    score += 2.0
                
                # Check for repeated characters
                for pattern in self.spam_regexes:
                    if pattern.search(text):
                        score += 1.5
                
                # Check for repeated messages
                recent_texts = self.user_text_history[user_id]
                if text in recent_texts:
                    score += 2.5
                
                recent_texts.append(text)
                
                # Check for excessive length
                if len(text) > 1000:  # Very long messages
                    score += 1.0
                
                # Check for excessive newlines
                if text.count('\n') > 10:
                    score += 1.0
            
            # Media spam detection
            if message.photo or message.video or message.document:
                media_id = None
                
                if message.photo:
                    media_id = message.photo.file_unique_id
                elif message.video:
                    media_id = message.video.file_unique_id
                elif message.document:
                    media_id = message.document.file_unique_id
                
                if media_id:
                    recent_media = self.user_media_history[user_id]
                    if media_id in recent_media:
                        score += 3.0  # Heavy penalty for duplicate media
                    
                    recent_media.append(media_id)
            
            # Check for excessive emojis
            emoji_count = sum(1 for char in text if ord(char) > 127)
            if emoji_count > 10:
                score += 1.5
            
            # Check for excessive mentions
            mention_count = len(message.entities) if message.entities else 0
            if mention_count > 5:
                score += 2.0
            
            # Check CAS database
            if await self.check_cas(user_id):
                score += 4.0
            
            return min(score, 10.0)  # Cap at 10
            
        except Exception as e:
            logger.error(f"Error calculating spam score: {e}")
            return 0.0
    
    async def check_cas(self, user_id: int) -> bool:
        """Check if user is in CAS (Combot Anti-Spam) database"""
        try:
            response = requests.get(f"{self.cas_api_url}?user_id={user_id}", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get('ok', False)
            return False
        except Exception as e:
            logger.error(f"Error checking CAS for user {user_id}: {e}")
            return False
    
    async def is_duplicate_message(self, user_id: int, message) -> bool:
        """Check if message is duplicate"""
        try:
            text = message.text or message.caption or ""
            
            # Check text duplicates
            if text:
                recent_texts = self.user_text_history[user_id]
                return text in recent_texts
            
            # Check media duplicates
            media_id = None
            if message.photo:
                media_id = message.photo.file_unique_id
            elif message.video:
                media_id = message.video.file_unique_id
            elif message.document:
                media_id = message.document.file_unique_id
            
            if media_id:
                recent_media = self.user_media_history[user_id]
                return media_id in recent_media
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking duplicate message: {e}")
            return False
    
    async def is_url_spam(self, text: str) -> bool:
        """Check if message contains spam URLs"""
        try:
            # Common spam URL patterns
            spam_url_patterns = [
                r'bit\.ly',
                r'tinyurl',
                r't\.co',
                r'goo\.gl',
                r'telegra\.ph',
                r'discord\.gg',
                r'invite\.gg',
                r'porn',
                r'xxx',
                r'sex',
                r'adult'
            ]
            
            for pattern in spam_url_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking URL spam: {e}")
            return False
    
    async def should_auto_moderate(self, message) -> bool:
        """Determine if message should be auto-moderated"""
        try:
            spam_score = await self.calculate_spam_score(message)
            
            # Auto-moderate if spam score is high
            if spam_score >= Config.SPAM_DETECTION_LIMIT:
                return True
            
            # Check for flood
            if await self.is_flooding(message.from_user.id, message.chat.id):
                return True
            
            # Check for duplicates
            if await self.is_duplicate_message(message.from_user.id, message):
                return True
            
            # Check for spam URLs
            text = message.text or message.caption or ""
            if await self.is_url_spam(text):
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error in should_auto_moderate: {e}")
            return False
    
    async def get_user_activity_stats(self, user_id: int, chat_id: int) -> Dict:
        """Get user activity statistics"""
        try:
            user_key = f"{user_id}_{chat_id}"
            recent_messages = self.user_messages[user_key]
            
            stats = {
                "message_count": len(recent_messages),
                "avg_time_between": 0,
                "flood_risk": False,
                "duplicate_rate": 0
            }
            
            if len(recent_messages) > 1:
                time_diffs = []
                for i in range(1, len(recent_messages)):
                    diff = recent_messages[i] - recent_messages[i-1]
                    time_diffs.append(diff)
                
                if time_diffs:
                    stats["avg_time_between"] = sum(time_diffs) / len(time_diffs)
                    stats["flood_risk"] = stats["avg_time_between"] < 2.0
            
            # Calculate duplicate rate
            text_history = self.user_text_history[user_id]
            if text_history:
                unique_texts = len(set(text_history))
                stats["duplicate_rate"] = (len(text_history) - unique_texts) / len(text_history)
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting activity stats for {user_id}: {e}")
            return {}
    
    async def cleanup_old_data(self):
        """Clean up old message tracking data"""
        try:
            current_time = time.time()
            cutoff_time = current_time - 3600  # 1 hour
            
            # Clean up old message timestamps
            for user_key in list(self.user_messages.keys()):
                recent_messages = self.user_messages[user_key]
                # Remove messages older than 1 hour
                while recent_messages and recent_messages[0] < cutoff_time:
                    recent_messages.popleft()
                
                # Remove user if no recent messages
                if not recent_messages:
                    del self.user_messages[user_key]
            
            logger.info("Cleaned up old anti-flood data")
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
    
    async def get_spam_summary(self, chat_id: int) -> Dict:
        """Get spam detection summary for chat"""
        try:
            summary = {
                "total_messages": 0,
                "spam_detected": 0,
                "flood_detected": 0,
                "duplicates_removed": 0,
                "top_spam_patterns": []
            }
            
            # This would need to be integrated with message counting
            # For now, return basic structure
            return summary
            
        except Exception as e:
            logger.error(f"Error getting spam summary: {e}")
            return {}