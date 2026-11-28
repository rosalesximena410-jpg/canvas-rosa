# ============================================
#   ABRE EL PANEL ROSA EN TU NAVEGADOR
#   Ábrelo en Thonny y presiona ▶ (Run).
# ============================================

import os
import sys
import subprocess

carpeta = os.getcwd()

# Evita que Streamlit pida un correo la primera vez
carpeta_streamlit = os.path.join(os.path.expanduser("~"), ".streamlit")
ruta_credenciales = os.path.join(carpeta_streamlit, "credentials.toml")
if not os.path.exists(ruta_credenciales):
    os.makedirs(carpeta_streamlit, exist_ok=True)
    with open(ruta_credenciales, "w", encoding="utf-8") as archivo:
        archivo.write('[general]\nemail = ""\n')

print("🌸 Abriendo Mi Canvas Rosa... (se abrirá una pestaña en tu navegador)")
print("Para cerrarlo, presiona el botón rojo de Thonny (Stop).")
subprocess.run([sys.executable, "-m", "streamlit", "run", os.path.join(carpeta, "app.py"),
                "--server.headless", "false"], cwd=carpeta, stdin=subprocess.DEVNULL)
