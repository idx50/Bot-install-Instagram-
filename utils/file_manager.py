import os
import shutil
from config import DOWNLOAD_PATH
import logging

logger = logging.getLogger(__name__)

def cleanup_files(file_paths):
    """حذف الملفات المؤقتة"""
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting {file_path}: {e}")

def cleanup_old_files(max_age_hours=24):
    """حذف الملفات القديمة من مجلد التحميلات"""
    try:
        current_time = time.time()
        for filename in os.listdir(DOWNLOAD_PATH):
            file_path = os.path.join(DOWNLOAD_PATH, filename)
            
            # التحقق من عمر الملف
            if os.path.isfile(file_path):
                file_age = current_time - os.path.getctime(file_path)
                if file_age > max_age_hours * 3600:
                    os.remove(file_path)
                    logger.info(f"Removed old file: {filename}")
    
    except Exception as e:
        logger.error(f"Error in cleanup: {e}")

def get_file_size(file_path):
    """الحصول على حجم الملف بالميجابايت"""
    return os.path.getsize(file_path) / (1024 * 1024)
