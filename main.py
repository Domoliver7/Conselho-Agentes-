from flask import Flask, request
from google import genai
import os

app = Flask(__name__)
client = genai.Client()  # requer GEMINI_API_KEY ou GOOGLE_API_KEY no ambiente

CHAT_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Conselho de Agentes</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
body { font-family: sans-serif; margin: 20px; background: #121212; color: #fff; }
.container { max-width: 600px; margin: auto; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.header h1 { margin: 0; font-size: 24px; }
#chat { height: 400px; border: 1px solid #333; padding: 10px; overflow-y: scroll; margin-bottom: 10px; background: #1e1e1e; border-radius: 5px; }
.msg { margin-bottom: 10px; padding: 8px; border-radius: 5px; white-space: pre-wrap; }
.user { background: #007bff; text-align: right; }
.bot { background: #333; text-align: left; }
.error { color: red; }
.controls { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
input[type="text"] { flex-grow: 1; padding: 10px; border-radius: 5px; border: 1px solid #444; background: #222; color: #fff; }
button { padding: 10px 20px; border-radius: 5px; border: none; background: #007bff; color: white; cursor: pointer; }
#voiceToggle { background: none; border: 1px solid #444; padding: 8px 12px; border-radius: 5px; cursor: pointer; font-size: 20px; }
#voiceToggle.active { border-color: #007bff; background: rgba(0,123,255,0.1); }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Conselho de Agentes</h1>
    <button id="voiceToggle" class="active" onclick="toggleVoice()" title="Ativar/Desativar Voz">🔊</button>
  </div>
  <div id="chat"></div>
  <div class="controls">
    <input type="text" id="userInput" placeholder="Digite sua mensagem...">
    <button onclick="enviar()">Enviar</button>
  </div>
</div>
<script>
let vozAtiva = true;
const chat = document.getElementById('chat');

function toggleVoice() {
  const btn = document.getElementById('voiceToggle');
  vozAtiva = !vozAtiva;
  btn.classList.toggle('active', vozAtiva);
  btn.textContent = vozAtiva ? '🔊' : '🔇';
  if (!vozAtiva && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
}

function limparMarkdown(t) {
  return t.replace(/[*_#`>~]/g, '').replace(/\[(.*?)\]\(.*?\)/g, '$1');
}

function falar(texto) {
  if (!vozAtiva || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(limparMarkdown(texto));
  utterance.lang = 'pt-BR';
  const voices = window.speechSynthesis.getVoices();
  const voz = voices.find(v => v.lang.includes('pt') &&
    (v.name.toLowerCase().includes('brazil') ||
     v.name.toLowerCase().includes('daniel') ||
     v.name.toLowerCase().includes('marcos')));
  if (voz) utterance.voice = voz;
  window.speechSynthesis.speak(utterance);
}

function addMsg(cls, label, text) {
  const div = document.createElement('div');
  div.className = 'msg ' + cls;
  const b = document.createElement('b');
  b.textContent = label + ' ';
  div.appendChild(b);
  div.appendChild(document.createTextNode(text));
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

async function enviar() {
  const input = document.getElementById('userInput');
  const mensagem = input.value;
  if (!mensagem.trim()) return;
  addMsg('user', 'Você:', mensagem);
  input.value = '';
  try {
    const res = await fetch('/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: mensagem})
    });
    const resposta = await res.text();
    if (!res.ok) throw new Error(resposta || 'Erro ao conectar.');
    addMsg('bot', 'Agentes:', resposta);
    falar(resposta);
  } catch (e) {
    addMsg('bot error', 'Erro:', e.message);
  }
}

document.getElementById('userInput').addEventListener('keydown', e => {
  if (e.key === 'Enter') enviar();
});
</script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST", "HEAD"])
def webhook():
    if request.method in ("GET", "HEAD"):
        return CHAT_HTML

    data = request.get_json(silent=True) or {}
    mensagem = data.get("text", "").strip()
    if not mensagem:
        return "Nenhum texto fornecido.", 400

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=mensagem,
        )
        if response and response.text:
            return response.text
        return "Os agentes não geraram resposta.", 500
    except Exception as e:
        app.logger.error(e)
        return "Erro interno ao consultar o modelo.", 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
