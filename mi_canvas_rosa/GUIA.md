# 🌸 Mi Canvas Rosa — Guía para usarla en tu compu

> ¿La quieres en tu iPhone, aunque la compu esté apagada? Sigue **GUIA_IPHONE.md**.

Tu app tiene dos partes:

- **El panel rosa** (`app.py`): se abre en tu navegador. Tiene 7 pestañas:
  - 🌷 **Hoy**: prioridades, plan del día, puntos de un vistazo y último anuncio.
  - 🗓️ **Mi plan**: reparte tareas y estudio en los próximos días según tus horas libres.
  - 🎯 **Mis puntos**: tus puntos netos reales de cada curso, cuánto te falta y cuánto queda en juego.
  - 📅 **Agenda**: todas las entregas por día.
  - 📣 **Anuncios**: lo que publican los catedráticos.
  - 📖 **Mi estudio**: cronómetro, diario de estudio y lo que la app aprende de ti.
  - 💗 **Sobre mí**: tu horario, dificultad de cada curso, puntos para ganar y ponderaciones.
- **El notificador** (`notificador.py`): revisa Canvas cada 30 minutos y te escribe a **Telegram** en tu teléfono.

| Archivo | Para qué sirve |
|---|---|
| `config.py` | Tus llaves y ajustes. **El único archivo que vas a editar.** |
| `canvas_api.py` | Habla con Canvas y calcula tus puntos netos y prioridades. |
| `perfil.py` | Guarda y aprende tus hábitos (horario, sesiones de estudio). |
| `planificador.py` | Arma tu plan de estudio y tareas. |
| `app.py` | El panel rosa. |
| `iniciar_app.py` | Abre el panel desde Thonny. |
| `notificador.py` | Envía los avisos a tu teléfono. |
| `obtener_chat_id.py` | Te dice tu número de chat de Telegram. |
| `probar_conexion.py` | Revisa que Canvas y Telegram funcionen. |
| `almacen.py` | Guarda tus datos (en la compu o en la nube). |
| `calendario_canvas.py` | Lee el Feed del calendario de Canvas (sin token). |
| `captura.py` y `boton_canvas.js` | El botón de un clic que lee tus notas desde Canvas. |
| `citas.py` | Tus citas personales y la lectura de frases como "viernes 5 dentista 3pm". |
| `.github/workflows/notificador.yml` | Hace que GitHub mande tus avisos cada 30 min (versión iPhone). |

---

## Paso 1 · Instala las librerías (5 min)

1. Descomprime la carpeta `mi_canvas_rosa` donde quieras (por ejemplo, en Documentos).
2. Abre **Thonny** → menú **Herramientas → Administrar paquetes**.
3. Busca e instala, uno por uno: `streamlit`, `plotly`, `requests`, `tzdata`.

## Paso 2 · Prueba el panel en modo demo (2 min)

1. En Thonny abre `iniciar_app.py` (desde la carpeta de la app) y presiona ▶.
2. Se abre una pestaña rosa en tu navegador con **datos de ejemplo**.
3. Para cerrarlo: botón rojo **Stop** en Thonny.

> Si la primera vez Streamlit te pide un correo en la consola, solo presiona Enter.

## Paso 3 · Conecta tu Canvas real (5 min)

> **Sin token (lo normal en la UVG):** en Canvas → **Calendario** → **Feed del calendario**, copia el enlace y pégalo en `config.py` como `CALENDARIO_URL = "..."`. Tus tareas y fechas aparecen solas. Para tus notas y puntos, instala el **botón de un clic** desde la pestaña **💗 Sobre mí** de la app.
>
> Los pasos de abajo son solo si la UVG te da un token.

1. Entra a Canvas → **Cuenta** → **Configuración**.
2. Baja hasta **Tokens de acceso aprobados** → **+ Nuevo token de acceso**.
   - Propósito: `Mi Canvas Rosa`. Fecha de vencimiento: el fin del semestre (opcional).
3. Copia el token **en ese momento** (Canvas solo lo muestra una vez).
4. Abre `config.py` y pega:
   ```python
   TOKEN_CANVAS = "aquí_va_tu_token"
   ```
5. Revisa que `URL_CANVAS` sea la misma dirección que ves en tu navegador al entrar a Canvas (solo la parte `https://....com`).
6. Corre `probar_conexion.py`: debe mostrar la lista de tus cursos.

> 🔒 El token es como tu contraseña. No lo compartas, no lo mandes por chat y no subas `config.py` a internet. Si se te filtra, bórralo en Canvas y crea otro.
>
> Si no aparece el botón **+ Nuevo token de acceso**, la universidad lo tiene desactivado. En ese caso escríbeme y buscamos otra ruta.

## Paso 4 · Crea tu bot de Telegram (5 min)

1. Instala **Telegram** en tu teléfono (y activa sus notificaciones).
2. Busca **@BotFather** (el que tiene la palomita azul) y escríbele `/newbot`.
3. Ponle un nombre, por ejemplo `Mi Canvas Rosa`, y un usuario que termine en `bot`, por ejemplo `ximena_canvas_bot`.
4. BotFather te da un **token**. Pégalo en `config.py`:
   ```python
   TOKEN_TELEGRAM = "123456:ABC..."
   ```
5. Abre tu bot nuevo en Telegram y escríbele **hola**.
6. Corre `obtener_chat_id.py` y copia el número que aparece en `config.py`:
   ```python
   CHAT_ID_TELEGRAM = "987654321"
   ```
7. Corre `probar_conexion.py` otra vez: te debe llegar un mensaje al teléfono. 🎉

## Paso 5 · Enciende el notificador

