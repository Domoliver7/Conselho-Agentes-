from flask import Flask, request
from google import genai

app = Flask(__name__)
client = genai.Client()

@app.route("/", methods=["POST"])
def webhook():
    mensagem = request.json.get("text")
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=mensagem
    )
    return response.text

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
