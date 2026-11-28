from flask import Flask, request
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from google import genai
from google.genai import types
from concurrent.futures import ThreadPoolExecutor
import os

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

client = genai.Client()  # requer GEMINI_API_KEY ou GOOGLE_API_KEY

MODELO = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
MOSTRAR_ERRO = os.environ.get("MOSTRAR_ERRO", "1") == "1"
MAX_CARACTERES = 2000
MAX_HISTORICO = 10

limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")

BASE = "Responda sempre em português do Brasil, de forma clara e concisa."

AGENTES = {
    "Analista": BASE + " Você é um analista: examine o assunto com lógica, "
                       "fatos e passos claros.",
    "Crítico": BASE + " Você é um crítico: aponte riscos, falhas, exceções e "
                      "alternativas que outros ignorariam.",
}
SINTESE = BASE + (" Você é o moderador de um conselho. Receberá a pergunta e "
                  "as opiniões de dois conselheiros. Entregue uma resposta "
                  "final única, equilibrada e objetiva, sem repetir as "
                  "opiniões por completo.")

CHAT_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Conselho de Agentes</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
body { font-family: sans-serif; margin: 20px; background: #121212; color: #fff; }
.container { max-width: 600px; margin: auto; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; gap: 8px; }
.header h1 { margin: 0; font-size: 24px; }
.tools { display: flex; gap: 8px; }
#chat { height: 400px; border: 1px solid #333; padding: 10px; overflow-y: scroll; margin-bottom: 10px; background: #1e1e1e; border-radius: 5px; }
.msg { margin-bottom: 10px; padding: 8px; border-radius: 5px; white-space: pre-wrap; }
.user { background: #007bff; text-align: right; }
.bot { background: #333; text-align: left; }
.error { color: #ff5555; }
.loading { color: #aaa; font-style: italic; }
.controls { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.opcoes { font-size: 14px; color: #bbb; display: flex; align-items: center; gap: 6px; }
input[type="text"] { flex-grow: 1; padding: 10px; border-radius: 5px; border: 1px solid #444; background: #222; color: #fff; }
button { padding: 10px 20px; border-radius: 5px; border: none; background: #007bff; color: white; cursor: pointer; }
button:disabled { background: #555; cursor: not-allowed; }
.icone { background: none; border: 1px solid #444; padding: 8px 12px; font-size: 18px; }
#voiceToggle.active { border-color: #007bff; background: rgba(0,123,255,0.1); }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>Conselho de Agentes</h1>
    <div class="tools">
      <button class="icone" id="limpar" title="Limpar conversa">🗑️</button>
      <button class="icone active" id="voiceToggle" title="Ativar/Desativar Voz">🔊</button>
    </div>
  </div>
  <div id="chat"></div>
  <form class="controls" id="form">
    <input type="text" id="userInput" maxlength="2000" autocomplete="off"
           placeholder="Digite sua mensagem...">
    <button type="submit" id="enviarBtn">Enviar</button>
  </form>
  <label class="opcoes">
    <input type="checkbox" id="conselho">
    Modo conselho (3 agentes, gasta mais cota)
  </label>
</div>
<script>
const chat = document.getElementById('chat');
const input = document.getElementById('userInput');
const btn = document.getElementById('enviarBtn');
const MAX_HIST = 10;
let vozAtiva = true;
let historico = [];

try { historico = JSON.parse(localStorage.getItem('historico') || '[]'); } catch (e) { historico = []; }
historico.forEach(m => addMsg(m.role === 'user' ? 'user' : 'bot',
                              m.role === 'user' ? 'Você:' : 'Agentes:', m.text));

function salvar() {
  historico = historico.slice(-MAX_HIST * 2);
  localStorage.setItem('historico', JSON.stringify(historico));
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
  return div;
}

function limparMarkdown(t) {
  return t.replace(/\[(.*?)\]\(.*?\)/g, '$1').replace(/[*_#`>~]/g, '');
}

function falar(texto) {
  if (!vozAtiva || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(limparMarkdown(texto));
  u.lang = 'pt-BR';
  const voz = window.speechSynthesis.getVoices().find(v => v.lang.includes('pt') &&
    ['brazil', 'daniel', 'marcos'].some(n => v.name.toLowerCase().includes(n)));
  if (voz) u.voice = voz;
  window.speechSynthesis.speak(u);
}

document.getElementById('voiceToggle').addEventListener('click', e => {
  vozAtiva = !vozAtiva;
  e.currentTarget.classList.toggle('active', vozAtiva);
  e.currentTarget.textContent = vozAtiva ? '🔊' : '🔇';
  if (!vozAtiva && 'speechSynthesis' in window) window.speechSynthesis.cancel();
});

document.getElementById('limpar').addEventListener('click', () => {
  historico = [];
  localStorage.removeItem('historico');
  chat.innerHTML = '';
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
});

document.getElementById('form').addEventListener('submit', async e => {
  e.preventDefault();
  const mensagem = input.value.trim();
  if (!mensagem) return;
  addMsg('user', 'Você:', mensagem);
  input.value = '';
  btn.disabled = true;
  const aguarde = addMsg('bot loading', '', 'Pensando...');
  try {
    const res = await fetch('/', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        text: mensagem,
        history: historico.slice(-MAX_HIST),
        conselho: document.getElementById('conselho').checked
      })
    });
    const resposta = await res.text();
    aguarde.remove();
    if (!res.ok) throw new Error(resposta || 'Erro ao conectar.');
    addMsg('bot', 'Agentes:', resposta);
    historico.push({role: 'user', text: mensagem}, {role: 'model', text: resposta});
    salvar();
    falar(resposta);
  } catch (err) {
    aguarde.remove();
    addMsg('bot error', 'Erro:', err.message);
  } finally {
    btn.disabled = false;
    input.focus();
  }
});
</script>
</body>
</html>
"""


def montar_contents(historico, mensagem):
    contents = []
    for m in historico[-MAX_HISTORICO:]:
        role = "user" if m.get("role") == "user" else "model"
        texto = str(m.get("text", ""))[:MAX_CARACTERES * 2]
        if texto:
            contents.append(types.Content(role=role, parts=[types.Part(text=texto)]))
    contents.append(types.Content(role="user", parts=[types.Part(text=mensagem)]))
    return contents


def chamar(contents, instrucao):
    r = client.models.generate_content(
        model=MODELO,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=instrucao),
    )
    return (r.text or "").strip()


def modo_simples(historico, mensagem):
    return chamar(montar_contents(historico, mensagem), BASE)


def modo_conselho(historico, mensagem):
    contents = montar_contents(historico, mensagem)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futuros = {nome: pool.submit(chamar, contents, inst)
                   for nome, inst in AGENTES.items()}
        opinioes = {nome: f.result() for nome, f in futuros.items()}
    resumo = f"Pergunta do usuário:\n{mensagem}\n\n" + "\n\n".join(
        f"Opinião do {nome}:\n{texto}" for nome, texto in opinioes.items())
    return chamar(resumo, SINTESE)


@app.route("/", methods=["GET", "HEAD"])
def index():
    return CHAT_HTML


@app.route("/", methods=["POST"])
@limiter.limit("8 per minute; 150 per day")
def webhook():
    data = request.get_json(silent=True) or {}
    mensagem = str(data.get("text", "")).strip()
    if not mensagem:
        return "Nenhum texto fornecido.", 400
    if len(mensagem) > MAX_CARACTERES:
        return f"Mensagem muito longa (máximo {MAX_CARACTERES} caracteres).", 400

    historico = data.get("history", [])
    if not isinstance(historico, list):
        historico = []
    historico = [m for m in historico if isinstance(m, dict)]

    try:
        if data.get("conselho"):
            texto = modo_conselho(historico, mensagem)
        else:
            texto = modo_simples(historico, mensagem)
        if texto:
            return texto
        return "Os agentes não geraram resposta.", 500
    except Exception as e:
        app.logger.exception("Falha ao chamar o Gemini (modelo=%s)", MODELO)
        codigo = getattr(e, "code", None)
        if codigo == 429:
            return "Cota do Gemini esgotada. Tente mais tarde.", 429
        if MOSTRAR_ERRO:
            return f"[{MODELO}] {type(e).__name__}: {e}", 500
        return "Erro interno ao consultar o modelo.", 500


@app.errorhandler(429)
def limite(e):
    return "Muitas requisições. Aguarde um pouco e tente de novo.", 429


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
