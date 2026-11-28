# ============================================
#   TUS CITAS Y EVENTOS PERSONALES
#   Entiende frases como "viernes 5 dentista 3pm" o
#   "mañana tengo cita con el doctor a las 10".
# ============================================

import re
import uuid
import datetime
import unicodedata

DIAS_SEMANA = {"lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3, "viernes": 4, "sabado": 5, "domingo": 6}
MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}
PALABRAS_VACIAS = {"tengo", "hay", "voy", "a", "al", "el", "la", "los", "las", "de", "del", "en", "este", "esta",
                   "proximo", "proxima", "que", "ir", "y", "para", "por", "me", "toca"}


def sin_acentos(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def siguiente_dia_del_mes(dia, hoy):
    """La próxima fecha con ese número de día (este mes o el siguiente)."""
    año = hoy.year
    mes = hoy.month
    for _ in range(13):
        try:
            fecha = datetime.date(año, mes, dia)
            if fecha >= hoy:
                return fecha
        except ValueError:
            pass
        mes = mes + 1
        if mes == 13:
            mes = 1
            año = año + 1
    return None


def fecha_con_año(dia, mes, hoy):
    try:
        fecha = datetime.date(hoy.year, mes, dia)
    except ValueError:
        return None
    if fecha < hoy - datetime.timedelta(days=1):
        try:
            fecha = datetime.date(hoy.year + 1, mes, dia)
        except ValueError:
            return None
    return fecha


def interpretar(texto, hoy):
    """Devuelve {'titulo', 'fecha', 'hora'} o None si no encuentra la fecha."""
    original = " " + texto.strip() + " "
    base = sin_acentos(original.lower())
    usados = []
    fecha = None
    pista_tarde = None

    def marcar(coincidencia):
        usados.append((coincidencia.start(), coincidencia.end()))

    # "en la mañana", "de la tarde" son pistas de hora, no de fecha
    for patron, es_tarde in ((r"\b(por|en|de) la manana\b", False), (r"\b(por|en|de) la (tarde|noche)\b", True)):
        coincidencia = re.search(patron, base)
        if coincidencia:
            pista_tarde = es_tarde
            marcar(coincidencia)

    def libre(coincidencia):
        return all(coincidencia.end() <= a or coincidencia.start() >= b for a, b in usados)

    patrones_fecha = [
        (r"\bpasado manana\b", lambda m: hoy + datetime.timedelta(days=2)),
        (r"\bmanana\b", lambda m: hoy + datetime.timedelta(days=1)),
        (r"\bhoy\b", lambda m: hoy),
        (r"\b(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?\b",
         lambda m: fecha_con_año(int(m.group(1)), int(m.group(2)), hoy) if not m.group(3) else
         _fecha_segura(int(m.group(3)) + (2000 if len(m.group(3)) == 2 else 0), int(m.group(2)), int(m.group(1)))),
        (r"\b(\d{1,2}) de (" + "|".join(MESES) + r")\b", lambda m: fecha_con_año(int(m.group(1)), MESES[m.group(2)], hoy)),
        (r"\b(" + "|".join(DIAS_SEMANA) + r")\s+(\d{1,2})\b(?!\s*(?::|am|pm|a\.m|p\.m|hrs|h\b))",
         lambda m: siguiente_dia_del_mes(int(m.group(2)), hoy)),
        (r"\b(" + "|".join(DIAS_SEMANA) + r")\b", lambda m: _proximo_dia_semana(DIAS_SEMANA[m.group(1)], hoy)),
        (r"\bel (\d{1,2})\b(?!\s*(?::|am|pm|a\.m|p\.m|hrs|h\b|de la))", lambda m: siguiente_dia_del_mes(int(m.group(1)), hoy)),
    ]
    for patron, calcular in patrones_fecha:
        for coincidencia in re.finditer(patron, base):
            if not libre(coincidencia):
                continue
            posible = calcular(coincidencia)
            if posible:
                fecha = posible
                marcar(coincidencia)
                break
        if fecha:
            break
    if fecha is None:
        return None

    hora = None
    patrones_hora = [
        r"\b(?:a las |a la |las )?(\d{1,2}):(\d{2})\s*(am|pm|a\.m\.|p\.m\.)?",
        r"\b(?:a las |a la |las )?(\d{1,2})()\s*(am|pm|a\.m\.|p\.m\.)",
        r"\b(?:a las |a la )(\d{1,2})()()\b",
        r"\b(\d{1,2})()\s*(hrs|h)\b",
    ]
    for patron in patrones_hora:
        for coincidencia in re.finditer(patron, base):
            if not libre(coincidencia):
                continue
            horas = int(coincidencia.group(1))
            minutos = int(coincidencia.group(2)) if coincidencia.group(2) else 0
            sufijo = (coincidencia.group(3) or "").replace(".", "")
            if horas > 23 or minutos > 59:
                continue
            if sufijo == "pm" and horas < 12:
                horas = horas + 12
            elif sufijo == "am" and horas == 12:
                horas = 0
            elif not sufijo and horas <= 12:
                if pista_tarde is True and horas < 12:
                    horas = horas + 12
                elif pista_tarde is None and 1 <= horas <= 7:
                    # "a las 3" casi siempre es de la tarde
                    horas = horas + 12
            hora = str(horas).zfill(2) + ":" + str(minutos).zfill(2)
            marcar(coincidencia)
            break
        if hora:
            break

    # lo que sobra es el título
    caracteres = list(original)
    for inicio, fin in usados:
        for i in range(inicio, fin):
            caracteres[i] = " "
    palabras = "".join(caracteres).split()
    while palabras and sin_acentos(palabras[0].lower()) in PALABRAS_VACIAS:
        palabras.pop(0)
    while palabras and sin_acentos(palabras[-1].lower()) in PALABRAS_VACIAS:
        palabras.pop()
    titulo = " ".join(palabras).strip(" ,.-") or "Cita"
    titulo = titulo[0].upper() + titulo[1:]
    return {"titulo": titulo[:80], "fecha": fecha, "hora": hora}


def _proximo_dia_semana(numero, hoy):
    dias = (numero - hoy.weekday()) % 7
    if dias == 0:
        dias = 7
    return hoy + datetime.timedelta(days=dias)


def _fecha_segura(año, mes, dia):
    try:
        return datetime.date(año, mes, dia)
    except ValueError:
        return None


def nueva(titulo, fecha, hora=None, duracion_horas=1.0, notas="", aviso_horas=2):
    return {
        "id": uuid.uuid4().hex[:10],
        "titulo": titulo.strip()[:80] or "Cita",
        "fecha": fecha.isoformat(),
        "hora": hora or "",
        "duracion": float(duracion_horas),
        "notas": notas.strip()[:300],
        "aviso_horas": int(aviso_horas),
    }


def momento_de(cita, zona):
    fecha = datetime.date.fromisoformat(cita["fecha"])
    if cita.get("hora"):
        horas, minutos = cita["hora"].split(":")
        return datetime.datetime.combine(fecha, datetime.time(int(horas), int(minutos)), tzinfo=zona)
    return datetime.datetime.combine(fecha, datetime.time(8, 0), tzinfo=zona)


def horas_ocupadas(citas, dia):
    """Horas del día que ocupan tus citas (para no planear estudio encima)."""
    total = 0
    for cita in citas:
        if cita["fecha"] == dia.isoformat():
            total = total + float(cita.get("duracion") or 1)
    return total


def citas_demo(hoy):
    return [
        dict(nueva("Dentista", hoy + datetime.timedelta(days=2), "15:00"), demo=True),
        dict(nueva("Cumpleaños de una amiga", hoy + datetime.timedelta(days=5), "", 3), demo=True),
        dict(nueva("Reunión de grupo del proyecto", hoy + datetime.timedelta(days=1), "17:30", 1.5), demo=True),
    ]