1. Abre `notificador.py` en Thonny y presiona ▶.
2. La primera vez te llega un saludo, los recordatorios de lo que vence pronto y tu resumen del día.
3. Desde ahí solo te avisa de lo **nuevo**:
   - 📣 Anuncios nuevos
   - 🆕 Tareas nuevas
   - 🔁 Cambios de fecha de entrega
   - 📝 Notas nuevas (con ánimo si es baja, felicitación si es alta)
   - ⏰ Recordatorios 48 h y 24 h antes de cada entrega
   - ⚠️ Tareas que se acaban de atrasar
   - 🌸 Resumen diario a las 7:00 am: tu plan del día, entregas de la semana y tus puntos por curso
   - 🎯 Con cada nota nueva, cuántos puntos netos sumaste y cuánto te falta para ganar
4. Mientras Thonny esté abierto con el notificador corriendo y la compu encendida, seguirá revisando.

### Usar el panel y el notificador al mismo tiempo

Thonny corre un solo programa a la vez. Para tener los dos:

1. Deja `notificador.py` corriendo con ▶.
2. Ve a **Herramientas → Abrir consola del sistema** (System shell).
3. En esa ventana escribe y presiona Enter:
   ```
   python -m streamlit run app.py
   ```
4. Se abre el panel rosa y el notificador sigue trabajando.

## Paso 6 · Cuéntale a la app sobre ti (10 min, una vez por semestre)

En la pestaña 💗 **Sobre mí**:

1. **Horas libres por día**: cuánto tiempo real tienes para estudiar o hacer tareas. El plan nunca se pasa de eso.
2. **Horas para un parcial**: lo que sueles estudiar para un parcial normal (5 h por defecto).
3. **Cada curso**:
   - **Puntos para ganar** (61 por defecto; cámbialo si un curso pide otra nota).
   - **Dificultad**: un curso difícil recibe más horas de estudio en el plan.
   - **Ponderación**: revisa que coincida con el programa del curso. Si el catedrático dice "Parciales 40, Final 25…" y Canvas tiene otra cosa, corrígelo aquí. Agrega rubros que aún no existen en Canvas, como el examen final, para que cuenten como puntos en juego.

## Cómo funcionan tus puntos netos

- **Canvas** te muestra un porcentaje calculado solo sobre lo que ya calificaron. Si sacaste 80 en lo único calificado, dice 80 %, aunque solo lleves 8 puntos del curso.
- **La app** cuenta tus puntos sobre 100:
  - **Llevas**: puntos ya ganados.
  - **Ya perdidos**: lo que no sacaste en lo calificado, incluidos ceros.
  - **En juego**: lo que aún falta calificar, incluidos rubros que Canvas no ha publicado.
  - **Te faltan**: lo que necesitas para llegar a la nota para ganar.
  - **Necesitas X %**: el promedio que debes sacar en lo que queda.
- Situación del curso: **Vas bien** (necesitas 60 % o menos), **Atención** (60–80 %), **En riesgo** (más de 80 %), **No alcanza** (ya no es posible con lo que queda).

## Cómo funciona el plan

- Las **tareas** se adelantan lo más posible y se programan para estar listas un día antes de la entrega.
- El **estudio para parciales** se reparte en varios días (máximo 2 h por día por examen) en la semana antes.
- Si un día es de entrega o no alcanzan las horas, te aparece un aviso para que decidas qué mover.
- Marca **✓ Ya la hice** en las tareas que entregas en papel, para que salgan del plan y de los recordatorios.

## Cómo te va conociendo

1. En 📖 **Mi estudio**, elige curso y actividad y presiona **▶ Empezar a estudiar**.
2. Al terminar, presiona **■ Terminar y guardar** e indica qué método usaste y qué tal tu concentración.
3. Con tus sesiones, la app aprende:
   - **Cuánto te toma realmente** cada tipo de actividad en cada curso. El plan deja de usar estimados y usa tus tiempos reales.
   - **A qué hora y con qué método** te concentras mejor.
   - **Cuánto estudiaste para cada evaluación y qué nota sacaste**, para que veas qué te funciona.
4. Si olvidaste usar el cronómetro, registra la sesión en **➕ Registrar una sesión que ya hice**.

> En modo demo verás sesiones de ejemplo. Desaparecen en cuanto guardas tu primera sesión real.

Todo esto se guarda en `perfil.json`, dentro de la carpeta de la app. Haz una copia de ese archivo de vez en cuando: ahí está todo lo que la app sabe de ti.

## Personaliza en `config.py`

| Ajuste | Qué cambia |
|---|---|
| `MINUTOS_ENTRE_REVISIONES` | Cada cuánto revisa Canvas (30 por defecto). |
| `HORA_RESUMEN_DIARIO` | Hora del resumen diario (7 = 7:00 am). |
| `HORAS_RECORDATORIO` | Cuándo avisar antes de entregar, por ejemplo `[72, 48, 24, 3]`. |
| `NOTA_BAJA` / `NOTA_ALTA` | Desde qué % de una calificación llegan mensajes de ánimo o felicitación. |
| `NOTA_PARA_GANAR` | Puntos para ganar por defecto (cada curso se ajusta en la app). |
| `HORAS_ESTUDIO_PARCIAL` | Horas base para estudiar un parcial (también se ajusta en la app). |

## Si algo falla

| Mensaje | Solución |
|---|---|
| `Canvas rechazó el token` | El token está mal copiado o venció. Crea uno nuevo. |
| `ModuleNotFoundError` | Falta instalar una librería (Paso 1). |
| No llegan mensajes | Revisa que le escribiste "hola" al bot y que el `CHAT_ID` es correcto. |
| El panel no abre | Revisa que `iniciar_app.py` esté en la misma carpeta que `app.py`. |
