import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')

# Instagram credentials (اختياري للحالات الخاصة)
INSTAGRAM_USERNAME = os.getenv('INSTAGRAM_USERNAME')
INSTAGRAM_PASSWORD = os.getenv('INSTAGRAM_PASSWORD')

# Bot settings
DOWNLOAD_PATH = 'downloads'
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB (حد تيليغرام)
