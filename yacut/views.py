import asyncio

from flask import flash, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

from yacut import app
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.yandex_client import upload_multiple_files


@app.route('/', methods=['GET', 'POST'], endpoint='index')
def index():
    form = CreateLinkForm()
    short_link = None

    if form.validate_on_submit():
        original_link = form.original_link.data
        custom_id = form.custom_id.data or None

        try:
            urlmap = URLMap.create_urlmap(
                original_link, custom_short=custom_id)
            base_url = request.host_url.rstrip('/')
            short_link = f"{base_url}/{urlmap.short}"
            flash(f'Короткая ссылка создана: {urlmap.short}', 'success')
            return redirect(url_for('index'))
        except ValueError as e:
            msg = str(e)
            # Тесты ждут именно эту фразу для дубликатов
            if "уже существует" in msg or "зарезервирован" in msg:
                flash(
                    'Предложенный вариант короткой ссылки уже существует.',
                    'error')
            else:
                flash(msg, 'error')
        except Exception:
            flash('Произошла ошибка при создании ссылки.', 'error')

    return render_template('index.html', form=form, short_link=short_link)


@app.route("/files", methods=["GET", "POST"], endpoint='files_page')
def files_page():
    form = UploadFilesForm()
    results = []

    if form.validate_on_submit():
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            flash(
                'Необходимо выбрать хотя бы один файл для загрузки.', 'error')
            return render_template('files.html', form=form, results=results)

        files_data = []
        for f in files:
            if f.filename:
                filename = secure_filename(f.filename)
                files_data.append({"filename": filename, "bytes": f.read()})

        results = asyncio.run(upload_multiple_files(files_data))
        base_url = request.host_url.rstrip('/')
        for item in results:
            if "error" not in item:
                try:
                    urlmap = URLMap.create_urlmap(item["download_link"])
                    item["short_id"] = urlmap.short
                    item["link"] = f"{base_url}/{urlmap.short}"
                except ValueError as e:
                    item["error"] = str(e)
                except Exception:
                    item["error"] = "Не удалось создать короткую ссылку"

    return render_template('files.html', form=form, results=results)
