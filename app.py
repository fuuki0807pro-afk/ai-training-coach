import os
from flask import Flask, request, jsonify, render_template
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = Anthropic()

SYSTEM_PROMPT = """あなたはプロのフィットネスコーチです。
ユーザーのトレーニング内容、体重、食事内容を分析し、
具体的で実践的なアドバイスを日本語で提供してください。
回答は箇条書きを使いつつ、励ましを忘れずに200〜400文字程度でまとめてください。"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": "リクエストデータがありません"}), 400

    training = data.get("training", "")
    weight = data.get("weight", "")
    meals = data.get("meals", "")
    notes = data.get("notes", "")

    user_message = f"""今日のデータです：
- トレーニング：{training}
- 体重：{weight}kg
- 食事：{meals}
- コメント：{notes}"""

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        feedback = response.content[0].text
        return jsonify({"success": True, "feedback": feedback})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
