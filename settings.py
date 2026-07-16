import os


class Config(object):
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///db.sqlite3')
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_key')
    YANDEX_DISK_TOKEN = os.getenv('DISK_TOKEN')
    YANDEX_API_HOST = os.getenv('API_HOST', 'https://cloud-api.yandex.net/')
    YANDEX_API_VERSION = os.getenv('API_VERSION', 'v1')
    YANDEX_DISK_UPLOADS_DIR = 'ya_cut_uploads'