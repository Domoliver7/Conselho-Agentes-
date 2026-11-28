from flask import Flask, render_template_string, request
from google import genai
import os

app = Flask(__name__)
client = genai.Client()

CHAT_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Conselho de Agentes</title>
    <style>
        body { font-family: sans-serif; margin: 20px; background: #121212; color: #fff; }
        .container { max-width: 600px; margin: auto; }
        #chat { height: 400px; border: 1px solid #333; padding: 10px; overflow-y: scroll; margin-bottom: 10px; background: #1e1e1e; border-radius: 5px; }
        .msg { margin-bottom: 10px; padding: 8px; border-radius: 5px; }
        .user { background: #007bff; text-align: right; }
        .bot { background: #333; text-align: left; }
        input[type="text"] { width: 80%; padding: 10px; border-radius: 5px; border: 1px solid #444; background: #222; color: #fff; }
        button { width: 18%; padding: 10px; border-radius: 5px; border: none; background: #007bff; color: white; cursor: pointer; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Conselho de Agentes</h1>
        <div id="chat"></div>
        <input type="text" id="userInput" placeholder="Digite sua mensagem...">
        <button onclick="enviar()">Enviar</button>
    </div>

    <script>
        async function enviar() {
            const input = document.getElementById('userInput');
            const mensagem = input.value;
            if(!mensagem) return;
            
            const chat = document.getElementById('chat');
            chat.innerHTML += `<div class="msg user"><b>Você:</b> ${mensagem}</div>`;
            input.value = '';
            
            try {
                const res = await fetch('/', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({text: mensagem})
                });
                const resposta = await res.text();
                chat.innerHTML += `<div class="msg bot"><b>Agentes:</b> ${resposta}</div>`;
            } catch (e) {
                chat.innerHTML += `<div class="msg bot" style="color:red;">Erro ao conectar.</div>`;
            }
            chat.scrollTop = chat.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        return CHAT_HTML
    
    if request.method == "POST":
        data = request.get_json() or {}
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
