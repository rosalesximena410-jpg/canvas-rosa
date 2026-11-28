# 📱 Mi Canvas Rosa en tu iPhone — guía paso a paso

Al terminar vas a tener:

- Un **ícono rosa en la pantalla de inicio de tu iPhone** que abre tu app con todo: calendario con tus entregas y citas, puntos, faltantes, plan, anuncios y cronómetro de estudio.
- **Tus tareas y fechas de Canvas se actualizan solas** con tu enlace de calendario (sin token).
- **Un botón de un clic** que, estando en Canvas, actualiza tus notas, puntos netos, faltantes y anuncios.
- **Avisos en Telegram** cada 30 minutos (de 6:00 am a 11:30 pm), **aunque tu compu esté apagada**.
- Tus datos protegidos con **contraseña**.

Todo es **gratis**. Te va a tomar unos 40 minutos, una sola vez. Hazlo desde la compu, con el iPhone a la mano.

Vas a usar 3 servicios:

| Servicio | Para qué |
|---|---|
| **GitHub** | Guarda el código, tu perfil y manda los avisos cada 30 min. |
| **Streamlit Cloud** | Muestra tu app en internet (lo que abres en el iPhone). |
| **Telegram** | Te llegan los avisos al iPhone. |

Ve marcando cada paso ✅ conforme avances.

---

## Parte A · Junta tus 4 llaves (10 min)

Abre el **Bloc de notas** en tu compu. Ahí vas a ir pegando cada llave para tenerlas juntas. **No compartas ese archivo con nadie** y bórralo al terminar.

### A1. Enlace de tu calendario de Canvas (no necesita token)
1. Entra a Canvas desde la compu.
2. Copia la dirección de arriba del navegador, **solo el inicio**. Ejemplo: `https://uvg.instructure.com`. Pégala en el Bloc de notas como **URL_CANVAS**.
3. En Canvas, menú de la izquierda: **Calendario**.
4. Abajo a la derecha toca **Feed del calendario** y copia el enlace que aparece (empieza con `https://uvg.instructure.com/feeds/calendars/...`).
5. Pégalo en el Bloc de notas como **CALENDARIO_URL**.

> Ese enlace funciona como una contraseña de tu calendario: no se lo pases a nadie (ni a mí por el chat).
>
> ¿La UVG te dio un token? Guárdalo como **TOKEN_CANVAS** y agrégalo también en las partes D y E: con él todo es automático y ni siquiera necesitas el botón.

### A2. Bot de Telegram
1. En el iPhone, instala **Telegram** y acepta las notificaciones.
2. Busca **@BotFather** (con palomita azul) y escríbele: `/newbot`
3. Te pide un nombre: escribe `Mi Canvas Rosa`.
4. Te pide un usuario que termine en `bot`, por ejemplo `ximena_canvas_rosa_bot`.
5. Te responde con un **token** como `123456789:ABCdefGhi...`. Mándatelo a la compu (por WhatsApp Web o correo) y pégalo como **TOKEN_TELEGRAM**.
6. Toca el enlace `t.me/...` que te dio BotFather para abrir tu bot, presiona **Iniciar** y escríbele **hola**.

### A3. Tu número de chat
1. En el navegador de la compu, escribe esta dirección, cambiando `TU_TOKEN` por tu TOKEN_TELEGRAM (sin espacios):
   ```
   https://api.telegram.org/botTU_TOKEN/getUpdates
   ```
   Ejemplo: `https://api.telegram.org/bot123456789:ABCdefGhi/getUpdates`
2. Busca en el texto la parte que dice `"chat":{"id":` y copia el número que sigue. Ejemplo: `987654321`.
3. Pégalo como **CHAT_ID_TELEGRAM**.

> Si sale `"result":[]`, escríbele otro "hola" a tu bot y recarga la página.

### A4. Tu contraseña de la app
Inventa una contraseña para entrar a tu app y anótala como **CLAVE_APP**.

---

## Parte B · Sube tu app a GitHub (10 min)

### B1. Crea tu cuenta
1. Entra a **github.com** → **Sign up** y crea tu cuenta con tu correo.

### B2. Crea tu repositorio (la carpeta en la nube)
1. Arriba a la derecha toca **+** → **New repository**.
2. Repository name: `mi-canvas-rosa`
3. Marca **Private** (importante).
4. Presiona **Create repository**.

