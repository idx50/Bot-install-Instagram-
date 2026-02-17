import instaloader
import os
from config import DOWNLOAD_PATH, INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD
import logging

logger = logging.getLogger(__name__)

async def download_story(username):
    """تحميل ستوري من حساب انستغرام"""
    try:
        # إنشاء مجلد مخصص للمستخدم
        user_folder = os.path.join(DOWNLOAD_PATH, f"stories_{username}")
        os.makedirs(user_folder, exist_ok=True)
        
        # إعداد Instaloader
        L = instaloader.Instaloader(
            dirname_pattern=user_folder,
            download_videos=True,
            download_video_thumbnails=False,
            save_metadata=False,
            compress_json=False
        )
        
        # تسجيل الدخول إذا توفرت البيانات
        if INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD:
            L.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
        
        # تحميل الستوري
        profile = instaloader.Profile.from_username(L.context, username)
        stories_downloaded = []
        
        for story in L.get_stories(userids=[profile.userid]):
            for item in story.get_items():
                # تحميل القصة
                L.download_storyitem(item, user_folder)
                
                # البحث عن الملف المحمل
                for file in os.listdir(user_folder):
                    if item.date_local.strftime("%Y-%m-%d") in file:
                        file_path = os.path.join(user_folder, file)
                        if file_path not in stories_downloaded:
                            stories_downloaded.append(file_path)
        
        return stories_downloaded
    
    except Exception as e:
        logger.error(f"Error downloading story: {e}")
        return []

def handle_story_download():
    """وظيفة مساعدة لتحميل الستوري"""
    pass
