# ============================================
#   CALENDARIO DE CANVAS (sin token)
#   Lee el "Feed del calendario" de Canvas: un enlace
#   privado que trae tus tareas y eventos con fecha.
#   El enlace funciona como contraseña: nunca se muestra.
# ============================================

import re
import datetime

import requests

import config

MAXIMO_BYTES = 10 * 1024 * 1024


def enlace_valido(enlace):
    enlace = (enlace or "").strip()
    if enlace.startswith("webcal://"):
        enlace = "https://" + enlace[len("webcal://"):]
    if not enlace.startswith("https://") or len(enlace) > 2048:
        return None
    return enlace


def descargar():
    enlace = enlace_valido(config.CALENDARIO_URL)
    if enlace is None:
        raise ValueError("El enlace del calendario no es válido. Debe empezar con https:// o webcal://")
    try:
        respuesta = requests.get(enlace, timeout=20, allow_redirects=True)
    except requests.RequestException:
        # el mensaje original podría incluir el enlace; no se muestra
        raise ConnectionError("No pude descargar tu calendario de Canvas. Revisa tu conexión.")
    if respuesta.status_code in (401, 403, 404):
        raise PermissionError("Canvas no reconoció el enlace del calendario. Cópialo de nuevo desde Canvas.")
    if not respuesta.ok:
        raise ConnectionError("Canvas respondió con un error (" + str(respuesta.status_code) + ") al leer tu calendario.")
    if len(respuesta.content) > MAXIMO_BYTES:
        raise ValueError("Tu calendario es demasiado grande.")
    return respuesta.content.decode("utf-8", errors="replace")


def desdoblar(texto):
    """En los archivos .ics, una línea larga sigue en la siguiente si empieza con espacio."""
    lineas = []
    for linea in texto.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if linea.startswith((" ", "\t")) and lineas:
            lineas[-1] = lineas[-1] + linea[1:]
        else:
            lineas.append(linea)
    return lineas


def quitar_escapes(valor):
    valor = valor.replace("\\n", "\n").replace("\\N", "\n")
    valor = valor.replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f​-‏‪-‮⁦-⁩]", "", valor).strip()


def leer_fecha(nombre_completo, valor, zona):
    """Devuelve (fecha_con_hora_local, es_todo_el_dia)."""
    valor = valor.strip()
    if "VALUE=DATE" in nombre_completo.upper() and len(valor) == 8:
        dia = datetime.datetime.strptime(valor, "%Y%m%d").date()
        # una entrega "de todo el día" se toma como a las 23:59
        return datetime.datetime.combine(dia, datetime.time(23, 59), tzinfo=zona), True
    if valor.endswith("Z"):
        fecha = datetime.datetime.strptime(valor, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
        return fecha.astimezone(zona), False
    fecha = datetime.datetime.strptime(valor[:15], "%Y%m%dT%H%M%S")
    return fecha.replace(tzinfo=zona), False


def separar_curso(titulo):
    """Canvas pone el curso entre corchetes al final: 'Lab 5 [QQ1002 Química 2]'."""
    coincidencia = re.match(r"^(.*\S)\s*\[([^\[\]]+)\]\s*$", titulo)
    if coincidencia:
        return coincidencia.group(1), coincidencia.group(2).strip()
    return titulo, None


def leer(texto, zona):
    texto = texto.strip()
    if not texto.startswith("BEGIN:VCALENDAR"):
        raise ValueError("Lo que descargué no es un calendario. Revisa el enlace.")
    eventos = []
    actual = None
    for linea in desdoblar(texto):
        if linea == "BEGIN:VEVENT":
            actual = {}
            continue
        if linea == "END:VEVENT":
            if actual is not None and "uid" in actual and "inicio" in actual:
                eventos.append(actual)
            actual = None
            continue
        if actual is None or ":" not in linea:
            continue
        nombre_completo, valor = linea.split(":", 1)
        nombre = nombre_completo.split(";", 1)[0].upper()
        if nombre == "UID":
            actual["uid"] = valor.strip()
        elif nombre == "SUMMARY":
            actual["titulo_completo"] = quitar_escapes(valor)[:300]
        elif nombre == "DESCRIPTION":
            actual["descripcion"] = quitar_escapes(valor)[:500]
        elif nombre == "LOCATION":
            actual["lugar"] = quitar_escapes(valor)[:200]
        elif nombre == "URL":
            actual["url"] = valor.strip()
        elif nombre in ("DTSTART", "DTEND"):
            try:
                fecha, todo_el_dia = leer_fecha(nombre_completo, valor, zona)
            except ValueError:
                continue
            if nombre == "DTSTART":
                actual["inicio"] = fecha
                actual["todo_el_dia"] = todo_el_dia
            else:
                actual["fin"] = fecha

    resultado = []
    for evento in eventos:
        titulo, curso = separar_curso(evento.get("titulo_completo", "Sin título"))
        uid = evento["uid"]
        id_tarea = None
        coincidencia = re.match(r"^event-assignment-(?:override-)?(\d+)", uid)
        if coincidencia:
            id_tarea = int(coincidencia.group(1))
            tipo = "tarea"
        elif uid.startswith("event-calendar-event-"):
            tipo = "evento"
        else:
            tipo = "otro"
        url = evento.get("url") or ""
        if not url.startswith("https://"):
            url = ""
        resultado.append({
            "uid": uid,
            "tipo": tipo,
            "id_tarea": id_tarea,
            "titulo": titulo,
            "curso_etiqueta": curso,
            "inicio": evento["inicio"],
            "fin": evento.get("fin"),
            "todo_el_dia": evento.get("todo_el_dia", False),
            "lugar": evento.get("lugar", ""),
            "url": url,
        })
    return resultado


def codigo_materia(texto):
    """Saca el código de materia (por ejemplo QQ1002) de un nombre o código de curso."""
    coincidencia = re.search(r"([A-Z]{2,3})\s?-?(\d{4})", (texto or "").upper())
    if coincidencia:
        return coincidencia.group(1) + coincidencia.group(2)
    return None


def buscar_curso(etiqueta, cursos):
    """Une la etiqueta del calendario con un curso conocido."""
    if not etiqueta:
        return None
    etiqueta_baja = etiqueta.lower()
    for curso in cursos:
        if etiqueta_baja in (curso["nombre"].lower(), str(curso.get("codigo", "")).lower()):
            return curso
    materia = codigo_materia(etiqueta)
    if materia:
        for curso in cursos:
            if materia in (codigo_materia(curso["nombre"]), codigo_materia(curso.get("codigo", ""))):
                return curso
    for curso in cursos:
        nombre = curso["nombre"].lower()
        if nombre and (nombre in etiqueta_baja or etiqueta_baja in nombre):
            return curso
    return None
