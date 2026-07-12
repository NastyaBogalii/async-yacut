import os

API_HOST = 'https://cloud-api.yandex.net/'
API_VERSION = 'v1'

DISK_TOKEN = os.environ.get('DISK_TOKEN')
if not DISK_TOKEN:
    raise RuntimeError('DISK_TOKEN не задан в переменных окружения')

AUTH_HEADERS = {
    'Authorization': f'OAuth {DISK_TOKEN}'
}
