from http import HTTPStatus
import asyncio

from flask import abort, flash, send_file, redirect, render_template

from yacut import app, db
from yacut.constants import (
    REDIRECT_VIEW,
    INDEX_ENDPOINT,
    OPENAPI_PATH,
    OPENAPI_SHORT,
)
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.yandex_client import process_files_and_get_download_urls


@app.route('/', methods=['GET', 'POST'], endpoint=INDEX_ENDPOINT)
def index_view():
    form = CreateLinkForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    try:
        short_link = URLMap.create(
            original=form.original_link.data,
            short=form.custom_id.data,
            validation=True,
        ).get_short_url()
        return render_template(
            'index.html',
            form=form,
            short_link=short_link,
        )
    except Exception as error:
        flash(str(error))
        return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'], endpoint='files_page')
def files_page_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    files = form.files.data
    if not files:
        flash('Файлы не загружены.')
        return render_template('files.html', form=form)

    try:
        download_links = asyncio.run(
            process_files_and_get_download_urls(files)
        )
    except Exception as e:
        flash(f'Произошла ошибка при обработке файлов: {e}')
        return render_template('files.html', form=form)

    result = []
    for storage, link in zip(files, download_links):
        if not (storage and storage.filename):
            continue

        record = URLMap.create(
            original=link,
            validation=True,
        )
        result.append({
            'filename': storage.filename,
            'download_link': record.get_short_url(),
        })

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        flash('Не удалось сохранить ссылки на файлы (откат транзакции).')
        return render_template('files.html', form=form)

    return render_template('files.html', form=form, files=result)


@app.route('/<short>', endpoint=REDIRECT_VIEW)
def redirect_view(short: str):
    if (db_record := URLMap.get(short)):
        return redirect(db_record.original)
    abort(HTTPStatus.NOT_FOUND)


@app.route(f'/{OPENAPI_SHORT}', endpoint='openapi_spec')
def openapi_spec():
    return send_file(OPENAPI_PATH, mimetype='text/yaml')
