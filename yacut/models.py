import random
import re
from datetime import datetime

from flask import url_for

from yacut import db
from yacut.constants import (RESERVED_SHORTS, LENGTH_OF_RANDOM_SHORT, LITERALS,
                             MAX_ATTEMPTS, MAX_ORIGINAL_LENGTH,
                             MAX_SHORT_LENGTH, REDIRECT_VIEW, SHORT_REGEX)

ALREADY_EXISTS_SHORT = 'Предложенный вариант короткой ссылки уже существует.'
ERROR_LENGTH_ORIGINAL = (
    'Слишком длинная короткая ссылка больше допустимого значения равного'
    f'{MAX_SHORT_LENGTH}')
ERROR_TO_SHORT = (
    'Не удалось создать короткую ссылку за максимальное количество попыток - '
    f'{MAX_ATTEMPTS}')
ERROR_SHORT = 'Указано недопустимое имя для короткой ссылки'


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.Text(MAX_ORIGINAL_LENGTH), nullable=False)
    short = db.Column(db.Text(MAX_SHORT_LENGTH), unique=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def get_unique_short():
        for _ in range(MAX_ATTEMPTS):
            short = ''.join(random.choices(LITERALS, k=LENGTH_OF_RANDOM_SHORT))
            if short not in RESERVED_SHORTS and not URLMap.get(short):
                return short
        raise ValueError(ERROR_TO_SHORT)

    def get_short_url(self):
        return url_for(
            REDIRECT_VIEW,
            short=self.short,
            _external=True,
        )

    @staticmethod
    def get(short):
        return URLMap.query.filter_by(short=short).first()

    @staticmethod
    def create(original, short=None, validation=False):
        if validation:
            if len(original) > MAX_ORIGINAL_LENGTH:
                raise ValueError(ERROR_LENGTH_ORIGINAL)
            if short:
                if len(short) > MAX_SHORT_LENGTH or not re.match(
                        SHORT_REGEX, short
                ):
                    raise ValueError(ERROR_SHORT)

        if not short:
            short = URLMap.get_unique_short()
        else:
            if short in RESERVED_SHORTS or URLMap.get(short):
                raise ValueError(ALREADY_EXISTS_SHORT)
        db_record = URLMap(original=original, short=short)
        db.session.add(db_record)
        db.session.commit()
        return db_record
