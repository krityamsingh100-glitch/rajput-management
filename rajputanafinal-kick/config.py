import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Bot Configuration
    BOT_TOKEN = os.getenv("BOT_TOKEN", "8049587538:AAG-o4ywI9_e0tK-qSlBEatSmY16MiiazGY")
    API_ID = int(os.getenv("API_ID", "23357672"))
    API_HASH = os.getenv("API_HASH", "4cc7c7b793426e5ffdc3a75dadfd6223")
    
    # Owner IDs
    OWNER_IDS = [7878477646, 7813673601, 8065110619, 7059082455]
    
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "mongodb://localhost:27017/algora")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Music Configuration
    MUSIC_SESSION = os.getenv("MUSIC_SESSION", "")
    
    # Group Links
    GROUP_LINKS = [
        ("Spiciiiii", "https://t.me/spiciiiii"),
        ("Titanzx", "https://t.me/Titanzx")
    ]
    
    # Bot Information
    BOT_NAME = "Algora"
    BOT_USERNAME = "AlgoraBot"
    
    # File Paths
    DOWNLOAD_PATH = "./downloads"
    CAPTCHA_PATH = "./captcha"
    TEMP_PATH = "./temp"
    
    # Anti-Spam Configuration
    CAS_API_URL = "https://api.cas.chat/check"
    SPAM_DETECTION_LIMIT = 5
    FLOOD_CONTROL_LIMIT = 10
    
    # Welcome Configuration
    DELETE_WELCOME_AFTER = 300  # 5 minutes
    DELETE_GOODBYE_AFTER = 300  # 5 minutes
    
    # Federation Configuration
    FEDERATION_BAN_DURATION = 86400  # 24 hours
    
    # Music Configuration
    QUEUE_LIMIT = 10
    SUDO_USERS = OWNER_IDS.copy()
    
    # NSFW Configuration
    NSFW_DETECTION_THRESHOLD = 0.8
    
    @classmethod
    def ensure_directories(cls):
        """Ensure required directories exist"""
        directories = [cls.DOWNLOAD_PATH, cls.CAPTCHA_PATH, cls.TEMP_PATH]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
