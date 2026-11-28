# ============================================
#   PRUEBA QUE TODO ESTÉ BIEN CONECTADO
#   Corre este archivo después de llenar config.py
# ============================================

import requests

import config
import canvas_api

import calendario_canvas

print("📅 Probando tu calendario de Canvas...")
if not config.CALENDARIO_URL:
    print("Falta CALENDARIO_URL en config.py (Canvas → Calendario → Feed del calendario).")
else:
    try:
        eventos = calendario_canvas.leer(calendario_canvas.descargar(), canvas_api.zona)
        tareas_cal = [e for e in eventos if e["tipo"] == "tarea"]
        print("✅ Calendario leído: " + str(len(tareas_cal)) + " tareas y " + str(len(eventos) - len(tareas_cal)) + " eventos.")
        proximas = sorted([e for e in tareas_cal if e["inicio"] > canvas_api.ahora()], key=lambda e: e["inicio"])[:3]
        for evento in proximas:
            print("   · " + evento["inicio"].strftime("%d/%m %H:%M") + " " + evento["titulo"])
    except Exception as error:
        print("❌ " + str(error))

print("\n🌸 Probando el token de Canvas (solo si la UVG te lo dio)...")
if not config.TOKEN_CANVAS:
    print("Sin token: está bien, la app usa tu calendario y el botón de un clic.")
else:
    try:
        cursos = canvas_api.obtener_cursos()
        print("✅ Canvas respondió. Encontré " + str(len(cursos)) + " cursos activos:")
        for curso in cursos:
            if curso["nota_oficial"] is None:
                nota = "sin nota oficial aún"
            else:
                nota = str(round(curso["nota_oficial"], 1)) + "%"
            print("   · " + curso["nombre"] + " (" + nota + ")")
    except Exception as error:
        print("❌ No pude entrar a Canvas: " + str(error))
        print("   Revisa URL_CANVAS y TOKEN_CANVAS en config.py.")

print("\n💬 Probando Telegram...")
if not config.TOKEN_TELEGRAM or not config.CHAT_ID_TELEGRAM:
    print("Falta TOKEN_TELEGRAM o CHAT_ID_TELEGRAM en config.py.")
else:
    respuesta = requests.post("https://api.telegram.org/bot" + config.TOKEN_TELEGRAM + "/sendMessage",
                              data={"chat_id": config.CHAT_ID_TELEGRAM,
                                    "text": "🌸 ¡Hola, " + config.NOMBRE + "! Tu Canvas Rosa ya puede escribirte."},
                              timeout=20)
    if respuesta.ok:
        print("✅ Revisa tu teléfono: te llegó un mensaje de prueba.")
    else:
        print("❌ Telegram respondió: " + respuesta.text)
