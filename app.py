import base64
import io
import os
import socket

from flask import Flask, render_template, request, send_file
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "fonts", "DejaVuSansCondensed-Bold.ttf")
MAX_WIDTH = 800


def in_docker():
    return os.path.exists("/.dockerenv") or os.environ.get("RUNNING_IN_DOCKER") == "1"


def runtime_info():
    return {
        "in_docker": in_docker(),
        "hostname": socket.gethostname(),
        "port": os.environ.get("PORT", "5000"),
    }


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if current == "" else current + " " + word
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
        else:
            if current != "":
                lines.append(current)
            current = word
    if current != "":
        lines.append(current)
    return lines


def fit_font(draw, text, img_width, img_height):
    size = int(img_height / 8)
    while size > 12:
        font = ImageFont.truetype(FONT_PATH, size)
        lines = wrap_text(draw, text, font, img_width * 0.94)
        line_height = font.getbbox("Ay")[3]
        if len(lines) * line_height <= img_height * 0.3:
            return font, lines, line_height
        size = size - 2
    font = ImageFont.truetype(FONT_PATH, 12)
    return font, wrap_text(draw, text, font, img_width * 0.94), font.getbbox("Ay")[3]


def draw_block(draw, text, img_width, img_height, position):
    if not text.strip():
        return
    font, lines, line_height = fit_font(draw, text.upper(), img_width, img_height)
    stroke = max(2, int(font.size / 15))
    spacing = int(line_height * 0.1)
    block_height = len(lines) * (line_height + spacing)
    margin = int(img_height * 0.03)
    y = margin if position == "top" else img_height - block_height - margin
    for line in lines:
        line_width = draw.textlength(line, font=font)
        x = (img_width - line_width) / 2
        draw.text((x, y), line, font=font, fill="white",
                  stroke_width=stroke, stroke_fill="black")
        y = y + line_height + spacing


def make_meme(image_bytes, top_text, bottom_text):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    if img.width > MAX_WIDTH:
        ratio = MAX_WIDTH / img.width
        img = img.resize((MAX_WIDTH, int(img.height * ratio)))
    draw = ImageDraw.Draw(img)
    draw_block(draw, top_text, img.width, img.height, "top")
    draw_block(draw, bottom_text, img.width, img.height, "bottom")
    out = io.BytesIO()
    img.save(out, format="PNG")
    out.seek(0)
    return out


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", info=runtime_info())


@app.route("/generate", methods=["POST"])
def generate():
    file = request.files.get("image")
    top_text = request.form.get("top_text", "")
    bottom_text = request.form.get("bottom_text", "")
    if file is None or file.filename == "":
        return render_template("index.html", info=runtime_info(),
                               error="Izberi sliko."), 400
    try:
        meme = make_meme(file.read(), top_text, bottom_text)
    except UnidentifiedImageError:
        return render_template("index.html", info=runtime_info(),
                               error="Datoteka ni veljavna slika."), 400
    if request.args.get("download") == "1":
        return send_file(meme, mimetype="image/png",
                         as_attachment=True, download_name="meme.png")
    encoded = base64.b64encode(meme.getvalue()).decode("ascii")
    return render_template("result.html", info=runtime_info(),
                           image_data=encoded,
                           top_text=top_text, bottom_text=bottom_text)


@app.route("/health")
def health():
    return {"status": "ok", **runtime_info()}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
