# ============================================
#   CONEXIÓN CON CANVAS
#   Lee cursos, grupos de calificación, tareas, notas
#   y anuncios con la API oficial de Canvas.
#   También calcula tus PUNTOS NETOS reales.
# ============================================

import datetime
import random
import re
import html
from zoneinfo import ZoneInfo

import requests

import config
import almacen
import calendario_canvas

zona = ZoneInfo(config.ZONA_HORARIA)


def ahora():
    return datetime.datetime.now(zona)


def convertir_fecha(texto_fecha):
    if not texto_fecha:
        return None
    fecha = datetime.datetime.fromisoformat(texto_fecha.replace("Z", "+00:00"))
    return fecha.astimezone(zona)


def limpiar_html(texto):
    if not texto:
        return ""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", texto)
    sin_etiquetas = html.unescape(sin_etiquetas)
    return re.sub(r"\s+", " ", sin_etiquetas).strip()


def pedir_a_canvas(ruta, parametros=None):
    url = config.URL_CANVAS.rstrip("/") + "/api/v1" + ruta
    encabezados = {"Authorization": "Bearer " + config.TOKEN_CANVAS}
    resultados = []
    while url:
        respuesta = requests.get(url, headers=encabezados, params=parametros, timeout=30)
        if respuesta.status_code == 401:
            raise PermissionError("Canvas rechazó el token. Revisa TOKEN_CANVAS en config.py.")
        respuesta.raise_for_status()
        datos = respuesta.json()
        if not isinstance(datos, list):
            return datos
        resultados.extend(datos)
        # Canvas entrega los resultados por páginas
        url = respuesta.links.get("next", {}).get("url")
        parametros = None
    return resultados


# ---------- Convertir lo que entrega Canvas ----------
# Se usa igual con token (API) o con los datos del botón de un clic,
# porque el botón guarda la misma forma que entrega la API de Canvas.

def cursos_desde_canvas(datos):
    cursos = []
    for curso in datos:
        if "name" not in curso:
            continue
        nota_oficial = None
        for inscripcion in curso.get("enrollments") or []:
            if inscripcion.get("computed_current_score") is not None:
                nota_oficial = inscripcion["computed_current_score"]
        cursos.append({
            "id": curso["id"],
            "nombre": curso["name"],
            "codigo": curso.get("course_code", ""),
            "nota_oficial": nota_oficial,
            "usa_ponderacion": bool(curso.get("apply_assignment_group_weights", False)),
        })
    return cursos


def estado_de_tarea(entrega, fecha_entrega):
    if entrega.get("excused"):
        return "excusada"
    calificada = entrega.get("workflow_state") == "graded" and entrega.get("score") is not None
    if calificada:
        return "calificada"
    if entrega.get("missing"):
        return "faltante"
    if entrega.get("submitted_at"):
        return "entregada"
    if fecha_entrega and fecha_entrega < ahora():
        return "atrasada"
    return "pendiente"


def grupos_y_tareas_desde_canvas(curso, datos, url_base):
    grupos = []
    tareas = []
    for grupo in datos:
        grupos.append({
            "id": grupo["id"],
            "curso_id": curso["id"],
            "nombre": grupo["name"],
            "peso": grupo.get("group_weight") or 0,
        })
        for tarea in grupo.get("assignments") or []:
            if not tarea.get("published", True):
                continue
            entrega = tarea.get("submission") or {}
            fecha_entrega = convertir_fecha(tarea.get("due_at"))
            url = tarea.get("html_url") or (url_base.rstrip("/") + "/courses/" + str(curso["id"])
                                            + "/assignments/" + str(tarea["id"]))
            tareas.append({
                "id": tarea["id"],
                "curso_id": curso["id"],
                "curso": curso["nombre"],
                "nombre": tarea["name"],
                "fecha_entrega": fecha_entrega,
                "puntos": tarea.get("points_possible") or 0,
                "puntaje": entrega.get("score"),
                "estado": estado_de_tarea(entrega, fecha_entrega),
                "entrega_tarde": bool(entrega.get("late")),
                "grupo": grupo["name"],
                "grupo_id": grupo["id"],
                "peso_grupo": grupo.get("group_weight") or 0,
                "cuenta_para_nota": not tarea.get("omit_from_final_grade", False),
                "url": url,
                "origen": "canvas",
            })
    return grupos, tareas


