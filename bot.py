import asyncio
import logging
from pathlib import Path
from aiogram import Bot, Dispatcher, F, types
from config import BOT_TOKEN, REQUIRED_CHANNELS
from downloader import download_instagram, download_tiktok
from db import ensure_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher()

# Ensure DB exists
ensure_db()

async def check_subscriptions(user_id: int) -> bool:
    """Проверяем подписку на все каналы в REQUIRED_CHANNELS"""
    for channel in REQUIRED_CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
            if member.status not in ("member", "creator", "administrator"):
                return False
        except Exception as e:
            logger.warning("Failed to check membership for %s: %s", channel, e)
            return False
    return True

@dp.message(F.text)
async def process_message(message: types.Message):
    url = message.text.strip()

    if not await check_subscriptions(message.from_user.id):
        channels = "\n".join(REQUIRED_CHANNELS)
        await message.answer(
            f"Чтобы пользоваться ботом, подпишись на каналы:\n\n{channels}\n\nПосле подписки — отправь ссылку снова ❤️"
        )
        return

    if "instagram.com" in url:
        await message.answer("Скачиваю видео из Instagram… 🔄")
        file_path = await download_instagram(url)
    elif "tiktok.com" in url or "vm.tiktok.com" in url:
        await message.answer("Скачиваю видео из TikTok… 🔄")
        file_path = await download_tiktok(url)
    else:
        await message.answer("Отправь ссылку на Instagram или TikTok 📎")
        return

    if not file_path:
        await message.answer("Не удалось скачать видео. Попробуй другую ссылку 😕")
        return

    try:
        await message.answer_video(video=open(file_path, "rb"))
    except Exception as e:
        logger.exception("Failed to send video: %s", e)
        await message.answer("Не удалось отправить видео. Ошибка на сервере.")
    finally:
        try:
            Path(file_path).unlink(missing_ok=True)
        except Exception:
            pass

async def on_startup():
    logger.info("Bot starting...")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
