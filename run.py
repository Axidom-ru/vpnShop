import os
import asyncio
import logging
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from app.handlers import main_router
from app.database.models import async_main


os.makedirs("logs", exist_ok=True)
logger = logging.getLogger("bot")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler("logs/bot.log", encoding="utf-8")
file_handler.setFormatter(
    logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%d.%m.%Y %H:%M"  # день.месяц.год час:минута
    )
)
logger.addHandler(file_handler)

class LevelColorFormatter(logging.Formatter):
    COLORS = {"INFO": "\033[32m", "WARNING": "\033[33m", "ERROR": "\033[31m", "CRITICAL": "\033[41m",}
    RESET = "\033[0m"

    def format(self, record):
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"
        return super().format(record)

console_handler = logging.StreamHandler()
console_handler.setFormatter(LevelColorFormatter("%(levelname)s: %(message)s"))
logger.addHandler(console_handler)


async def main():
    load_dotenv()

    tg_token = os.getenv('TG_TOKEN')
    if not tg_token:
        logger.critical("TG_TOKEN не задан в .env")
        raise RuntimeError("TG_TOKEN обязателен")

    await async_main()

    bot = Bot(token=tg_token)
    dp = Dispatcher()
    dp.include_router(main_router)

    logger.info("Бот запущен. Начинаю polling...")
    await dp.start_polling(bot)
    

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен вручную.")
