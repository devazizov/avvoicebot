import asyncio
import os
import sys
import subprocess
from aiogram import Bot, Dispatcher, F, types
from aiogram.types import FSInputFile
from aiogram.filters import CommandStart
from dotenv import load_dotenv

load_dotenv()


TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    sys.exit("Xatolik: .env fayl topilmadi yoki ichida BOT_TOKEN yo'q.")

bot = Bot(token=TOKEN)
dp = Dispatcher()

MEDIA_FILTER = F.content_type.in_({"video", "audio", "document", "voice", "video_note"})


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_name = message.from_user.first_name

    text = (
        f"👋 Salom, <b>{user_name}</b>!\n\n"
        "🤖 Men har qanday <b>Video</b>, <b>Audio</b> yoki <b>Musiqani</b> "
        "Telegram <b>Voice</b> (ovozli xabar) formatiga o'tkazib beraman.\n\n"
        "🚀 Ishlatish uchun menga fayl yuboring yoki shunchaki forward qiling!"
    )

    await message.answer(text, parse_mode="HTML")


@dp.message(MEDIA_FILTER)
async def converter_handler(message: types.Message):
    media = (
        message.video
        or message.audio
        or message.voice
        or message.video_note
        or message.document
    )

    if message.document:
        mime = media.mime_type if media.mime_type else ""
        if not (mime.startswith("audio") or mime.startswith("video")):
            return await message.reply("❌ Bu fayl audio yoki video emas.")

    status_msg = await message.reply(
        "🔄 <b>Yuklanmoqda va Voicega aylantirilmoqda...</b>", parse_mode="HTML"
    )

    file_ext = "mp4"
    if hasattr(media, "file_name") and media.file_name:
        parts = media.file_name.split(".")
        if len(parts) > 1:
            file_ext = parts[-1]

    input_file = f"temp_{media.file_unique_id}.{file_ext}"
    output_file = f"voice_{media.file_unique_id}.ogg"

    try:
        file_info = await bot.get_file(media.file_id)
        if file_info.file_size > 20 * 1024 * 1024:
            await status_msg.edit_text("❌ Fayl hajmi juda katta (maksimal 20MB).")
            return

        await bot.download_file(file_info.file_path, input_file)

        # 3. Konvertatsiya (FFmpeg ni subprocess orqali chaqiramiz)
        # Buyruq: ffmpeg -i input -c:a libopus -b:a 32k -vn output.ogg -y
        process = await asyncio.create_subprocess_exec(
            "ffmpeg",
            "-i",
            input_file,
            "-c:a",
            "libopus",
            "-b:a",
            "32k",
            "-vn",
            "-y",
            output_file,  # Chiqish fayli
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        await process.wait()

        if not os.path.exists(output_file):
            raise Exception(
                "FFmpeg faylni yarata olmadi. Codec muammosi bo'lishi mumkin."
            )

        voice = FSInputFile(output_file)
        await message.reply_voice(voice)
        await status_msg.delete()

    except Exception as e:
        await status_msg.edit_text(f"❌ Xatolik: {e}")

    finally:
        if os.path.exists(input_file):
            os.remove(input_file)
        if os.path.exists(output_file):
            os.remove(output_file)


@dp.message()
async def unknown_message(message: types.Message):
    await message.reply(
        "⚠️ <b>Uzr, men bu xabarni tushunmadim.</b>\n\n"
        "Menga faqat <b>Video</b> yoki <b>Audio</b> (mp3) fayl yuboring, "
        "men uni Voice (ovozli xabar) qilib qaytaraman.",
        parse_mode="HTML",
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

