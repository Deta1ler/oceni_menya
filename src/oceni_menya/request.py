import re
from pathlib import Path
from typing import Any


_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _validate_ident(name: str) -> str:
    if not _IDENT_RE.match(name):
        raise ValueError(f"Некорректное имя идентификатора: {name!r}")
    return name


class PhotosTable:
    def __init__(self, connector: Any, photos_dir: str | Path, limit: int = 100) -> None:
        # connector — пул (например asyncpg.Pool) или обёртка с методом execute / acquire
        self.connector = connector
        self.photos_dir = Path(photos_dir)
        self.limit = limit
        self._image_exts = {".jpg", ".jpeg", ".png", ".webp"}

    def _iter_photo_bytes(self, count: int) -> list[bytes]:
        if not self.photos_dir.exists() or not self.photos_dir.is_dir():
            raise FileNotFoundError(f"Папка с фото не найдена: {self.photos_dir}")

        files = sorted(
            p for p in self.photos_dir.iterdir()
            if p.is_file() and p.suffix.lower() in self._image_exts
        )
        if not files:
            raise ValueError(f"В папке {self.photos_dir} нет подходящих изображений")

        result: list[bytes] = []
        for i in range(count):
            file_path = files[i % len(files)]
            result.append(file_path.read_bytes())
        return result

    async def create_table(self, table_name: str, seed_count: int | None = None) -> None:
        safe_name = _validate_ident(table_name)
        target_rows = seed_count if seed_count is not None else self.limit

        create_query = f"""
            CREATE TABLE IF NOT EXISTS {safe_name} (
                user_id BIGINT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'active',
                photo BYTEA NOT NULL,
                rating DOUBLE PRECISION NOT NULL DEFAULT 1200,
                games_count INTEGER NOT NULL DEFAULT 0
            );
        """
        await self.connector.execute(create_query)

        insert_query = f"""
            INSERT INTO {safe_name} (user_id, status, photo, rating, games_count)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (user_id) DO NOTHING;
        """

        photos = self._iter_photo_bytes(target_rows)
        for idx, photo_bytes in enumerate(photos, start=1):
            await self.connector.execute(
                insert_query,
                100_000 + idx,
                "active",
                photo_bytes,
                1200.0,
                0,
            )

    async def get_pair(
        self,
        table_name: str,
        offset: int = 0,
        status: str = "active",
) -> list[dict[str, Any]]:
        safe_name = _validate_ident(table_name)
        query = f"""
        SELECT user_id, status, photo
        FROM {safe_name}
        WHERE status = $1
        ORDER BY user_id ASC
        LIMIT 2 OFFSET $2;
        """
        rows = await self.connector.fetch(query, status, offset)
        return [dict(row) for row in rows]