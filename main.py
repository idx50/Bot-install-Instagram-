import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    filters, ContextTypes, CallbackQueryHandler, 
    ConversationHandler
)
from config import BOT_TOKEN, DOWNLOAD_PATH
from handlers.video_handler import download_instagram_video
from handlers.audio_handler import extract_audio
from handlers.story_handler import download_story

# إعداد التسجيل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# حالات المحادثة
(
    VIDEO_URL, 
    AUDIO_URL, 
    AUDIO_TITLE, 
    ARTIST_NAME, 
    STORY_USERNAME
) = range(5)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رسالة الترحيب مع الأزرار"""
    welcome_message = """
🎥 **مرحباً بك في بوت التحميل الشامل!**

📌 **الأوامر المتاحة:**
• /start - عرض هذه الرسالة
• /help - مساعدة مفصلة
• /cancel - إلغاء العملية الحالية

✨ **اختر ما تريد القيام به من الأزرار أدناه:**
    """
    
    keyboard = [
        [InlineKeyboardButton("🎬 تحميل فيديو", callback_data='video')],
        [InlineKeyboardButton("🎵 استخراج صوت", callback_data='audio')],
        [InlineKeyboardButton("📱 تحميل ستوري", callback_data='story')],
        [InlineKeyboardButton("❓ مساعدة", callback_data='help')],
        [InlineKeyboardButton("🗑 إلغاء", callback_data='cancel')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.message:
        await update.message.reply_text(
            welcome_message, 
            reply_markup=reply_markup, 
            parse_mode='Markdown'
        )
    else:
        await update.callback_query.edit_message_text(
            welcome_message,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الأزرار الرئيسي"""
    query = update.callback_query
    await query.answer()
    
    if query.data == 'video':
        await query.edit_message_text(
            "📹 **أرسل رابط الفيديو من انستغرام:**\n\n"
            "⚠️ ملاحظة: الفيديو يجب أن يكون عاماً وليس خاصاً",
            parse_mode='Markdown'
        )
        return VIDEO_URL
    
    elif query.data == 'audio':
        await query.edit_message_text(
            "🎵 **أرسل رابط الفيديو لاستخراج الصوت منه:**\n\n"
            "✅ **روابط مقبولة:**\n"
            parse_mode='Markdown'
        )
        return AUDIO_URL
    
    elif query.data == 'story':
        await query.edit_message_text(
            "👤 **أرسل اسم المستخدم (username) لتحميل الستوري:**\n\n"
            "✅ **مثال:**\n"
            "• `instagram`\n"
            "• `user_name`\n\n"
            "⚠️ بدون علامة @ وبدون رابط",
            parse_mode='Markdown'
        )
        return STORY_USERNAME
    
    elif query.data == 'help':
        help_text = """
📚 **مساعدة مفصلة:**

🎬 **تحميل فيديو:**
1. انسخ رابط الفيديو من انستغرام
2. أرسل الرابط هنا
3. انتظر التحميل (قد يستغرق بضع ثوانٍ)

🎵 **استخراج صوت:**
1. أرسل رابط فيديو انستغرام
2. أدخل اسم الأغنية
3. أدخل اسم المغني
4. انتظر استخراج الصوت وإرساله

📱 **تحميل ستوري:**
1. أدخل اسم المستخدم
2. انتظر تحميل جميع القصص المتاحة
3. سيتم إرسال كل قصة على حدة

⚠️ **ملاحظات مهمة:**
• الحد الأقصى للحجم: 50 MB
• الفيديوهات الخاصة غير مدعومة
• قد يستغرق التحميل وقتاً حسب سرعة الإنترنت
• استخدم /cancel لإلغاء أي عملية

❓ **للتواصل والدعم:**
@BotSupport
        """
        await query.edit_message_text(help_text, parse_mode='Markdown')
        return ConversationHandler.END
    
    elif query.data == 'cancel':
        await query.edit_message_text("❌ **تم إلغاء العملية.**\nأرسل /start للبدء من جديد")
        return ConversationHandler.END

