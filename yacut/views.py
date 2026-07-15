import asyncio
from http import HTTPStatus

from flask import abort, flash, redirect, render_template

from yacut import app
from yacut.constants import REDIRECT_VIEW
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.yandex_client import upload_file_to_yandex_disk


@app.route('/', methods=['GET', 'POST'], endpoint='index')
def index_view():
    form = CreateLinkForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form, index_url='/')

    try:
        url_map = URLMap.create(
            original=form.original_link.data,
            short=form.custom_id.data
        )
        short_link = url_map.get_short_url()
        return render_template(
            'index.html',
            form=form,
            short_link=short_link,
            index_url='/'
        )
    except ValueError as error:
        flash(str(error))
        return render_template('index.html', form=form, index_url='/')


async def process_files_async(files):
    tasks = []
    for storage in files:
        if not storage or not storage.filename:
            continue
        file_bytes = storage.read()
        storage.seek(0)
        task = asyncio.create_task(
            upload_file_to_yandex_disk(
                filename=storage.filename,
                file_bytes=file_bytes
            )
        )
        tasks.append((storage, task))

    results = []
    for storage, task in tasks:
        try:
            link = await task
            results.append((storage, link))
        except Exception as e:
            flash(f'Ошибка загрузки файла {storage.filename}: {e}')
    return results


def create_short_links(uploaded_files):
    download_links = []
    for storage, link in uploaded_files:
        try:
            url_map = URLMap.create(original=link)
            download_links.append({
                'filename': storage.filename,
                'download_link': url_map.get_short_url(),
            })
        except ValueError as error:
            flash(
                'Не удалось создать короткую ссылку для файла '
                f'{storage.filename}: {error}'
            )
    return download_links


@app.route('/files', methods=['GET', 'POST'], endpoint='files_page')
def file_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)

    files = form.files.data

    uploaded = asyncio.run(process_files_async(files))
    download_links = create_short_links(uploaded)

    return render_template(
        'files.html',
        form=form,
        files=download_links
    )


@app.route('/<short>', endpoint=REDIRECT_VIEW)
def redirect_view(short):
    db_record = URLMap.get(short)
    if db_record:
        return redirect(db_record.original)
    abort(HTTPStatus.NOT_FOUND)
