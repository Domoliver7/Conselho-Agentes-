
from flask import Flask, render_template_string, request
from google import genai
import os

app = Flask(__name__)
client = genai.Client()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Conselho de Agentes</title>
    <style>
        body { font-family: sans-serif; margin: 40px; line-height: 1.6; }
        .container { max-width: 800px; margin: auto; }
        h1 { color: #333; }
        p { color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <h1>O Conselho de Agentes está ativo!</h1>
        <p>O servidor está online.</p>
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        return render_template_string(HTML_TEMPLATE)
    
    if request.method == "POST":
        data = request.get_json()
        mensagem = data.get("text", "")
        
        if not mensagem:
            return "Nenhum texto fornecido", 400
            
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=mensagem
            )
            return response.text
        except Exception as e:
            return str(e), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
