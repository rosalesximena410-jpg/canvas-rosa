# ============================================
#   NOTIFICADOR DE MI CANVAS ROSA
#   Revisa Canvas cada cierto tiempo y te manda
#   mensajes a Telegram en tu teléfono.
#   Déjalo corriendo en Thonny (botón verde ▶).
# ============================================

import sys
import datetime
import time
import random
import html

import requests

import config
import canvas_api
import almacen
import perfil as modulo_perfil
import planificador
import citas as modulo_citas

MENSAJES_ANIMO = [
    "Una nota no define lo que sabes ni lo que vas a lograr. 💗",
    "Respira. Esto es información para mejorar, no un veredicto sobre ti. 🌷",
    "Las ingenieras también tienen días difíciles; lo importante es lo que haces después. 🌸",
    "Te dolió porque te importa, y eso ya dice mucho de ti. 💕",
    "Un mal resultado es un punto en la gráfica, no la tendencia. 📈",
]
MENSAJES_FELICITACION = [
    "¡Eso, Ximena! Tu esfuerzo se nota. 🎉",
    "¡Qué notón! Celébralo aunque sea con un cafecito. ☕💗",
    "Así se hace. Sigue con ese ritmo. ✨",
]


def escapar(texto):
    return html.escape(str(texto))


def enviar(texto):
    if config.MODO_DEMO or not config.TOKEN_TELEGRAM or not config.CHAT_ID_TELEGRAM:
        print("\n--- (vista previa, no enviado) ---\n" + texto)
        return
    url = "https://api.telegram.org/bot" + config.TOKEN_TELEGRAM + "/sendMessage"
    respuesta = requests.post(url, data={
        "chat_id": config.CHAT_ID_TELEGRAM,
        "text": texto,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }, timeout=20)
    if not respuesta.ok:
        print("Telegram no aceptó el mensaje: " + respuesta.text)


def cargar_estado():
    estado = {"inicializado": False, "anuncios": [], "tareas": {}, "recordatorios": [],
              "atrasos_avisados": [], "ultimo_resumen": "", "citas_avisadas": []}
    guardado = almacen.leer("estado_notificador.json", {})
    if isinstance(guardado, dict):
        estado.update(guardado)
    return estado


def guardar_estado(estado):
    almacen.guardar("estado_notificador.json", estado)


def texto_fecha(fecha):
    if fecha is None:
        return "sin fecha"
    dias = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
    return dias[fecha.weekday()] + " " + fecha.strftime("%d/%m %H:%M")


def enlace(texto, url):
    return "<a href='" + escapar(url) + "'>" + escapar(texto) + "</a>"


def linea_puntos(resumen):
    if resumen["falta"] == 0:
        return "Llevas " + str(round(resumen["ganados"], 1)) + " pts netos: ¡ya ganaste el curso! 🎉"
    texto = ("Llevas " + str(round(resumen["ganados"], 1)) + " pts netos · te faltan "
             + str(round(resumen["falta"], 1)) + " para ganar · quedan " + str(round(resumen["en_juego"], 1)) + " en juego")
    if resumen["necesitas_pct"] is not None:
        texto = texto + " (necesitas ~" + str(round(resumen["necesitas_pct"])) + "% de lo que falta)"
    else:
        texto = texto + ". Con lo que queda ya no se alcanza: habla con tu catedrático/a sobre opciones."
    return texto


def mensaje_nota(tarea, curso, grupos, tareas):
    porcentaje = tarea["puntaje"] / tarea["puntos"] * 100 if tarea["puntos"] else 0
    valor = canvas_api.valor_neto(tarea, tareas, curso)
    resumen = canvas_api.puntos_netos(curso, grupos, tareas)
    texto = ("📝 <b>Nueva calificación</b>\n" + escapar(tarea["curso"]) + "\n"
             + enlace(tarea["nombre"], tarea["url"]) + "\n"
             + "Obtuviste " + str(round(tarea["puntaje"], 1)) + " / " + str(round(tarea["puntos"], 1))
             + " (" + str(round(porcentaje, 1)) + "%) → sumas " + str(round(porcentaje / 100 * valor, 2))
             + " de " + str(round(valor, 2)) + " pts netos posibles."
             + "\n🎯 " + escapar(linea_puntos(resumen)))
    if porcentaje < config.NOTA_BAJA:
        texto = (texto + "\n\n" + random.choice(MENSAJES_ANIMO)
                 + "\nTodavía quedan " + str(round(resumen["en_juego"], 1)) + " puntos en juego en este curso."
                 + "\nIdea: lee la retroalimentación en Canvas y anota qué temas repasar; "
                 + "la app ya ajustó tu plan de estudio.")
    elif porcentaje >= config.NOTA_ALTA:
        texto = texto + "\n\n" + random.choice(MENSAJES_FELICITACION)
    return texto