### B3. Sube los archivos
1. En la página que aparece, toca el enlace **uploading an existing file**.
2. Abre en tu compu la carpeta **mi_canvas_rosa** (la nueva, que descomprimiste de este zip).
3. Selecciona **todo** lo que hay adentro con **Ctrl + A**, incluidas las carpetas `.github` y `.streamlit`.
4. **Arrástralo** a la página de GitHub.
5. Espera a que carguen todos y presiona **Commit changes** (botón verde, abajo).
6. Revisa que en la lista aparezcan las carpetas **.github** y **.streamlit**. Si falta **.github**, ve al final de esta guía, a "Si falta la carpeta .github".

> ⚠️ No subas un `config.py` donde hayas pegado tus tokens. El del zip viene vacío, y así debe quedarse: en la nube tus llaves van en los "Secrets".

---

## Parte C · Crea dónde guardar tu perfil (5 min)

Aquí se guarda lo que la app aprende de ti: tu horario, tus sesiones de estudio y tus tareas hechas.

### C1. El Gist (archivo privado)
1. Entra a **gist.github.com** (ya con tu sesión de GitHub).
2. En "Filename including extension" escribe: `perfil.json`
3. En el cuadro grande escribe: `{}`
4. Presiona la flechita del botón verde y elige **Create secret gist**.
5. Mira la dirección arriba. Termina con un código largo, por ejemplo `gist.github.com/tuusuario/`**`a1b2c3d4e5f6...`**. Copia **solo ese código** y pégalo como **GIST_ID**.

### C2. Llave de GitHub
1. En GitHub toca tu foto (arriba a la derecha) → **Settings**.
2. Baja hasta el final del menú izquierdo → **Developer settings**.
3. **Personal access tokens** → **Tokens (classic)** → **Generate new token** → **Generate new token (classic)**.
4. Note: `canvas rosa`. Expiration: **No expiration**.
5. Marca **solo** la casilla **gist**.
6. Baja y presiona **Generate token**. Copia el código que empieza con `ghp_` y pégalo como **TOKEN_GITHUB**.

---

## Parte D · Publica tu app (5 min)

1. Entra a **share.streamlit.io** → **Continue with GitHub** y acepta los permisos (incluido el acceso a repositorios privados si te lo pide).
2. Toca **Create app** → **Deploy a public app from GitHub**.
3. Llena:
   - **Repository**: `tuusuario/mi-canvas-rosa`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: inventa uno, por ejemplo `canvas-rosa-ximena`
4. Toca **Advanced settings**. En **Secrets** pega esto, cambiando cada valor por tus llaves (deja las comillas):
   ```toml
   URL_CANVAS = "https://uvg.instructure.com"
   CALENDARIO_URL = "pega_aquí"
   TOKEN_GITHUB = "pega_aquí"
   GIST_ID = "pega_aquí"
   CLAVE_APP = "tu_contraseña"
   ```
5. **Save** → **Deploy**.
6. Espera de 2 a 4 minutos. Te aparece la pantalla rosa pidiendo tu contraseña. 🎉

> Aunque diga "public app", nadie puede ver tus datos sin tu contraseña.

---

## Parte E · Enciende los avisos (5 min)

1. En GitHub, entra a tu repositorio **mi-canvas-rosa** → **Settings** (arriba).
2. Menú izquierdo: **Secrets and variables** → **Actions** → **New repository secret**.
3. Crea **un secret por cada línea**: en "Name" va el nombre exacto y en "Secret" tu llave, **sin comillas**.

   | Name | Secret |
   |---|---|
   | `URL_CANVAS` | tu dirección de Canvas |
   | `CALENDARIO_URL` | tu enlace del calendario de Canvas |
   | `TOKEN_TELEGRAM` | tu token del bot |
   | `CHAT_ID_TELEGRAM` | tu número de chat |
   | `TOKEN_GITHUB` | tu llave `ghp_...` |
   | `GIST_ID` | el código de tu Gist |

4. Ve a la pestaña **Actions** de tu repositorio. Si te pregunta, presiona **I understand my workflows, go ahead and enable them**.
5. Toca **Notificador Canvas Rosa** (izquierda) → **Run workflow** → **Run workflow**.
6. Espera de 1 a 2 minutos: **te debe llegar un mensaje a Telegram** con tu saludo y tu resumen. 💗

Desde ahora se ejecuta solo cada 30 minutos.

---

## Parte F · El ícono en tu iPhone (2 min)

1. En el iPhone abre **Safari** (no Chrome) y entra a tu app: `https://canvas-rosa-ximena.streamlit.app` (con el nombre que elegiste).
2. Escribe tu contraseña → **Entrar**.
3. Toca el botón **Compartir** (cuadrito con flecha ↑) → **Agregar a pantalla de inicio**.
4. Nombre: `Canvas Rosa` → **Agregar**.

