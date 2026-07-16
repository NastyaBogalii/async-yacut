from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, Regexp

from yacut.constants import MAX_ORIGINAL_LENGTH, MAX_SHORT_LENGTH, SHORT_REGEX

ORIGINAL_LINK_LABEL = 'Длинная ссылка'
CREATE = 'Создать'
UPLOAD = 'Загрузить'
REQUIRED_FIELD = 'Обязательное поле'
SHORT_LABEL = 'Ваш вариант короткой ссылки'
SHORT_LENGTH_MESSAGE = f'Количество символов не более {MAX_SHORT_LENGTH}'
ORIGINAL_LENGTH_MESSAGE = f'Количество символов не более {MAX_ORIGINAL_LENGTH}'
SHORT_REGEX_MESSAGE = 'Только цифры и латинские буквы'
FILES_LABEL = 'Выберите файлы'


class CreateLinkForm(FlaskForm):
    original_link = URLField(
        label=ORIGINAL_LINK_LABEL,
        validators=[
            DataRequired(
                message=REQUIRED_FIELD,
            ),
            Length(
                max=MAX_ORIGINAL_LENGTH,
                message=ORIGINAL_LENGTH_MESSAGE
            )
        ]
    )
    custom_id = StringField(
        label=SHORT_LABEL,
        validators=[
            Optional(),
            Length(
                max=MAX_SHORT_LENGTH,
                message=SHORT_LENGTH_MESSAGE,
            ),
            Regexp(
                SHORT_REGEX,
                message=SHORT_REGEX_MESSAGE,
            )
        ],
    )
    submit = SubmitField(CREATE)


class UploadFilesForm(FlaskForm):
    files = MultipleFileField(
        label=FILES_LABEL,
        validators=[DataRequired(message=REQUIRED_FIELD)]
    )
    submit = SubmitField(UPLOAD)
