import asyncio
from typing import Iterable, Tuple, List

from werkzeug.datastructures import FileStorage

from yacut.models import URLMap
from yacut.yandex_client import upload_file_to_yandex_disk


async def process_files_async(
        files: Iterable[FileStorage]) -> List[Tuple[FileStorage, str]]:
    valid_files = [f for f in files if f and f.filename]
    tasks = [
        asyncio.create_task(
            upload_file_to_yandex_disk(
                filename=storage.filename,
                file_bytes=storage.read(),
            )
        )
        for storage in valid_files
    ]
    return [
        (storage, await task)
        for storage, task in zip(valid_files, tasks)
    ]


def create_short_links(uploaded_files):
    return [
        {
            "filename": storage.filename,
            "download_link": URLMap.create(original=link).get_short_url(),
        }
        for storage, link in uploaded_files
    ]


def process_files(files):
    return asyncio.run(process_files_async(files))
