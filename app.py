# ============================================
#   MI CANVAS ROSA  ·  panel principal
#   Se abre con iniciar_app.py
# ============================================

import copy
import html
import hashlib
import datetime

import streamlit as st
import streamlit.components.v1 as componentes
import plotly.graph_objects as go

import config
import canvas_api
import perfil as modulo_perfil
import planificador
import citas as modulo_citas
import captura

st.set_page_config(page_title="Mi Canvas Rosa", page_icon="🌸", layout="wide")

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
COLORES_CURSO = ["#E0457B", "#B65FCF", "#F08A5D", "#3FA7A0", "#6C7BD9", "#D4A017", "#C2185B"]
CARITAS = {1: "😵 Nada", 2: "😕 Poca", 3: "🙂 Normal", 4: "😊 Buena", 5: "🤩 Excelente"}
NOMBRES_TIPO = {"parcial": "Parcial", "quiz": "Quiz", "laboratorio": "Laboratorio",
                "proyecto": "Proyecto", "tarea": "Tarea"}
FRASES = [
    "Un paso a la vez también es avanzar.",
    "Lo que haces hoy lo agradece tu yo de la semana de parciales.",
    "No tienes que hacerlo perfecto, solo tienes que empezarlo.",
    "Organizada y tranquila: así se ve la ingeniería bien hecha.",
    "Pequeñas entregas, grandes resultados.",
    "Hoy también cuenta.",
]
FUENTE = dict(family="DM Sans, Helvetica, sans-serif", color="#4A1F35")

# ---------- Estilo ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=DM+Sans:wght@400;500;700&display=swap');

