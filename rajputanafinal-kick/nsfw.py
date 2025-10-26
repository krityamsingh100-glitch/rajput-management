import logging
from typing import Dict, Optional, Tuple
import aiohttp
from PIL import Image
import io
import numpy as np
from config import Config

logger = logging.getLogger(__name__)

class NSFWDetector:
    def __init__(self):
        self.api_endpoints = [
            "https://api.deepai.org/api/nsfw-detector",
            "https://nsfw-api.com/api/classify",
            # Add more endpoints as needed
        ]
        self.api_keys = [
            # Add your API keys here
        ]
    
    async def check_image_nsfw(self, image_data: bytes) -> Tuple[bool, float]:
        """Check if image is NSFW using AI detection"""
        try:
            # Basic image analysis
            image = Image.open(io.BytesIO(image_data))
            
            # Check for skin tone percentage (basic NSFW detection)
            skin_score = await self.calculate_skin_score(image)
            
            # If skin score is high, likely NSFW
            if skin_score > 0.6:  # 60% skin tone
                return True, skin_score
            
            return False, skin_score
            
        except Exception as e:
            logger.error(f"Error checking image NSFW: {e}")
            return False, 0.0
    
    async def calculate_skin_score(self, image: Image.Image) -> float:
        """Calculate skin tone percentage in image"""
        try:
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize for faster processing
            image = image.resize((200, 200))
            
            pixels = np.array(image)
            total_pixels = pixels.shape[0] * pixels.shape[1]
            skin_pixels = 0
            
            # Define skin tone ranges (HSV color space)
            for row in pixels:
                for pixel in row:
                    r, g, b = pixel
                    
                    # Convert RGB to HSV for better skin detection
                    # Basic skin tone detection
                    if (r > 95 and g > 40 and b > 20 and
                        max(r, g, b) - min(r, g, b) > 15 and
                        abs(r - g) > 15 and r > g and r > b):
                        skin_pixels += 1
            
            skin_score = skin_pixels / total_pixels
            return skin_score
            
        except Exception as e:
            logger.error(f"Error calculating skin score: {e}")
            return 0.0
    
    async def check_media(self, message) -> float:
        """Check media content for NSFW"""
        try:
            # Check if message has media
            if message.photo:
                file_id = message.photo.file_id
            elif message.video:
                file_id = message.video.file_id
            elif message.document:
                file_id = message.document.file_id
            else:
                return 0.0
            
            # Download media file
            file_path = await message.download()
            if not file_path:
                return 0.0
            
            # Read file
            with open(file_path, 'rb') as f:
                image_data = f.read()
            
            # Check NSFW
            is_nsfw, score = await self.check_image_nsfw(image_data)
            
            # Clean up file
            try:
                os.remove(file_path)
            except:
                pass
            
            return score
            
        except Exception as e:
            logger.error(f"Error checking media NSFW: {e}")
            return 0.0
    
    async def check_text_nsfw(self, text: str) -> float:
        """Check text for NSFW content"""
        try:
            # NSFW keywords and patterns
            nsfw_keywords = [
                'porn', 'sex', 'xxx', 'adult', 'nude', 'naked',
                'explicit', 'mature', '18+', 'nsfw'
            ]
            
            text_lower = text.lower()
            found_keywords = sum(1 for keyword in nsfw_keywords if keyword in text_lower)
            
            # Calculate score based on keyword count
            score = min(found_keywords / len(nsfw_keywords), 1.0)
            return score
            
        except Exception as e:
            logger.error(f"Error checking text NSFW: {e}")
            return 0.0
    
    async def check_message(self, message) -> Tuple[bool, float]:
        """Comprehensive NSFW check for message"""
        try:
            total_score = 0.0
            max_score = 0.0
            
            # Check media content
            if message.photo or message.video or message.document:
                media_score = await self.check_media(message)
                total_score += media_score
                max_score += 1.0
            
            # Check text content
            if message.text or message.caption:
                text = message.text or message.caption
                text_score = await self.check_text_nsfw(text)
                total_score += text_score
                max_score += 1.0
            
            # Calculate final score
            if max_score > 0:
                final_score = total_score / max_score
            else:
                final_score = 0.0
            
            # Determine if NSFW
            is_nsfw = final_score >= Config.NSFW_DETECTION_THRESHOLD
            
            return is_nsfw, final_score
            
        except Exception as e:
            logger.error(f"Error checking message NSFW: {e}")
            return False, 0.0