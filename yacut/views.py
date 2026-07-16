from http import HTTPStatus
import os

from flask import abort, flash, send_file, redirect, render_template

from yacut import app
from yacut.constants import REDIRECT_VIEW, INDEX_ENDPOINT
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.file_processor import process_files, create_short_links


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
def file_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    files = form.files.data
    try:
        uploaded = process_files(files)
        download_links = create_short_links(uploaded)
    except Exception as e:
        flash(f'Произошла ошибка при обработке файлов: {e}')
        return render_template('files.html', form=form)

    return render_template('files.html', form=form, files=download_links)


@app.route('/<short>', endpoint=REDIRECT_VIEW)
def redirect_view(short):
    db_record = URLMap.get(short)
    if db_record:
        return redirect(db_record.original)
    abort(HTTPStatus.NOT_FOUND)


@app.route('/openapi.yml')
def openapi_spec():
    openapi_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'openapi.yml')
    return send_file(openapi_path, mimetype="text/yaml")
