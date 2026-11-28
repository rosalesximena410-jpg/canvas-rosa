# ============================================
#   DÓNDE SE GUARDAN TUS DATOS
#   En tu compu: archivos .json en la carpeta de la app.
#   En la nube: un Gist privado de GitHub, para que
#   no se borre nada cuando la app se reinicia.
# ============================================

import os
import json

import requests

import config

URL_GIST = "https://api.github.com/gists/"


def usa_nube():
    return bool(config.TOKEN_GITHUB and config.GIST_ID)


def encabezados():
    return {"Authorization": "Bearer " + config.TOKEN_GITHUB,
            "Accept": "application/vnd.github+json"}


def leer(nombre, defecto):
    if usa_nube():
        respuesta = requests.get(URL_GIST + config.GIST_ID, headers=encabezados(), timeout=20)
        if respuesta.status_code == 401:
            raise PermissionError("GitHub rechazó TOKEN_GITHUB. Revisa que tenga permiso de 'gist'.")
        if respuesta.status_code == 404:
            raise FileNotFoundError("No encontré el Gist. Revisa GIST_ID.")
        respuesta.raise_for_status()
        archivos = respuesta.json().get("files", {})
        if nombre not in archivos:
            return defecto
        informacion = archivos[nombre]
        contenido = informacion.get("content") or ""
        if informacion.get("truncated"):
            contenido = requests.get(informacion["raw_url"], timeout=20).text
        try:
            return json.loads(contenido)
        except json.JSONDecodeError:
            return defecto
    ruta = os.path.join(os.getcwd(), nombre)
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return defecto


def guardar(nombre, datos):
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    if usa_nube():
        respuesta = requests.patch(URL_GIST + config.GIST_ID, headers=encabezados(),
                                   json={"files": {nombre: {"content": texto}}}, timeout=20)
        respuesta.raise_for_status()
        return
    ruta = os.path.join(os.getcwd(), nombre)
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(texto)
