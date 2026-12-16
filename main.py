import os
import logging
import requests
from io import BytesIO
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes
import replicate

# التوكنات من المتغيرات البيئية
BOT_TOKEN = os.getenv("BOT_TOKEN")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أرسل لي صورة وسأزيل الخلفية عنها تلقائياً ✅"
    )

async def remove_background(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message

    if not message.photo:
        await message.reply_text("أرسل صورة من فضلك.")
        return

    status = await message.reply_text("جاري إزالة الخلفية... انتظر قليلاً ⏳")

    try:
        # تحميل الصورة بأعلى جودة
        photo = message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        image_bytes = await file.download_as_bytearray()

        # رفع الصورة لـ Replicate وإزالة الخلفية
        output = replicate.run(
            "cjwbw/rembg",
            input={
                "image": BytesIO(image_bytes)
            }
        )

        # تحميل النتيجة
        result_url = output
        if isinstance(output, list):
            result_url = output[0]

        response = requests.get(result_url)
        result_image = BytesIO(response.content)
        result_image.name = "no_bg.png"

        await message.reply_document(document=result_image, caption="تم إزالة الخلفية ✅")
        await status.delete()

    except Exception as e:
        await status.edit_text(f"حدث خطأ:\n{str(e)[:200]}")

def main():
    if not BOT_TOKEN or not REPLICATE_API_TOKEN:
        print("خطأ: تأكد من وجود التوكنات")
        return

    os.environ["REPLICATE_API_TOKEN"] = REPLICATE_API_TOKEN

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, remove_background))

    print("البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()
