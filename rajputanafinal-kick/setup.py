#!/usr/bin/env python3
"""
Algora Bot Setup Script
This script helps with initial setup and configuration
"""

import os
import sys
import json
from pathlib import Path

def create_config():
    """Create configuration files"""
    print("🤖 Setting up Algora Bot...")
    
    # Create directories
    directories = ['downloads', 'captcha', 'temp', 'logs', 'data']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # Check if .env exists
    if not os.path.exists('.env'):
        print("\n⚠️  .env file not found!")
        print("Please create a .env file with your configuration:")
        print("\nExample .env file:")
        print("BOT_TOKEN=your_bot_token_here")
        print("API_ID=your_api_id_here")
        print("API_HASH=your_api_hash_here")
        print("DATABASE_URL=mongodb://localhost:27017/algora")
        print("REDIS_URL=redis://localhost:6379")
        
        # Create sample .env file
        with open('.env.example', 'w') as f:
            f.write("""# Bot Configuration
BOT_TOKEN=your_bot_token_here
API_ID=your_api_id_here
API_HASH=your_api_hash_here

# Database Configuration
DATABASE_URL=mongodb://localhost:27017/algora
REDIS_URL=redis://localhost:6379

# Music Session (Optional)
MUSIC_SESSION=

# Heroku Configuration (Optional)
PORT=8080
HEROKU_APP_NAME=
HEROKU_API_KEY=
""")
        print("\n✅ Created .env.example file for reference")
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Fill in your .env file with actual credentials")
    print("2. Install dependencies: pip install -r requirements.txt")
    print("3. Run the bot: python main.py")
    print("\nFor Heroku deployment:")
    print("1. Connect your GitHub repository to Heroku")
    print("2. Set environment variables in Heroku dashboard")
    print("3. Deploy!")

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import pyrogram
        import pymongo
        import redis
        print("✅ All required dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies: pip install -r requirements.txt")
        return False

def main():
    """Main setup function"""
    print("🚀 Algora Bot Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check dependencies
    if not check_dependencies():
        print("\nInstalling dependencies...")
        os.system("pip install -r requirements.txt")
        if not check_dependencies():
            print("❌ Failed to install dependencies")
            sys.exit(1)
    
    # Create configuration
    create_config()
    
    print("\n" + "=" * 50)
    print("🎊 Algora Bot is ready to use!")
    print("=" * 50)

if __name__ == "__main__":
    main()