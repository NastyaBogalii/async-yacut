import random
import re
import string
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.exc import SQLAlchemyError

from yacut import db
from yacut.constants import (CUSTOM_ID_REGEX, MAX_GEN_ATTEMPTS,
                             SHORTENED_ID_GEN_LENGTH, SHORTENED_ID_MAX_LENGTH,
                             URL_MAX_LENGTH)
from yacut.exceptions import ShortIDGenerationError


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(URL_MAX_LENGTH), nullable=False)
    short = db.Column(
        db.String(SHORTENED_ID_MAX_LENGTH),
        unique=True,
        nullable=False,
        index=True,
    )
    timestamp = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self):
        return f'<URLMap {self.short}>'

    @staticmethod
    def get_by_short(short_id: str) -> Optional["URLMap"]:
        return URLMap.query.filter_by(short=short_id).first()

    @staticmethod
    def get_unique_short_id() -> str:
        selected_symbols = string.ascii_letters + string.digits
        for _ in range(MAX_GEN_ATTEMPTS):
            new_id = "".join(random.choices(selected_symbols,
                                            k=SHORTENED_ID_GEN_LENGTH))
            if not URLMap.get_by_short(new_id):
                return new_id
        raise ShortIDGenerationError(
            f'Не удалось создать уникальный short_id за {MAX_GEN_ATTEMPTS} '
            'попыток.'
        )

    @staticmethod
    def create_urlmap(original: str,
                      custom_short: Optional[str] = None) -> "URLMap":
        if not original:
            raise ValueError("URL не может быть пустым")
        if custom_short == '':
            custom_short = None

        short_id = None

        if custom_short is not None:
            if custom_short.lower() == "files":
                raise ValueError(
                    'Предложенный вариант короткой ссылки уже существует.')

            if len(custom_short) > SHORTENED_ID_MAX_LENGTH:
                raise ValueError(
                    "Указано недопустимое имя для короткой ссылки")

            if not re.fullmatch(CUSTOM_ID_REGEX, custom_short):
                raise ValueError(
                    "Указано недопустимое имя для короткой ссылки")

            if URLMap.get_by_short(custom_short):
                raise ValueError(
                    "Предложенный вариант короткой ссылки уже существует.")

            short_id = custom_short
        else:
            short_id = URLMap.get_unique_short_id()

        urlmap = URLMap(original=original, short=short_id)
        try:
            db.session.add(urlmap)
            db.session.commit()
        except SQLAlchemyError as e:
            db.session.rollback()
            raise e

        return urlmap
