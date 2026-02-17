import os
import yt_dlp
from config import DOWNLOAD_PATH
import logging
import asyncio
import subprocess
import re

logger = logging.getLogger(__name__)

async def download_instagram_video(url):
    """تحميل فيديو من انستغرام - نسخة محسنة"""
    try:
        logger.info(f"🚀 بدء تحميل: {url}")
        
        # تأكد من وجود مجلد التحميلات
        os.makedirs(DOWNLOAD_PATH, exist_ok=True)
        
        # طريقة 1: استخدام yt-dlp مع إعدادات مبسطة
        filename = await download_with_ytdlp(url)
        if filename and os.path.exists(filename):
            logger.info(f"✅ تم التحميل: {filename}")
            return filename
        
        # طريقة 2: استخدام instaloader إذا فشلت الطريقة الأولى
        logger.info("⚠️ المحاولة الأولى فشلت، جرب طريقة بديلة...")
        filename = await download_with_instaloader(url)
        if filename and os.path.exists(filename):
            logger.info(f"✅ تم التحميل بالطريقة البديلة: {filename}")
            return filename
        
        # طريقة 3: استخدام رابط مباشر
        logger.info("⚠️ جرب طريقة ثالثة...")
        filename = await download_direct_video(url)
        if filename and os.path.exists(filename):
            return filename
        
        logger.error("❌ جميع طرق التحميل فشلت")
        return None
        
    except Exception as e:
        logger.error(f"❌ خطأ في التحميل: {e}")
        return None

async def download_with_ytdlp(url):
    """الطريقة الأولى: استخدام yt-dlp"""
    try:
        # إعدادات بسيطة لـ yt-dlp
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s_%(id)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
        }
        
        # تنفيذ في thread منفصل
        loop = asyncio.get_event_loop()
        
        def download():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                return filename if os.path.exists(filename) else None
        
        filename = await loop.run_in_executor(None, download)
        return filename
        
    except Exception as e:
        logger.error(f"yt-dlp فشل: {e}")
        return None

async def download_with_instaloader(url):
    """الطريقة الثانية: استخدام instaloader"""
    try:
        # استخراج الرمز القصير من الرابط
        shortcode = extract_shortcode(url)
        if not shortcode:
            return None
        
        # استخدام instaloader للتحميل
        import instaloader
        
        loop = asyncio.get_event_loop()
        
        def download():
            L = instaloader.Instaloader(
                dirname_pattern=DOWNLOAD_PATH,
                download_videos=True,
                download_video_thumbnails=False,
                save_metadata=False
            )
            
            try:
                post = instaloader.Post.from_shortcode(L.context, shortcode)
                L.download_post(post, target=f"insta_{shortcode}")
                
                # البحث عن الفيديو المحمل
                for file in os.listdir(DOWNLOAD_PATH):
                    if file.endswith('.mp4') and shortcode in file:
                        return os.path.join(DOWNLOAD_PATH, file)
            except:
                pass
            return None
        
        filename = await loop.run_in_executor(None, download)
        return filename
        
    except Exception as e:
        logger.error(f"instaloader فشل: {e}")
        return None

async def download_direct_video(url):
    """الطريقة الثالثة: استخدام رابط مباشر"""
    try:
        import requests
        
        # استخدم yt-dlp للحصول على رابط مباشر
        ydl_opts = {
            'format': 'best',
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            if 'url' in info:
                video_url = info['url']
                filename = os.path.join(DOWNLOAD_PATH, f"{info['id']}.mp4")
                
                # تحميل باستخدام requests
                response = requests.get(video_url, stream=True)
                if response.status_code == 200:
                    with open(filename, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    if os.path.exists(filename) and os.path.getsize(filename) > 0:
                        return filename
        
        return None
        
    except Exception as e:
        logger.error(f"Direct download فشل: {e}")
        return None

def extract_shortcode(url):
    """استخراج رمز المنشور من رابط انستغرام"""
    patterns = [
        r'instagram\.com/p/([^/?]+)',
        r'instagram\.com/reel/([^/?]+)',
        r'instagram\.com/tv/([^/?]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def handle_video_download():
    """وظيفة مساعدة"""
    pass