def anuncios_desde_canvas(datos, cursos, url_base):
    nombres = {"course_" + str(c["id"]): c["nombre"] for c in cursos}
    anuncios = []
    for anuncio in datos:
        anuncios.append({
            "id": anuncio["id"],
            "curso": nombres.get(anuncio.get("context_code"), "Curso"),
            "titulo": anuncio.get("title", "Anuncio"),
            "mensaje": limpiar_html(anuncio.get("message")),
            "fecha": convertir_fecha(anuncio.get("posted_at")),
            "autor": (anuncio.get("author") or {}).get("display_name", ""),
            "url": anuncio.get("html_url") or url_base,
        })
    anuncios.sort(key=lambda a: a["fecha"] or ahora(), reverse=True)
    return anuncios


# ---------- Lectura con token (si la UVG te lo da) ----------

def leer_con_token():
    datos_cursos = pedir_a_canvas("/courses", {
        "enrollment_state": "active", "include[]": ["total_scores"], "per_page": 100,
    })
    cursos = cursos_desde_canvas(datos_cursos)
    grupos = []
    tareas = []
    for curso in cursos:
        datos_grupos = pedir_a_canvas("/courses/" + str(curso["id"]) + "/assignment_groups", {
            "include[]": ["assignments", "submission"], "per_page": 100,
        })
        grupos_curso, tareas_curso = grupos_y_tareas_desde_canvas(curso, datos_grupos, config.URL_CANVAS)
        grupos.extend(grupos_curso)
        tareas.extend(tareas_curso)
    anuncios = []
    if cursos:
        inicio = (ahora() - datetime.timedelta(days=30)).date().isoformat()
        datos_anuncios = pedir_a_canvas("/announcements", {
            "context_codes[]": ["course_" + str(c["id"]) for c in cursos],
            "start_date": inicio, "per_page": 100,
        })
        anuncios = anuncios_desde_canvas(datos_anuncios, cursos, config.URL_CANVAS)
    return {"cursos": cursos, "grupos": grupos, "tareas": tareas, "anuncios": anuncios}


def obtener_cursos():
    return leer_con_token()["cursos"]


# ---------- Lectura con el botón de un clic ----------

def leer_captura():
    """Los datos que guardó el botón la última vez que lo tocaste."""
    captura = almacen.leer("canvas_captura.json", None)
    if not isinstance(captura, dict) or captura.get("v") != 1:
        return None
    return captura


def datos_desde_captura(captura):
    url_base = captura.get("base") or config.URL_CANVAS
    cursos = cursos_desde_canvas(captura.get("cursos") or [])
    grupos = []
    tareas = []
    for curso in cursos:
        datos_grupos = (captura.get("grupos") or {}).get(str(curso["id"])) or []
        grupos_curso, tareas_curso = grupos_y_tareas_desde_canvas(curso, datos_grupos, url_base)
        grupos.extend(grupos_curso)
        tareas.extend(tareas_curso)
    anuncios = anuncios_desde_canvas(captura.get("anuncios") or [], cursos, url_base)
    return {"cursos": cursos, "grupos": grupos, "tareas": tareas, "anuncios": anuncios}


# ---------- Unir con el calendario ----------