async def handle_video_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج رابط الفيديو"""
    url = update.message.text.strip()
    user_id = update.effective_user.id
    
    logger.info(f"User {user_id} requested video download: {url}")
    
    # إرسال رسالة انتظار
    status_message = await update.message.reply_text(
        "⏳ **جاري تحميل الفيديو...**\n"
        "🔍 يرجى الانتظار قليلاً",
        parse_mode='Markdown'
    )
    
    try:
        # تحميل الفيديو
        video_path = await download_instagram_video(url)
        
        if video_path and os.path.exists(video_path):
            # حذف رسالة الانتظار
            await status_message.delete()
            
            # التحقق من حجم الملف
            file_size = os.path.getsize(video_path) / (1024 * 1024)  # حجم بالميجابايت
            if file_size > 50:
                await update.message.reply_text(
                    "⚠️ **الملف كبير جداً (>50MB)**\n"
                    "لا يمكن إرساله عبر تيليغرام",
                    parse_mode='Markdown'
                )
            else:
                # إرسال الفيديو
                with open(video_path, 'rb') as video:
                    await update.message.reply_video(
                        video=video,
                        caption=f"✅ **تم التحميل بنجاح!**\n📁 الحجم: {file_size:.1f} MB",
                        parse_mode='Markdown'
                    )
            
            # تنظيف الملفات
            try:
                os.remove(video_path)
                logger.info(f"Deleted temp file: {video_path}")
            except Exception as e:
                logger.error(f"Error deleting file: {e}")
        else:
            await status_message.edit_text(
                "❌ **فشل تحميل الفيديو.**\n\n"
                "🔍 **الأسباب المحتملة:**\n"
                "• الرابط غير صحيح\n"
                "• الفيديو خاص (ليس عاماً)\n"
                "• مشكلة في الاتصال\n\n"
                "📝 **حاول مرة أخرى برابط آخر**",
                parse_mode='Markdown'
            )
    
    except Exception as e:
        logger.error(f"Error in video download: {e}")
        await status_message.edit_text(
            f"❌ **حدث خطأ أثناء التحميل:**\n"
            f"`{str(e)[:100]}`\n\n"
            "🔄 يرجى المحاولة مرة أخرى",
            parse_mode='Markdown'
        )
    
    return ConversationHandler.END

async def handle_audio_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج رابط الصوت - الخطوة الأولى"""
    url = update.message.text.strip()
    context.user_data['audio_url'] = url
    logger.info(f"User {update.effective_user.id} requested audio extraction from: {url}")
    
    await update.message.reply_text(
        "📝 **أرسل اسم الأغنية:**\n\n"
        "مثال: `Shape of You`",
        parse_mode='Markdown'
    )
    return AUDIO_TITLE

async def handle_audio_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج اسم الأغنية"""
    title = update.message.text.strip()
    context.user_data['audio_title'] = title
    
    await update.message.reply_text(
        "🎤 **أرسل اسم المغني:**\n\n"
        "مثال: `Ed Sheeran`",
        parse_mode='Markdown'
    )
    return ARTIST_NAME

async def handle_artist_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج اسم المغني واستخراج الصوت"""
    artist = update.message.text.strip()
    video_url = context.user_data.get('audio_url')
    audio_title = context.user_data.get('audio_title')
    
    logger.info(f"Extracting audio: {audio_title} - {artist}")
    
    # إرسال رسالة انتظار
    status_message = await update.message.reply_text(
        "⏳ **جاري استخراج الصوت...**\n"
        "🎵 هذه العملية قد تستغرق دقيقة",
        parse_mode='Markdown'
    )
    
    try:
        # تحميل واستخراج الصوت
        audio_path, metadata = await extract_audio(video_url, audio_title, artist)
        
        if audio_path and os.path.exists(audio_path):
            await status_message.delete()
            
            # التحقق من حجم الملف
            file_size = os.path.getsize(audio_path) / (1024 * 1024)
            if file_size > 50:
                await update.message.reply_text("⚠️ الملف الصوتي كبير جداً (>50MB)")
            else:
                # إرسال الملف الصوتي
                with open(audio_path, 'rb') as audio:
                    await update.message.reply_audio(
                        audio=audio,
                        title=audio_title,
                        performer=artist,
                        caption=f"✅ **تم استخراج الصوت بنجاح!**\n📁 الحجم: {file_size:.1f} MB",
                        parse_mode='Markdown'
                    )
            
            # تنظيف الملفات
            try:
                os.remove(audio_path)
                logger.info(f"Deleted audio file: {audio_path}")
            except Exception as e:
                logger.error(f"Error deleting audio: {e}")
        else:
            await status_message.edit_text(
                "❌ **فشل استخراج الصوت.**\n\n"
                "🔍 **الأسباب المحتملة:**\n"
                "• الرابط غير صحيح\n"
                "• الفيديو لا يحتوي على صوت\n"
                "• مشكلة في المعالجة",
                parse_mode='Markdown'
            )
    
    except Exception as e:
        logger.error(f"Error in audio extraction: {e}")
        await status_message.edit_text(
            f"❌ **حدث خطأ:**\n`{str(e)[:100]}`",
            parse_mode='Markdown'
        )
    
    # تنظيف بيانات المستخدم
    context.user_data.clear()
    return ConversationHandler.END