def resumen_diario(cursos, grupos, tareas, perfil, captura_fecha=None):
    texto = "🌸 <b>Tu resumen del día, " + escapar(config.NOMBRE) + "</b>\n"
    hoy_texto = canvas_api.ahora().date().isoformat()
    citas_hoy = sorted([c for c in perfil.get("citas", []) if c["fecha"] == hoy_texto], key=lambda c: c.get("hora") or "99")
    if citas_hoy:
        texto = texto + "\n💜 <b>Tus citas de hoy</b>"
        for cita in citas_hoy:
            texto = texto + "\n• " + escapar(cita.get("hora") or "Todo el día") + " · " + escapar(cita["titulo"])
        texto = texto + "\n"

    plan = planificador.generar_plan(cursos, tareas, perfil, dias=7)
    hoy = planificador.plan_de_hoy(plan)
    texto = texto + "\n📌 <b>Tu plan de hoy</b> (" + str(round(hoy["usado"], 1)) + " h)"
    if not hoy["bloques"]:
        texto = texto + "\nNada planeado. Descansa o adelanta algo 💗"
    for bloque in hoy["bloques"]:
        icono = "📖" if bloque["tipo"] in ("parcial", "quiz") else "✏️"
        texto = (texto + "\n" + icono + " " + str(round(bloque["horas"], 1)) + " h · " + escapar(bloque["accion"])
                 + " <b>" + escapar(bloque["nombre"]) + "</b> (" + escapar(bloque["curso"]) + ")")

    proximas = [t for t in canvas_api.prioridades(cursos, tareas, dias=7, hechas=perfil["hechas"]) if t["horas_restantes"] >= 0]
    texto = texto + "\n\n🗓️ <b>Entregas de la semana</b>"
    if not proximas:
        texto = texto + "\nNada pendiente en los próximos 7 días. 🎀"
    for tarea in proximas[:8]:
        if tarea["horas_restantes"] < 24:
            icono = "🔴"
        elif tarea["horas_restantes"] < 72:
            icono = "🟠"
        else:
            icono = "🟢"
        valor = (" · vale " + str(round(tarea["valor_neto"], 1)) + " pts netos") if tarea["valor_neto"] else ""
        texto = (texto + "\n" + icono + " <b>" + escapar(tarea["nombre"]) + "</b> · " + escapar(tarea["curso"])
                 + "\n      " + texto_fecha(tarea["fecha_entrega"]) + valor)

    if any(not c.get("sin_notas") for c in cursos):
        texto = texto + "\n\n🎯 <b>Tus puntos</b>"
    for curso in cursos:
        if curso.get("sin_notas"):
            continue
        resumen = canvas_api.puntos_netos(curso, grupos, tareas)
        if resumen["falta"] == 0:
            detalle = "✅ ganado (" + str(round(resumen["ganados"], 1)) + ")"
        else:
            detalle = (str(round(resumen["ganados"], 1)) + " pts · faltan " + str(round(resumen["falta"], 1))
                       + " · " + resumen["situacion"])
        texto = texto + "\n• " + escapar(curso["nombre"]) + ": " + escapar(detalle)

    if plan["alertas"]:
        texto = texto + "\n\n⚠️ " + escapar(plan["alertas"][0])
    if captura_fecha is None and not config.TOKEN_CANVAS:
        texto = texto + "\n\n🎯 Aún no tengo tus notas: toca el botón 🌸 Actualizar Canvas Rosa estando en Canvas."
    elif captura_fecha is not None and not config.TOKEN_CANVAS:
        dias = (canvas_api.ahora() - captura_fecha).days
        if dias >= 5:
            texto = texto + ("\n\n🎯 Tus notas son de hace " + str(dias)
                             + " días. Toca el botón 🌸 en Canvas para ver si hay notas nuevas.")
    return texto