html, body, [class*="css"], .stMarkdown, p, div { font-family: 'DM Sans', sans-serif; }
.stApp { background: radial-gradient(circle at 10% 0%, #FFE3EE 0%, #FFF6F9 40%, #FFF6F9 100%); }
h1, h2, h3, .titulo { font-family: 'Fraunces', serif !important; color: #4A1F35; }
.block-container { padding-top: 2rem; max-width: 1200px; }

.hero {
  background: linear-gradient(120deg, #F7A8C4 0%, #E0457B 55%, #B65FCF 100%);
  border-radius: 28px; padding: 30px 34px; color: white; margin-bottom: 22px;
  box-shadow: 0 18px 40px -18px rgba(224,69,123,.55); position: relative; overflow: hidden;
}
.hero:after { content: "🌸"; position: absolute; right: 28px; top: 8px; font-size: 92px; opacity: .25; }
.hero h1 { color: white !important; margin: 0; font-size: 2.3rem; }
.hero p { margin: 6px 0 0 0; opacity: .95; font-size: 1.02rem; }
.hero .frase { margin-top: 14px; font-style: italic; background: rgba(255,255,255,.18);
  display: inline-block; padding: 6px 14px; border-radius: 999px; }

.metricas { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 18px; }
@media (max-width: 800px) { .metricas { grid-template-columns: repeat(2, 1fr); } }
.metrica { background: white; border-radius: 22px; padding: 18px 20px;
  border: 1px solid #F8D3E1; box-shadow: 0 6px 18px -12px rgba(74,31,53,.35);
  transition: transform .2s ease; }
.metrica:hover { transform: translateY(-3px); }
.metrica .valor { font-family: 'Fraunces', serif; font-size: 2rem; color: #E0457B; line-height: 1.1; }
.metrica .etiqueta { color: #8A5A72; font-size: .9rem; }

.tarjeta { background: white; border-radius: 20px; padding: 16px 18px; margin-bottom: 12px;
  border: 1px solid #F8D3E1; border-left: 7px solid var(--color);
  box-shadow: 0 6px 16px -12px rgba(74,31,53,.35); transition: transform .2s ease; }
.tarjeta:hover { transform: translateX(4px); }
.tarjeta .curso { font-size: .78rem; font-weight: 700; color: var(--color); text-transform: uppercase; letter-spacing: .04em; }
.tarjeta .nombre { font-size: 1.05rem; font-weight: 700; color: #4A1F35; margin: 2px 0 6px 0; }
.tarjeta .detalle { color: #7A5468; font-size: .9rem; }
.tarjeta a { color: #E0457B; text-decoration: none; font-weight: 600; }

.bloque { background: white; border-radius: 16px; padding: 10px 14px; margin-bottom: 8px;
  border: 1px solid #F8D3E1; border-left: 6px solid var(--color); display: flex;
  justify-content: space-between; align-items: center; gap: 10px; }
.bloque .texto { color: #4A1F35; font-size: .95rem; }
.bloque .texto small { color: #8A5A72; }
.bloque .horas { font-family: 'Fraunces', serif; color: var(--color); font-size: 1.2rem; white-space: nowrap; }

.puntos { background: white; border-radius: 24px; padding: 20px 22px; margin-bottom: 16px;
  border: 1px solid #F8D3E1; border-top: 6px solid var(--color);
  box-shadow: 0 8px 20px -14px rgba(74,31,53,.4); }
.puntos .encabezado { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 8px; }
.puntos .nombre-curso { font-family: 'Fraunces', serif; font-size: 1.3rem; color: #4A1F35; }
.puntos .cifras { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 14px 0 10px 0; }
@media (max-width: 800px) { .puntos .cifras { grid-template-columns: repeat(2, 1fr); } }
.puntos .cifra { background: #FFF6F9; border-radius: 16px; padding: 10px 12px; }
.puntos .cifra b { font-family: 'Fraunces', serif; font-size: 1.5rem; color: var(--color); display: block; }
.puntos .cifra span { color: #8A5A72; font-size: .82rem; }
.barra { height: 16px; border-radius: 999px; background: #F3E3EA; overflow: hidden; display: flex; position: relative; }
.barra .ganado { background: var(--color); }
.barra .perdido { background: #BFA7B3; }
.barra .meta { position: absolute; top: -3px; bottom: -3px; width: 3px; background: #4A1F35; border-radius: 2px; }
.leyenda { font-size: .85rem; color: #8A5A72; margin-top: 8px; }
.nota-canvas { font-size: .88rem; color: #7A5468; margin-top: 10px; background: #FFF6F9;
  border-radius: 12px; padding: 8px 12px; }

.chip { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: .78rem;
  font-weight: 700; margin-right: 6px; white-space: nowrap; }
.chip-urgente { background: #FFE0E6; color: #C21E4E; }
.chip-pronto { background: #FFF0D9; color: #A6620B; }
.chip-tranquila { background: #E4F6EE; color: #217A55; }
.chip-atrasada { background: #4A1F35; color: white; }
.chip-peso { background: #F3E6FA; color: #8A3FAF; }
.chip-nuevo { background: #E0457B; color: white; }
.chip-ganado { background: #E4F6EE; color: #217A55; }
.chip-bien { background: #E4F6EE; color: #217A55; }
.chip-atencion { background: #FFF0D9; color: #A6620B; }
.chip-riesgo { background: #FFE0E6; color: #C21E4E; }
.chip-noalcanza { background: #4A1F35; color: white; }

.dia { font-family: 'Fraunces', serif; font-size: 1.15rem; color: #B03A69; margin: 18px 0 8px 0; }
.dia small { font-family: 'DM Sans', sans-serif; font-size: .85rem; color: #8A5A72; }
.vacio { text-align: center; padding: 26px; color: #8A5A72; background: white; border-radius: 20px;
  border: 1px dashed #F2B6CC; }
.alerta { background: #FFF0F4; border: 1px solid #F7B6CA; border-radius: 16px; padding: 10px 14px;
  margin-bottom: 8px; color: #8C2350; font-size: .92rem; }
.aprendi { background: linear-gradient(120deg, #FFF0F6, #F6E9FB); border-radius: 20px; padding: 16px 20px;
  border: 1px solid #F2C9DA; margin-bottom: 12px; color: #4A1F35; }

.stTabs [role="tablist"] { gap: 8px; flex-wrap: wrap; border-bottom: none !important; box-shadow: none !important; }
.stTabs [role="tab"] { background: white; border-radius: 999px !important; padding: 7px 18px !important;
  height: auto !important; border: 1px solid #F8D3E1; transition: all .2s ease; }
.stTabs [role="tab"]:hover { border-color: #E0457B; }
.stTabs [role="tab"][aria-selected="true"] { background: #E0457B !important; border-color: #E0457B; }
.stTabs [role="tab"][aria-selected="true"] p { color: white !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
section[data-testid="stSidebar"] { background: #FCE4EE; }
.stButton button { border-radius: 999px; border: 1px solid #F2B6CC; }
</style>
""", unsafe_allow_html=True)


# ---------- Utilidades ----------

def escapar(texto):
    return html.escape(str(texto))


def horas_texto(horas):
    return str(round(horas, 1)).replace(".0", "")


def fecha_bonita(fecha, con_hora=True):
    if fecha is None:
        return "Sin fecha"
    texto = DIAS[fecha.weekday()] + " " + str(fecha.day) + " de " + MESES[fecha.month - 1]
    if con_hora and isinstance(fecha, datetime.datetime):
        texto = texto + ", " + fecha.strftime("%H:%M")
    return texto


def titulo_de_dia(dia, hoy):
    if dia == hoy:
        return "Hoy"
    if dia == hoy + datetime.timedelta(days=1):
        return "Mañana"
    return DIAS[dia.weekday()].capitalize() + " " + str(dia.day) + " de " + MESES[dia.month - 1]


def cuenta_regresiva(horas):
    if horas < 0:
        return "<span class='chip chip-atrasada'>Atrasada</span>"
    if horas < 24:
        return "<span class='chip chip-urgente'>Vence en " + str(round(horas)) + " h</span>"
    if horas < 72:
        return "<span class='chip chip-pronto'>Faltan " + str(round(horas / 24, 1)) + " días</span>"
    return "<span class='chip chip-tranquila'>Faltan " + str(round(horas / 24)) + " días</span>"


def chip_situacion(situacion):
    clases = {"¡Ya lo ganaste!": "chip-ganado", "Vas bien": "chip-bien", "Atención": "chip-atencion",
              "En riesgo": "chip-riesgo", "No alcanza": "chip-noalcanza"}
    return "<span class='chip " + clases.get(situacion, "chip-peso") + "'>" + escapar(situacion) + "</span>"


@st.cache_data(ttl=600, show_spinner="Leyendo tu Canvas...")
def leer_canvas():
    return canvas_api.cargar_todo()


def guardar_y_recargar(perfil_actual):
    modulo_perfil.guardar(perfil_actual)
    st.rerun()


def tarjeta_tarea(tarea, color):
    chips = cuenta_regresiva(tarea["horas_restantes"])
    if tarea.get("valor_neto"):
        chips = chips + "<span class='chip chip-peso'>Vale " + str(round(tarea["valor_neto"], 1)) + " pts netos</span>"
    return (
        "<div class='tarjeta' style='--color:" + color + "'>"
        "<div class='curso'>" + escapar(tarea["curso"]) + " · " + escapar(tarea["grupo"]) + "</div>"
        "<div class='nombre'>" + escapar(tarea["nombre"]) + "</div>"
        "<div>" + chips + "</div>"
        "<div class='detalle' style='margin-top:8px'>📅 " + fecha_bonita(tarea["fecha_entrega"])
        + (" · " + str(round(tarea["puntos"], 1)) + " pts en Canvas" if tarea["puntos"] else "")
        + " · <a href='" + escapar(tarea["url"])
        + "' target='_blank'>Abrir en Canvas ↗</a></div></div>"
    )


def bloque_html(bloque, color):
    icono = "📖" if bloque["tipo"] in ("parcial", "quiz") else "✏️"
    extra = ""
    if bloque.get("dia_de_entrega"):
        extra = " · <b>se entrega este día</b>"
    if bloque.get("atrasada"):
        extra = " · <b>atrasada</b>"
    return (
        "<div class='bloque' style='--color:" + color + "'>"
        "<div class='texto'>" + icono + " " + escapar(bloque["accion"]) + " <b>" + escapar(bloque["nombre"]) + "</b><br>"
        "<small>" + escapar(bloque["curso"]) + " · entrega " + fecha_bonita(bloque["entrega"]) + extra + "</small></div>"
        "<div class='horas'>" + horas_texto(bloque["horas"]) + " h</div></div>"
    )


# ---------- Contraseña (solo si configuraste CLAVE_APP) ----------

def puede_entrar():
    if not config.CLAVE_APP:
        return True
    ficha = hashlib.sha256(("canvas-rosa:" + config.CLAVE_APP).encode("utf-8")).hexdigest()[:24]
    if st.session_state.get("adentro") or st.query_params.get("k") == ficha:
        st.session_state["adentro"] = True
        return True
    st.markdown("<div class='hero'><h1>Mi Canvas Rosa 🌸</h1><p>Escribe tu contraseña para entrar.</p></div>",
                unsafe_allow_html=True)
    with st.form("entrar"):
        clave = st.text_input("Contraseña", type="password")
        if st.form_submit_button("Entrar", type="primary"):
            if clave == config.CLAVE_APP:
                st.session_state["adentro"] = True
                # queda en la dirección para que tu ícono del iPhone entre directo
                st.query_params["k"] = ficha
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
    return False


if not puede_entrar():
    st.stop()

# ---------- Datos que manda el botón de un clic ----------

def recibir_del_boton(texto):
    try:
        recibido = captura.decodificar(texto)
        cantidad_cursos, cantidad_tareas = captura.guardar(recibido)
    except Exception as error:
        st.error("🌸 " + str(error))
        return False
    st.cache_data.clear()
    st.session_state["aviso_boton"] = ("✨ ¡Actualizado! Leí " + str(cantidad_cursos) + " cursos y "
                                       + str(cantidad_tareas) + " actividades de tu Canvas.")
    return True


if "datos" in st.query_params:
    paquete = st.query_params["datos"]
    del st.query_params["datos"]
    recibir_del_boton(paquete)
    st.rerun()

if st.session_state.get("aviso_boton"):
    st.toast(st.session_state.pop("aviso_boton"), icon="🌸")

if "pegar" in st.query_params:
    st.markdown("<div class='aprendi'>📋 <b>Pega aquí los datos que copiaste en Canvas</b> "
                "(mantén presionado → Pegar, o Ctrl + V) y toca <b>Actualizar</b>.</div>", unsafe_allow_html=True)
    with st.form("pegar_datos"):
        pegado = st.text_area("Datos del botón", height=100, label_visibility="collapsed")
        if st.form_submit_button("Actualizar", type="primary"):
            if recibir_del_boton(pegado):
                del st.query_params["pegar"]
                st.rerun()

# ---------- Datos ----------

try:
    datos_canvas = copy.deepcopy(leer_canvas())
except Exception as error:
    st.error("No pude leer tu Canvas: " + str(error))
    st.info("Revisa CALENDARIO_URL o TOKEN_CANVAS (en config.py o en los Secrets de la nube).")
    st.stop()

modo = datos_canvas["modo"]
es_demo = modo == "demo"

grupos_originales = copy.deepcopy(datos_canvas["grupos"])
try:
    perfil_actual = modulo_perfil.cargar()
except Exception as error:
    st.error("No pude leer tu perfil guardado: " + str(error))
    st.info("Revisa TOKEN_GITHUB y GIST_ID en los Secrets.")
    st.stop()
if es_demo and not perfil_actual["registro"]:
    perfil_actual["registro"] = modulo_perfil.registro_demo(datos_canvas["tareas"])
if es_demo and not perfil_actual.get("citas"):
    perfil_actual["citas"] = modulo_citas.citas_demo(canvas_api.ahora().date())
datos = canvas_api.aplicar_ajustes(datos_canvas, perfil_actual["cursos"])

cursos = datos["cursos"]
grupos = datos["grupos"]
tareas_todas = datos["tareas"]
anuncios = datos["anuncios"]
eventos_curso = datos.get("eventos_curso", [])
lista_citas = perfil_actual.get("citas", [])
colores = {c["nombre"]: COLORES_CURSO[i % len(COLORES_CURSO)] for i, c in enumerate(cursos)}
momento = canvas_api.ahora()
hoy = momento.date()

# ---------- Barra lateral ----------

with st.sidebar:
    st.markdown("### 🌸 Ajustes rápidos")
    if es_demo:
        st.warning("Modo demo: estás viendo datos de ejemplo. Conecta tu calendario o toca el botón en Canvas.")
    elif modo == "token":
        st.success("Conectada a tu Canvas (todo automático)")
    else:
        if config.CALENDARIO_URL:
            st.success("📅 Calendario de Canvas conectado")
        if datos_canvas.get("captura_fecha"):
            dias_captura = (momento - datos_canvas["captura_fecha"]).days
            texto_captura = "hoy" if dias_captura == 0 else ("hace " + str(dias_captura) + " días")
            if dias_captura >= 7:
                st.warning("🎯 Tus notas se actualizaron " + texto_captura + ". Toca el botón en Canvas.")
            else:
                st.info("🎯 Notas actualizadas " + texto_captura)
        else:
            st.info("🎯 Toca el botón en Canvas para ver tus notas y puntos.")
    for aviso_fuente in datos_canvas.get("avisos", []):
        st.error(aviso_fuente)
    elegidos = st.multiselect("Cursos", [c["nombre"] for c in cursos], default=[c["nombre"] for c in cursos])
    dias_vista = st.slider("Días a planificar", 7, 21, 14)
    if st.button("🔄 Actualizar desde Canvas", width="stretch"):
        st.cache_data.clear()
        st.rerun()
    st.caption("Última lectura: " + momento.strftime("%d/%m %H:%M"))

cursos_vista = [c for c in cursos if c["nombre"] in elegidos]
tareas = [t for t in tareas_todas if t["curso"] in elegidos]
anuncios = [a for a in anuncios if a["curso"] in elegidos]
hechas = perfil_actual["hechas"]
lista_prioridades = canvas_api.prioridades(cursos_vista, tareas, dias=dias_vista, hechas=hechas)
plan = planificador.generar_plan(cursos_vista, tareas, perfil_actual, dias=dias_vista)
puntos_por_curso = {c["id"]: canvas_api.puntos_netos(c, grupos, tareas) for c in cursos_vista}
aprendizaje = modulo_perfil.lo_que_aprendi(perfil_actual, cursos, tareas_todas)

# ---------- Encabezado ----------

if momento.hour < 12:
    saludo = "Buenos días"
elif momento.hour < 19:
    saludo = "Buenas tardes"
else:
    saludo = "Buenas noches"
frase = FRASES[momento.timetuple().tm_yday % len(FRASES)]

st.markdown(
    "<div class='hero'><h1>" + saludo + ", " + escapar(config.NOMBRE) + "</h1>"
    "<p>Hoy es " + DIAS[momento.weekday()] + " " + str(momento.day) + " de " + MESES[momento.month - 1]
    + ". Esto es lo que tienes en Canvas.</p>"
    "<div class='frase'>✨ " + frase + "</div></div>",
    unsafe_allow_html=True,
)

vencen_48 = [t for t in lista_prioridades if 0 <= t["horas_restantes"] <= 48]
plan_hoy = planificador.plan_de_hoy(plan)
en_riesgo = [c for c in cursos_vista if not c.get("sin_notas")
             and puntos_por_curso[c["id"]]["situacion"] in ("En riesgo", "No alcanza")]
no_entregadas = perfil_actual.get("confirmadas_no_entregadas", [])
faltantes = [t for t in tareas if t["id"] not in hechas and
             (t["estado"] in ("faltante", "atrasada") or (t["estado"] == "por_confirmar" and t["id"] in no_entregadas))]
por_confirmar = [t for t in tareas if t["estado"] == "por_confirmar" and t["id"] not in hechas and t["id"] not in no_entregadas]
ceros = [t for t in tareas if t["estado"] == "calificada" and t["puntaje"] == 0 and t["puntos"]]

st.markdown(
    "<div class='metricas'>"
    "<div class='metrica'><div class='valor'>" + str(len(vencen_48)) + "</div><div class='etiqueta'>Vencen en 48 horas</div></div>"
    "<div class='metrica'><div class='valor'>" + str(len(faltantes) + len(por_confirmar)) + "</div><div class='etiqueta'>Faltantes por revisar</div></div>"
    "<div class='metrica'><div class='valor'>" + str(len(en_riesgo)) + "</div><div class='etiqueta'>Cursos en riesgo</div></div>"
    "<div class='metrica'><div class='valor'>" + str(aprendizaje["racha"]) + " 🔥</div><div class='etiqueta'>Días seguidos estudiando</div></div>"
    "</div>",
    unsafe_allow_html=True,
)

(pestana_hoy, pestana_calendario, pestana_plan, pestana_puntos, pestana_faltantes,
 pestana_anuncios, pestana_estudio, pestana_yo) = st.tabs(
    ["🌷 Hoy", "📆 Calendario", "🗓️ Mi plan", "🎯 Mis puntos", "⚠️ Faltantes", "📣 Anuncios", "📖 Mi estudio", "💗 Sobre mí"]
)

# ======================= HOY =======================

with pestana_hoy:
    izquierda, derecha = st.columns([3, 2], gap="large")
    with izquierda:
        st.markdown("### Tus prioridades")
        st.caption("Por fecha de entrega y, el mismo día, por los puntos netos que valen.")
        primeras = lista_prioridades[:6]
        if not primeras:
            st.markdown("<div class='vacio'>🎀 Nada pendiente por ahora. ¡Disfruta tu tiempo libre!</div>", unsafe_allow_html=True)
        for tarea in primeras:
            st.markdown(tarjeta_tarea(tarea, colores.get(tarea["curso"], "#E0457B")), unsafe_allow_html=True)
            if st.button("✓ Ya la hice", key="hecha_hoy_" + str(tarea["id"])):
                perfil_actual["hechas"].append(tarea["id"])
                guardar_y_recargar(perfil_actual)

    with derecha:
        proximas_24 = [c for c in lista_citas if c["fecha"] in (hoy.isoformat(), (hoy + datetime.timedelta(days=1)).isoformat())]
        if proximas_24:
            st.markdown("### 💜 Tus citas")
            for cita in sorted(proximas_24, key=lambda c: (c["fecha"], c.get("hora") or "99")):
                cuando = "Hoy" if cita["fecha"] == hoy.isoformat() else "Mañana"
                st.markdown(
                    "<div class='bloque' style='--color:#9C4DCC'><div class='texto'>💜 <b>" + escapar(cita["titulo"])
                    + "</b><br><small>" + cuando + "</small></div><div class='horas'>"
                    + escapar(cita.get("hora") or "todo el día") + "</div></div>", unsafe_allow_html=True)

        st.markdown("### Tu plan de hoy")
        st.caption(horas_texto(plan_hoy["capacidad"]) + " h libres según tu horario")
        if not plan_hoy["bloques"]:
            st.markdown("<div class='vacio'>Hoy no hay nada planeado. Descansa o adelanta algo 💗</div>", unsafe_allow_html=True)
        for bloque in plan_hoy["bloques"]:
            st.markdown(bloque_html(bloque, colores.get(bloque["curso"], "#E0457B")), unsafe_allow_html=True)

        st.markdown("### Tus puntos de un vistazo")
        for curso in cursos_vista:
            resumen = puntos_por_curso[curso["id"]]
            if curso.get("sin_notas"):
                st.markdown(
                    "<div class='bloque' style='--color:" + colores.get(curso["nombre"], "#E0457B") + "'>"
                    "<div class='texto'><b>" + escapar(curso["nombre"]) + "</b><br><small>toca el botón en Canvas para ver tus puntos</small></div></div>",
                    unsafe_allow_html=True)
                continue
            if resumen["falta"] == 0:
                texto = "ya lo ganaste 🎉"
            else:
                texto = "llevas " + str(round(resumen["ganados"], 1)) + " · te faltan <b>" + str(round(resumen["falta"], 1)) + "</b> para ganar"
            st.markdown(
                "<div class='bloque' style='--color:" + colores.get(curso["nombre"], "#E0457B") + "'>"
                "<div class='texto'><b>" + escapar(curso["nombre"]) + "</b><br><small>" + texto + "</small></div>"
                "<div>" + chip_situacion(resumen["situacion"]) + "</div></div>",
                unsafe_allow_html=True,
            )

        st.markdown("### Último anuncio")
        if anuncios:
            ultimo = anuncios[0]
            st.markdown(
                "<div class='tarjeta' style='--color:" + colores.get(ultimo["curso"], "#E0457B") + "'>"
                "<div class='curso'>" + escapar(ultimo["curso"]) + "</div>"
                "<div class='nombre'>" + escapar(ultimo["titulo"]) + "</div>"
                "<div class='detalle'>" + escapar(ultimo["mensaje"][:180]) + "</div></div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown("<div class='vacio'>Sin anuncios recientes.</div>", unsafe_allow_html=True)

# ======================= MI PLAN =======================

with pestana_plan:
    st.markdown("### Tu plan de estudio y tareas")
    st.caption("Adelanta tus tareas lo más posible y reparte el estudio de cada parcial en varios días, "
               "sin pasarte de tus horas libres (cámbialas en “Sobre mí”).")

    for alerta in plan["alertas"]:
        st.markdown("<div class='alerta'>⚠️ " + escapar(alerta) + "</div>", unsafe_allow_html=True)

    etiquetas = [DIAS[d["fecha"].weekday()][:3].capitalize() + " " + str(d["fecha"].day) for d in plan["dias"]]
    figura = go.Figure()
    for curso in cursos_vista:
        horas = [sum(b["horas"] for b in d["bloques"] if b["curso"] == curso["nombre"]) for d in plan["dias"]]
        if sum(horas) > 0:
            figura.add_trace(go.Bar(x=etiquetas, y=horas, name=curso["nombre"],
                                    marker_color=colores.get(curso["nombre"]),
                                    hovertemplate=curso["nombre"] + ": %{y} h<extra></extra>"))
    figura.add_trace(go.Scatter(x=etiquetas, y=[d["capacidad"] for d in plan["dias"]], mode="markers",
                                name="Horas libres",
                                marker=dict(symbol="line-ew-open", size=26, color="#4A1F35", line=dict(width=2)),
                                hovertemplate="Libres: %{y} h<extra></extra>"))
    figura.update_layout(barmode="stack", height=300, margin=dict(l=10, r=10, t=10, b=10),
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         yaxis=dict(title="horas", gridcolor="#F8D3E1"), font=FUENTE,
                         legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(figura, width="stretch", config={"displayModeBar": False})

    for dia_plan in plan["dias"]:
        if not dia_plan["bloques"]:
            continue
        st.markdown(
            "<div class='dia'>" + titulo_de_dia(dia_plan["fecha"], hoy) + " <small>· "
            + horas_texto(dia_plan["usado"]) + " h de " + horas_texto(dia_plan["capacidad"]) + " h libres</small></div>",
            unsafe_allow_html=True,
        )
        for bloque in dia_plan["bloques"]:
            st.markdown(bloque_html(bloque, colores.get(bloque["curso"], "#E0457B")), unsafe_allow_html=True)

    with st.expander("¿Cuántas horas calculé para cada cosa?"):
        filas = []
        for actividad in sorted(plan["actividades"], key=lambda a: a["entrega"]):
            filas.append({
                "Curso": actividad["curso"], "Actividad": actividad["nombre"],
                "Tipo": NOMBRES_TIPO[actividad["tipo"]],
                "Horas estimadas": actividad["horas_total"],
                "Ya trabajadas": actividad["horas_hechas"],
                "De dónde sale": actividad["origen"],
                "Entrega": fecha_bonita(actividad["entrega"]),
            })
        if filas:
            st.dataframe(filas, hide_index=True, width="stretch")
        st.caption("“Estimado inicial” usa tus horas base y la dificultad del curso. Cuando registras sesiones "
                   "en “Mi estudio”, cambia a lo que realmente te toma.")

    st.markdown("### Mis pendientes personales")
    st.caption("Para lo que no está en Canvas: imprimir, reuniones de grupo, trámites.")
    with st.form("nuevo_pendiente", clear_on_submit=True):
        columna_texto, columna_fecha, columna_boton = st.columns([4, 2, 1])
        texto = columna_texto.text_input("Pendiente", placeholder="Ej. imprimir reporte de laboratorio")
        fecha = columna_fecha.date_input("Para", value=hoy)
        agregar = columna_boton.form_submit_button("Agregar")
        if agregar and texto.strip():
            perfil_actual["pendientes_personales"].append({"texto": texto.strip(), "fecha": fecha.isoformat(), "hecho": False})
            guardar_y_recargar(perfil_actual)
    personales = perfil_actual["pendientes_personales"]
    hubo_cambio = False
    for indice, pendiente in enumerate(sorted(personales, key=lambda p: (p["hecho"], p["fecha"]))):
        marcado = st.checkbox(pendiente["texto"] + "  ·  " + pendiente["fecha"], value=pendiente["hecho"],
                              key="personal" + str(indice) + pendiente["texto"])
        if marcado != pendiente["hecho"]:
            pendiente["hecho"] = marcado
            hubo_cambio = True
    if hubo_cambio:
        guardar_y_recargar(perfil_actual)
    if any(p["hecho"] for p in personales):
        if st.button("🧹 Borrar los ya hechos"):
            perfil_actual["pendientes_personales"] = [p for p in personales if not p["hecho"]]
            guardar_y_recargar(perfil_actual)

# ======================= MIS PUNTOS =======================

with pestana_puntos:
    st.markdown("### Tus puntos netos reales")
    cursos_con_notas = [c for c in cursos_vista if not c.get("sin_notas")]
    sin_notas = [c["nombre"] for c in cursos_vista if c.get("sin_notas")]
    if sin_notas:
        st.markdown("<div class='alerta'>🎯 Aún no tengo las notas de: <b>" + escapar(", ".join(sin_notas))
                    + "</b>. Toca el botón <b>🌸 Actualizar Canvas Rosa</b> estando en Canvas (instrucciones en “Sobre mí”).</div>",
                    unsafe_allow_html=True)
    if datos_canvas.get("captura_fecha") and modo != "token":
        st.caption("Notas leídas de Canvas el " + datos_canvas["captura_fecha"].strftime("%d/%m a las %H:%M")
                   + ". Para actualizarlas, toca el botón en Canvas.")
    st.markdown(
        "<div class='aprendi'>💡 <b>¿Por qué no coincide con el % de Canvas?</b> Canvas calcula tu porcentaje "
        "<i>solo sobre lo que ya calificaron</i>. Aquí cuento tus <b>puntos netos sobre 100</b>: lo que ya ganaste, "
        "lo que ya no puedes recuperar y lo que todavía está en juego, incluso exámenes que Canvas aún no publica.</div>",
        unsafe_allow_html=True,
    )

    nombres = [c["nombre"] for c in cursos_con_notas]
    figura = go.Figure()
    figura.add_trace(go.Bar(y=nombres, x=[puntos_por_curso[c["id"]]["ganados"] for c in cursos_con_notas],
                            orientation="h", name="Ganados", marker_color="#E0457B",
                            hovertemplate="Ganados: %{x:.1f}<extra></extra>"))
    figura.add_trace(go.Bar(y=nombres, x=[puntos_por_curso[c["id"]]["perdidos"] for c in cursos_con_notas],
                            orientation="h", name="Perdidos", marker_color="#BFA7B3",
                            hovertemplate="Perdidos: %{x:.1f}<extra></extra>"))
    figura.add_trace(go.Bar(y=nombres, x=[puntos_por_curso[c["id"]]["en_juego"] for c in cursos_con_notas],
                            orientation="h", name="En juego", marker_color="#FBD3E2",
                            hovertemplate="En juego: %{x:.1f}<extra></extra>"))
    figura.add_trace(go.Scatter(y=nombres, x=[puntos_por_curso[c["id"]]["nota_aprobar"] for c in cursos_con_notas],
                                mode="markers", name="Para ganar",
                                marker=dict(symbol="line-ns-open", size=30, color="#4A1F35", line=dict(width=3)),
                                hovertemplate="Para ganar: %{x}<extra></extra>"))
    figura.update_layout(barmode="stack", height=90 + 52 * len(nombres), margin=dict(l=10, r=10, t=10, b=10),
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         xaxis=dict(range=[0, 100], title="puntos netos", gridcolor="#F8D3E1"),
                         font=FUENTE, legend=dict(orientation="h", y=-0.35))
    st.plotly_chart(figura, width="stretch", config={"displayModeBar": False})

    for curso in cursos_con_notas:
        resumen = puntos_por_curso[curso["id"]]
        color = colores.get(curso["nombre"], "#E0457B")
        if resumen["falta"] == 0:
            consejo = "🎉 Ya tienes los puntos para ganar. Lo que sigue es para subir tu nota."
        elif resumen["necesitas_pct"] is None:
            consejo = ("Con lo que queda en juego ya no se alcanzan los " + horas_texto(resumen["nota_aprobar"])
                       + " pts. Habla con tu catedrático/a sobre opciones (reposición, puntos extra, retiro).")
        else:
            consejo = ("Necesitas sacar en promedio <b>" + str(resumen["necesitas_pct"])
                       + "%</b> de lo que falta para ganar.")
        texto_canvas = ""
        if resumen["porcentaje_canvas"] is not None:
            texto_canvas = ("<div class='nota-canvas'>Canvas te muestra <b>" + str(round(resumen["porcentaje_canvas"], 1))
                            + "%</b>: es tu rendimiento en lo ya calificado, no los puntos que llevas del curso.</div>")
        ceros = ""
        if resumen["ceros"]:
            ceros = "<div class='leyenda'>🔴 Ceros: " + ", ".join(escapar(t["nombre"]) for t in resumen["ceros"]) + "</div>"
        st.markdown(
            "<div class='puntos' style='--color:" + color + "'>"
            "<div class='encabezado'><span class='nombre-curso'>" + escapar(curso["nombre"]) + "</span>"
            + chip_situacion(resumen["situacion"]) + "</div>"
            "<div class='cifras'>"
            "<div class='cifra'><b>" + str(round(resumen["ganados"], 1)) + "</b><span>puntos netos que llevas</span></div>"
            "<div class='cifra'><b>" + str(round(resumen["falta"], 1)) + "</b><span>te faltan para ganar (" + horas_texto(resumen["nota_aprobar"]) + ")</span></div>"
            "<div class='cifra'><b>" + str(round(resumen["en_juego"], 1)) + "</b><span>quedan en juego</span></div>"
            "<div class='cifra'><b>" + str(round(resumen["perdidos"], 1)) + "</b><span>ya perdidos</span></div>"
            "</div>"
            "<div class='barra'><div class='ganado' style='width:" + str(round(resumen["ganados"], 2)) + "%'></div>"
            "<div class='perdido' style='width:" + str(round(resumen["perdidos"], 2)) + "%'></div>"
            "<div class='meta' style='left:" + str(resumen["nota_aprobar"]) + "%'></div></div>"
            "<div class='leyenda'>Máximo que aún puedes alcanzar: <b>" + str(round(resumen["maximo"], 1)) + "</b> pts · " + consejo + "</div>"
            + texto_canvas + ceros + "</div>",
            unsafe_allow_html=True,
        )
        with st.expander("Ver el detalle de " + curso["nombre"]):
            filas = []
            for fila in resumen["detalle"]:
                filas.append({"Rubro": fila["grupo"], "Vale": round(fila["peso"], 1),
                              "Ganados": round(fila["ganados"], 2), "Perdidos": round(fila["perdidos"], 2),
                              "En juego": round(fila["en_juego"], 2), "Actividades en Canvas": fila["tareas"]})
            st.markdown("**Por rubro**")
            st.dataframe(filas, hide_index=True, width="stretch")

            calificadas = []
            for tarea in tareas:
                if tarea["curso_id"] == curso["id"] and tarea["estado"] == "calificada" and tarea["puntos"]:
                    valor = canvas_api.valor_neto(tarea, tareas, curso)
                    calificadas.append({
                        "Actividad": tarea["nombre"], "Rubro": tarea["grupo"],
                        "Nota en Canvas": str(round(tarea["puntaje"], 1)) + " / " + str(round(tarea["puntos"], 1)),
                        "Puntos netos ganados": round(tarea["puntaje"] / tarea["puntos"] * valor, 2),
                        "Valía": round(valor, 2),
                    })
            if calificadas:
                st.markdown("**Lo ya calificado**")
                st.dataframe(calificadas, hide_index=True, width="stretch")

            proximas = [t for t in canvas_api.prioridades([curso], tareas, dias=60, hechas=hechas) if t["horas_restantes"] >= 0]
            proximas.sort(key=lambda t: -t["valor_neto"])
            if proximas:
                st.markdown("**Dónde ganar los puntos que faltan**")
                for tarea in proximas[:5]:
                    st.markdown(tarjeta_tarea(tarea, color), unsafe_allow_html=True)
            st.caption("¿El catedrático usa ponderaciones distintas a las de Canvas? Corrígelas en “Sobre mí”.")

# ======================= CALENDARIO =======================

COLOR_CITA = "#9C4DCC"
COLOR_EVENTO = "#3FA7A0"


def cosas_del_dia(dia):
    """Entregas, eventos de curso y citas de un día, ordenados por hora."""
    cosas = []
    for tarea in tareas:
        if tarea["fecha_entrega"] is None or tarea["estado"] == "excusada" or tarea["fecha_entrega"].date() != dia:
            continue
        hecha = tarea["id"] in hechas or tarea["estado"] in ("entregada", "calificada")
        cosas.append({"tipo": "entrega", "hora": tarea["fecha_entrega"].strftime("%H:%M"), "titulo": tarea["nombre"],
                      "detalle": tarea["curso"], "color": colores.get(tarea["curso"], "#E0457B"), "hecha": hecha,
                      "url": tarea["url"], "id": tarea["id"]})
    for evento in eventos_curso:
        if evento["inicio"].date() != dia:
            continue
        cosas.append({"tipo": "evento", "hora": "" if evento["todo_el_dia"] else evento["inicio"].strftime("%H:%M"),
                      "titulo": evento["titulo"], "detalle": evento["curso"] + (" · " + evento["lugar"] if evento["lugar"] else ""),
                      "color": COLOR_EVENTO, "hecha": False, "url": evento["url"], "id": evento["id"]})
    for cita in lista_citas:
        if cita["fecha"] != dia.isoformat():
            continue
        cosas.append({"tipo": "cita", "hora": cita.get("hora", ""), "titulo": cita["titulo"],
                      "detalle": "Cita personal" + (" · " + cita["notas"] if cita.get("notas") else ""),
                      "color": COLOR_CITA, "hecha": False, "url": "", "id": cita["id"]})
    cosas.sort(key=lambda c: c["hora"] or "99:99")
    return cosas


ICONOS_TIPO = {"entrega": "📝", "evento": "🏫", "cita": "💜"}

with pestana_calendario:
    st.markdown("""
<style>
.cal-encabezado { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; margin-bottom: 6px;
  color: #8A5A72; font-weight: 700; font-size: .8rem; text-align: center; }
.cal { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; }
.celda { background: white; border: 1px solid #F8D3E1; border-radius: 14px; min-height: 96px; padding: 6px 6px 4px 6px;
  overflow: hidden; }
.celda.otro-mes { opacity: .35; }
.celda.hoy { border: 2px solid #E0457B; box-shadow: 0 6px 16px -10px rgba(224,69,123,.7); }
.celda .num { font-family: 'Fraunces', serif; font-weight: 700; color: #4A1F35; font-size: .95rem; }
.celda.hoy .num { color: #E0457B; }
.item { font-size: .72rem; line-height: 1.25; margin-top: 3px; padding: 2px 6px; border-radius: 8px; color: white;
  background: var(--color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.item.hecha { opacity: .45; text-decoration: line-through; }
.mas { font-size: .7rem; color: #8A5A72; margin-top: 2px; }
.puntitos { display: none; }
.puntito { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: var(--color); margin: 1px; }
@media (max-width: 700px) {
  .celda { min-height: 54px; padding: 4px; border-radius: 10px; }
  .item, .mas { display: none; }
  .puntitos { display: block; }
}
.leyenda-cal span { display: inline-block; margin-right: 14px; font-size: .85rem; color: #7A5468; }
.leyenda-cal i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; }
</style>
""", unsafe_allow_html=True)

    if "mes_vista" not in st.session_state:
        st.session_state["mes_vista"] = (hoy.year, hoy.month)
    año_vista, mes_vista = st.session_state["mes_vista"]

    st.markdown("""<style>
.st-key-navegacion_mes [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 8px; }
.st-key-navegacion_mes [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; }
.st-key-navegacion_mes h3 { font-size: clamp(1.05rem, 4.5vw, 1.7rem) !important; white-space: nowrap; }
</style>""", unsafe_allow_html=True)
    navegacion = st.container(key="navegacion_mes")
    columna_atras, columna_titulo, columna_hoy, columna_adelante = navegacion.columns([1, 4, 1.4, 1], vertical_alignment="center")
    if columna_atras.button("◀", key="mes_atras", width="stretch"):
        st.session_state["mes_vista"] = (año_vista - 1, 12) if mes_vista == 1 else (año_vista, mes_vista - 1)
        st.rerun()
    if columna_adelante.button("▶", key="mes_adelante", width="stretch"):
        st.session_state["mes_vista"] = (año_vista + 1, 1) if mes_vista == 12 else (año_vista, mes_vista + 1)
        st.rerun()
    if columna_hoy.button("Hoy", key="mes_hoy", width="stretch"):
        st.session_state["mes_vista"] = (hoy.year, hoy.month)
        st.rerun()
    columna_titulo.markdown("<h3 style='margin:0;text-align:center'>" + MESES[mes_vista - 1].capitalize() + " "
                            + str(año_vista) + "</h3>", unsafe_allow_html=True)

    primero = datetime.date(año_vista, mes_vista, 1)
    inicio_grilla = primero - datetime.timedelta(days=primero.weekday())
    celdas = []
    for numero in range(42):
        dia = inicio_grilla + datetime.timedelta(days=numero)
        if numero == 35 and dia.month != mes_vista:
            break
        cosas = cosas_del_dia(dia)
        clases = "celda"
        if dia.month != mes_vista:
            clases = clases + " otro-mes"
        if dia == hoy:
            clases = clases + " hoy"
        contenido = "<div class='num'>" + str(dia.day) + "</div>"
        for cosa in cosas[:3]:
            texto = (cosa["hora"] + " " if cosa["hora"] else "") + cosa["titulo"]
            contenido = (contenido + "<div class='item" + (" hecha" if cosa["hecha"] else "") + "' style='--color:"
                         + cosa["color"] + "' title='" + escapar(texto) + "'>" + ICONOS_TIPO[cosa["tipo"]] + " "
                         + escapar(texto) + "</div>")
        if len(cosas) > 3:
            contenido = contenido + "<div class='mas'>+" + str(len(cosas) - 3) + " más</div>"
        if cosas:
            contenido = (contenido + "<div class='puntitos'>" + "".join(
                "<span class='puntito' style='--color:" + c["color"] + "'></span>" for c in cosas[:6]) + "</div>")
        celdas.append("<div class='" + clases + "'>" + contenido + "</div>")

    st.markdown("<div class='cal-encabezado'>" + "".join("<div>" + d[:3].capitalize() + "</div>" for d in DIAS)
                + "</div><div class='cal'>" + "".join(celdas) + "</div>"
                "<div class='leyenda-cal' style='margin-top:10px'><span><i style='background:#E0457B'></i>Entregas (color del curso)</span>"
                "<span><i style='background:" + COLOR_EVENTO + "'></i>Eventos de clase</span>"
                "<span><i style='background:" + COLOR_CITA + "'></i>Tus citas</span></div>",
                unsafe_allow_html=True)

    columna_dia, columna_citas = st.columns([3, 2], gap="large")
    with columna_dia:
        st.markdown("### Ver un día")
        dia_elegido = st.date_input("Día", value=hoy, format="DD/MM/YYYY", label_visibility="collapsed")
        cosas = cosas_del_dia(dia_elegido)
        st.markdown("<div class='dia'>" + titulo_de_dia(dia_elegido, hoy) + "</div>", unsafe_allow_html=True)
        if not cosas:
            st.markdown("<div class='vacio'>Nada este día 🎀</div>", unsafe_allow_html=True)
        for cosa in cosas:
            enlace = ""
            if cosa["url"]:
                enlace = " · <a href='" + escapar(cosa["url"]) + "' target='_blank'>Abrir ↗</a>"
            estado_texto = " · ✓ entregada" if cosa["hecha"] else ""
            st.markdown(
                "<div class='bloque' style='--color:" + cosa["color"] + "'><div class='texto'>"
                + ICONOS_TIPO[cosa["tipo"]] + " <b>" + escapar(cosa["titulo"]) + "</b><br><small>"
                + escapar(cosa["detalle"]) + estado_texto + enlace + "</small></div>"
                "<div class='horas'>" + escapar(cosa["hora"] or "todo el día") + "</div></div>",
                unsafe_allow_html=True,
            )

    with columna_citas:
        st.markdown("### 💜 Agregar una cita")
        st.caption("Escríbela como me la dirías: “viernes 5 dentista 3pm”, “mañana reunión de grupo a las 10”, “12/12 cumpleaños de una amiga”.")
        with st.form("cita_rapida", clear_on_submit=True):
            frase_cita = st.text_input("Tu cita", placeholder="Ej. el martes tengo cita con el doctor a las 4",
                                       label_visibility="collapsed")
            if st.form_submit_button("Entender ✨", type="primary"):
                entendida = modulo_citas.interpretar(frase_cita, hoy) if frase_cita.strip() else None
                if entendida is None:
                    st.session_state["cita_propuesta"] = None
                    st.session_state["cita_error"] = "No encontré la fecha. Prueba con “mañana”, “viernes”, “el 5” o “12/12”."
                else:
                    st.session_state["cita_propuesta"] = entendida
                    st.session_state["cita_error"] = None
        if st.session_state.get("cita_error"):
            st.warning(st.session_state["cita_error"])
        propuesta = st.session_state.get("cita_propuesta")
        if propuesta:
            texto_hora = propuesta["hora"] or "todo el día"
            st.markdown("<div class='aprendi'>Entendí: <b>" + escapar(propuesta["titulo"]) + "</b><br>📅 "
                        + fecha_bonita(propuesta["fecha"], con_hora=False) + " · 🕒 " + escapar(texto_hora) + "</div>",
                        unsafe_allow_html=True)
            columna_si, columna_no = st.columns(2)
            if columna_si.button("✓ Guardar", key="guardar_propuesta", type="primary", width="stretch"):
                perfil_actual["citas"] = [c for c in lista_citas if not c.get("demo")]
                perfil_actual["citas"].append(modulo_citas.nueva(propuesta["titulo"], propuesta["fecha"], propuesta["hora"]))
                st.session_state["cita_propuesta"] = None
                guardar_y_recargar(perfil_actual)
            if columna_no.button("Corregir", key="corregir_propuesta", width="stretch"):
                st.session_state["cita_manual"] = propuesta
                st.session_state["cita_propuesta"] = None
                st.rerun()

        manual = st.session_state.get("cita_manual") or {}
        with st.expander("✏️ Agregar o corregir a mano", expanded=bool(manual)):
            with st.form("cita_manual_form"):
                titulo_cita = st.text_input("Qué", value=manual.get("titulo", ""))
                columna_a, columna_b = st.columns(2)
                fecha_cita = columna_a.date_input("Día", value=manual.get("fecha", hoy), format="DD/MM/YYYY")
                todo_el_dia = columna_b.checkbox("Todo el día", value=not manual.get("hora"))
                hora_inicial = datetime.time(15, 0)
                if manual.get("hora"):
                    partes = manual["hora"].split(":")
                    hora_inicial = datetime.time(int(partes[0]), int(partes[1]))
                hora_cita = columna_b.time_input("Hora", value=hora_inicial, step=900)
                duracion_cita = columna_a.number_input("Duración (horas)", 0.25, 12.0, 1.0, 0.25)
                aviso_cita = st.selectbox("Avisarme antes", [1, 2, 3, 24], index=1,
                                          format_func=lambda h: str(h) + (" hora" if h == 1 else " horas"))
                notas_cita = st.text_input("Notas (opcional)")
                if st.form_submit_button("Guardar cita", type="primary"):
                    if titulo_cita.strip():
                        perfil_actual["citas"] = [c for c in lista_citas if not c.get("demo")]
                        perfil_actual["citas"].append(modulo_citas.nueva(
                            titulo_cita, fecha_cita, None if todo_el_dia else hora_cita.strftime("%H:%M"),
                            duracion_cita, notas_cita, aviso_cita))
                        st.session_state["cita_manual"] = None
                        guardar_y_recargar(perfil_actual)
                    else:
                        st.warning("Escribe qué es la cita.")

        st.markdown("### Tus próximas citas")
        proximas_citas = sorted([c for c in lista_citas if c["fecha"] >= hoy.isoformat()],
                                key=lambda c: (c["fecha"], c.get("hora") or "99"))
        if es_demo and any(c.get("demo") for c in lista_citas):
            st.caption("Estas son de ejemplo; desaparecen cuando guardes la primera tuya.")
        if not proximas_citas:
            st.markdown("<div class='vacio'>No tienes citas próximas.</div>", unsafe_allow_html=True)
        for cita in proximas_citas[:10]:
            columna_texto, columna_borrar = st.columns([5, 1])
            columna_texto.markdown(
                "<div class='bloque' style='--color:" + COLOR_CITA + "'><div class='texto'>💜 <b>" + escapar(cita["titulo"])
                + "</b><br><small>" + fecha_bonita(datetime.date.fromisoformat(cita["fecha"]), con_hora=False)
                + (" · " + escapar(cita["hora"]) if cita.get("hora") else " · todo el día") + "</small></div></div>",
                unsafe_allow_html=True)
            if columna_borrar.button("🗑️", key="borrar_cita_" + cita["id"], help="Borrar esta cita"):
                perfil_actual["citas"] = [c for c in lista_citas if c["id"] != cita["id"] and not c.get("demo")]
                guardar_y_recargar(perfil_actual)

    st.markdown("### 📝 Próximas entregas")
    futuras = [t for t in lista_prioridades if t["horas_restantes"] >= 0]
    futuras.sort(key=lambda t: t["fecha_entrega"])
    if not futuras:
        st.markdown("<div class='vacio'>No hay entregas en los próximos " + str(dias_vista) + " días.</div>", unsafe_allow_html=True)
    dia_actual = None
    for tarea in futuras:
        dia = tarea["fecha_entrega"].date()
        if dia != dia_actual:
            dia_actual = dia
            st.markdown("<div class='dia'>" + titulo_de_dia(dia, hoy) + "</div>", unsafe_allow_html=True)
        st.markdown(tarjeta_tarea(tarea, colores.get(tarea["curso"], "#E0457B")), unsafe_allow_html=True)

# ======================= FALTANTES =======================

with pestana_faltantes:
    st.markdown("### Tareas que se te pasaron")
    st.caption("Para que ninguna se quede sin revisar. Pregúntale a tu catedrático/a si alguna todavía se puede entregar tarde o reponer.")
    if modo == "calendario" and not datos_canvas.get("captura_fecha"):
        st.markdown("<div class='aprendi'>🎯 Para saber cuáles marcó Canvas como <b>faltantes</b> y cuántos puntos te costaron, "
                    "toca el botón <b>🌸 Actualizar Canvas Rosa</b> estando en Canvas (instrucciones en “Sobre mí”).</div>",
                    unsafe_allow_html=True)

    def valor_de(tarea):
        curso_tarea = next((c for c in cursos if c["id"] == tarea["curso_id"]), None)
        return canvas_api.valor_neto(tarea, tareas, curso_tarea)

    perdidos_faltantes = sum(valor_de(t) for t in faltantes)
    perdidos_ceros = sum(valor_de(t) for t in ceros)
    st.markdown(
        "<div class='metricas'>"
        "<div class='metrica'><div class='valor'>" + str(len(faltantes)) + "</div><div class='etiqueta'>Faltantes o atrasadas</div></div>"
        "<div class='metrica'><div class='valor'>" + str(len(ceros)) + "</div><div class='etiqueta'>Calificadas con cero</div></div>"
        "<div class='metrica'><div class='valor'>" + str(round(perdidos_faltantes + perdidos_ceros, 1)) + "</div><div class='etiqueta'>Puntos netos en juego por esto</div></div>"
        "<div class='metrica'><div class='valor'>" + str(len(por_confirmar)) + "</div><div class='etiqueta'>Por confirmar</div></div>"
        "</div>", unsafe_allow_html=True)

    def tarjeta_faltante(tarea, etiqueta, clase):
        valor = valor_de(tarea)
        texto_valor = ("Vale " + str(round(valor, 1)) + " pts netos") if valor else "Valor desconocido"
        return (
            "<div class='tarjeta' style='--color:" + colores.get(tarea["curso"], "#E0457B") + "'>"
            "<div class='curso'>" + escapar(tarea["curso"]) + " · " + escapar(tarea["grupo"]) + "</div>"
            "<div class='nombre'>" + escapar(tarea["nombre"]) + "</div>"
            "<span class='chip " + clase + "'>" + etiqueta + "</span><span class='chip chip-peso'>" + texto_valor + "</span>"
            "<div class='detalle' style='margin-top:8px'>📅 Vencía " + fecha_bonita(tarea["fecha_entrega"])
            + " · <a href='" + escapar(tarea["url"]) + "' target='_blank'>Abrir en Canvas ↗</a></div></div>"
        )

    if por_confirmar:
        st.markdown("<div class='dia'>🤔 ¿Las entregaste?</div>", unsafe_allow_html=True)
        st.caption("Ya pasó su fecha y aún no sé si las entregaste. Al tocar el botón en Canvas se aclaran solas.")
        for tarea in sorted(por_confirmar, key=lambda t: t["fecha_entrega"], reverse=True):
            st.markdown(tarjeta_faltante(tarea, "Por confirmar", "chip-pronto"), unsafe_allow_html=True)
            columna_si, columna_no, _ = st.columns([1.3, 1.3, 3])
            if columna_si.button("✓ Sí la entregué", key="si_" + str(tarea["id"])):
                perfil_actual["hechas"].append(tarea["id"])
                guardar_y_recargar(perfil_actual)
            if columna_no.button("✗ No la entregué", key="no_" + str(tarea["id"])):
                perfil_actual.setdefault("confirmadas_no_entregadas", []).append(tarea["id"])
                guardar_y_recargar(perfil_actual)

    st.markdown("<div class='dia'>⚠️ Faltantes y atrasadas</div>", unsafe_allow_html=True)
    if not faltantes:
        st.markdown("<div class='vacio'>🎉 No tienes tareas faltantes. ¡Así se hace!</div>", unsafe_allow_html=True)
    for tarea in sorted(faltantes, key=lambda t: -valor_de(t)):
        if tarea["estado"] == "faltante":
            etiqueta, clase = "Canvas la marca como faltante", "chip-riesgo"
        elif tarea["estado"] == "atrasada":
            etiqueta, clase = "Atrasada sin entregar", "chip-atrasada"
        else:
            etiqueta, clase = "No entregada", "chip-riesgo"
        st.markdown(tarjeta_faltante(tarea, etiqueta, clase), unsafe_allow_html=True)
        if st.button("✓ Ya la entregué", key="ya_" + str(tarea["id"])):
            perfil_actual["hechas"].append(tarea["id"])
            guardar_y_recargar(perfil_actual)

    if ceros:
        st.markdown("<div class='dia'>🔴 Calificadas con cero</div>", unsafe_allow_html=True)
        for tarea in sorted(ceros, key=lambda t: -valor_de(t)):
            st.markdown(tarjeta_faltante(tarea, "Cero", "chip-riesgo"), unsafe_allow_html=True)

# ======================= ANUNCIOS =======================

with pestana_anuncios:
    st.markdown("### Anuncios recientes")
    if not anuncios:
        st.markdown("<div class='vacio'>Sin anuncios en los últimos 30 días.</div>", unsafe_allow_html=True)
    for anuncio in anuncios:
        nuevo = ""
        if anuncio["fecha"] and (momento - anuncio["fecha"]).days < 3:
            nuevo = "<span class='chip chip-nuevo'>Nuevo</span>"
        st.markdown(
            "<div class='tarjeta' style='--color:" + colores.get(anuncio["curso"], "#E0457B") + "'>"
            "<div class='curso'>" + escapar(anuncio["curso"]) + "</div>"
            "<div class='nombre'>" + nuevo + escapar(anuncio["titulo"]) + "</div>"
            "<div class='detalle'>" + escapar(anuncio["mensaje"][:400]) + "</div>"
            "<div class='detalle' style='margin-top:8px'>🗓️ " + fecha_bonita(anuncio["fecha"]) + " · "
            + escapar(anuncio["autor"]) + " · <a href='" + escapar(anuncio["url"]) + "' target='_blank'>Ver completo ↗</a></div></div>",
            unsafe_allow_html=True,
        )

# ======================= MI ESTUDIO =======================

with pestana_estudio:
    columna_crono, columna_datos = st.columns([2, 3], gap="large")

    with columna_crono:
        st.markdown("### ⏱️ Cronómetro de estudio")
        sesion = perfil_actual.get("sesion_activa")
        if sesion is None:
            curso_elegido = st.selectbox("¿Qué curso?", cursos, format_func=lambda c: c["nombre"], key="crono_curso")
            opciones = [None] + [t for t in tareas_todas if t["curso_id"] == curso_elegido["id"]
                                 and t["estado"] in ("pendiente", "atrasada", "faltante") and t["id"] not in hechas]
            actividad = st.selectbox(
                "¿Para qué?", opciones, key="crono_actividad",
                format_func=lambda t: "Repaso general" if t is None else t["nombre"] + " · " + NOMBRES_TIPO[modulo_perfil.tipo_de_tarea(t)])
            if st.button("▶ Empezar a estudiar", type="primary", width="stretch"):
                perfil_actual["sesion_activa"] = {
                    "inicio": canvas_api.ahora().isoformat(), "curso_id": curso_elegido["id"],
                    "curso": curso_elegido["nombre"], "tarea_id": actividad["id"] if actividad else None,
                    "actividad": actividad["nombre"] if actividad else "Repaso general",
                }
                guardar_y_recargar(perfil_actual)
        else:
            inicio = datetime.datetime.fromisoformat(sesion["inicio"])
            minutos = max(1, round((canvas_api.ahora() - inicio).total_seconds() / 60))
            st.markdown("<div class='aprendi'>Estudiando <b>" + escapar(sesion["actividad"]) + "</b><br><small>"
                        + escapar(sesion["curso"]) + "</small></div>", unsafe_allow_html=True)
            componentes.html(
                "<div id='reloj' style=\"font-family:Georgia,serif;font-size:54px;color:#E0457B;text-align:center\">00:00</div>"
                "<script>const inicio=new Date('" + sesion["inicio"] + "').getTime();"
                "function t(){let s=Math.max(0,Math.floor((Date.now()-inicio)/1000));let h=Math.floor(s/3600);"
                "let m=Math.floor(s%3600/60);let x=s%60;document.getElementById('reloj').textContent="
                "(h?h+':':'')+String(m).padStart(2,'0')+':'+String(x).padStart(2,'0');}"
                "t();setInterval(t,1000);</script>",
                height=80,
            )
            with st.form("terminar_sesion"):
                minutos_final = st.number_input("Minutos estudiados", 1, 600, min(minutos, 600))
                metodo = st.selectbox("¿Cómo estudiaste?", perfil_actual["metodos"])
                concentracion = st.select_slider("¿Qué tal tu concentración?", options=[1, 2, 3, 4, 5], value=3,
                                                 format_func=lambda n: CARITAS[n])
                nota = st.text_input("Algo que quieras recordar (opcional)", placeholder="Ej. me costó la parte de entropía")
                columna_a, columna_b = st.columns(2)
                terminar = columna_a.form_submit_button("■ Terminar y guardar", type="primary")
                cancelar = columna_b.form_submit_button("Cancelar")
            if terminar:
                perfil_actual["registro"].append({
                    "inicio": sesion["inicio"], "minutos": int(minutos_final), "curso_id": sesion["curso_id"],
                    "curso": sesion["curso"], "tarea_id": sesion["tarea_id"], "actividad": sesion["actividad"],
                    "metodo": metodo, "concentracion": concentracion, "nota": nota,
                })
                perfil_actual["sesion_activa"] = None
                guardar_y_recargar(perfil_actual)
            if cancelar:
                perfil_actual["sesion_activa"] = None
                guardar_y_recargar(perfil_actual)

        with st.expander("➕ Registrar una sesión que ya hice"):
            curso_pasado = st.selectbox("Curso", cursos, format_func=lambda c: c["nombre"], key="curso_pasado")
            opciones_pasadas = [None] + [t for t in tareas_todas if t["curso_id"] == curso_pasado["id"]]
            with st.form("sesion_pasada", clear_on_submit=True):
                actividad_pasada = st.selectbox("Actividad", opciones_pasadas,
                                                format_func=lambda t: "Repaso general" if t is None else t["nombre"])
                columna_a, columna_b = st.columns(2)
                fecha_pasada = columna_a.date_input("Día", value=hoy)
                hora_pasada = columna_b.time_input("Hora de inicio", value=datetime.time(15, 0))
                minutos_pasados = st.number_input("Minutos", 5, 600, 60, step=5)
                metodo_pasado = st.selectbox("Método", perfil_actual["metodos"], key="metodo_pasado")
                concentracion_pasada = st.select_slider("Concentración", options=[1, 2, 3, 4, 5], value=3,
                                                        format_func=lambda n: CARITAS[n], key="conc_pasada")
                if st.form_submit_button("Guardar sesión"):
                    inicio = datetime.datetime.combine(fecha_pasada, hora_pasada, tzinfo=canvas_api.zona)
                    perfil_actual["registro"].append({
                        "inicio": inicio.isoformat(), "minutos": int(minutos_pasados),
                        "curso_id": curso_pasado["id"], "curso": curso_pasado["nombre"],
                        "tarea_id": actividad_pasada["id"] if actividad_pasada else None,
                        "actividad": actividad_pasada["nombre"] if actividad_pasada else "Repaso general",
                        "metodo": metodo_pasado, "concentracion": concentracion_pasada, "nota": "",
                    })
                    guardar_y_recargar(perfil_actual)
        st.caption("El cronómetro sigue contando aunque cierres la página; al volver solo presiona “Terminar y guardar”.")

    with columna_datos:
        st.markdown("### Lo que he aprendido de ti")
        if es_demo and any(s.get("demo") for s in perfil_actual["registro"]):
            st.caption("Estos datos son de ejemplo. Con tus sesiones reales, esta sección se vuelve tuya.")
        if aprendizaje["sesiones"] == 0:
            st.markdown("<div class='vacio'>Aún no registras sesiones. Usa el cronómetro y aquí verás cuánto te toma cada cosa, "
                        "a qué hora te concentras mejor y qué método te funciona.</div>", unsafe_allow_html=True)
        else:
            st.markdown(
                "<div class='metricas'>"
                "<div class='metrica'><div class='valor'>" + horas_texto(aprendizaje["horas_semana"]) + " h</div><div class='etiqueta'>Esta semana</div></div>"
                "<div class='metrica'><div class='valor'>" + str(round(aprendizaje["promedio_sesion"] * 60)) + " min</div><div class='etiqueta'>Sesión promedio</div></div>"
                "<div class='metrica'><div class='valor'>" + escapar(aprendizaje["mejor_franja"] or "—") + "</div><div class='etiqueta'>Te concentras mejor</div></div>"
                "<div class='metrica'><div class='valor'>" + str(aprendizaje["sesiones"]) + "</div><div class='etiqueta'>Sesiones</div></div>"
                "</div>",
                unsafe_allow_html=True,
            )
            if aprendizaje["mejor_metodo"]:
                st.markdown("<div class='aprendi'>✨ Te concentras mejor con <b>" + escapar(aprendizaje["mejor_metodo"])
                            + "</b> y en la <b>" + escapar((aprendizaje["mejor_franja"] or "").lower()) + "</b>. "
                            "Deja lo más difícil para ese momento.</div>", unsafe_allow_html=True)

            nombres_cursos = list(aprendizaje["por_curso"].keys())
            figura = go.Figure(go.Bar(
                x=[round(aprendizaje["por_curso"][n], 1) for n in nombres_cursos], y=nombres_cursos, orientation="h",
                marker_color=[colores.get(n, "#E0457B") for n in nombres_cursos],
                hovertemplate="%{y}: %{x} h<extra></extra>"))
            figura.update_layout(title=dict(text="Horas estudiadas por curso", font=dict(size=14)),
                                 height=80 + 40 * len(nombres_cursos), margin=dict(l=10, r=10, t=40, b=10),
                                 paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                 xaxis=dict(gridcolor="#F8D3E1"), font=FUENTE)
            st.plotly_chart(figura, width="stretch", config={"displayModeBar": False})

            filas = []
            for metodo_nombre, valores in aprendizaje["por_metodo"].items():
                filas.append({"Método": metodo_nombre, "Horas": round(valores["horas"], 1),
                              "Concentración promedio (1-5)": round(sum(valores["concentracion"]) / len(valores["concentracion"]), 1)})
            filas.sort(key=lambda f: -f["Concentración promedio (1-5)"])
            st.markdown("**Tus métodos de estudio**")
            st.dataframe(filas, hide_index=True, width="stretch")

            filas = []
            for curso in cursos:
                for tipo in ("parcial", "quiz", "laboratorio", "proyecto", "tarea"):
                    horas, origen = modulo_perfil.horas_aprendidas(perfil_actual, tareas_todas, curso["id"], tipo)
                    if horas is not None and origen == "aprendido de este curso":
                        filas.append({"Curso": curso["nombre"], "Tipo": NOMBRES_TIPO[tipo],
                                      "Lo que realmente te toma": horas_texto(horas) + " h"})
            if filas:
                st.markdown("**Cuánto te toma cada cosa (aprendido)**")
                st.dataframe(filas, hide_index=True, width="stretch")

            if aprendizaje["estudio_vs_nota"]:
                puntos = aprendizaje["estudio_vs_nota"]
                figura = go.Figure(go.Scatter(
                    x=[p["horas"] for p in puntos], y=[p["nota"] for p in puntos], mode="markers",
                    marker=dict(size=13, color=[colores.get(p["curso"], "#E0457B") for p in puntos],
                                line=dict(width=1, color="white")),
                    text=[p["actividad"] + " · " + p["curso"] for p in puntos],
                    hovertemplate="%{text}<br>%{x} h → %{y}%<extra></extra>"))
                figura.update_layout(title=dict(text="Horas de estudio vs. nota obtenida", font=dict(size=14)),
                                     height=300, margin=dict(l=10, r=10, t=40, b=10),
                                     paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                     xaxis=dict(title="horas", gridcolor="#F8D3E1"),
                                     yaxis=dict(title="nota %", gridcolor="#F8D3E1", range=[0, 105]), font=FUENTE)
                st.plotly_chart(figura, width="stretch", config={"displayModeBar": False})

            with st.expander("Ver mi diario completo"):
                diario = []
                for s in sorted(perfil_actual["registro"], key=lambda s: s["inicio"], reverse=True):
                    inicio_sesion = datetime.datetime.fromisoformat(s["inicio"])
                    diario.append({"Día": inicio_sesion.strftime("%d/%m %H:%M"), "Curso": s["curso"],
                                   "Actividad": s["actividad"], "Minutos": s["minutos"], "Método": s.get("metodo", ""),
                                   "Concentración": CARITAS.get(s.get("concentracion", 3), ""), "Nota": s.get("nota", "")})
                st.dataframe(diario, hide_index=True, width="stretch")

# ======================= SOBRE MÍ =======================

with pestana_yo:
    if modo != "token":
        st.markdown("### 🌸 Tu botón de un clic")
        st.markdown("<div class='aprendi'>Con este botón, tus <b>notas, puntos, faltantes y anuncios</b> se actualizan "
                    "en un clic: abres Canvas en el navegador (web, no la app de Canvas), tocas el botón y tu app se abre "
                    "ya actualizada. Solo lee tu información; no cambia nada en Canvas.</div>", unsafe_allow_html=True)
        servidor = ""
        try:
            servidor = st.context.headers.get("host", "")
        except Exception:
            servidor = ""
        if servidor and not servidor.startswith(("localhost", "127.0.0.1")):
            sugerida = "https://" + servidor
        else:
            sugerida = "http://" + (servidor or "localhost:8501")
        direccion_app = st.text_input("Dirección de tu app", value=perfil_actual.get("url_app") or sugerida,
                                      help="La que ves arriba en el navegador cuando abres tu app.")
        if direccion_app != (perfil_actual.get("url_app") or sugerida) and direccion_app.startswith("http"):
            perfil_actual["url_app"] = direccion_app.strip()
            guardar_y_recargar(perfil_actual)
        ficha_boton = ""
        if config.CLAVE_APP:
            ficha_boton = hashlib.sha256(("canvas-rosa:" + config.CLAVE_APP).encode("utf-8")).hexdigest()[:24]
        codigo_boton = captura.codigo_del_boton(direccion_app, ficha_boton)
        columna_pc, columna_iphone = st.columns(2, gap="large")
        with columna_pc:
            st.markdown("**💻 En la compu (Chrome o Edge)**")
            st.markdown("1. Muestra la barra de favoritos: **Ctrl + Shift + B**.\n"
                        "2. Clic derecho en la barra → **Agregar página** (o *Agregar favorito*).\n"
                        "3. Nombre: `🌸 Actualizar Canvas Rosa`.\n"
                        "4. En **URL** pega el código de abajo (botón 📋 de la esquina) → **Guardar**.")
        with columna_iphone:
            st.markdown("**📱 En el iPhone (Safari)**")
            st.markdown("1. Copia el código de abajo (botón 📋).\n"
                        "2. En Safari abre cualquier página → **Compartir ↑ → Agregar marcador** → Guardar.\n"
                        "3. Abre **Marcadores** (📖) → **Editar** → toca el marcador nuevo.\n"
                        "4. Cambia el nombre a `🌸 Actualizar Canvas Rosa` y en la dirección **borra todo y pega** el código.")
        st.code(codigo_boton, language=None, wrap_lines=True, height=160)
        st.caption("Para usarlo: entra a Canvas en el navegador → abre tus marcadores → toca 🌸 Actualizar Canvas Rosa. "
                   "Si tus datos no caben en un enlace, te pedirá tocar “Copiar” y pegarlos aquí.")
        with st.expander("📋 Pegar datos del botón a mano"):
            with st.form("pegar_manual"):
                pegado_manual = st.text_area("Pega aquí lo que copiaste en Canvas", height=100)
                if st.form_submit_button("Actualizar", type="primary"):
                    if recibir_del_boton(pegado_manual):
                        st.rerun()

    st.markdown("### Cuéntame de ti")
    st.caption("Con esto la app arma tu plan y calcula tus puntos. Todo se guarda en tu perfil (en tu compu o en tu Gist privado).")

    with st.form("horario"):
        st.markdown("**Horas libres para estudiar o hacer tareas cada día**")
        columnas = st.columns(7)
        nuevo_horario = {}
        for numero, columna in enumerate(columnas):
            nuevo_horario[str(numero)] = columna.number_input(
                DIAS[numero][:3].capitalize(), 0.0, 14.0, float(perfil_actual["horario"].get(str(numero), 0)), 0.5,
                key="horario" + str(numero))
        horas_parcial = st.number_input("Horas que sueles estudiar para un parcial de dificultad media",
                                        1.0, 20.0, float(perfil_actual["horas_estudio_parcial"]), 0.5)
        metodos_texto = st.text_area("Tus métodos de estudio (uno por línea)", "\n".join(perfil_actual["metodos"]))
        if st.form_submit_button("Guardar mi horario"):
            perfil_actual["horario"] = nuevo_horario
            perfil_actual["horas_estudio_parcial"] = horas_parcial
            perfil_actual["metodos"] = [m.strip() for m in metodos_texto.splitlines() if m.strip()] or modulo_perfil.METODOS_INICIALES
            guardar_y_recargar(perfil_actual)

    st.markdown("### Tus cursos")
    for curso in cursos:
        ajuste = modulo_perfil.ajustes_curso(perfil_actual, curso["id"])
        originales = {g["nombre"]: float(g["peso"]) for g in grupos_originales if g["curso_id"] == curso["id"]}
        with st.expander("⚙️ " + curso["nombre"]):
            with st.form("curso" + str(curso["id"])):
                nombre_curso = st.text_input("Nombre que quieres ver", value=ajuste.get("nombre") or curso["nombre"],
                                             help="Útil si Canvas solo muestra un código como 1QQ10023020262.")
                columna_a, columna_b = st.columns(2)
                nota_aprobar = columna_a.number_input("Puntos para ganar", 0.0, 100.0,
                                                      float(ajuste.get("nota_aprobar", config.NOTA_PARA_GANAR)), 1.0)
                dificultad = columna_b.select_slider(
                    "¿Qué tan difícil se te hace?", options=[1, 2, 3, 4, 5], value=int(ajuste.get("dificultad", 3)),
                    format_func=lambda n: ["Muy fácil", "Fácil", "Normal", "Difícil", "Muy difícil"][n - 1])
                st.markdown("**Ponderación del curso** (cuánto vale cada rubro sobre 100). Viene de Canvas; "
                            "corrígela si el programa del curso dice otra cosa. Puedes agregar rubros que aún "
                            "no existen en Canvas, como el examen final.")
                manuales = ajuste.get("pesos_manuales") or {}
                fuente_filas = manuales if manuales else originales
                filas = [{"Rubro": nombre, "Vale": float(valor)} for nombre, valor in fuente_filas.items()]
                tabla = st.data_editor(filas, num_rows="dynamic", hide_index=True, width="stretch",
                                       key="pesos" + str(curso["id"]))
                total = sum(float(f.get("Vale") or 0) for f in tabla)
                st.caption("Total: " + horas_texto(total) + " pts (debería sumar 100).")
                puntos_totales = 0
                if not curso["usa_ponderacion"]:
                    puntos_totales = st.number_input(
                        "Si el curso es por puntos: total de puntos de todo el curso (0 = automático)",
                        0.0, 2000.0, float(ajuste.get("puntos_totales") or 0), 1.0)
                if st.form_submit_button("Guardar " + curso["nombre"]):
                    ajuste["nota_aprobar"] = nota_aprobar
                    ajuste["dificultad"] = dificultad
                    ajuste["nombre"] = nombre_curso.strip()
                    nuevos = {str(f["Rubro"]).strip(): float(f.get("Vale") or 0) for f in tabla if f.get("Rubro")}
                    ajuste["pesos_manuales"] = {} if nuevos == originales else nuevos
                    ajuste["puntos_totales"] = puntos_totales or None
                    guardar_y_recargar(perfil_actual)
