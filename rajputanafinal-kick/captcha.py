import asyncio
import logging
import random
import string
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont
import io
import os
from pyrogram import Client
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.errors import FloodWait, UserNotParticipant
from database import Database
from config import Config

logger = logging.getLogger(__name__)

class CaptchaSystem:
    def __init__(self, client: Client, db: Database):
        self.client = client
        self.db = db
        
        # Store active captcha sessions
        self.active_captchas = {}  # {user_id: captcha_data}
        self.pending_users = {}  # {chat_id: {user_id: join_time}}
        
        # Captcha types
        self.captcha_types = ['image', 'math', 'button']
        
        # Captcha settings
        self.captcha_timeout = 300  # 5 minutes
        self.max_attempts = 3
        
    def generate_math_captcha(self) -> Tuple[str, str]:
        """Generate math captcha question and answer"""
        try:
            operations = ['+', '-', '*']
            operation = random.choice(operations)
            
            if operation == '+':
                a = random.randint(1, 50)
                b = random.randint(1, 50)
                question = f"{a} + {b} = ?"
                answer = str(a + b)
            elif operation == '-':
                a = random.randint(10, 50)
                b = random.randint(1, a)
                question = f"{a} - {b} = ?"
                answer = str(a - b)
            else:  # multiplication
                a = random.randint(2, 12)
                b = random.randint(2, 12)
                question = f"{a} × {b} = ?"
                answer = str(a * b)
            
            return question, answer
            
        except Exception as e:
            logger.error(f"Error generating math captcha: {e}")
            return "2 + 2 = ?", "4"
    
    def generate_text_captcha(self, length: int = 6) -> Tuple[str, str]:
        """Generate text captcha"""
        try:
            characters = string.ascii_uppercase + string.digits
            captcha_text = ''.join(random.choice(characters) for _ in range(length))
            return f"Type: {captcha_text}", captcha_text
            
        except Exception as e:
            logger.error(f"Error generating text captcha: {e}")
            return "Type: ABCD1234", "ABCD1234"
    
    def generate_image_captcha(self, text: str) -> Optional[bytes]:
        """Generate image captcha"""
        try:
            # Create image
            width, height = 300, 100
            image = Image.new('RGB', (width, height), color='white')
            draw = ImageDraw.Draw(image)
            
            # Add noise and lines
            for _ in range(50):
                x = random.randint(0, width)
                y = random.randint(0, height)
                draw.point((x, y), fill='black')
            
            # Add random lines
            for _ in range(5):
                x1, y1 = random.randint(0, width), random.randint(0, height)
                x2, y2 = random.randint(0, width), random.randint(0, height)
                draw.line([(x1, y1), (x2, y2)], fill='black', width=2)
            
            # Add text
            try:
                font = ImageFont.truetype("arial.ttf", 36)
            except:
                font = ImageFont.load_default()
            
            text_width = draw.textlength(text, font=font)
            x = (width - text_width) // 2
            y = (height - 36) // 2
            
            # Add text with random colors
            for i, char in enumerate(text):
                color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
                draw.text((x + i * 30, y + random.randint(-10, 10)), char, font=font, fill=color)
            
            # Save to bytes
            img_bytes = io.BytesIO()
            image.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            return img_bytes.read()
            
        except Exception as e:
            logger.error(f"Error generating image captcha: {e}")
            return None
    
    def generate_button_captcha(self) -> Tuple[str, List[str], str]:
        """Generate button-based captcha"""
        try:
            # Generate correct answer
            correct_answer = ''.join(random.choices(string.digits, k=4))
            
            # Generate wrong answers
            wrong_answers = []
            for _ in range(3):
                wrong = ''.join(random.choices(string.digits, k=4))
                while wrong == correct_answer or wrong in wrong_answers:
                    wrong = ''.join(random.choices(string.digits, k=4))
                wrong_answers.append(wrong)
            
            # Shuffle answers
            all_answers = [correct_answer] + wrong_answers
            random.shuffle(all_answers)
            
            question = "Click the correct code:"
            
            return question, all_answers, correct_answer
            
        except Exception as e:
            logger.error(f"Error generating button captcha: {e}")
            return "Click 1234", ["1234", "5678", "9012", "3456"], "1234"
    
    async def create_captcha(self, user_id: int, chat_id: int, captcha_type: str = None) -> bool:
        """Create captcha for user"""
        try:
            if not captcha_type:
                captcha_type = random.choice(self.captcha_types)
            
            captcha_data = {
                'user_id': user_id,
                'chat_id': chat_id,
                'type': captcha_type,
                'created_at': datetime.utcnow(),
                'attempts': 0,
                'max_attempts': self.max_attempts
            }
            
            if captcha_type == 'math':
                question, answer = self.generate_math_captcha()
                captcha_data.update({
                    'question': question,
                    'answer': answer
                })
                
            elif captcha_type == 'image':
                question, answer = self.generate_text_captcha()
                image_data = self.generate_image_captcha(answer)
                if not image_data:
                    # Fallback to math captcha
                    return await self.create_captcha(user_id, chat_id, 'math')
                
                captcha_data.update({
                    'question': question,
                    'answer': answer,
                    'image_data': image_data
                })
                
            elif captcha_type == 'button':
                question, options, answer = self.generate_button_captcha()
                captcha_data.update({
                    'question': question,
                    'options': options,
                    'answer': answer
                })
            
            self.active_captchas[user_id] = captcha_data
            return True
            
        except Exception as e:
            logger.error(f"Error creating captcha for user {user_id}: {e}")
            return False
    
    async def send_captcha(self, user_id: int, chat_id: int) -> bool:
        """Send captcha to user"""
        try:
            if user_id not in self.active_captchas:
                return False
            
            captcha_data = self.active_captchas[user_id]
            
            if captcha_data['type'] == 'math':
                text = f"🤖 **CAPTCHA**\n\nSolve this to continue:\n\n{captcha_data['question']}\n\n⏱️ You have {self.captcha_timeout // 60} minutes"
                await self.client.send_message(chat_id, text)
                
            elif captcha_data['type'] == 'image':
                text = f"🤖 **CAPTCHA**\n\nType the text shown below:\n\n⏱️ You have {self.captcha_timeout // 60} minutes"
                
                # Send image
                image_data = captcha_data.get('image_data')
                if image_data:
                    await self.client.send_photo(chat_id, image_data, caption=text)
                else:
                    await self.client.send_message(chat_id, text)
                    
            elif captcha_data['type'] == 'button':
                text = f"🤖 **CAPTCHA**\n\n{captcha_data['question']}\n\n⏱️ You have {self.captcha_timeout // 60} minutes"
                
                # Create buttons
                keyboard = []
                for option in captcha_data['options']:
                    keyboard.append([InlineKeyboardButton(option, callback_data=f"captcha_{option}")])
                
                markup = InlineKeyboardMarkup(keyboard)
                await self.client.send_message(chat_id, text, reply_markup=markup)
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending captcha to user {user_id}: {e}")
            return False
    
    async def verify_captcha(self, user_id: int, answer: str) -> Tuple[bool, str]:
        """Verify captcha answer"""
        try:
            if user_id not in self.active_captchas:
                return False, "No active captcha found"
            
            captcha_data = self.active_captchas[user_id]
            
            # Check timeout
            if datetime.utcnow() - captcha_data['created_at'] > timedelta(seconds=self.captcha_timeout):
                del self.active_captchas[user_id]
                return False, "Captcha timed out"
            
            # Check attempts
            if captcha_data['attempts'] >= captcha_data['max_attempts']:
                del self.active_captchas[user_id]
                return False, "Too many attempts"
            
            # Verify answer
            correct_answer = captcha_data['answer']
            is_correct = answer.strip().lower() == correct_answer.lower()
            
            if is_correct:
                del self.active_captchas[user_id]
                return True, "Captcha verified successfully"
            else:
                captcha_data['attempts'] += 1
                remaining = captcha_data['max_attempts'] - captcha_data['attempts']
                
                if remaining <= 0:
                    del self.active_captchas[user_id]
                    return False, "Too many attempts"
                else:
                    return False, f"Incorrect answer. {remaining} attempts remaining"
                    
        except Exception as e:
            logger.error(f"Error verifying captcha for user {user_id}: {e}")
            return False, "Verification error"
    
    async def handle_new_member(self, message: Message) -> bool:
        """Handle new member joining with captcha"""
        try:
            chat_id = message.chat.id
            
            for new_member in message.new_chat_members:
                user_id = new_member.id
                
                # Skip if user is admin
                try:
                    member = await self.client.get_chat_member(chat_id, user_id)
                    if member.status in ["administrator", "creator"]:
                        continue
                except Exception:
                    continue
                
                # Create and send captcha
                success = await self.create_captcha(user_id, chat_id)
                if success:
                    await self.send_captcha(user_id, chat_id)
                    
                    # Restrict user until captcha is solved
                    try:
                        await self.client.restrict_chat_member(
                            chat_id,
                            user_id,
                            permissions=None,  # No permissions
                            until_date=datetime.utcnow() + timedelta(seconds=self.captcha_timeout)
                        )
                    except Exception as e:
                        logger.error(f"Error restricting user {user_id}: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error handling new member: {e}")
            return False
    
    async def handle_captcha_callback(self, callback_query: CallbackQuery) -> bool:
        """Handle captcha button callbacks"""
        try:
            user_id = callback_query.from_user.id
            chat_id = callback_query.message.chat.id
            answer = callback_query.data.replace("captcha_", "")
            
            is_correct, message = await self.verify_captcha(user_id, answer)
            
            if is_correct:
                # Remove restrictions
                try:
                    await self.client.restrict_chat_member(
                        chat_id,
                        user_id,
                        permissions=None  # Default permissions
                    )
                    
                    await callback_query.answer("✅ Captcha verified! Welcome to the group!")
                    
                    # Delete captcha message
                    await callback_query.message.delete()
                    
                except Exception as e:
                    logger.error(f"Error removing restrictions for user {user_id}: {e}")
                    await callback_query.answer("✅ Captcha verified but failed to remove restrictions")
            else:
                await callback_query.answer(f"❌ {message}", show_alert=True)
            
            return True
            
        except Exception as e:
            logger.error(f"Error handling captcha callback: {e}")
            return False
    
    async def handle_captcha_message(self, message: Message) -> bool:
        """Handle user message as captcha answer"""
        try:
            user_id = message.from_user.id
            chat_id = message.chat.id
            
            if user_id not in self.active_captchas:
                return False
            
            captcha_data = self.active_captchas[user_id]
            
            # Only handle text answers for math/image captchas
            if captcha_data['type'] not in ['math', 'image']:
                return False
            
            answer = message.text.strip()
            is_correct, response_message = await self.verify_captcha(user_id, answer)
            
            if is_correct:
                # Remove restrictions
                try:
                    await self.client.restrict_chat_member(
                        chat_id,
                        user_id,
                        permissions=None  # Default permissions
                    )
                    
                    await message.reply_text("✅ Captcha verified! Welcome to the group!")
                    
                    # Delete captcha message and user's answer
                    try:
                        await message.delete()
                    except Exception:
                        pass
                    
                except Exception as e:
                    logger.error(f"Error removing restrictions: {e}")
                    await message.reply_text("✅ Captcha verified but failed to remove restrictions")
            else:
                await message.reply_text(f"❌ {response_message}")
                
                if "Too many attempts" in response_message or "timed out" in response_message:
                    # Kick user for failing captcha
                    try:
                        await self.client.ban_chat_member(chat_id, user_id)
                        await asyncio.sleep(1)
                        await self.client.unban_chat_member(chat_id, user_id)
                        await message.reply_text(f"🚫 {user_id} was kicked for failing captcha")
                    except Exception as e:
                        logger.error(f"Error kicking user {user_id}: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error handling captcha message: {e}")
            return False
    
    async def cleanup_expired_captchas(self):
        """Clean up expired captcha sessions"""
        try:
            current_time = datetime.utcnow()
            expired_users = []
            
            for user_id, captcha_data in self.active_captchas.items():
                if current_time - captcha_data['created_at'] > timedelta(seconds=self.captcha_timeout):
                    expired_users.append(user_id)
            
            for user_id in expired_users:
                del self.active_captchas[user_id]
                
                # Kick expired users
                try:
                    captcha_data = self.active_captchas.get(user_id, {})
                    chat_id = captcha_data.get('chat_id')
                    if chat_id:
                        await self.client.ban_chat_member(chat_id, user_id)
                        await asyncio.sleep(1)
                        await self.client.unban_chat_member(chat_id, user_id)
                except Exception as e:
                    logger.error(f"Error kicking expired user {user_id}: {e}")
            
            if expired_users:
                logger.info(f"Cleaned up {len(expired_users)} expired captchas")
                
        except Exception as e:
            logger.error(f"Error cleaning up expired captchas: {e}")
    
    async def get_captcha_stats(self) -> Dict:
        """Get captcha system statistics"""
        try:
            return {
                "active_sessions": len(self.active_captchas),
                "types_available": self.captcha_types,
                "timeout_minutes": self.captcha_timeout // 60,
                "max_attempts": self.max_attempts
            }
        except Exception as e:
            logger.error(f"Error getting captcha stats: {e}")
            return {}