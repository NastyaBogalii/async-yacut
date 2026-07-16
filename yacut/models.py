import random
import re
from datetime import datetime

from flask import url_for

from yacut import db
from yacut.constants import (
    RESERVED_SHORTS,
    LENGTH_OF_RANDOM_SHORT,
    SHORT_CHARS,
    SHORT_REGEX,
    MAX_GEN_ATTEMPTS,
    MAX_ORIGINAL_LENGTH,
    MAX_SHORT_LENGTH,
    REDIRECT_VIEW,
)
from yacut.exception import ShortGenerationError

ALREADY_EXISTS_SHORT = 'Предложенный вариант короткой ссылки уже существует.'
ERROR_LENGTH_ORIGINAL = (
    f'Длина исходной ссылки превышает {MAX_ORIGINAL_LENGTH}.')
ERROR_MAX_ATTEMPTS_EXCEEDED = (
    f'Не удалось создать короткую ссылку за {MAX_GEN_ATTEMPTS} попыток.')
ERROR_INVALID_SHORT = 'Указано недопустимое имя для короткой ссылки'


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.Text(MAX_ORIGINAL_LENGTH), nullable=False)
    short = db.Column(db.Text(MAX_SHORT_LENGTH), unique=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def get_unique_short():
        for _ in range(MAX_GEN_ATTEMPTS):
            short = "".join(random.choices(
                SHORT_CHARS, k=LENGTH_OF_RANDOM_SHORT))
            if short not in RESERVED_SHORTS and not URLMap.get(short):
                return short
        raise ShortGenerationError(ERROR_MAX_ATTEMPTS_EXCEEDED)

    def get_short_url(self):
        return url_for(REDIRECT_VIEW, short=self.short, _external=True)

    @staticmethod
    def get(short):
        return URLMap.query.filter_by(short=short).first()

    @staticmethod
    def create(original, short=None, validation=True):
        if validation:
            if len(original) > MAX_ORIGINAL_LENGTH:
                raise ValueError(ERROR_LENGTH_ORIGINAL)
            if short:
                if len(short) > MAX_SHORT_LENGTH or not re.match(
                   SHORT_REGEX, short):
                    raise ValueError(ERROR_INVALID_SHORT)
                if short in RESERVED_SHORTS or URLMap.get(short):
                    raise ValueError(ALREADY_EXISTS_SHORT)

        if not short:
            short = URLMap.get_unique_short()

        db_record = URLMap(original=original, short=short)
        db.session.add(db_record)
        db.session.commit()
        return db_record

    @staticmethod
    def create_no_commit(original, short=None, validation=True):
        if validation:
            if len(original) > MAX_ORIGINAL_LENGTH:
                raise ValueError(ERROR_LENGTH_ORIGINAL)
            if short:
                if len(short) > MAX_SHORT_LENGTH or not re.match(
                   SHORT_REGEX, short):
                    raise ValueError(ERROR_INVALID_SHORT)
                if short in RESERVED_SHORTS or URLMap.get(short):
                    raise ValueError(ALREADY_EXISTS_SHORT)

        if not short:
            short = URLMap.get_unique_short()

        db_record = URLMap(original=original, short=short)
        db.session.add(db_record)
        return db_record
