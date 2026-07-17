from http import HTTPStatus

from flask import jsonify, request

from yacut import app
from yacut.error_handlers import InvalidAPIUsage
from yacut.exception import ShortGenerationError
from yacut.models import URLMap

REQUEST_BODY_MISSING = 'Отсутствует тело запроса'
URL_REQUIRED = '"url" является обязательным полем!'
URL_STRING = 'Поле url должно быть строкой'
ID_NOT_FOUND = 'Указанный id не найден'


@app.route('/api/id/', methods=['POST'])
def create_link():
    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        raise InvalidAPIUsage(REQUEST_BODY_MISSING)
    if 'url' not in data:
        raise InvalidAPIUsage(URL_REQUIRED)

    try:
        return jsonify(
            {
                'url': data['url'],
                'short_link': URLMap.create(
                    original=data['url'],
                    short=data.get('custom_id')
                ).get_short_url(),
            }
        ), HTTPStatus.CREATED
    except ValueError as error:
        raise InvalidAPIUsage(str(error), HTTPStatus.BAD_REQUEST)
    except ShortGenerationError as error:
        raise InvalidAPIUsage(str(error), HTTPStatus.BAD_REQUEST)


@app.route('/api/id/<short>/', methods=['GET'])
def get_link(short):
    if db_record := URLMap.get(short):
        return jsonify(
            {
                "url": db_record.original,
            }
        ), HTTPStatus.OK
    raise InvalidAPIUsage(ID_NOT_FOUND, HTTPStatus.NOT_FOUND)
