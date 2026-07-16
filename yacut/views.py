from http import HTTPStatus

from flask import abort, flash, send_file, redirect, render_template

from yacut import app
from yacut.constants import REDIRECT_VIEW, INDEX_ENDPOINT, OPENAPI_PATH
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.file_processor import process_files


@app.route('/', methods=['GET', 'POST'], endpoint=INDEX_ENDPOINT)
def index_view():
    form = CreateLinkForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)

    try:
        short_link = URLMap.create(
            original=form.original_link.data,
            short=form.custom_id.data,
        ).get_short_url()
        return render_template(
            'index.html',
            form=form,
            short_link=short_link
        )
    except ValueError as error:
        flash(str(error))
        return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'], endpoint='files_page')
def files_page_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    files = form.files.data
    try:
        download_links = process_files(files)
    except Exception as e:
        flash(f'Произошла ошибка при обработке файлов: {e}')
        return render_template('files.html', form=form)

    try:
        result = [
            {
                'filename': storage.filename,
                'download_link': URLMap.create(original=link).get_short_url(),
            }
            for storage, link in zip(files, download_links)
            if storage and storage.filename
        ]
    except ValueError as e:
        flash(f'Ошибка при создании короткой ссылки: {e}')
        return render_template('files.html', form=form)

    return render_template('files.html', form=form, files=result)


@app.route('/<short>', endpoint=REDIRECT_VIEW)
def redirect_view(short: str):
    if (db_record := URLMap.get(short)) is not None:
        return redirect(db_record.original)
    abort(HTTPStatus.NOT_FOUND)


@app.route('/openapi.yml')
def openapi_spec():
    return send_file(OPENAPI_PATH, mimetype='text/yaml')