async def handle_story_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج تحميل الستوري"""
    username = update.message.text.strip().replace('@', '')
    logger.info(f"User {update.effective_user.id} requested stories for: {username}")
    
    # إرسال رسالة انتظار
    status_message = await update.message.reply_text(
        f"⏳ **جاري تحميل ستوري {username}...**\n"
        "📱 قد يستغرق ذلك بضع ثوانٍ",
        parse_mode='Markdown'
    )
    
    try:
        stories = await download_story(username)
        
        if stories:
            await status_message.delete()
            
            stories_count = len(stories)
            sent_count = 0
            
            for story_path in stories:
                if os.path.exists(story_path):
                    try:
                        with open(story_path, 'rb') as story:
                            if story_path.endswith('.mp4'):
                                await update.message.reply_video(video=story)
                            else:
                                await update.message.reply_photo(photo=story)
                        sent_count += 1
                    except Exception as e:
                        logger.error(f"Error sending story: {e}")
            
            await update.message.reply_text(
                f"✅ **تم تحميل {sent_count} من {stories_count} ستوري بنجاح!**",
                parse_mode='Markdown'
            )
            
            # تنظيف الملفات
            for story_path in stories:
                try:
                    os.remove(story_path)
                except Exception as e:
                    logger.error(f"Error deleting story: {e}")
        else:
            await status_message.edit_text(
                f"❌ **لا توجد قصص لـ {username} أو الحساب خاص.**\n\n"
                "🔍 تأكد من:\n"
                "• اسم المستخدم صحيح\n"
                "• الحساب عام\n"
                "• وجود قصص جديدة",
                parse_mode='Markdown'
            )
    
    except Exception as e:
        logger.error(f"Error in story download: {e}")
        await status_message.edit_text(
            f"❌ **حدث خطأ:**\n`{str(e)[:100]}`",
            parse_mode='Markdown'
        )
    
    return ConversationHandler.END

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الرسائل العامة (خارج المحادثات)"""
    await update.message.reply_text(
        "❓ **أمر غير معروف**\n"
        "استخدم /start للبدء أو اختر من الأزرار",
        parse_mode='Markdown'
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إلغاء العملية الحالية"""
    user_id = update.effective_user.id
    logger.info(f"User {user_id} cancelled the operation")
    
    await update.message.reply_text(
        "❌ **تم إلغاء العملية بنجاح.**\n"
        "أرسل /start للبدء من جديد",
        parse_mode='Markdown'
    )
    
    # تنظيف بيانات المستخدم
    if context.user_data:
        context.user_data.clear()
    
    return ConversationHandler.END

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الأخطاء"""
    logger.error(f"Update {update} caused error {context.error}")
    
    try:
        if update and update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="❌ **عذراً، حدث خطأ غير متوقع.**\nيرجى المحاولة مرة أخرى لاحقاً.",
                parse_mode='Markdown'
            )
    except:
        pass

def main():
    """تشغيل البوت"""
    try:
        # إنشاء مجلد التحميلات إذا لم يكن موجوداً
        os.makedirs(DOWNLOAD_PATH, exist_ok=True)
        logger.info(f"✅ Download directory: {DOWNLOAD_PATH}")
        
        # إنشاء التطبيق
        application = Application.builder().token(BOT_TOKEN).build()
        
        # إضافة معالج الأخطاء
        application.add_error_handler(error_handler)
        
        # معالج المحادثة للفيديو
        video_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(button_handler, pattern='^video$')],
            states={
                VIDEO_URL: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_video_url)]
            },
            fallbacks=[
                CommandHandler('cancel', cancel),
                CallbackQueryHandler(button_handler, pattern='^cancel$')
            ],
            name="video_conversation",
            persistent=False,
            per_chat=True,
            per_user=True,
            per_message=False
        )
        
        # معالج المحادثة للصوت
        audio_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(button_handler, pattern='^audio$')],
            states={
                AUDIO_URL: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_audio_url)],
                AUDIO_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_audio_title)],
                ARTIST_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_artist_name)]
            },
            fallbacks=[
                CommandHandler('cancel', cancel),
                CallbackQueryHandler(button_handler, pattern='^cancel$')
            ],
            name="audio_conversation",
            persistent=False,
            per_chat=True,
            per_user=True,
            per_message=False
        )
        
        # معالج المحادثة للستوري
        story_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(button_handler, pattern='^story$')],
            states={
                STORY_USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_story_username)]
            },
            fallbacks=[
                CommandHandler('cancel', cancel),
                CallbackQueryHandler(button_handler, pattern='^cancel$')
            ],
            name="story_conversation",
            persistent=False,
            per_chat=True,
            per_user=True,
            per_message=False
        )
        
        # إضافة المعالجات
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", start))
        application.add_handler(CommandHandler("cancel", cancel))
        
        application.add_handler(video_conv)
        application.add_handler(audio_conv)
        application.add_handler(story_conv)
        
        # معالج الأزرار العامة (للقوائم الرئيسية)
        application.add_handler(CallbackQueryHandler(button_handler))
        
        # معالج الرسائل العامة
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        logger.info("✅ Bot started successfully!")
        logger.info("🚀 Waiting for messages...")
        
        # تشغيل البوت
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")
        raise

if __name__ == '__main__':
    main()
