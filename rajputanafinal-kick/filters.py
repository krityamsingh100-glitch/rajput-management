import logging
import re
from typing import List, Dict, Optional
from database import Database

logger = logging.getLogger(__name__)

class ContentFilter:
    def __init__(self, db: Database):
        self.db = db
        self.filtered_words = {}  # Cache filtered words per chat
        self.url_patterns = [
            r'bit\.ly',
            r'tinyurl',
            r't\.co',
            r'goo\.gl',
            r'discord\.gg',
            r'invite\.gg',
            r'porn',
            r'xxx',
            r'sex',
            r'adult'
        ]
    
    async def should_filter(self, message) -> bool:
        """Check if message should be filtered"""
        try:
            chat_id = message.chat.id
            text = message.text or message.caption or ""
            
            # Get filtered words for chat
            if chat_id not in self.filtered_words:
                # Load from database
                chat_settings = await self.db.get_group(chat_id)
                self.filtered_words[chat_id] = chat_settings.get('filtered_words', [])
            
            # Check filtered words
            for word in self.filtered_words[chat_id]:
                if word.lower() in text.lower():
                    return True
            
            # Check URLs
            for pattern in self.url_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking filter: {e}")
            return False
    
    async def add_filtered_word(self, chat_id: int, word: str) -> bool:
        """Add word to filter list"""
        try:
            chat_settings = await self.db.get_group(chat_id)
            filtered_words = chat_settings.get('filtered_words', [])
            
            if word not in filtered_words:
                filtered_words.append(word)
                
            success = await self.db.update_group(chat_id, {
                'filtered_words': filtered_words
            })
            
            if success:
                self.filtered_words[chat_id] = filtered_words
            
            return success
            
        except Exception as e:
            logger.error(f"Error adding filtered word: {e}")
            return False
    
    async def remove_filtered_word(self, chat_id: int, word: str) -> bool:
        """Remove word from filter list"""
        try:
            chat_settings = await self.db.get_group(chat_id)
            filtered_words = chat_settings.get('filtered_words', [])
            
            if word in filtered_words:
                filtered_words.remove(word)
            
            success = await self.db.update_group(chat_id, {
                'filtered_words': filtered_words
            })
            
            if success:
                self.filtered_words[chat_id] = filtered_words
            
            return success
            
        except Exception as e:
            logger.error(f"Error removing filtered word: {e}")
            return False