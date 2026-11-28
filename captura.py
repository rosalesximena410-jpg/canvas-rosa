# ============================================
#   BOTÓN DE UN CLIC
#   Recibe y guarda lo que manda el marcador
#   "🌸 Actualizar Canvas Rosa" desde Canvas.
# ============================================

import os
import json
import gzip
import base64
import urllib.parse

import almacen
import canvas_api

MAXIMO_TEXTO = 3_000_000


def decodificar(texto):
    """El botón manda los datos comprimidos (gzip) y en base64 para que quepan en un enlace."""
    texto = (texto or "").strip()
    if texto.startswith("CANVASROSA:"):
        texto = texto[len("CANVASROSA:"):]
    texto = urllib.parse.unquote(texto)
    texto = texto.replace("-", "+").replace("_", "/")
    texto = texto + "=" * (-len(texto) % 4)
    if len(texto) > MAXIMO_TEXTO:
        raise ValueError("Los datos son demasiado grandes.")
    try:
        crudo = gzip.decompress(base64.b64decode(texto))
        datos = json.loads(crudo.decode("utf-8"))
    except Exception:
        raise ValueError("No pude leer los datos del botón. Vuelve a tocarlo en Canvas.")
    if not isinstance(datos, dict) or datos.get("v") != 1 or not isinstance(datos.get("cursos"), list):
        raise ValueError("Los datos del botón no tienen el formato esperado.")
    return datos


def guardar(datos):
    datos["fecha"] = datos.get("fecha") or canvas_api.ahora().isoformat()
    almacen.guardar("canvas_captura.json", datos)
    cursos = len(datos.get("cursos") or [])
    tareas = sum(len(g.get("assignments") or []) for grupos in (datos.get("grupos") or {}).values() for g in grupos)
    return cursos, tareas


def codigo_del_boton(direccion_app, ficha):
    """Arma el marcador con la dirección de tu app (y tu acceso, si tienes contraseña)."""
    ruta = os.path.join(os.getcwd(), "boton_canvas.js")
    with open(ruta, "r", encoding="utf-8") as archivo:
        codigo = archivo.read()
    destino = direccion_app.rstrip("/") + "/"
    codigo = codigo.replace("__DIRECCION_APP__", json.dumps(destino)[1:-1])
    codigo = codigo.replace("__FICHA__", ficha or "")
    # quita comentarios y saltos de línea para que quepa en un marcador
    lineas = []
    for linea in codigo.splitlines():
        limpia = linea.strip()
        if not limpia or limpia.startswith("//"):
            continue
        lineas.append(limpia)
    compacto = " ".join(lineas)
    return "javascript:" + urllib.parse.quote(compacto, safe="(){}[];,.:=!?'+*<>/&|$@~^")
