from typing import Callable, Awaitable, Dict, Any
import asyncpg
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from oceni_menya.request import PhotosTable
from pathlib import Path


class DbSession(BaseMiddleware):
    def __init__(self, connector: asyncpg.pool.Pool):
        super().__init__()
        self.connector = connector
        self.BASE_DIR = Path(__file__).resolve().parent

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        async with self.connector.acquire() as connect:
            data["request"] = PhotosTable(connector=connect,
                                          photos_dir=self.BASE_DIR / "photos",
                                          limit=100
                                          )
            return await handler(event, data)