import os
import requests
from flask import Flask, request

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN")
API = f"https://api.telegram.org/bot{TOKEN}"

def resolver_link(url):
    try:
        if not url.startswith(("http://", "https://")):
            return "Link inválido."

        resposta = requests.get(
            url,
            allow_redirects=True,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"},
            stream=True
        )

        destino = resposta.url
        resposta.close()
        return destino

    except requests.RequestException:
        return "Não foi possível resolver esse link."

@app.route("/", methods=["GET"])
def inicio():
    return "Bot online!"

@app.route("/webhook", methods=["POST"])
def webhook():
    dados = request.json or {}
    mensagem = dados.get("message", {})
    texto = mensagem.get("text", "")
    chat_id = mensagem.get("chat", {}).get("id")

    if texto and chat_id:
        resultado = resolver_link(texto)

        requests.post(
            f"{API}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": resultado
            },
            timeout=15
        )

    return "OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
