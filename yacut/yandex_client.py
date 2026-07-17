import asyncio
import urllib.parse
from typing import Iterable, List, Optional
from pathlib import PurePosixPath

import aiohttp
from werkzeug.datastructures import FileStorage

from settings import Config

BASE_URL = (
    f'{Config.YANDEX_API_HOST}{Config.YANDEX_API_VERSION}/disk/resources'
)

AUTH_HEADERS = {
    'Authorization': f'OAuth {Config.YANDEX_DISK_TOKEN}',
}

UPLOAD_URL = f'{BASE_URL}/upload'
DOWNLOAD_URL = f'{BASE_URL}/download'


async def get_upload_url(path: str, overwrite: bool = True) -> Optional[str]:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            UPLOAD_URL,
            headers=AUTH_HEADERS,
            params={'path': path, 'overwrite': str(overwrite).lower()},
        ) as resp:
            resp.raise_for_status()
            return (await resp.json()).get('href')


async def upload_file_content(upload_url: str, file_bytes: bytes) -> str:
    async with aiohttp.ClientSession() as session:
        async with session.put(upload_url, data=file_bytes) as resp:
            resp.raise_for_status()
            location = resp.headers.get('Location')
            if not location:
                raise RuntimeError(
                    'Не получен заголовок Location после загрузки файла'
                )
            return location


async def get_download_url(path: str) -> Optional[str]:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            DOWNLOAD_URL,
            headers=AUTH_HEADERS,
            params={'path': path},
        ) as resp:
            resp.raise_for_status()
            return (await resp.json()).get('href')


async def upload_file_to_yandex_disk(filename: str, file_bytes: bytes) -> str:
    base_dir = Config.YANDEX_DISK_UPLOADS_DIR or ''
    disk_path = PurePosixPath('app:', base_dir, filename).as_posix()

    upload_url = await get_upload_url(disk_path, overwrite=True)

    location_header = await upload_file_content(upload_url, file_bytes)

    decoded_path = urllib.parse.unquote(location_header)
    clean_path = decoded_path.replace('/disk', '', 1).lstrip('/')

    download_url = await get_download_url(clean_path)
    return download_url


async def process_files_and_get_download_urls(
    files: Iterable[FileStorage],
) -> List[str]:
    return await asyncio.gather(
        *[
            asyncio.create_task(
                upload_file_to_yandex_disk(
                    filename=storage.filename,
                    file_bytes=storage.read(),
                )
            )
            for storage in files
        ],
    )
