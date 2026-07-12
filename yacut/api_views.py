from http import HTTPStatus

from flask import jsonify, request

from yacut import app
from yacut.models import URLMap


@app.route("/api/id/", methods=["POST"])
def create_short():
    if not request.is_json:
        return jsonify({"error": "Требуется JSON-тело запроса"}
                       ), HTTPStatus.BAD_REQUEST

    data = request.get_json(silent=True) or {}
    original = data.get("url")
    custom_short = data.get("custom_id")

    if not original:
        return jsonify({"error": "Обязательное поле: url"}
                       ), HTTPStatus.BAD_REQUEST

    try:
        urlmap = URLMap.create_urlmap(original, custom_short=custom_short)
    except ValueError as e:
        return jsonify({"error": str(e)}), HTTPStatus.BAD_REQUEST
    except Exception:
        return jsonify({"error": "Ошибка сохранения в базу данных"}
                       ), HTTPStatus.INTERNAL_SERVER_ERROR

    base_url = request.host_url.rstrip("/")
    short_link = f"{base_url}/{urlmap.short}"

    return jsonify({
        "url": original,
        "short_link": short_link,
        "id": urlmap.short,
    }), HTTPStatus.CREATED


@app.route("/api/id/<string:short_id>/", methods=["GET"])
def get_original_link(short_id: str):
    urlmap = URLMap.get_by_short(short_id)
    if not urlmap:
        return jsonify({"error": "Короткая ссылка не найдена"}
                       ), HTTPStatus.NOT_FOUND

    return jsonify({
        "original_link": urlmap.original,
    }), HTTPStatus.OK
