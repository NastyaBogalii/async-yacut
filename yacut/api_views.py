from http import HTTPStatus

from flask import jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from yacut import app
from yacut.exceptions import ShortIDGenerationError
from yacut.error_handlers import InvalidAPIUsage
from yacut.models import URLMap


@app.route('/api/id/', methods=['POST'])
def add_short_id():
    if not request.is_json:
        raise InvalidAPIUsage(
            'Content-Type должен быть application/json',
            status_code=HTTPStatus.BAD_REQUEST
        )

    data = request.get_json(silent=True)
    if data is None:
        raise InvalidAPIUsage(
            'Отсутствует тело запроса',
            status_code=HTTPStatus.BAD_REQUEST
        )

    original_url = data.get('url')
    custom_short = data.get('custom_id')
    if not original_url:
        raise InvalidAPIUsage(
            '"url" является обязательным полем!',
            status_code=HTTPStatus.BAD_REQUEST
        )

    try:
        urlmap = URLMap.create_urlmap(original_url, custom_short=custom_short)

        base_url = request.host_url.rstrip('/')
        full_short_link = f"{base_url}/{urlmap.short}"
        response_payload = {
            "url": original_url,
            "short_link": full_short_link,
            "short_id": urlmap.short
        }

        return jsonify(response_payload), HTTPStatus.CREATED

    except ValueError as e:
        error_msg = str(e)
        if "уже существует" in error_msg.lower(
        ) or "зарезервирован" in error_msg.lower():
            raise InvalidAPIUsage(
                "Предложенный вариант короткой ссылки уже существует.",
                status_code=HTTPStatus.CONFLICT
            )
        elif "недопустимые символы" in error_msg.lower(
        ) or "некорректный формат" in error_msg.lower():
            raise InvalidAPIUsage(
                "Указано недопустимое имя для короткой ссылки",
                status_code=HTTPStatus.BAD_REQUEST
            )

        else:
            raise InvalidAPIUsage(error_msg,
                                  status_code=HTTPStatus.BAD_REQUEST)

    except ShortIDGenerationError as e:
        raise InvalidAPIUsage(str(e),
                              status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    except SQLAlchemyError as e:
        raise InvalidAPIUsage('Произошла ошибка базы данных',
                              status_code=HTTPStatus.INTERNAL_SERVER_ERROR
                              ) from e


@app.route('/api/id/<short_id>/', methods=['GET'])
def get_original_url(short_id):
    """
    Получение оригинальной ссылки по short_id.
    Соответствует пути /api/id/{short_id}/ в openapi.yml
    """
    urlmap = URLMap.get_by_short(short_id)

    if not urlmap:
        raise InvalidAPIUsage(
            "Указанный id не найден",
            status_code=HTTPStatus.NOT_FOUND
        )
    return jsonify({"url": urlmap.original}), HTTPStatus.OK
