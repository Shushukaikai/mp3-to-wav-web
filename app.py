from flask import Flask, request, send_file, render_template_string
import os
import uuid
import subprocess
from werkzeug.utils import secure_filename

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

HTML = """
<!doctype html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MP3 转 WAV 工具</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
            background: #f4f7fb;
        }
        .container {
            max-width: 520px;
            margin: 80px auto;
            background: #ffffff;
            padding: 32px;
            border-radius: 18px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.08);
        }
        h1 {
            margin-top: 0;
            text-align: center;
            color: #222;
        }
        p {
            text-align: center;
            color: #666;
            margin-bottom: 24px;
        }
        form {
            display: flex;
            flex-direction: column;
            gap: 16px;
        }
        input[type="file"] {
            padding: 12px;
            border: 1px solid #dcdcdc;
            border-radius: 10px;
            background: #fafafa;
        }
        button {
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 10px;
            padding: 14px;
            font-size: 16px;
            cursor: pointer;
        }
        button:hover {
            background: #1d4ed8;
        }
        .message {
            margin-top: 20px;
            padding: 12px;
            border-radius: 10px;
            background: #f3f4f6;
            color: #222;
            white-space: pre-wrap;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>MP3 转 WAV 工具</h1>
        <p>上传一个 MP3 文件，自动转换成 WAV 并下载。</p>

        <form method="post" enctype="multipart/form-data">
            <input type="file" name="audio" accept=".mp3" required>
            <button type="submit">开始转换</button>
        </form>

        {% if message %}
        <div class="message">{{ message }}</div>
        {% endif %}
    </div>
</body>
</html>
"""

def convert_mp3_to_wav(input_path, output_path):
    command = [
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-ar", "44100",
        "-ac", "2",
        output_path
    ]

    result = subprocess.run(command, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "audio" not in request.files:
            return render_template_string(HTML, message="没有检测到上传文件。")

        file = request.files["audio"]

        if file.filename == "":
            return render_template_string(HTML, message="你还没有选择文件。")

        filename = secure_filename(file.filename)

        if not filename.lower().endswith(".mp3"):
            return render_template_string(HTML, message="目前只支持 .mp3 文件。")

        unique_id = str(uuid.uuid4())
        input_path = os.path.join(UPLOAD_DIR, f"{unique_id}_{filename}")

        output_name = os.path.splitext(filename)[0] + ".wav"
        output_path = os.path.join(OUTPUT_DIR, f"{unique_id}_{output_name}")

        try:
            file.save(input_path)
            convert_mp3_to_wav(input_path, output_path)
            return send_file(output_path, as_attachment=True, download_name=output_name)
        except Exception as e:
            return render_template_string(HTML, message=f"转换失败：\\n{e}")

    return render_template_string(HTML, message=None)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)