¡Listo! Ya tienes tu app en el iPhone. Como el ícono guarda tu acceso, entra directo sin pedir la contraseña. Por eso **no compartas ese enlace con nadie**.

---

## Parte G · Instala tu botón de un clic (5 min)

El botón lee tus **notas, puntos, faltantes y anuncios** desde Canvas y los manda a tu app. Solo lee tu información; no cambia nada en Canvas.

1. Abre tu app → pestaña **💗 Sobre mí** → sección **🌸 Tu botón de un clic**.
2. Revisa que **Dirección de tu app** sea la de tu app (por ejemplo `https://canvas-rosa-ximena.streamlit.app`).
3. Sigue las instrucciones de ahí para guardarlo como marcador:
   - **En la compu:** muestra la barra de favoritos (**Ctrl + Shift + B**) → clic derecho → **Agregar página** → nombre `🌸 Actualizar Canvas Rosa` → en URL pega el código (botón 📋) → **Guardar**.
   - **En el iPhone (Safari):** copia el código → agrega cualquier página a marcadores → **Marcadores → Editar** → toca el marcador → cambia el nombre y en la dirección **borra todo y pega** el código.

**Para usarlo:** entra a Canvas en el navegador (en la web, no en la app de Canvas) → abre tus marcadores → toca **🌸 Actualizar Canvas Rosa**. En unos segundos se abre tu app ya actualizada. 🎉

> Si te aparece un cuadro rosa que dice "Tus datos son muchos para un enlace", toca **📋 Copiar y abrir mi app** y en la app pega los datos en el cuadro que aparece arriba → **Actualizar**.

## Primeros pasos dentro de la app

1. Pestaña **💗 Sobre mí**: pon tus horas libres de cada día, revisa la ponderación de cada curso según el programa y, si un curso aparece con un código raro (como `1QQ10023020262`), ponle su nombre.
2. Pestaña **📆 Calendario**: agrega tus citas escribiéndolas normal, por ejemplo *"viernes 5 dentista 3pm"* o *"mañana reunión de grupo a las 10"*. El plan de estudio deja libre ese tiempo y Telegram te avisa antes.
3. Pestaña **⚠️ Faltantes**: revisa las tareas que se te pasaron y cuántos puntos te costaron.
4. Pestaña **🎯 Mis puntos**: revisa tus puntos netos reales (después de tocar el botón).
5. Cuando estudies, usa **📖 Mi estudio → ▶ Empezar a estudiar**. Así la app aprende tus tiempos.

## Bueno saber

- **Si la app "se duerme"**: cuando no la abres en unas horas, Streamlit la apaga. Al abrirla verás un botón **"Yes, get this app back up!"**. Tócalo y espera un minuto. Los avisos de Telegram **no** se detienen por esto.
- **Los avisos** pueden llegar unos minutos tarde: GitHub a veces se retrasa un poco.
- **Si cambias algo del código** en GitHub, la app se actualiza sola en un minuto.
- **Si se te filtra una llave**: bórrala donde la creaste (Canvas, BotFather con `/revoke` o GitHub), crea una nueva y cámbiala en los Secrets de Streamlit y de GitHub.

## Si falta la carpeta .github

1. En tu repositorio: **Add file** → **Create new file**.
2. En el nombre escribe exactamente: `.github/workflows/notificador.yml` (las `/` crean las carpetas solas).
3. Abre en tu compu el archivo `.github\workflows\notificador.yml` con el Bloc de notas, copia todo y pégalo en GitHub.
4. **Commit changes**.

## Si algo sale mal

| Lo que ves | Qué hacer |
|---|---|
| "No pude descargar tu calendario" o "Canvas no reconoció el enlace" | Copia de nuevo el **Feed del calendario** en Canvas y cámbialo en los Secrets (`CALENDARIO_URL`). |
| El botón dice "Abre Canvas e inicia sesión primero" | Entra a Canvas en el navegador, inicia sesión y vuelve a tocarlo. |
| El botón abre la app pero no cambia nada | Revisa en **Sobre mí** que la **Dirección de tu app** sea la correcta y vuelve a copiar el código del botón. |
| "No pude leer tu perfil guardado" | Revisa `TOKEN_GITHUB` (con permiso **gist**) y `GIST_ID`. |
| No llega nada a Telegram | En **Actions**, abre la última ejecución: si tiene ❌, mándame captura. Revisa también que le escribiste "hola" al bot. |
| La app sigue en "Modo demo" | Falta `CALENDARIO_URL` en los Secrets de Streamlit, o tiene un espacio de más. |
