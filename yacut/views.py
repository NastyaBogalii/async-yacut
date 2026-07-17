from http import HTTPStatus
import asyncio

from flask import abort, flash, send_file, redirect, render_template

from yacut import app
from yacut.constants import (
    REDIRECT_VIEW,
    INDEX_ENDPOINT,
    OPENAPI_PATH,
    OPENAPI_SHORT
)
from yacut.exception import ShortGenerationError
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.yandex_client import process_files_and_get_download_urls


@app.route('/', methods=['GET', 'POST'], endpoint=INDEX_ENDPOINT)
def index_view():
    form = CreateLinkForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    try:
        return render_template(
            'index.html',
            form=form,
            short_link=URLMap.create(
                original=form.original_link.data,
                short=form.custom_id.data,
                validation=False
            ).get_short_url(),
        )
    except (ValueError, ShortGenerationError) as error:
        flash(str(error))
        return render_template('index.html', form=form)


@app.route("/files", methods=["GET", "POST"], endpoint="files_page")
def files_page_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template("files.html", form=form, results=[])

    files = form.files.data

    try:
        download_links = asyncio.run(
            process_files_and_get_download_urls(files))
    except Exception as e:
        flash(f'Произошла ошибка при обработке файлов: {e}')
        return render_template("files.html", form=form, results=[])

    n = len(files)

    try:
        results = [
            {
                "filename": storage.filename,
                "download_link": URLMap.create(
                    original=link,
                    validation=True,
                    make_commit=(i == n - 1)
                ).get_short_url(),
            }
            for i, (storage, link) in enumerate(zip(files, download_links))
        ]
    except (ValueError, ShortGenerationError) as e:
        flash(f'Не удалось сохранить одну или несколько ссылок: {e}')
        return render_template('files.html', form=form, results=results)
    return render_template('files.html', form=form, results=results)


@app.route('/<short>', endpoint=REDIRECT_VIEW)
def redirect_view(short: str):
    if (db_record := URLMap.get(short)):
        return redirect(db_record.original)
    abort(HTTPStatus.NOT_FOUND)


@app.route('/' + OPENAPI_SHORT, endpoint='openapi_spec')
def openapi_spec():
    return send_file(OPENAPI_PATH, mimetype='text/yaml')
