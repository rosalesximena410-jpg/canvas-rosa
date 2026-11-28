# ============================================
#   TU PERFIL: lo que la app sabe y aprende de ti
#   Se guarda en perfil.json (en tu compu o en tu Gist).
# ============================================

import copy
import datetime

import config
import canvas_api
import almacen

METODOS_INICIALES = ["Resolver ejercicios", "Resumen o mapa mental", "Flashcards",
                     "Videos", "Explicar en voz alta", "Grupo de estudio", "Releer apuntes"]

PERFIL_INICIAL = {
    "cursos": {},
    # horas disponibles para estudiar o hacer tareas: 0 = lunes ... 6 = domingo
    "horario": {"0": 3, "1": 3, "2": 3, "3": 3, "4": 2.5, "5": 5, "6": 4},
    "horas_estudio_parcial": config.HORAS_ESTUDIO_PARCIAL,
    "metodos": METODOS_INICIALES,
    "registro": [],
    "hechas": [],
    "pendientes_personales": [],
    "citas": [],
    "url_app": "",
    "confirmadas_no_entregadas": [],
    "sesion_activa": None,
}

# horas iniciales por tipo de actividad (antes de aprender de ti)
HORAS_INICIALES = {"parcial": None, "quiz": 1.5, "laboratorio": 2.5, "proyecto": 4, "tarea": 2}
FACTOR_DIFICULTAD = {1: 0.7, 2: 0.85, 3: 1.0, 4: 1.2, 5: 1.4}


def cargar():
    datos = almacen.leer("perfil.json", {})
    perfil = copy.deepcopy(PERFIL_INICIAL)
    if isinstance(datos, dict):
        perfil.update(datos)
    return perfil


def guardar(perfil):
    datos = dict(perfil)
    # las sesiones de ejemplo del modo demo nunca se guardan
    datos["registro"] = [s for s in perfil["registro"] if not s.get("demo")]
    datos["citas"] = [c for c in perfil.get("citas", []) if not c.get("demo")]
    almacen.guardar("perfil.json", datos)


def registro_demo(tareas):
    """Sesiones de estudio inventadas para ver cómo se ve el aprendizaje."""
    import random
    random.seed(3)
    momento = canvas_api.ahora()
    sesiones = []
    terminadas = [t for t in tareas if t["estado"] == "calificada"]
    for tarea in terminadas[:18]:
        tipo = tipo_de_tarea(tarea)
        cantidad = 3 if tipo == "parcial" else 1
        for i in range(cantidad):
            dia = tarea["fecha_entrega"] - datetime.timedelta(days=cantidad - i, hours=random.choice([0, 3, 6]))
            hora = random.choice([9, 15, 16, 19, 20])
            inicio = dia.replace(hour=hora, minute=0)
            sesiones.append({
                "inicio": inicio.isoformat(), "minutos": random.choice([45, 60, 90, 120]),
                "curso_id": tarea["curso_id"], "curso": tarea["curso"], "tarea_id": tarea["id"],
                "actividad": tarea["nombre"], "metodo": random.choice(METODOS_INICIALES[:5]),
                "concentracion": random.choice([3, 4, 4, 5]) if hora < 18 else random.choice([2, 3, 4]),
                "nota": "", "demo": True,
            })
    for i in range(4):
        dia = momento - datetime.timedelta(days=i)
        if dia.date() == momento.date():
            continue
        sesiones.append({
            "inicio": dia.replace(hour=16, minute=0).isoformat(), "minutos": 60,
            "curso_id": terminadas[0]["curso_id"], "curso": terminadas[0]["curso"], "tarea_id": None,
            "actividad": "Repaso general", "metodo": "Resolver ejercicios", "concentracion": 4,
            "nota": "", "demo": True,
        })
    return sesiones


def ajustes_curso(perfil, curso_id):
    return perfil["cursos"].setdefault(str(curso_id), {})


# ---------- Tipos de actividad ----------

def tipo_de_tarea(tarea):
    texto = (tarea["nombre"] + " " + tarea["grupo"]).lower()
    if "parcial" in texto or "examen" in texto or "exam" in texto:
        return "parcial"
    if "proyecto" in texto or "project" in texto:
        return "proyecto"
    if "lab" in texto:
        return "laboratorio"
    if "quiz" in texto or "corto" in texto:
        return "quiz"
    if "final" in texto:
        return "parcial"
    return "tarea"


def es_de_estudio(tipo):
    return tipo in ("parcial", "quiz")


# ---------- Aprendizaje ----------

def minutos_por_actividad(perfil):
    """Suma los minutos registrados para cada tarea o examen."""
    total = {}
    for sesion in perfil["registro"]:
        if sesion.get("tarea_id"):
            clave = str(sesion["tarea_id"])
            total[clave] = total.get(clave, 0) + sesion["minutos"]
    return total


