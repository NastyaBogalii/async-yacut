# YaCut - Сервис на базе фреймфорка Flask.

Проект YaCut — это сервис укорачивания ссылок. Его назначение — ассоциировать длинную пользовательскую ссылку с короткой, которую предлагает сам пользователь или предоставляет сервис.

Дополнительная функция YaCut — загрузка сразу нескольких файлов на Яндекс Диск и предоставление коротких ссылок пользователю для скачивания этих файлов.

---
## Возможности

- Создание коротких ссылок
- Кастомные короткие идентификаторы для ссылок
- Перенаправление на оригинальные URL
- Ассинхронная загрузка файлов на Яндекс Диск и получение ссылки для скачивания
- Интеграция с фронтендом для удобного использования

---
## Технологии

### Основные технологии
- Python
- Flask
- Flask-WTF
- SQLAlchemy
- SQLite
- Asyncio и Aiohttp

Установка и запуск

1. Клонируйте репозиторий и перейдите в директорию:
```
git clone git@github.com:NastyaBogalii/async-yacut.git
cd async-yacut
```

- В дальнейшем вариации Python:
   ```python
   python (Windows)
   python3 (linux, macOS)
   ```

2. Создайте и активируйте виртуальное окружение
```
python -m venv venv
source venv/bin/activate          # Linux / macOS
venv\Scripts\activate             # Windows
```
3. Установите зависимости
```
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. Создайте файл .env в корне проекта и заполните необходимые переменные
```
DISK_TOKEN=ваш_токен_из_https://yandex.ru/dev/disk/
FLASK_APP=yacut
FLASK_DEBUG=1
DATABASE_URI=sqlite:///yacut.db
SECRET_KEY=your_secret_key
```
5. Инициализируйте и примените миграции базы данных
```
flask db init
flask db migrate
flask db upgrade
```
6. Запустите приложение
```
flask run
```
Приложение будет доступно по адресу: http://127.0.0.1:5000

## Автор

* **ФИО:** Богалий Анастасия Валентиновна
* **Email:** [djessika1213@gmail.com](mailto:djessika1213@gmail.com)
* **GitHub:** [Анастасия Богалий](https://github.com/NastyaBogalii)