def unir_calendario(datos, eventos):
    """Agrega al resto lo que trae el calendario: fechas al día, tareas nuevas
    que aún no estaban en la captura y eventos de los cursos."""
    por_id = {t["id"]: t for t in datos["tareas"]}
    eventos_curso = []
    momento = ahora()
    for evento in eventos:
        curso = calendario_canvas.buscar_curso(evento["curso_etiqueta"], datos["cursos"])
        if curso is None and evento["curso_etiqueta"]:
            curso = {"id": "cal-" + evento["curso_etiqueta"], "nombre": evento["curso_etiqueta"],
                     "codigo": evento["curso_etiqueta"], "nota_oficial": None, "usa_ponderacion": False}
            datos["cursos"].append(curso)
        nombre_curso = curso["nombre"] if curso else "Canvas"
        if evento["tipo"] == "tarea":
            tarea = por_id.get(evento["id_tarea"])
            if tarea is not None:
                # el calendario está más al día que la última captura
                tarea["fecha_entrega"] = evento["inicio"]
                if tarea["estado"] == "atrasada" and evento["inicio"] > momento:
                    tarea["estado"] = "pendiente"
                elif tarea["estado"] == "pendiente" and evento["inicio"] < momento:
                    tarea["estado"] = "atrasada"
                continue
            if evento["inicio"] < momento:
                # sin la captura no se sabe si la entregaste
                estado = "por_confirmar"
            else:
                estado = "pendiente"
            nueva = {
                "id": evento["id_tarea"], "curso_id": curso["id"] if curso else "cal-canvas",
                "curso": nombre_curso, "nombre": evento["titulo"], "fecha_entrega": evento["inicio"],
                "puntos": 0, "puntaje": None, "estado": estado, "entrega_tarde": False,
                "grupo": "Del calendario", "grupo_id": "cal-" + str(curso["id"] if curso else "canvas"),
                "peso_grupo": 0, "cuenta_para_nota": True,
                "url": evento["url"] or config.URL_CANVAS, "origen": "calendario",
            }
            datos["tareas"].append(nueva)
            por_id[nueva["id"]] = nueva
        else:
            eventos_curso.append({
                "id": evento["uid"], "titulo": evento["titulo"], "curso": nombre_curso,
                "inicio": evento["inicio"], "fin": evento["fin"], "todo_el_dia": evento["todo_el_dia"],
                "lugar": evento["lugar"], "url": evento["url"],
            })
    datos["eventos_curso"] = eventos_curso
    return datos


# ---------- Tus ajustes sobre los datos de Canvas ----------

def aplicar_ajustes(datos, ajustes_cursos):
    """Aplica lo que configuraste en la app: nota para ganar, dificultad,
    ponderaciones corregidas a mano y total de puntos del curso."""
    for curso in datos["cursos"]:
        ajuste = ajustes_cursos.get(str(curso["id"]), {})
        # sin notas de Canvas todavía (solo viene del calendario)
        curso["sin_notas"] = not any(g["curso_id"] == curso["id"] for g in datos["grupos"])
        nombre_nuevo = (ajuste.get("nombre") or "").strip()
        if nombre_nuevo and nombre_nuevo != curso["nombre"]:
            anterior = curso["nombre"]
            curso["nombre"] = nombre_nuevo
            for tarea in datos["tareas"]:
                if tarea["curso_id"] == curso["id"]:
                    tarea["curso"] = nombre_nuevo
            for anuncio in datos["anuncios"]:
                if anuncio["curso"] == anterior:
                    anuncio["curso"] = nombre_nuevo
            for evento in datos.get("eventos_curso", []):
                if evento["curso"] == anterior:
                    evento["curso"] = nombre_nuevo
        curso["nota_aprobar"] = ajuste.get("nota_aprobar", config.NOTA_PARA_GANAR)
        curso["dificultad"] = ajuste.get("dificultad", 3)
        curso["puntos_totales"] = ajuste.get("puntos_totales")
        pesos_manuales = ajuste.get("pesos_manuales") or {}
        curso["pesos_manuales"] = pesos_manuales
        if pesos_manuales:
            curso["usa_ponderacion"] = True
            for grupo in datos["grupos"]:
                if grupo["curso_id"] == curso["id"] and grupo["nombre"] in pesos_manuales:
                    grupo["peso"] = pesos_manuales[grupo["nombre"]]
            for tarea in datos["tareas"]:
                if tarea["curso_id"] == curso["id"] and tarea["grupo"] in pesos_manuales:
                    tarea["peso_grupo"] = pesos_manuales[tarea["grupo"]]
            existentes = [g["nombre"] for g in datos["grupos"] if g["curso_id"] == curso["id"]]
            for nombre_grupo, peso in pesos_manuales.items():
                if nombre_grupo not in existentes:
                    datos["grupos"].append({"id": "manual-" + str(curso["id"]) + "-" + nombre_grupo,
                                            "curso_id": curso["id"], "nombre": nombre_grupo, "peso": peso})
    return datos


# ---------- Cálculos ----------