def horas_aprendidas(perfil, tareas, curso_id, tipo):
    """Promedio real de horas que te tomó este tipo de actividad.
    Primero en el mismo curso; si no hay datos, en todos tus cursos."""
    por_actividad = minutos_por_actividad(perfil)
    por_id = {str(t["id"]): t for t in tareas}
    mismo_curso = []
    todos = []
    for clave, minutos in por_actividad.items():
        tarea = por_id.get(clave)
        if tarea is None:
            continue
        # solo cuenta actividades ya terminadas
        terminada = tarea["estado"] in ("calificada", "entregada") or tarea["id"] in perfil["hechas"]
        if not terminada or tipo_de_tarea(tarea) != tipo:
            continue
        todos.append(minutos / 60)
        if tarea["curso_id"] == curso_id:
            mismo_curso.append(minutos / 60)
    if mismo_curso:
        return sum(mismo_curso) / len(mismo_curso), "aprendido de este curso"
    if len(todos) >= 2:
        return sum(todos) / len(todos), "aprendido de tus otros cursos"
    return None, None


def horas_estimadas(tarea, perfil, tareas, curso):
    tipo = tipo_de_tarea(tarea)
    aprendidas, origen = horas_aprendidas(perfil, tareas, tarea["curso_id"], tipo)
    if aprendidas is not None:
        return round(aprendidas * 2) / 2, origen
    dificultad = int((curso or {}).get("dificultad", 3))
    factor = FACTOR_DIFICULTAD.get(dificultad, 1.0)
    if tipo == "parcial":
        base = perfil["horas_estudio_parcial"]
    else:
        base = HORAS_INICIALES[tipo]
        if tipo == "tarea" and tarea["puntos"] >= 50:
            base = base + 1
    return max(0.5, round(base * factor * 2) / 2), "estimado inicial"


def franja(hora):
    if hora < 12:
        return "Mañana"
    if hora < 18:
        return "Tarde"
    return "Noche"


def lo_que_aprendi(perfil, cursos, tareas):
    """Resume tus hábitos de estudio a partir del diario."""
    registro = perfil["registro"]
    momento = canvas_api.ahora()
    resultado = {"sesiones": len(registro), "horas_totales": 0, "horas_semana": 0,
                 "promedio_sesion": 0, "mejor_franja": None, "mejor_metodo": None,
                 "por_curso": {}, "por_franja": {}, "por_metodo": {}, "estudio_vs_nota": [],
                 "racha": 0}
    if not registro:
        return resultado
    inicio_semana = (momento - datetime.timedelta(days=momento.weekday())).date()
    nombres = {c["id"]: c["nombre"] for c in cursos}
    dias_con_estudio = set()
    for sesion in registro:
        fecha = datetime.datetime.fromisoformat(sesion["inicio"])
        horas = sesion["minutos"] / 60
        resultado["horas_totales"] = resultado["horas_totales"] + horas
        if fecha.date() >= inicio_semana:
            resultado["horas_semana"] = resultado["horas_semana"] + horas
        nombre = nombres.get(sesion["curso_id"], sesion.get("curso", "Otro"))
        resultado["por_curso"][nombre] = resultado["por_curso"].get(nombre, 0) + horas
        f = resultado["por_franja"].setdefault(franja(fecha.hour), {"horas": 0, "concentracion": []})
        f["horas"] = f["horas"] + horas
        f["concentracion"].append(sesion.get("concentracion", 3))
        m = resultado["por_metodo"].setdefault(sesion.get("metodo", "Otro"), {"horas": 0, "concentracion": []})
        m["horas"] = m["horas"] + horas
        m["concentracion"].append(sesion.get("concentracion", 3))
        dias_con_estudio.add(fecha.date())
    resultado["promedio_sesion"] = resultado["horas_totales"] / len(registro)

    def mejor(diccionario):
        candidatos = [(sum(v["concentracion"]) / len(v["concentracion"]), clave) for clave, v in diccionario.items()]
        candidatos.sort(reverse=True)
        return candidatos[0][1] if candidatos else None

    resultado["mejor_franja"] = mejor(resultado["por_franja"])
    resultado["mejor_metodo"] = mejor(resultado["por_metodo"])

    # días seguidos estudiando, contando hacia atrás desde hoy o ayer
    dia = momento.date()
    if dia not in dias_con_estudio:
        dia = dia - datetime.timedelta(days=1)
    while dia in dias_con_estudio:
        resultado["racha"] = resultado["racha"] + 1
        dia = dia - datetime.timedelta(days=1)

    # cuánto estudiaste para cada evaluación y qué nota sacaste
    por_actividad = minutos_por_actividad(perfil)
    for tarea in tareas:
        clave = str(tarea["id"])
        if clave in por_actividad and tarea["estado"] == "calificada" and tarea["puntos"]:
            resultado["estudio_vs_nota"].append({
                "curso": tarea["curso"], "actividad": tarea["nombre"],
                "horas": round(por_actividad[clave] / 60, 1),
                "nota": round(tarea["puntaje"] / tarea["puntos"] * 100, 1),
            })
    return resultado
