from flask import flash, render_template, request, redirect, abort
from werkzeug.utils import secure_filename

from yacut import app
from yacut.forms import CreateLinkForm, UploadFilesForm
from yacut.models import URLMap
from yacut.yandex_client import upload_multiple_files


@app.route('/', methods=['GET', 'POST'], endpoint='index')
def index():
    form = CreateLinkForm()
    short_link = None
    success_message = None

    if form.validate_on_submit():
        original_link = form.original_link.data
        custom_id = form.custom_id.data

        try:
            urlmap = URLMap.create_urlmap(original_link,
                                          custom_short=custom_id)
            base_url = request.host_url.rstrip('/')
            short_link = f"{base_url}/{urlmap.short}"
            success_message = f"Короткая ссылка создана: {urlmap.short}"
        except ValueError as e:
            msg = str(e)
            flash(msg, 'error')
        except Exception:
            flash('Произошла ошибка при создании ссылки.', 'error')

    return render_template('index.html', form=form,
                           short_link=short_link,
                           success_message=success_message)


def _collect_uploaded_files(files):
    """Собирает данные о файлах: оригинальное имя, безопасное имя и байты."""
    files_data = []
    for f in files:
        if not f.filename:
            continue

        original_filename = f.filename
        safe_filename_val = secure_filename(f.filename)

        files_data.append({
            "original_filename": original_filename,
            "safe_filename": safe_filename_val,
            "bytes": f.read()
        })
    return files_data


def _process_file_results(results, base_url):
    """Добавляет короткие ссылки к результатам."""
    for item in results:
        if "error" in item:
            continue

        if "download_link" not in item:
            item["error"] = "Отсутствует ссылка для скачивания"
            continue

        try:
            urlmap = URLMap.create_urlmap(item["download_link"])
            item["short_id"] = urlmap.short
            item["link"] = f"{base_url}/{urlmap.short}"
        except ValueError as e:
            item["error"] = str(e)
        except Exception:
            item["error"] = "Не удалось создать короткую ссылку"


@app.route("/files", methods=["GET", "POST"], endpoint="files_page")
async def files_page():
    form = UploadFilesForm()
    results = []

    if form.validate_on_submit():
        files = request.files.getlist("files")
        if not files or all(f.filename == "" for f in files):
            flash("Необходимо выбрать хотя бы один файл для загрузки.",
                  "error")
            return render_template("files.html", form=form, results=results)

        files_data = _collect_uploaded_files(files)

        if not files_data:
            flash("Не удалось обработать выбранные файлы.", "error")
            return render_template("files.html", form=form, results=results)
        results = await upload_multiple_files(files_data)

        base_url = request.host_url.rstrip("/")
        _process_file_results(results, base_url)

    return render_template("files.html", form=form, results=results)


@app.route('/<short_id>')
def redirect_to_original(short_id):
    url_map = URLMap.query.filter_by(short=short_id).first()
    if not url_map:
        abort(404)
    return redirect(url_map.original, code=302)
