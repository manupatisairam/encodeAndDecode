from flask import Flask, render_template, request, send_file, abort
import os
from steganography import encode_message, decode_message

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/encode", methods=["POST"])
def encode():
    image = request.files["image"]
    message = request.form["message"]

    img_path = os.path.join(UPLOAD_FOLDER, image.filename)
    image.save(img_path)

    # force PNG output (lossless) regardless of uploaded extension
    base = os.path.splitext(image.filename)[0]
    output_path = os.path.join(OUTPUT_FOLDER, f"stego_{base}.png")

    try:
        encode_message(img_path, message, output_path)
    except Exception as e:
        return f"<h2>Error encoding:</h2><pre>{e}</pre>", 400

    return send_file(output_path, as_attachment=True)

@app.route("/decode", methods=["POST"])
def decode():
    image = request.files["stego_image"]
    img_path = os.path.join(UPLOAD_FOLDER, image.filename)
    image.save(img_path)

    try:
        message = decode_message(img_path)
    except Exception as e:
        return f"<h2>Error decoding:</h2><pre>{e}</pre>", 400

    return f"<h2>🔍 Hidden Message:</h2><p>{message}</p>"

if __name__ == "__main__":
    app.run(debug=True)
