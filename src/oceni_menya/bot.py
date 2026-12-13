from aiogram import Bot, Dispatcher
import asyncio
from .router import router
import os                      
from dotenv import load_dotenv 
import asyncpg
from .request import PhotosTable
from .dbmiddlware import DbSession




load_dotenv() #функция что считывает пари ключ значения с енв

bot_token = os.getenv("BOT_TOKEN")
if not bot_token:
    raise RuntimeError("Не задан BOT_TOKEN в .env")

async def on_startup(dispatcher: Dispatcher, bot: Bot) -> None:
    pool = await asyncpg.create_pool(
        host="localhost",
        port=5432,
        user="postgres",
        password="root",
        database="rassilka",
        min_size=1,
        max_size=10,
    )
    # Сохраняем пул в контексте диспетчера, чтобы до него можно было дотянуться при старте / в middleware
    dispatcher["db_pool"] = pool   #решаем проблему scope, то есть локально видимости poo
    dispatcher.update.middleware(DbSession(pool))
    

async def on_shutdown(dispatcher: Dispatcher) -> None:
    pool: asyncpg.Pool | None = dispatcher.get("db_pool")
    if pool is not None:
        await pool.close()

    


async def main():
    bot = Bot(token=bot_token)
    dp = Dispatcher()
    dp.startup.register(on_startup)  #«Когда бот будет запускаться — выполни вот эту функцию»
    dp.shutdown.register(on_shutdown)#«Когда бот будет запускаться — выполни вот эту функцию»
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("БОт остановлен")

