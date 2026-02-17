import os
from moviepy.editor import VideoFileClip
import yt_dlp
from config import DOWNLOAD_PATH
import logging

logger = logging.getLogger(__name__)

async def extract_audio(video_url, audio_name, artist_name):
    """استخراج الصوت من الفيديو مع إضافة البيانات الوصفية"""
    try:
        # تحميل الفيديو أولاً
        video_path = await download_video_for_audio(video_url)
        
        if not video_path:
            return None, None
        
        # تحديد مسار ملف الصوت
        audio_filename = f"{audio_name} - {artist_name}.mp3"
        audio_path = os.path.join(DOWNLOAD_PATH, audio_filename)
        
        # استخراج الصوت باستخدام moviepy
        video = VideoFileClip(video_path)
        audio = video.audio
        
        if audio:
            # حفظ الصوت
            audio.write_audiofile(audio_path, codec='mp3')
            
            # إغلاق الملفات
            audio.close()
            video.close()
            
            # حذف الفيديو الأصلي
            os.remove(video_path)
            
            # إرجاع مسار الصوت والبيانات الوصفية
            metadata = {
                'title': audio_name,
                'artist': artist_name
            }
            
            return audio_path, metadata
        
        return None, None
    
    except Exception as e:
        logger.error(f"Error extracting audio: {e}")
        return None, None

async def download_video_for_audio(url):
    """تحميل الفيديو لاستخراج الصوت"""
    try:
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            if os.path.exists(filename):
                return filename
    
    except Exception as e:
        logger.error(f"Error downloading for audio: {e}")
        return None
def handle_audio_extraction():
    """وظيفة مساعدة لاستخراج الصوت"""
    pass
