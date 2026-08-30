import os, base64
from flask import Flask, request, jsonify, send_from_directory
from openai import OpenAI

app=Flask(__name__, static_folder="public")
client=OpenAI(api_key=os.environ["OPENAI_API_KEY"])

@app.get("/")
def index():
    return send_from_directory("public","index.html")

@app.post("/api/ask")
def ask():
    question=request.form.get("question","").strip()
    image=request.files.get("image")
    content=[{"type":"input_text","text":
        "Ты Sn1kers AI, многоязычный учебный помощник. Понимай русский, туркменский и турецкий языки. Автоматически определяй язык пользователя и отвечай на том же языке. "
        "Объясняй школьные задачи пошагово, простыми словами. Для режима обучения строй программу от абсолютного нуля до продвинутого уровня и постепенно усложняй материал. "
        "Если есть фото задания, распознай условие, затем реши и объясни. "
        "Не выдумывай нечитаемые данные; если фото неясное, попроси переснять.\n\n"
        "Вопрос пользователя: "+(question or "Реши задание на фото.")
    }]
    if image:
        raw=image.read()
        mime=image.mimetype or "image/jpeg"
        b64=base64.b64encode(raw).decode()
        content.append({"type":"input_image","image_url":f"data:{mime};base64,{b64}","detail":"high"})
    try:
        r=client.responses.create(
            model=os.getenv("OPENAI_MODEL","gpt-5.6-luna"),
            input=[{"role":"user","content":content}]
        )
        return jsonify(answer=r.output_text)
    except Exception as e:
        return jsonify(error="ИИ временно недоступен. Проверь API-ключ и сервер."),500

if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.getenv("PORT","8000")))
