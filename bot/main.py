"""
Точка входа MindVault: запуск Telegram-бота.
Все чувствительные данные — в .env.
"""
import asyncio
import sys

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import TELEGRAM_BOT_TOKEN, ensure_dirs, ALLOWED_USER_ID
from log_helper import setup_logging, get_log
from storage.db import init_db
from bot.handlers import router

def main():
    setup_logging()
    log = get_log()

    if not TELEGRAM_BOT_TOKEN:
        log.error("Не задан TELEGRAM_BOT_TOKEN в .env")
        sys.exit(1)
    if ALLOWED_USER_ID is None:
        log.info("ALLOWED_USER_ID не задан — бот принимает всех (для отладки задай свой id в .env)")

    ensure_dirs()
    init_db()

    log.info("Запуск бота...")
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    bot = Bot(token=TELEGRAM_BOT_TOKEN)

    async def run():
        await dp.start_polling(bot)

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        log.info("Остановка бота")

if __name__ == "__main__":
    main()