def valor_neto(tarea, tareas, curso):
    """Cuántos puntos netos (sobre 100) vale una tarea en la nota final."""
    if not tarea["cuenta_para_nota"] or tarea["puntos"] == 0 or tarea["estado"] == "excusada":
        return 0
    if curso and curso["usa_ponderacion"]:
        del_grupo = [t for t in tareas if t["grupo_id"] == tarea["grupo_id"] and t["cuenta_para_nota"] and t["estado"] != "excusada"]
        puntos_grupo = sum(t["puntos"] for t in del_grupo)
        if puntos_grupo == 0:
            return 0
        return tarea["peso_grupo"] * tarea["puntos"] / puntos_grupo
    del_curso = [t for t in tareas if t["curso_id"] == tarea["curso_id"] and t["cuenta_para_nota"] and t["estado"] != "excusada"]
    total = (curso or {}).get("puntos_totales") or sum(t["puntos"] for t in del_curso)
    if not total:
        return 0
    return tarea["puntos"] * 100 / total


def puntos_netos(curso, grupos, tareas):
    """Tus puntos reales del curso sobre 100.
    - ganados: lo que ya tienes asegurado
    - perdidos: lo que ya no puedes recuperar (incluye ceros)
    - en_juego: lo que aún falta calificar (incluye exámenes que Canvas todavía no publica)
    """
    tareas_curso = [t for t in tareas if t["curso_id"] == curso["id"] and t["cuenta_para_nota"] and t["estado"] != "excusada"]
    grupos_curso = [g for g in grupos if g["curso_id"] == curso["id"]]
    detalle = []
    ganados = 0
    perdidos = 0
    en_juego = 0

    if curso["usa_ponderacion"]:
        for grupo in grupos_curso:
            del_grupo = [t for t in tareas_curso if t["grupo_id"] == grupo["id"]]
            posible = sum(t["puntos"] for t in del_grupo)
            calificadas = [t for t in del_grupo if t["estado"] == "calificada"]
            obtenido = sum(t["puntaje"] for t in calificadas)
            posible_calificado = sum(t["puntos"] for t in calificadas)
            if posible > 0:
                g = grupo["peso"] * obtenido / posible
                p = grupo["peso"] * (posible_calificado - obtenido) / posible
                j = grupo["peso"] * (posible - posible_calificado) / posible
            else:
                g = 0
                p = 0
                j = grupo["peso"]
            ganados = ganados + g
            perdidos = perdidos + max(p, 0)
            en_juego = en_juego + j
            detalle.append({"grupo": grupo["nombre"], "peso": grupo["peso"], "ganados": g,
                            "perdidos": max(p, 0), "en_juego": j, "tareas": len(del_grupo)})
        total_curso = sum(g["peso"] for g in grupos_curso) or 100
        if total_curso != 100:
            # lleva todo a escala de 100 puntos
            factor = 100 / total_curso
            ganados = ganados * factor
            perdidos = perdidos * factor
            en_juego = en_juego * factor
            for fila in detalle:
                for campo in ("peso", "ganados", "perdidos", "en_juego"):
                    fila[campo] = fila[campo] * factor
    else:
        posible = sum(t["puntos"] for t in tareas_curso)
        total = curso.get("puntos_totales") or posible
        if total:
            factor = 100 / total
            calificadas = [t for t in tareas_curso if t["estado"] == "calificada"]
            obtenido = sum(t["puntaje"] for t in calificadas)
            posible_calificado = sum(t["puntos"] for t in calificadas)
            ganados = obtenido * factor
            perdidos = max(posible_calificado - obtenido, 0) * factor
            en_juego = max(100 - ganados - perdidos, 0)
        else:
            en_juego = 100
        detalle.append({"grupo": "Todo el curso", "peso": 100, "ganados": ganados,
                        "perdidos": perdidos, "en_juego": en_juego, "tareas": len(tareas_curso)})

    nota_aprobar = curso.get("nota_aprobar", config.NOTA_PARA_GANAR)
    falta = max(nota_aprobar - ganados, 0)
    maximo = ganados + en_juego
    if falta == 0:
        situacion = "¡Ya lo ganaste!"
        necesitas = 0
    elif maximo < nota_aprobar:
        situacion = "No alcanza"
        necesitas = None
    else:
        necesitas = falta / en_juego * 100 if en_juego > 0 else None
        if necesitas is None:
            situacion = "No alcanza"
        elif necesitas <= 60:
            situacion = "Vas bien"
        elif necesitas <= 80:
            situacion = "Atención"
        else:
            situacion = "En riesgo"

    calificado = ganados + perdidos
    return {
        "ganados": round(ganados, 2),
        "perdidos": round(perdidos, 2),
        "en_juego": round(en_juego, 2),
        "falta": round(falta, 2),
        "maximo": round(maximo, 2),
        "nota_aprobar": nota_aprobar,
        "necesitas_pct": round(necesitas, 1) if necesitas is not None else None,
        "situacion": situacion,
        "porcentaje_canvas": curso.get("nota_oficial"),
        "porcentaje_sobre_calificado": round(ganados / calificado * 100, 1) if calificado > 0 else None,
        "ceros": [t for t in tareas_curso if t["estado"] == "calificada" and t["puntaje"] == 0],
        "detalle": detalle,
    }


