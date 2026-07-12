import urllib.parse

import aiohttp

from config import API_HOST, API_VERSION, AUTH_HEADERS

BASE_URL = f'{API_HOST}{API_VERSION}/disk/resources'


async def get_upload_url(path: str, overwrite: bool = True):
    """Получает временную ссылку для загрузки файла."""
    url = f'{BASE_URL}/upload'
    params = {'path': path, 'overwrite': str(overwrite).lower()}

    async with aiohttp.ClientSession() as session:
        async with session.get(url,
                               headers=AUTH_HEADERS, params=params) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return data['href']


async def upload_file_content(upload_url: str, file_bytes: bytes):
    """Загружает байты файла по предоставленной ссылке."""
    async with aiohttp.ClientSession() as session:
        async with session.put(upload_url, data=file_bytes) as resp:
            resp.raise_for_status()
            location = resp.headers.get('Location')
            if not location:
                raise RuntimeError(
                    'Не получен заголовок Location после загрузки')
            return location


async def get_download_url(path: str):
    """Получает публичную ссылку для скачивания файла."""
    url = f'{BASE_URL}/download'
    params = {'path': path}

    async with aiohttp.ClientSession() as session:
        async with session.get(url,
                               headers=AUTH_HEADERS, params=params) as resp:
            resp.raise_for_status()
            data = await resp.json()
            href = data['href']
            return href


async def upload_multiple_files(files_data):
    """
    files_data: список словарей [{'filename': 'name.txt',
    'bytes': b'...'}, ...]
    Возвращает список словарей с результатами: [{'filename': '...',
    'disk_path': '...', 'download_link': '...'}, ...]
    """
    results = []

    for file_item in files_data:
        filename = file_item['filename']
        file_bytes = file_item['bytes']
        disk_path = f'app:/ya_cut_uploads/{filename}'

        try:
            upload_url = await get_upload_url(disk_path, overwrite=True)
            location_header = await upload_file_content(upload_url, file_bytes)
            decoded_path = urllib.parse.unquote(location_header)
            clean_path = decoded_path.replace('/disk', '', 1).strip()
            download_link = await get_download_url(clean_path)

            results.append({
                'filename': filename,
                'disk_path': clean_path,
                'download_link': download_link
            })

        except Exception as e:
            print(f"Ошибка при загрузке файла {filename}: {e}")
            results.append({
                'filename': filename,
                'error': str(e)
            })

    return results
