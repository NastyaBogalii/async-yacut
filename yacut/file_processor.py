from typing import Iterable
import asyncio

from werkzeug.datastructures import FileStorage
from yacut.yandex_client import process_files_and_get_download_urls


def process_files(files: Iterable[FileStorage]) -> list[str]:
    return asyncio.run(process_files_and_get_download_urls(files))