def prioridades(cursos, tareas, dias=7, hechas=None):
    """Tareas sin entregar, ordenadas por urgencia e importancia."""
    hechas = hechas or []
    por_id = {c["id"]: c for c in cursos}
    momento = ahora()
    lista = []
    for tarea in tareas:
        if tarea["estado"] not in ("pendiente", "atrasada", "faltante"):
            continue
        if tarea["id"] in hechas or tarea["fecha_entrega"] is None:
            continue
        horas = (tarea["fecha_entrega"] - momento).total_seconds() / 3600
        if horas > dias * 24:
            continue
        copia = dict(tarea)
        copia["horas_restantes"] = horas
        copia["valor_neto"] = round(valor_neto(tarea, tareas, por_id.get(tarea["curso_id"])), 2)
        lista.append(copia)
    lista.sort(key=lambda t: (int(t["horas_restantes"] // 24), -t["valor_neto"]))
    return lista


# ---------- Datos de ejemplo ----------

def generar_demo():
    random.seed(7)
    momento = ahora().replace(minute=0, second=0, microsecond=0)
    nombres_cursos = [
        ("Química 2", "QQ1002"),
        ("Cálculo 1", "MM2015"),
        ("Física 1", "FF1004"),
        ("Ciencias de la Vida", "BB1001"),
        ("Estadística 1", "MM2025"),
    ]
    grupos_base = [("Tareas", 20, 4), ("Laboratorios", 15, 4), ("Parciales", 30, 2),
                   ("Proyecto", 15, 2), ("Examen final", 20, 0)]
    nombres_tareas = {
        "Tareas": ["Hoja de trabajo", "Problemas del capítulo", "Quiz corto", "Ejercicios"],
        "Laboratorios": ["Reporte de laboratorio", "Pre-laboratorio"],
        "Parciales": ["Parcial"],
        "Proyecto": ["Avance de proyecto", "Entrega final de proyecto"],
    }
    cursos = []
    grupos = []
    tareas = []
    id_tarea = 1000
    for indice, (nombre, codigo) in enumerate(nombres_cursos):
        curso = {"id": indice + 1, "nombre": nombre, "codigo": codigo,
                 "nota_oficial": None, "usa_ponderacion": True}
        cursos.append(curso)
        nivel = [0.86, 0.72, 0.58, 0.91, 0.79][indice]
        for numero_grupo, (grupo, peso, cantidad) in enumerate(grupos_base):
            id_grupo = curso["id"] * 10 + numero_grupo
            grupos.append({"id": id_grupo, "curso_id": curso["id"], "nombre": grupo, "peso": peso})
            for i in range(cantidad):
                id_tarea = id_tarea + 1
                dias = random.randint(-40, 25)
                if grupo == "Parciales" and 0 <= dias <= 3:
                    dias = dias + 6
                fecha = (momento + datetime.timedelta(days=dias)).replace(hour=23, minute=59)
                puntos = 100 if grupo == "Parciales" else random.choice([10, 20, 25, 50])
                if dias < -2:
                    estado = "calificada"
                    if random.random() < 0.07:
                        puntaje = 0
                    else:
                        puntaje = round(puntos * min(1, max(0.3, random.gauss(nivel, 0.12))), 1)
                elif dias < 0:
                    estado = random.choice(["entregada", "atrasada"])
                    puntaje = None
                else:
                    estado = "pendiente"
                    puntaje = None
                base = nombres_tareas[grupo][i % len(nombres_tareas[grupo])]
                tareas.append({
                    "id": id_tarea, "curso_id": curso["id"], "curso": nombre,
                    "nombre": base + " " + str(i + 1), "fecha_entrega": fecha,
                    "puntos": puntos, "puntaje": puntaje, "estado": estado,
                    "grupo": grupo, "grupo_id": id_grupo,
                    "peso_grupo": peso, "cuenta_para_nota": True,
                    "url": config.URL_CANVAS,
                })
    tareas[3]["fecha_entrega"] = momento + datetime.timedelta(hours=20)
    tareas[3]["estado"] = "pendiente"
    tareas[3]["puntaje"] = None
    tareas[17]["fecha_entrega"] = momento + datetime.timedelta(hours=40)
    tareas[17]["estado"] = "pendiente"
    tareas[17]["puntaje"] = None

    # Canvas muestra el % solo sobre lo calificado; lo imitamos para comparar
    for curso in cursos:
        obtenido = 0
        posible = 0
        for grupo in [g for g in grupos if g["curso_id"] == curso["id"]]:
            calificadas = [t for t in tareas if t["grupo_id"] == grupo["id"] and t["estado"] == "calificada"]
            puntos = sum(t["puntos"] for t in calificadas)
            if puntos > 0:
                obtenido = obtenido + grupo["peso"] * sum(t["puntaje"] for t in calificadas) / puntos
                posible = posible + grupo["peso"]
        if posible > 0:
            curso["nota_oficial"] = round(obtenido / posible * 100, 2)

    textos_anuncios = [
        ("Química 2", "Cambio de aula para el laboratorio", "El laboratorio de esta semana será en el salón C-210. Traigan bata y lentes."),
        ("Cálculo 1", "Material de repaso para el parcial", "Subí una guía de repaso con ejercicios de derivadas implícitas y razón de cambio."),
        ("Física 1", "Horario de atención", "Esta semana atenderé dudas el jueves de 14:00 a 15:30."),
        ("Estadística 1", "Rúbrica del proyecto", "Ya está disponible la rúbrica del Proyecto 1 en la sección de Archivos."),
        ("Ciencias de la Vida", "Recordatorio de lectura", "Para la próxima clase lean el capítulo 8 sobre metabolismo celular."),
    ]
    anuncios = []
    for indice, (curso, titulo, mensaje) in enumerate(textos_anuncios):
        anuncios.append({
            "id": 500 + indice, "curso": curso, "titulo": titulo, "mensaje": mensaje,
            "fecha": momento - datetime.timedelta(days=indice * 2, hours=indice * 3),
            "autor": "Catedrático/a", "url": config.URL_CANVAS,
        })
    return {"cursos": cursos, "grupos": grupos, "tareas": tareas, "anuncios": anuncios}


# ---------- Función principal ----------

def cargar_todo():
    """Lee tus datos de la mejor fuente disponible:
    - token de Canvas (si la UVG te lo da): todo automático
    - calendario + botón de un clic: tareas automáticas y notas al tocar el botón
    - nada configurado: datos de ejemplo"""
    avisos = []
    if config.TOKEN_CANVAS:
        datos = leer_con_token()
        datos["modo"] = "token"
        datos["captura_fecha"] = ahora()
    else:
        captura = leer_captura()
        if captura is None and not config.CALENDARIO_URL:
            datos = generar_demo()
            datos["modo"] = "demo"
            datos["captura_fecha"] = None
            datos["eventos_curso"] = []
            datos["avisos"] = avisos
            return datos
        if captura is not None:
            datos = datos_desde_captura(captura)
            datos["captura_fecha"] = convertir_fecha(captura.get("fecha"))
        else:
            datos = {"cursos": [], "grupos": [], "tareas": [], "anuncios": []}
            datos["captura_fecha"] = None
        datos["modo"] = "calendario" if config.CALENDARIO_URL else "boton"
    datos.setdefault("eventos_curso", [])
    if config.CALENDARIO_URL:
        try:
            eventos = calendario_canvas.leer(calendario_canvas.descargar(), zona)
            datos = unir_calendario(datos, eventos)
        except Exception as error:
            avisos.append(str(error))
    datos["avisos"] = avisos
    return datos
