import os
import urllib.parse
import asyncio
from typing import Optional

import aiohttp
from dotenv import load_dotenv

from settings import Config

load_dotenv()

BASE_URL = (
    f"{Config.YANDEX_API_HOST}{Config.YANDEX_API_VERSION}/disk/resources"
)

AUTH_HEADERS = {
    "Authorization": f"OAuth {os.getenv('YANDEX_DISK_TOKEN')}"
}

UPLOAD_URL = f"{BASE_URL}/upload"
DOWNLOAD_URL = f"{BASE_URL}/download"


async def get_upload_url(path: str, overwrite: bool = True) -> Optional[str]:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            UPLOAD_URL,
            headers=AUTH_HEADERS,
            params={"path": path, "overwrite": str(overwrite).lower()},
        ) as resp:
            resp.raise_for_status()
            return (await resp.json()).get("href")


async def upload_file_content(upload_url: str, file_bytes: bytes) -> str:
    async with aiohttp.ClientSession() as session:
        async with session.put(upload_url, data=file_bytes) as resp:
            resp.raise_for_status()
            location = resp.headers.get("Location")
            if not location:
                raise RuntimeError(
                    "Не получен заголовок Location после загрузки файла"
                )
            return location


async def get_download_url(path: str) -> Optional[str]:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            DOWNLOAD_URL,
            headers=AUTH_HEADERS,
            params={"path": path},
        ) as resp:
            resp.raise_for_status()
            return (await resp.json()).get("href")


async def upload_file_to_yandex_disk(filename: str, file_bytes: bytes) -> str:
    if not filename:
        raise ValueError("Имя файла не может быть пустым")

    disk_path = f"app:/{Config.YANDEX_DISK_UPLOADS_DIR}/{filename}"

    upload_url = await get_upload_url(disk_path, overwrite=True)
    if not upload_url:
        raise RuntimeError("Не удалось получить ссылку для загрузки файла")

    location_header = await upload_file_content(upload_url, file_bytes)

    decoded_path = urllib.parse.unquote(location_header)
    clean_path = decoded_path.replace("/disk", "", 1).lstrip("/")

    download_href = await get_download_url(clean_path)
    if not download_href:
        raise RuntimeError("Не удалось получить ссылку на скачивание файла")
    return download_href


async def process_files_and_get_download_urls(files) -> list[str]:
    tasks = [
        asyncio.create_task(
            upload_file_to_yandex_disk(
                filename=storage.filename,
                file_bytes=storage.read(),
            )
        )
        for storage in files
    ]
    return await asyncio.gather(*tasks)
