import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

UPLOAD_DIR = os.path.join(app.static_folder, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/setup")
def setup_live():
    return render_template("setup.html", title="Konfiguracja gry na żywo")


@app.route("/gra", methods=["GET"])
def game():
    video_id = request.args.get("video_id", "")
    audio_id = request.args.get("audio_id", "")
    video_name = request.args.get("video_name", "Domyślna kamera")
    audio_name = request.args.get("audio_name", "Domyślny mikrofon")

    return render_template(
        "game.html",
        video_id=video_id,
        audio_id=audio_id,
        video_name=video_name,
        audio_name=audio_name,
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files.get("video_file")
        if not file or file.filename == "":
            return redirect(request.url)

        save_path = os.path.join(UPLOAD_DIR, file.filename)
        file.save(save_path)
        return redirect(url_for("analiza_wideo", video=file.filename))

    return render_template("upload.html")


@app.route("/analiza-wideo", methods=["GET"])
def analiza_wideo():
    video_filename = request.args.get("video")
    if not video_filename:
        return redirect(url_for("upload"))

    video_url = url_for("static", filename=f"uploads/{video_filename}")
    return render_template("analiza_wideo.html", video_url=video_url, filename=video_filename)


@app.route("/wczytaj-zapis")
def load_game():
    return "<body style='background:#020B13;color:#DAAB2D;font-family:sans-serif;padding:40px;'><h1>Wczytaj zapis rozgrywki — w budowie</h1><a href='/' style='color:#fff;'>Wróć</a></body>"


if __name__ == "__main__":
    app.run(debug=True)