def revisar():
    perfil = modulo_perfil.cargar()
    datos = canvas_api.aplicar_ajustes(canvas_api.cargar_todo(), perfil["cursos"])
    cursos = datos["cursos"]
    grupos = datos["grupos"]
    tareas = datos["tareas"]
    anuncios = datos["anuncios"]
    por_id = {c["id"]: c for c in cursos}
    estado = cargar_estado()
    primera_vez = not estado["inicializado"]
    momento = canvas_api.ahora()
    mensajes = []

    # 1. Anuncios nuevos
    for anuncio in anuncios:
        if anuncio["id"] in estado["anuncios"]:
            continue
        estado["anuncios"].append(anuncio["id"])
        if not primera_vez:
            mensajes.append("📣 <b>Nuevo anuncio</b> · " + escapar(anuncio["curso"]) + "\n<b>"
                            + escapar(anuncio["titulo"]) + "</b>\n" + escapar(anuncio["mensaje"][:350])
                            + "\n" + enlace("Ver en Canvas", anuncio["url"]))

    # 2. Tareas nuevas, cambios de fecha y notas nuevas
    notas_nuevas = []
    tareas_nuevas = []
    for tarea in tareas:
        clave = str(tarea["id"])
        fecha_texto = tarea["fecha_entrega"].isoformat() if tarea["fecha_entrega"] else ""
        anterior = estado["tareas"].get(clave)
        if anterior is None:
            # solo avisa de tareas que aún vienen (las viejas aparecen al tocar el botón)
            viene = tarea["estado"] == "pendiente" and (tarea["fecha_entrega"] is None or tarea["fecha_entrega"] > momento)
            if not primera_vez and viene:
                tareas_nuevas.append(tarea)
        else:
            if anterior["fecha"] != fecha_texto and tarea["estado"] in ("pendiente", "atrasada"):
                mensajes.append("🔁 <b>Cambió la fecha de entrega</b> · " + escapar(tarea["curso"]) + "\n"
                                + enlace(tarea["nombre"], tarea["url"]) + "\nAhora: " + texto_fecha(tarea["fecha_entrega"]))
            if tarea["estado"] == "calificada" and anterior["puntaje"] != tarea["puntaje"]:
                notas_nuevas.append(tarea)
        estado["tareas"][clave] = {"fecha": fecha_texto, "puntaje": tarea["puntaje"] if tarea["estado"] == "calificada" else None}

    if len(tareas_nuevas) <= 3:
        for tarea in tareas_nuevas:
            mensajes.append("🆕 <b>Nueva tarea</b> · " + escapar(tarea["curso"]) + "\n"
                            + enlace(tarea["nombre"], tarea["url"]) + "\nEntrega: " + texto_fecha(tarea["fecha_entrega"]))
    else:
        texto = "🆕 <b>" + str(len(tareas_nuevas)) + " tareas nuevas</b>"
        for tarea in sorted(tareas_nuevas, key=lambda t: t["fecha_entrega"] or momento)[:15]:
            texto = (texto + "\n• " + texto_fecha(tarea["fecha_entrega"]) + " · " + escapar(tarea["curso"])
                     + " · " + escapar(tarea["nombre"]))
        mensajes.append(texto)

    if len(notas_nuevas) <= 3:
        for tarea in notas_nuevas:
            mensajes.append(mensaje_nota(tarea, por_id[tarea["curso_id"]], grupos, tareas))
    else:
        texto = "📝 <b>" + str(len(notas_nuevas)) + " calificaciones nuevas</b>"
        for tarea in notas_nuevas[:15]:
            texto = (texto + "\n• " + escapar(tarea["curso"]) + " · " + escapar(tarea["nombre"]) + ": "
                     + str(round(tarea["puntaje"], 1)) + " / " + str(round(tarea["puntos"], 1)))
        texto = texto + "\nMira tus puntos netos actualizados en tu app 🎯"
        mensajes.append(texto)

    # 3. Recordatorios antes de cada entrega
    for tarea in tareas:
        if tarea["estado"] != "pendiente" or tarea["fecha_entrega"] is None or tarea["id"] in perfil["hechas"]:
            continue
        horas = (tarea["fecha_entrega"] - momento).total_seconds() / 3600
        for limite in sorted(config.HORAS_RECORDATORIO):
            clave = str(tarea["id"]) + "-" + str(limite)
            if 0 < horas <= limite and clave not in estado["recordatorios"]:
                # marca también los avisos más largos para no repetir
                for otro in config.HORAS_RECORDATORIO:
                    if otro >= limite:
                        estado["recordatorios"].append(str(tarea["id"]) + "-" + str(otro))
                mensajes.append("⏰ <b>Faltan " + str(round(horas)) + " horas</b> · " + escapar(tarea["curso"]) + "\n"
                                + enlace(tarea["nombre"], tarea["url"]) + "\nEntrega: " + texto_fecha(tarea["fecha_entrega"]))
                break

    # 4. Tareas que se acaban de atrasar o que Canvas marca como faltantes
    atrasos = []
    for tarea in tareas:
        if tarea["id"] in perfil["hechas"] or tarea["id"] in estado["atrasos_avisados"]:
            continue
        if tarea["estado"] in ("atrasada", "faltante", "por_confirmar"):
            estado["atrasos_avisados"].append(tarea["id"])
            if not primera_vez:
                atrasos.append(tarea)
    if len(atrasos) <= 3:
        for tarea in atrasos:
            if tarea["estado"] == "por_confirmar":
                mensajes.append("🤔 <b>¿Entregaste esta tarea?</b> · " + escapar(tarea["curso"]) + "\n"
                                + enlace(tarea["nombre"], tarea["url"]) + "\nVencía: " + texto_fecha(tarea["fecha_entrega"])
                                + "\nMárcala en la pestaña ⚠️ Faltantes de tu app (o toca el botón en Canvas).")
            else:
                mensajes.append("⚠️ <b>Se pasó la fecha</b> · " + escapar(tarea["curso"]) + "\n"
                                + enlace(tarea["nombre"], tarea["url"])
                                + "\nRevisa si aún se acepta entrega tardía.")
    else:
        texto = "⚠️ <b>Encontré " + str(len(atrasos)) + " tareas sin entregar o por confirmar</b>"
        for tarea in atrasos[:15]:
            texto = texto + "\n• " + escapar(tarea["curso"]) + " · " + escapar(tarea["nombre"])
        texto = texto + "\nRevísalas en la pestaña ⚠️ Faltantes de tu app."
        mensajes.append(texto)

    # 4b. Tus citas
    for cita in perfil.get("citas", []):
        if cita.get("demo"):
            continue
        cuando = modulo_citas.momento_de(cita, canvas_api.zona)
        manana = (momento + datetime.timedelta(days=1)).date().isoformat()
        clave_vispera = cita["id"] + "-vispera"
        if cita["fecha"] == manana and momento.hour >= 19 and clave_vispera not in estado["citas_avisadas"]:
            estado["citas_avisadas"].append(clave_vispera)
            mensajes.append("💜 <b>Mañana</b>: " + escapar(cita["titulo"])
                            + (" a las " + escapar(cita["hora"]) if cita.get("hora") else " (todo el día)"))
        if cita.get("hora"):
            horas = (cuando - momento).total_seconds() / 3600
            clave_antes = cita["id"] + "-antes"
            if 0 < horas <= float(cita.get("aviso_horas") or 2) and clave_antes not in estado["citas_avisadas"]:
                estado["citas_avisadas"].append(clave_antes)
                mensajes.append("💜 <b>En " + (str(round(horas * 60)) + " minutos" if horas < 1 else str(round(horas, 1)).replace(".0", "") + " h")
                                + "</b>: " + escapar(cita["titulo"]) + " a las " + escapar(cita["hora"]))

    # 5. Resumen diario
    hoy = momento.date().isoformat()
    if momento.hour >= config.HORA_RESUMEN_DIARIO and estado["ultimo_resumen"] != hoy:
        estado["ultimo_resumen"] = hoy
        mensajes.append(resumen_diario(cursos, grupos, tareas, perfil, datos.get("captura_fecha")))

    if primera_vez:
        mensajes.insert(0, "💗 <b>¡Hola, " + escapar(config.NOMBRE) + "!</b> Ya estoy vigilando tu Canvas: "
                        + str(len(cursos)) + " cursos y " + str(len(tareas)) + " tareas. Te aviso de lo nuevo.")
        estado["inicializado"] = True

    for mensaje in mensajes:
        enviar(mensaje)
        time.sleep(1)
    guardar_estado(estado)
    print(momento.strftime("%d/%m %H:%M") + " · revisión lista · " + str(len(mensajes)) + " mensajes")


# ---------- Ejecución ----------

if "--una-vez" in sys.argv:
    # En la nube, GitHub lo ejecuta solo cada 30 minutos
    revisar()
else:
    print("🌸 Notificador encendido. Revisaré Canvas cada " + str(config.MINUTOS_ENTRE_REVISIONES) + " minutos.")
    print("Para detenerlo, presiona el botón rojo de Thonny (Stop).")
    while True:
        try:
            revisar()
        except Exception as error:
            print("Hubo un problema en esta revisión: " + str(error))
        time.sleep(config.MINUTOS_ENTRE_REVISIONES * 60)
