# ============================================
#   CONFIGURACIÓN DE MI CANVAS ROSA
#   Este archivo guarda tus llaves privadas.
#   No lo compartas.
#
#   EN TU COMPU: llena los datos de abajo.
#   EN LA NUBE (iPhone): deja todo vacío aquí y pon los
#   datos en los "Secrets" (ver GUIA_IPHONE.md).
# ============================================

import os

# Dirección de tu Canvas (la que ves en el navegador al entrar a Canvas)
URL_CANVAS = "https://uvg.instructure.com"

# Enlace privado de tu calendario: Canvas -> Calendario -> "Feed del calendario".
# Trae tus tareas y fechas solas, sin token. Funciona como contraseña: no lo compartas.
CALENDARIO_URL = ""

# Token de Canvas (solo si la UVG te lo da). Con él, todo es automático.
TOKEN_CANVAS = ""

# Bot de Telegram para las notificaciones
TOKEN_TELEGRAM = ""
CHAT_ID_TELEGRAM = ""

# Solo para la versión en la nube (déjalos vacíos en tu compu)
TOKEN_GITHUB = ""   # para guardar tu perfil en un Gist privado
GIST_ID = ""
CLAVE_APP = ""      # contraseña para entrar a tu app

# Tu nombre para los saludos
NOMBRE = "Ximena"

# Zona horaria
ZONA_HORARIA = "America/Guatemala"

# Cada cuántos minutos revisa Canvas el notificador (en tu compu)
MINUTOS_ENTRE_REVISIONES = 30

# Hora (formato 24 h) del resumen diario de prioridades
HORA_RESUMEN_DIARIO = 7

# Horas antes de cada entrega en que te avisa
HORAS_RECORDATORIO = [48, 24]

# Nota (en %) por debajo de la cual llega un mensaje de ánimo
NOTA_BAJA = 61

# Nota (en %) desde la cual llega una felicitación
NOTA_ALTA = 85

# Puntos netos (sobre 100) para ganar un curso.
# Se puede cambiar por curso desde la pestaña "Sobre mí" de la app.
NOTA_PARA_GANAR = 61

# Horas que sueles estudiar para un parcial de dificultad media.
# La app ajusta esto con tu diario de estudio.
HORAS_ESTUDIO_PARCIAL = 5


# ---------- No tocar: en la nube los datos llegan como "secrets" ----------
try:
    import streamlit
    streamlit.secrets.load_if_toml_exists()  # copia los Secrets de Streamlit a variables de entorno
except Exception:
    pass

for nombre_dato in ("URL_CANVAS", "CALENDARIO_URL", "TOKEN_CANVAS", "TOKEN_TELEGRAM", "CHAT_ID_TELEGRAM",
                    "TOKEN_GITHUB", "GIST_ID", "CLAVE_APP"):
    if os.environ.get(nombre_dato, "").strip():
        globals()[nombre_dato] = os.environ[nombre_dato].strip()

# Sin token ni calendario (y sin haber tocado el botón), la app muestra datos de ejemplo
MODO_DEMO = TOKEN_CANVAS == "" and CALENDARIO_URL == ""
