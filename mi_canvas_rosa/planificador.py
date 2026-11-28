# ============================================
#   PLANIFICADOR INTELIGENTE
#   Reparte tus tareas y tus horas de estudio en
#   los días que vienen, según tu horario real.
#
#   Reglas:
#   - Las tareas se adelantan lo más posible y se
#     terminan al menos un día antes de la entrega.
#   - El estudio para parciales se reparte en varios
#     días (máximo 2 h por día por examen), porque
#     estudiar espaciado funciona mejor que en un solo día.
#   - Nunca se pasa de las horas que tienes libres.
# ============================================

import datetime

import canvas_api
import citas
import perfil as modulo_perfil

BLOQUE = 0.5  # las sesiones se cuentan en medias horas

REGLAS = {
    # tipo: (días antes para empezar, máximo de horas por día)
    "parcial": (6, 2.0),
    "quiz": (3, 1.5),
    "laboratorio": (5, 2.5),
    "proyecto": (10, 3.0),
    "tarea": (7, 2.5),
}


def redondear_abajo(horas):
    return int(horas / BLOQUE) * BLOQUE


def capacidad_del_dia(perfil, dia, momento):
    horas = float(perfil["horario"].get(str(dia.weekday()), 0))
    # tus citas de ese día ocupan parte de tu tiempo libre
    horas = horas - citas.horas_ocupadas(perfil.get("citas", []), dia)
    if dia == momento.date():
        # hoy solo cuenta el tiempo que queda hasta las 10 pm
        hora_actual = momento.hour + momento.minute / 60
        horas = min(horas, max(0, 22 - hora_actual))
        # resta lo que ya estudiaste hoy
        hechas_hoy = sum(s["minutos"] for s in perfil["registro"]
                         if s["inicio"][:10] == dia.isoformat()) / 60
        horas = horas - hechas_hoy
    return max(0, redondear_abajo(horas))


def armar_actividades(cursos, tareas, perfil, dias):
    momento = canvas_api.ahora()
    hoy = momento.date()
    por_id = {c["id"]: c for c in cursos}
    ya_trabajado = modulo_perfil.minutos_por_actividad(perfil)
    actividades = []
    for tarea in tareas:
        if tarea["estado"] not in ("pendiente", "atrasada", "faltante"):
            continue
        if tarea["id"] in perfil["hechas"] or tarea["fecha_entrega"] is None:
            continue
        entrega = tarea["fecha_entrega"].date()
        if entrega > hoy + datetime.timedelta(days=dias + 10):
            continue
        tipo = modulo_perfil.tipo_de_tarea(tarea)
        curso = por_id.get(tarea["curso_id"])
        horas, origen = modulo_perfil.horas_estimadas(tarea, perfil, tareas, curso)
        horas_hechas = ya_trabajado.get(str(tarea["id"]), 0) / 60
        restantes = max(0, horas - horas_hechas)
        if restantes < BLOQUE:
            continue
        dias_antes, tope = REGLAS[tipo]
        atrasada = tarea["estado"] in ("atrasada", "faltante") or entrega < hoy
        if atrasada:
            limite = hoy
        elif entrega == hoy:
            limite = hoy
        else:
            limite = entrega - datetime.timedelta(days=1)
        inicio = max(hoy, entrega - datetime.timedelta(days=dias_antes))
        actividades.append({
            "id": tarea["id"],
            "nombre": tarea["nombre"],
            "curso": tarea["curso"],
            "curso_id": tarea["curso_id"],
            "tipo": tipo,
            "accion": "Estudiar para" if modulo_perfil.es_de_estudio(tipo) else "Trabajar en",
            "entrega": tarea["fecha_entrega"],
            "horas_total": horas,
            "horas_hechas": round(horas_hechas, 1),
            "origen": origen,
            "restantes": restantes,
            "inicio": inicio,
            "limite": limite,
            "tope_diario": tope,
            "atrasada": atrasada,
            "valor_neto": round(canvas_api.valor_neto(tarea, tareas, curso), 2),
            "url": tarea["url"],
        })
    return actividades


def generar_plan(cursos, tareas, perfil, dias=14):
    momento = canvas_api.ahora()
    hoy = momento.date()
    actividades = armar_actividades(cursos, tareas, perfil, dias)
    plan = []
    for numero in range(dias):
        dia = hoy + datetime.timedelta(days=numero)
        capacidad = capacidad_del_dia(perfil, dia, momento)
        libre = capacidad
        bloques = []
        # nunca se planifica algo después de su día de entrega (salvo lo ya atrasado)
        candidatas = [a for a in actividades if a["restantes"] > 0 and a["inicio"] <= dia
                      and (a["atrasada"] or dia <= a["entrega"].date())]
        # primero lo que vence antes; empate: lo que vale más puntos
        candidatas.sort(key=lambda a: (a["limite"], -a["valor_neto"]))
        for actividad in candidatas:
            if libre < BLOQUE:
                break
            horas = redondear_abajo(min(actividad["restantes"], actividad["tope_diario"], libre))
            # el estudio de un parcial se reparte: no lo adelantes todo el primer día
            if actividad["tipo"] in ("parcial", "quiz") and dia < actividad["limite"]:
                dias_disponibles = (actividad["limite"] - dia).days + 1
                reparto = actividad["restantes"] / dias_disponibles
                horas = min(horas, max(BLOQUE, redondear_abajo(reparto + 0.49)))
            if horas < BLOQUE:
                continue
            actividad["restantes"] = actividad["restantes"] - horas
            libre = libre - horas
            bloques.append({
                "id": actividad["id"], "nombre": actividad["nombre"], "curso": actividad["curso"],
                "accion": actividad["accion"], "tipo": actividad["tipo"], "horas": horas,
                "dia_de_entrega": dia > actividad["limite"] and not actividad["atrasada"],
                "atrasada": actividad["atrasada"], "entrega": actividad["entrega"],
                "url": actividad["url"],
            })
        plan.append({"fecha": dia, "capacidad": capacidad, "usado": capacidad - libre, "bloques": bloques})

    alertas = []
    for actividad in actividades:
        if actividad["restantes"] < BLOQUE:
            continue
        if actividad["atrasada"]:
            alertas.append(actividad["nombre"] + " (" + actividad["curso"] + ") está atrasada y aún le faltan "
                           + str(round(actividad["restantes"], 1)) + " h. Pregunta si aceptan entrega tardía.")
        elif actividad["entrega"].date() < hoy + datetime.timedelta(days=dias):
            alertas.append("No alcanzan tus horas libres para " + actividad["accion"].lower() + " "
                           + actividad["nombre"] + " (" + actividad["curso"] + "): faltan "
                           + str(round(actividad["restantes"], 1)) + " h antes de la entrega. "
                           + "Suma horas a tu horario esos días o pide ayuda con algo.")
    en_dia_de_entrega = sum(1 for d in plan for b in d["bloques"] if b["dia_de_entrega"])
    if en_dia_de_entrega:
        if en_dia_de_entrega == 1:
            inicio_texto = "1 bloque quedó"
        else:
            inicio_texto = str(en_dia_de_entrega) + " bloques quedaron"
        alertas.append(inicio_texto + " para el mismo día de entrega. Si puedes adelantarlo, vas a estar más tranquila.")
    return {"dias": plan, "alertas": alertas, "actividades": actividades}


def plan_de_hoy(plan):
    if plan["dias"]:
        return plan["dias"][0]
    return {"fecha": canvas_api.ahora().date(), "capacidad": 0, "usado": 0, "bloques": []}
