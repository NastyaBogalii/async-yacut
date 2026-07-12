import asyncio

from flask import flash, render_template, request
from werkzeug.utils import secure_filename

from yacut import app
from yacut.forms import UploadFilesForm
from yacut.models import URLMap
from yacut.yandex_client import upload_multiple_files


@app.route("/files", methods=["GET", "POST"])
def files_page():
    form = UploadFilesForm()
    results = []

    if form.validate_on_submit():
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            flash('Необходимо выбрать хотя бы один файл.', 'error')
            return render_template('files.html', form=form, results=results)

        files_data = []
        for f in files:
            if f.filename:
                filename = secure_filename(f.filename)
                files_data.append({"filename": filename, "bytes": f.read()})

        results = asyncio.run(upload_multiple_files(files_data))

        for item in results:
            if "error" not in item:
                try:
                    urlmap = URLMap.create_urlmap(item["download_link"])
                    item["short_id"] = urlmap.short
                except ValueError as e:
                    item["error"] = str(e)
                except Exception:
                    item["error"] = "Не удалось создать короткую ссылку"

    return render_template('files.html', form=form, results=results)
