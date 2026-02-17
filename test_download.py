import asyncio
import logging
from handlers.video_handler import download_instagram_video

logging.basicConfig(level=logging.INFO)

async def test():
    url = input("أدخل رابط انستغرام: ")
    result = await download_instagram_video(url)
    if result:
        print(f"✅ تم التحميل: {result}")
    else:
        print("❌ فشل التحميل")

asyncio.run(test())
#h
