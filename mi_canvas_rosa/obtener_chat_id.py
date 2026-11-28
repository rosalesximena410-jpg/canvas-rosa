# ============================================
#   AVERIGUA TU CHAT ID DE TELEGRAM
#   1. Pon tu TOKEN_TELEGRAM en config.py
#   2. Escríbele "hola" a tu bot en Telegram
#   3. Corre este archivo
# ============================================

import requests

import config

if not config.TOKEN_TELEGRAM:
    print("Primero pega TOKEN_TELEGRAM en config.py")
else:
    url = "https://api.telegram.org/bot" + config.TOKEN_TELEGRAM + "/getUpdates"
    datos = requests.get(url, timeout=20).json()
    chats = {}
    for actualizacion in datos.get("result", []):
        mensaje = actualizacion.get("message") or {}
        chat = mensaje.get("chat") or {}
        if "id" in chat:
            chats[chat["id"]] = chat.get("first_name", "")
    if not chats:
        print("No encontré mensajes. Escríbele 'hola' a tu bot en Telegram y vuelve a correr esto.")
    for identificador, nombre in chats.items():
        print("Chat de " + nombre + " -> CHAT_ID_TELEGRAM = \"" + str(identificador) + "\"")
