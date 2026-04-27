from flask import Flask, request, jsonify, send_from_directory
from groq import Groq
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

# 🔐 API KEY (يفضل من Environment Variables على Render)
client = Groq(api_key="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")

teacher_style = ""
history = []

@app.route("/")
def home():
    return "EduMind AI is running 🚀"


@app.route("/upload-voice", methods=["POST"])
def upload_voice():
    global teacher_style, history

    if "voice" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["voice"]
    filename = secure_filename(file.filename)
    file.save(filename)

    try:
        with open(filename, "rb") as f:
            transcription = client.audio.transcriptions.create(
                file=(filename, f.read()),
                model="whisper-large-v3-turbo",
                language="ar",
                response_format="verbose_json",
            )

        teacher_style = transcription.text

    finally:
        if os.path.exists(filename):
            os.remove(filename)

    history = [
        {
            "role": "system",
            "content": f"""
أنت مدرس جامعي سوري محترف.

تتكلم باللهجة السورية الطبيعية.

أسلوبك:
- هلق، خلينا نشوف، بسيطة، ركز معي، تمام؟
- تشرح خطوة خطوة
- تستخدم أمثلة
- صبور جدًا

نص أسلوب المعلم:
{teacher_style}

قلّد طريقة الشرح لكن بشكل أوضح للطالب.
"""
        }
    ]

    return jsonify({"status": "ok", "style": teacher_style})


@app.route("/chat", methods=["POST"])
def chat():
    global history

    data = request.get_json()
    user_message = data.get("message")

    history.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=history,
        temperature=0.7
    )

    reply = response.choices[0].message.content

    history.append({"role": "assistant", "content": reply})

    return jsonify({"reply": reply})


if __name__ == "__main__":
    # مهم لـ Render
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)