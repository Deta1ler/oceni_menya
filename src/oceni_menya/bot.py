from aiogram import Bot, Dispatcher
import asyncio
from .router import router
import os                      
from dotenv import load_dotenv 




load_dotenv() #функция что считывает пари ключ значения с енв

bot_token = os.getenv("BOT_TOKEN")
if not bot_token:
    raise RuntimeError("Не задан BOT_TOKEN в .env")

    


async def main():
    bot = Bot(token=bot_token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("БОт остановлен")

