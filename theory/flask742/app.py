from flask import Flask, render_template, request, jsonify
import os
import hashlib

app = Flask(__name__)

# Путь для сохранения загруженных файлов
app.config["UPLOAD_FOLDER"] = "uploads"
if not os.path.exists(app.config["UPLOAD_FOLDER"]):
    os.mkdir(app.config["UPLOAD_FOLDER"])


def calculate_hash(file_stream, algorithm="sha256"):
    """Считает хэш потокового файла, не загружая его целиком в память."""
    hasher = hashlib.new(algorithm)
    # читаем файл порциями, чтобы не грузить всё в память
    while chunk := file_stream.read(8192):
        hasher.update(chunk)
    # возвращаем указатель в начало для последующего save()
    file_stream.seek(0)
    return hasher.hexdigest()


@app.route("/", methods=["GET", "POST"])
def upload_file():
    if request.method == "POST":
        if "file" not in request.files:
            return "No file part"
        file = request.files["file"]
        if file.filename == "":
            return "No selected file"
        # Считаем хэш до сохранения
        file_hash = calculate_hash(file, algorithm='md5')
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(save_path)
        return jsonify(
            {
                "status": "uploaded",
                "filename": file.filename,
                "sha256": file_hash,
                "size": os.path.getsize(save_path),
            }
        )
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
