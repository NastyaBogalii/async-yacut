import os
import urllib.parse

import aiohttp
from dotenv import load_dotenv
from settings import Config

load_dotenv()

BASE_URL = f'{Config.API_HOST}{Config.API_VERSION}/disk/resources'

AUTH_HEADERS = {
    'Authorization': f'OAuth {os.getenv("DISK_TOKEN")}'
}

UPLOAD_URL = f'{BASE_URL}/upload'
DOWNLOAD_URL = f'{BASE_URL}/download'


async def get_upload_url(path: str, overwrite: bool = True):
    async with aiohttp.ClientSession() as session:
        async with session.get(
            UPLOAD_URL,
            headers=AUTH_HEADERS,
            params={'path': path, 'overwrite': str(overwrite).lower()}
        ) as resp:
            resp.raise_for_status()
            data = await resp.json()
            href = data.get('href')
            if not href:
                raise RuntimeError('В ответе API не найден href для загрузки')
            return href


async def upload_file_content(upload_url: str, file_bytes: bytes):
    async with aiohttp.ClientSession() as session:
        async with session.put(upload_url, data=file_bytes) as resp:
            resp.raise_for_status()
            location = resp.headers.get('Location')
            if not location:
                raise RuntimeError(
                    'Не получен заголовок Location после загрузки файла'
                )
            return location


async def get_download_url(path: str):
    async with aiohttp.ClientSession() as session:
        async with session.get(
            DOWNLOAD_URL,
            headers=AUTH_HEADERS,
            params={'path': path}
        ) as resp:
            resp.raise_for_status()
            data = await resp.json()
            href = data.get('href')
            if not href:
                raise RuntimeError(
                    'В ответе API не найден href для скачивания')
            return href


async def upload_file_to_yandex_disk(filename: str, file_bytes: bytes) -> str:
    disk_path = f'app:/{Config.YANDEX_DISK_UPLOADS_DIR}/{filename}'

    upload_url = await get_upload_url(disk_path, overwrite=True)
    location_header = await upload_file_content(upload_url, file_bytes)

    decoded_path = urllib.parse.unquote(location_header)
    clean_path = decoded_path.replace('/disk', '', 1).lstrip('/')

    return await get_download_url(clean_path)
