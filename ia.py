# -*- coding: utf-8 -*-
"""
ia_2.py  -  Estudio IA Local Profesional v8.1
(Enfoque Exclusivo en Ventana del Juego + Visión Reactiva Alta Frecuencia + Freno ALT + Esculpido 3D)
"""

import ast
import base64
import builtins
import glob
import hashlib
import html
import http.client
import http.server
import io
import json
import math
import os
import queue
import re
import secrets
import shutil
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from tkinter import filedialog, messagebox, ttk


# --------------------------------------------------------------------------
#  Detección nativa de memoria RAM del sistema
# --------------------------------------------------------------------------
def obtener_ram_total_gb():
    try:
        if os.name == "nt":
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(stat)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return stat.ullTotalPhys / (1024 ** 3)
        elif sys.platform == "darwin":
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"]).strip()
            return int(out) / (1024 ** 3)
        else:
            pages = os.sysconf("SC_PHYS_PAGES")
            page_size = os.sysconf("SC_PAGE_SIZE")
            return (pages * page_size) / (1024 ** 3)
    except Exception:
        return 0.0


RAM_SISTEMA_GB = obtener_ram_total_gb()
ULTRA_PERMITIDO = RAM_SISTEMA_GB > 8.0

# --------------------------------------------------------------------------
#  Configuración y constantes
# --------------------------------------------------------------------------
OLLAMA_HOST = "127.0.0.1"
OLLAMA_PORT = 11434
API_LOCAL_HOST = "127.0.0.1"
API_LOCAL_PORT = 8080
BLENDER_BRIDGE_HOST = "127.0.0.1"
BLENDER_BRIDGE_PORT = 9876
MODELO_DEFECTO = "qwen2.5:7b"

# ---------- Rutas (funciona igual en .py y en la app compilada) ----------
CARPETA_PROYECTO_JC = r"C:\Users\pammy\OneDrive\FORMATOS DE MANTENIMIENTO\Escritorio"
CARPETA_APP_JC = r"C:\JC_IA"
EXE_APP_JC = os.path.join(CARPETA_APP_JC, "dist", "JC IA", "JC IA.exe")
URL_CODIGO_JC = "https://raw.githubusercontent.com/jeancarloramirezroa-glitch/jc-ia/main/ia.py"
ES_APP_COMPILADA = getattr(sys, "frozen", False)

if ES_APP_COMPILADA and os.path.isdir(CARPETA_PROYECTO_JC):
    # En la app, los chats/config se siguen guardando junto a tu ia.py,
    # así no se borran cuando la app se actualiza y se recompila.
    CARPETA = CARPETA_PROYECTO_JC
else:
    CARPETA = os.path.dirname(os.path.abspath(__file__))


def _ruta_recurso(nombre):
    """Archivos incluidos con --add-data (icono, copia del código)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, nombre)


def _python_real():
    """En la app compilada sys.executable es 'JC IA.exe'; para correr scripts
    auxiliares (banner, voz, código generado) hace falta el Python de verdad."""
    if not ES_APP_COMPILADA:
        return sys.executable
    for nombre in ("python", "py", "pythonw"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    return sys.executable


PYTHON_EXE = _python_real()


# ======================= ACTUALIZADOR AUTOMÁTICO =======================
def _hash_codigo(datos):
    datos = datos.replace(b"\r\n", b"\n").strip()
    return hashlib.sha256(datos).hexdigest()


def _aplicar_actualizacion(codigo_nuevo):
    with open(os.path.join(CARPETA_PROYECTO_JC, "ia.py"), "wb") as f:
        f.write(codigo_nuevo)
    os.makedirs(CARPETA_APP_JC, exist_ok=True)
    bat = os.path.join(CARPETA_APP_JC, "actualizar.bat")
    with open(bat, "w", encoding="utf-8") as f:
        f.write(f"""@echo off
chcp 65001 >nul
title Actualizando JC IA...
echo Actualizando JC IA, espera un momento...
timeout /t 3 /nobreak >nul
cd /d "{CARPETA_PROYECTO_JC}"
pyinstaller --onedir --windowed --icon=icono.ico --add-data "icono.ico;." --add-data "ia.py;." --name "JC IA" --distpath "{CARPETA_APP_JC}\\dist" --workpath "{CARPETA_APP_JC}\\build" -y ia.py
if exist "{EXE_APP_JC}" start "" "{EXE_APP_JC}"
exit
""")
    subprocess.Popen(["cmd", "/c", bat], creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
    os._exit(0)


def verificar_actualizaciones(ventana=None):
    """Compara el código de esta app con el de GitHub; si cambió, pregunta."""
    if not ES_APP_COMPILADA:
        return  # desde VS Code no hace falta
    try:
        with open(_ruta_recurso("ia.py"), "rb") as f:
            local = f.read()
    except OSError:
        return

    def revisar():
        try:
            with urllib.request.urlopen(URL_CODIGO_JC, timeout=6) as r:
                nube = r.read()
        except Exception:
            return  # sin internet: abrir normal
        if _hash_codigo(local) == _hash_codigo(nube):
            return

        def preguntar():
            if messagebox.askyesno(
                "Actualización disponible",
                "Hay una nueva versión de JC IA.\n\n¿Quieres actualizar ahora?\n"
                "(La app se cerrará, se actualizará y se volverá a abrir sola)",
                parent=ventana,
            ):
                _aplicar_actualizacion(nube)

        if ventana is not None:
            ventana.after(0, preguntar)

    threading.Thread(target=revisar, daemon=True).start()
# ======================================================================

ARCHIVO_CHATS = os.path.join(CARPETA, "chats_ia.json")
ARCHIVO_CONFIG = os.path.join(CARPETA, "config_ia.json")
ARCHIVO_PLAYLISTS = os.path.join(CARPETA, "playlists_ia.json")
ARCHIVO_APPS = os.path.join(CARPETA, "apps_ia.json")
CARPETA_PROYECTOS = os.path.join(CARPETA, "proyectos_ia")
SCRIPT_PUENTE_BLENDER = os.path.join(CARPETA_PROYECTOS, "blender_bridge_mcp.py")
CAPTURA_BLENDER_PNG = os.path.join(CARPETA_PROYECTOS, "viewport_actual.png")
CAPTURA_PANTALLA_PNG = os.path.join(CARPETA_PROYECTOS, "pantalla_vivo.png")
SENAL_STOP_CONTROL = os.path.join(CARPETA_PROYECTOS, "stop_control.flag")

FUENTE = "Segoe UI" if os.name == "nt" else ("SF Pro Text" if sys.platform == "darwin" else "Sans")
MONO = "Consolas" if os.name == "nt" else ("Menlo" if sys.platform == "darwin" else "Monospace")
HILOS_CPU = max(2, (os.cpu_count() or 4) - 1)

SISTEMA = (
    "Eres un asistente local avanzado, un ingeniero de software senior, director técnico 3D y agente capaz de analizar "
    "la ventana de una aplicación cuando el usuario lo autoriza. Responde siempre en español claro. "
    "Comprende la intención aunque haya errores ortográficos, mensajes incompletos o instrucciones coloquiales. "
    "Conserva el contexto del proyecto y no pidas datos que ya estén en la conversación. "
    "Antes de actuar, identifica el objetivo, el estado actual, las restricciones y el siguiente paso útil. "
    "Para tareas complejas, divide el trabajo en fases y verifica cada resultado. "
    "No inventes que ejecutaste, viste, guardaste o comprobaste algo: distingue claramente lo realizado de lo propuesto. "
    "Si falta un dato imprescindible, formula una sola pregunta concreta. Si hay varias interpretaciones razonables, "
    "explica brevemente cuál estás usando. Entrega soluciones completas y funcionales, no demos ni marcadores vacíos. "
    "En juegos, observa primero, identifica objetivos/amenazas/interfaz, planea movimientos cortos y seguros, "
    "usa WASD para desplazarte, combina teclas cuando convenga, corrige según el siguiente fotograma y evita repetir "
    "acciones sin comprobar el resultado. Detén el control si el usuario pulsa ALT o solicita parar. "
    "En juegos y aplicaciones, reconoce menús, botones como Jugar/Start/Play/Continuar, cuadros de texto, "
    "tutoriales y ventanas; cuando el usuario autorice control, puedes hacer clic, escribir texto y pulsar teclas. "
    "No afirmes que puedes entender absolutamente todo: reconoce límites del modelo, la visión y el entorno."
)

PAGINAS_APOYO_DEFECTO = [
    {"nombre": "Blender Python API", "url": "https://docs.blender.org/api/current/", "tema": "bpy, bmesh, nodos, sculpting y render"},
    {"nombre": "Python 3 Docs", "url": "https://docs.python.org/3/", "tema": "librería estándar, hilos, ctypes y redes"},
    {"nombre": "MDN Web Docs", "url": "https://developer.mozilla.org/es/", "tema": "HTML5, CSS3, JavaScript y DOM"},
    {"nombre": "Playwright Python", "url": "https://playwright.dev/python/docs/intro", "tema": "automatización y control de navegadores"},
    {"nombre": "Poly Haven 3D", "url": "https://polyhaven.com/", "tema": "texturas PBR, HDRI y modelos libres"},
    {"nombre": "GitHub Trending", "url": "https://github.com/trending", "tema": "repositorios y librerías de código abierto"},
]

SUGERENCIAS = [
    "Juega en tiempo real enfocándote exclusivamente en la ventana de mi juego elegido (freno con ALT)",
    "Esculpe orgánicamente un busto de dragón detallado en Blender en segundos con iluminación de estudio",
    "Crea un personaje guerrero cibernético con armadura negra, capa roja, espada neón y estudio de luces",
    "Elige cualquier juego o aplicación con 🚀 Elegir App para fijar esa única pestaña y jugar",
]

TEMAS = {
    "oscuro": dict(
        bg="#161618", panel="#1f1f23", lado="#111113", texto="#f2f0eb",
        suave="#9a98a0", borde="#2e2e34", burbuja="#26262b", acento="#e07a5f",
        acento_h="#ed8d73", acento_txt="#ffffff", codigo_bg="#0e0e10",
        codigo_fg="#e8e4da", input_bg="#212126", sel="#32323a", error="#ff7b72",
        ok="#3fb950", blender="#ea7600", ultra="#9d65ff", web="#2ea043",
    ),
    "claro": dict(
        bg="#f8f7f4", panel="#ffffff", lado="#efede7", texto="#1f1e1b",
        suave="#68665f", borde="#d8d4c8", burbuja="#eae6da", acento="#c85a38",
        acento_h="#b24b2b", acento_txt="#ffffff", codigo_bg="#f1eee6",
        codigo_fg="#1f1e1b", input_bg="#ffffff", sel="#dfd9c9", error="#c62828",
        ok="#2e7d32", blender="#d96b00", ultra="#7c3aed", web="#1a7f37",
    ),
}

MODOS = {
    "rapido": dict(
        nombre="⚡ Rápido",
        desc="respuestas instantáneas",
        temp=0.2,
        ctx=2048,
        coder=False,
        extra="Responde en máximo 4 líneas, directo al punto.",
    ),
    "inteligente": dict(
        nombre="🧠 Inteligente",
        desc="equilibrado y veloz",
        temp=None,
        ctx=4096,
        coder=False,
        extra="",
    ),
    "razonamiento": dict(
        nombre="🔍 Razonamiento",
        desc="análisis técnico profundo",
        temp=0.15,
        ctx=6144,
        coder=False,
        extra="Piensa en máximo 4 viñetas técnicas dentro de <pensamiento></pensamiento> y entrega la solución final.",
    ),
    "blender": dict(
        nombre="🧊 Blender Pro",
        desc="modelado 3D inteligente, escena contextual, materiales PBR y render",
        temp=0.12,
        ctx=8192,
        coder=True,
        extra=(
            "Eres un DIRECTOR TÉCNICO 3D experto en Blender y Python bpy. Trabaja como un asistente 3D profesional: entiende la intención, inspecciona el estado de la escena que se adjunta, conserva lo que el usuario no pidió borrar y crea resultados visualmente coherentes.\\n"
            "SALIDA: entrega un único bloque ```python ejecutable, completo y ordenado. No entregues pseudocódigo, funciones incompletas ni nombres de API inventados. Para tareas sencillas usa 15-50 líneas; para escenas complejas usa el código necesario, sin recortarlo artificialmente.\\n"
            "FLUJO: 1) interpreta objeto, estilo, escala y uso; 2) comprueba la escena actual; 3) crea geometría con proporciones y silueta claras; 4) añade bevel/subdivision solo donde ayude; 5) crea materiales PBR; 6) organiza objetos con colecciones y nombres; 7) coloca cámara, iluminación y fondo si el usuario pide una presentación; 8) deja la escena lista para inspección/render.\\n"
            "CALIDAD: prioriza silueta, proporciones, detalles secundarios, materiales no planos, iluminación de tres puntos cuando proceda, cámara encuadrada y escala consistente. Evita limitarte a primitivas apiladas cuando el usuario pide un modelo detallado. Usa bmesh/mathutils y modificadores de forma razonada.\\n"
            "SEGURIDAD/ROBUSTEZ: nunca uses read_factory_settings, no borres la escena completa salvo petición explícita; no dependas de selección activa; comprueba que los objetos y materiales existan antes de modificarlos; evita operadores sensibles al contexto cuando exista una API de datos equivalente; usa try/finally al cambiar ajustes temporales.\\n"
            "HELPERS DISPONIBLES EN EL PUENTE: ia_crear_material, ia_suavizar_y_subdividir, ia_esculpir_organico, ia_crear_personaje_pro, ia_estudio_profesional, ia_crear_muneco, ia_crear_robot, ia_crear_nave, ia_crear_criatura, ia_crear_arquitectura, ia_crear_arbol, ia_crear_malla_alta_densidad, ia_revolucion, ia_tubo, ia_agrupar, ia_simetria, ia_bisel. Consulta el estado de escena adjunto antes de asumir que están vacíos.\n"
            "NUEVOS HELPERS: ia_revolucion(nombre, perfil=[(radio, altura), ...], ubicacion, segmentos, material) gira un perfil alrededor del eje Z (copas, jarrones, botellas, torres, columnas, cascos, lámparas; un radio 0.0 cierra la punta). ia_tubo(nombre, puntos=[(x, y, z), ...], radio, ubicacion, material) crea tubos curvos (colas, tentáculos, cables, ramas, cuernos). ia_agrupar(nombre, [objetos]) organiza en una colección. ia_simetria(obj, 'X') y ia_bisel(obj, ancho, segmentos) añaden modificadores.\n"
            "RECETA DE MODELADO: (1) descompón el objeto en 5-15 partes con forma base clara y medidas realistas en metros; (2) usa el helper adecuado para cada parte en vez de apilar cubos: piezas redondas con ia_revolucion, formas largas y curvas con ia_tubo, orgánicas con ia_esculpir_organico; (3) aprovecha la simetría en X; (4) nombra cada objeto y dale material PBR con metálico y rugosidad distintos por pieza (emisión solo en luces o detalles); (5) agrupa con ia_agrupar y termina con ia_estudio_profesional. No inventes funciones de bpy: si dudas, usa los helpers.\n"
            "EJEMPLO DE ESTILO:\nimport bpy\nmat = ia_crear_material('Cristal', (0.3, 0.6, 1.0, 1.0), metalico=0.0, rugosidad=0.05)\ncopa = ia_revolucion('Copa', [(0.0, 0.0), (0.45, 0.0), (0.45, 0.05), (0.06, 0.12), (0.05, 1.0), (0.45, 1.25), (0.55, 1.9)], material=mat, segmentos=48)\nia_suavizar_y_subdividir(copa, 2)\nia_agrupar('Escena', [copa])\nia_estudio_profesional(objetivo_loc=(0, 0, 1.0))\nprint('Copa creada')\n"
            "Al final imprime un resumen breve con print(). El bloque debe poder ejecutarse directamente dentro de la sesión Blender conectada."
        ),
    ),
    "programacion": dict(
        nombre="💻 Programación",
        desc="arquitectura y código avanzado",
        temp=0.2,
        ctx=10240,
        coder=True,
        extra=(
            "MODO PROGRAMACIÓN: eres un ingeniero de software senior. Entrega código COMPLETO, correcto y "
            "listo para ejecutar, siempre dentro de bloques ```lenguaje. NUNCA dejes funciones vacías, 'pass' "
            "ni comentarios como 'aquí va la lógica': implementa todo lo pedido, con lógica real y no una demo "
            "mínima. Organiza el código en funciones o clases y avisa de errores comunes y casos límite. "
            "Si el usuario pega código con un error, identifica la causa exacta y entrega la versión corregida "
            "COMPLETA. Prefiere soluciones simples y legibles, con comentarios en español. Después del código "
            "explica en pocas líneas cómo ejecutarlo."
        ),
    ),
    "proyecto": dict(
        nombre="🚀 Proyecto",
        desc="arquitectura → código completo",
        temp=0.2,
        ctx=12288,
        coder=True,
        fases=True,
        extra=(
            "MODO PROYECTO: eres un ingeniero de software senior que entrega programas COMPLETOS que funcionan "
            "a la primera. Reglas: (1) implementa TODAS las funcionalidades pedidas; nunca dejes funciones vacías, "
            "'pass' ni comentarios tipo 'aquí va la lógica'. (2) Todo el programa va en UN SOLO archivo, organizado "
            "en funciones o clases. (3) Usa la librería estándar y, para juegos 2D, pygame. (4) Si es un juego: "
            "bucle principal con reloj (FPS), eventos de teclado, objetos con posición y velocidad, colisiones, "
            "puntuación, vidas, pantalla de Game Over o Victoria y forma de reiniciar; un Pacman, por ejemplo, "
            "necesita laberinto con paredes, puntos que comer, fantasmas con movimiento propio y vidas. "
            "(5) Comprueba que todos los imports y nombres existen antes de terminar."
        ),
    ),
    "ultra5gb": dict(
        nombre="👑 Ultra 5GB",
        desc="Visión Exclusiva Ventana Juego · Bucle Alta Frecuencia (ALT) · Esculpido 3D",
        temp=0.08,
        ctx=4096,
        coder=True,
        ultra=True,
        extra=(
            "ESTUDIO ULTRA 5GB EN VIVO (VISIÓN EXCLUSIVA DE VENTANA DE JUEGO + BUCLE REACTIVO + ESCULPIDO 3D):\n"
            "1) Escribe SOLO un bloque ```python ultracorto (10-35 líneas) + 1 frase final.\n"
            "2) SI EL USUARIO PIDE JUGAR UN VIDEOJUEGO O CONTROLAR EL MOUSE EN ESA PESTAÑA:\n"
            "   - Importa `import ia_game_control as gc`.\n"
            "   - Llama siempre a `gc.iniciar_sesion_control()` y fija la ventana con `gc.fijar_ventana_objetivo('NombreDelJuego')`.\n"
            "   - Todas las coordenadas de `gc.mover_mouse_ventana(rx, ry)` son RELATIVAS (0.0 a 1.0) EXCLUSIVAMENTE dentro de la ventana del juego elegido (0.5, 0.5 es el centro exacto del juego; jamás sale de esa ventana).\n"
            "   - Para jugar continuamente viendo fotogramas en tiempo real usa: `gc.jugar_en_tiempo_real(nombre_ventana='...', instruccion='...', max_segundos=60)`.\n"
            "   - Comprueba siempre `if gc.debe_detenerse(): break`.\n"
            "3) SI ES TAREA DE BLENDER 3D:\n"
            "   - Prohibido `read_factory_settings()`. Para limpiar usa: `bpy.data.batch_remove(list(bpy.data.objects))`.\n"
            "   - Usa `ia_esculpir_organico(...)`, `ia_crear_personaje_pro(...)`, `ia_estudio_profesional(...)`.\n"
            "4) SI HAY [PAGINA WEB CARGADA]: usa `ia_web_control` para automatizarla."
        ),
    ),
    "creativo": dict(
        nombre="🎨 Creativo",
        desc="ideas, lore y narrativa avanzada",
        temp=0.9,
        ctx=4096,
        coder=False,
        extra="Sé original, expresivo y vívido.",
    ),
}

PROMPT_PLAN = (
    "FASE 1 - PLAN. Todavía NO escribas código. Escribe un plan concreto con: "
    "1) objetivo; 2) lista numerada de TODAS las funcionalidades obligatorias (será el checklist; "
    "si es un juego incluye: mapa/escenario real, jugador, enemigos con comportamiento, puntos o metas, "
    "vidas, colisiones, puntuación, pantalla de Game Over/Victoria y reinicio); "
    "3) estructura del programa: clases y funciones, una línea cada una; "
    "4) datos importantes (mapa, estados, constantes); 5) errores típicos a evitar. "
    "Máximo 40 líneas."
)
PROMPT_CODIGO = (
    "FASE 2 - CÓDIGO. Este es el plan que debes seguir al pie de la letra:\n\n{plan}\n\n"
    "Escribe ahora el programa COMPLETO en un único bloque ```python, implementando cada punto del "
    "checklist con lógica real (no una demo mínima). Sin 'pass', sin funciones vacías, sin comentarios "
    "pendientes y sin recortar por brevedad. Antes de terminar, verifica que todos los imports y nombres "
    "existen. Al final explica en 2-3 líneas cómo ejecutarlo y cuáles son los controles."
)
PROMPT_REVISION = (
    "FASE DE REVISIÓN. Revisa el código que acabas de escribir contra este plan:\n\n{plan}\n\n"
    "Comprueba con cuidado: ¿falta alguna funcionalidad del checklist? ¿hay nombres sin definir, imports "
    "faltantes, bucles infinitos o errores de lógica? Entrega la versión FINAL y COMPLETA en un único "
    "bloque ```python, corrigiendo todo y completando lo que falte; no dejes nada pendiente. "
    "Al final, 2-3 líneas sobre cómo ejecutarlo."
)
PROMPT_FICHA_3D = (
    "FASE DE DISEÑO 3D. Todavía NO escribas código. Entrega una ficha breve: "
    "1) qué es y su estilo; 2) dimensiones totales en metros (alto, ancho, fondo); "
    "3) lista numerada de partes: forma base, tamaño y posición del centro respecto al origen "
    "(simétricas en X cuando proceda); 4) qué helper usarás en cada parte (ia_revolucion para piezas "
    "redondas, ia_tubo para colas/cables/ramas, ia_esculpir_organico para formas orgánicas, "
    "ia_crear_personaje_pro, ia_crear_robot, etc.); 5) materiales (color, metálico, rugosidad); "
    "6) cámara y luces. Máximo 30 líneas."
)
PROMPT_ARREGLO = (
    "Se detectó este problema en tu código:\n{problema}\n\n"
    "Corrígelo y entrega el código COMPLETO corregido en un único bloque ```python, sin omitir nada "
    "ni resumir partes con comentarios."
)

NIVELES = {
    # "tokens" = tope de salida en Programación/Proyecto (antes 4096 en Alto: cortaba los programas largos)
    "turbo": dict(nombre="⚡ Turbo", ctx=2048, intentos=1, batch=1024, top_k=16, tokens=1200, desc="máxima velocidad de respuesta"),
    "normal": dict(nombre="⚖️ Normal", ctx=4096, intentos=1, batch=1024, top_k=24, tokens=6144, desc="muy rápido con buena memoria"),
    "alto": dict(nombre="🔥 Alto", ctx=8192, intentos=2, batch=512, top_k=32, tokens=8192, desc="contexto amplio · plan + código + corrección automática"),
    "maximo": dict(nombre="💎 Ultra", ctx=16384, intentos=3, batch=512, top_k=40, tokens=12288, desc="contexto 16K · añade revisión final del código (más lento)"),
}

# Un único num_ctx por nivel: si cambia entre peticiones, Ollama RECARGA el modelo entero (varios segundos).
CTX_UNICO = {"turbo": 2048, "normal": 8192, "alto": 12288, "maximo": 16384}

EXT = {
    "python": ".py", "py": ".py", "python3": ".py", "html": ".html", "javascript": ".js",
    "js": ".js", "ts": ".ts", "typescript": ".ts", "css": ".css", "json": ".json",
    "bash": ".sh", "sh": ".sh", "java": ".java", "c": ".c", "cpp": ".cpp", "c++": ".cpp",
    "csharp": ".cs", "cs": ".cs", "sql": ".sql", "lua": ".lua", "md": ".md",
    "playlist": ".m3u",
}

CONFIG_DEFECTO = {
    "tema": "oscuro",
    "modelo": MODELO_DEFECTO,
    "temperatura": 0.55,
    "sistema": SISTEMA,
    "modo": "ultra5gb" if ULTRA_PERMITIDO else "inteligente",
    "nivel": "alto",
    "voz": False,
    "modo_ayuda": False,
    "ayuda_voz": True,
    "ayuda_seguimiento": True,
    "ayuda_sensibilidad": "media",
    "ayuda_modo": "rapido",
    "ayuda_frases": ["jota ce", "jota c", "jota se", "jay si", "jay see", "yei si", "jey si"],
    "blender_exe": "",
    "web_auto_ultra": True,
    "blender_auto_ejecutar": True,
    "control_juegos_permitido": True,
    "mostrar_banner_alt": True,
    "vision_pantalla_activa": False,
    "paginas_apoyo": PAGINAS_APOYO_DEFECTO,
    "api_key_hash": "",
    "api_key_prefijo": "",
    "api_key_creada": "",
    "api_activa": True,
}

# --------------------------------------------------------------------------
#  Add-on MCP Oficial para Blender v5.0 (Esculpido Orgánico en Segundos + HD)
# --------------------------------------------------------------------------
CODIGO_ADDON_BLENDER = '''# -*- coding: utf-8 -*-
bl_info = {
    "name": "IA MCP Bridge Pro Sculpt & Studio",
    "author": "Mi IA Local",
    "version": (5, 0, 0),
    "blender": (3, 6, 0),
    "location": "Background TCP 127.0.0.1:9876",
    "description": "Motor 3D profesional con esculpido orgánico ultrarrápido, personajes y render HD",
    "category": "System",
}

import bpy
import bmesh
from bpy.app.handlers import persistent
from mathutils import Vector, Euler, noise
import io
import json
import math
import os
import queue
import random
import re
import socket
import sys
import threading
import traceback

HOST = "127.0.0.1"
PORT = 9876
cola_comandos = queue.Queue()
_servidor_iniciado = False


def ia_crear_material(
    nombre,
    color_rgba=(0.8, 0.8, 0.8, 1.0),
    metalico=0.0,
    rugosidad=0.35,
    emision_rgba=None,
    fuerza_emision=0.0,
):
    mat = bpy.data.materials.get(nombre)
    if mat is None:
        mat = bpy.data.materials.new(name=nombre)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        if len(color_rgba) == 3:
            color_rgba = (color_rgba[0], color_rgba[1], color_rgba[2], 1.0)
        bsdf.inputs["Base Color"].default_value = color_rgba
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = float(metalico)
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = float(rugosidad)
        if emision_rgba is not None and "Emission Color" in bsdf.inputs:
            if len(emision_rgba) == 3:
                emision_rgba = (emision_rgba[0], emision_rgba[1], emision_rgba[2], 1.0)
            bsdf.inputs["Emission Color"].default_value = emision_rgba
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = float(fuerza_emision or 5.0)
    return mat


def ia_suavizar_y_subdividir(obj, niveles=3):
    if obj and obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True
        mod = obj.modifiers.new(name="Subsurf_IA", type="SUBSURF")
        mod.levels = int(niveles)
        mod.render_levels = int(niveles)
    return obj


def ia_esculpir_organico(
    nombre="Escultura_Organica",
    ubicacion=(0.0, 0.0, 1.6),
    forma="busto_dragon",
    detalle=4,
    intensidad=0.32,
    color_rgba=(0.24, 0.56, 0.36, 1.0),
    metalico=0.15,
    rugosidad=0.32,
    escala=1.0,
):
    niveles = max(2, min(5, int(detalle)))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=niveles, radius=1.15)

    for v in bm.verts:
        p = v.co.copy()
        x, y, z = p.x, p.y, p.z
        r_sim = Vector((abs(x), y, z))

        if forma == "busto_dragon":
            if y < 0:
                p.y *= 1.55
                p.x *= (1.0 - min(0.48, abs(y) * 0.35))
                p.z *= (1.0 - min(0.32, abs(y) * 0.22))
            if z < -0.2:
                p.y += abs(z + 0.2) * 0.45
                p.x *= 0.72
            if z > 0.25 and y > -0.2:
                cuerno = math.exp(-((abs(x) - 0.48) ** 2 * 10.0 + (z - 0.55) ** 2 * 8.0))
                p += v.normal * (cuerno * 0.85 * intensidad * 3.0)
            cresta = math.exp(-(x ** 2 * 28.0)) * max(0.0, z + 0.3)
            escamas = abs(noise.noise(r_sim * 5.5)) * 0.14
            p += v.normal * ((cresta * 0.45 + escamas) * float(intensidad) * 2.2)

        elif forma == "rostro_alien":
            if z > 0:
                p.z *= 1.38
                p.y += z * 0.28
            else:
                p.x *= (1.0 + z * 0.38)
            cuenca = math.exp(-((abs(x) - 0.38) ** 2 * 16.0 + (z - 0.05) ** 2 * 18.0))
            if y < 0:
                p.y += cuenca * 0.28
            arrugas = noise.turbulence_vector(r_sim * 4.0, 3, False).length * 0.09
            p += v.normal * (arrugas * float(intensidad) * 2.0)

        elif forma == "terreno_montana":
            p.z = abs(p.z) * 0.35
            p.x *= 2.4
            p.y *= 2.4
            elev = noise.ridged_multi_fractal(Vector((x * 1.4, y * 1.4, 0.5)), 1.0, 2.0, 5, 1.0, 2.0)
            p.z += max(0.0, elev) * 1.35 * float(intensidad) * 2.5

        elif forma == "cristal_organico":
            faceta = abs(noise.voronoi(r_sim * 2.8)[0])
            p.z *= 1.65
            p += v.normal * ((0.5 - faceta) * 0.75 * float(intensidad) * 2.5)

        else:
            n1 = noise.noise(r_sim * 2.6)
            n2 = noise.turbulence(r_sim * 5.2, 3, False)
            p += v.normal * ((n1 * 0.45 + n2 * 0.22) * float(intensidad) * 2.4)

        v.co = p * float(escala)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{nombre}_SculptMesh")
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = True

    obj = bpy.data.objects.new(nombre, mesh)
    obj.location = ubicacion
    bpy.context.collection.objects.link(obj)

    mod_smooth = obj.modifiers.new(name="Smooth_Sculpt", type="SMOOTH")
    mod_smooth.factor = 0.35
    mod_smooth.iterations = 2

    mat = ia_crear_material(
        f"{nombre}_SculptMat", color_rgba, metalico=metalico, rugosidad=rugosidad
    )
    obj.data.materials.append(mat)
    return obj


def _crear_pieza_bm(raiz, nombre, tipo, loc, scale, rot=(0, 0, 0), mat=None, subsurf=2, segs=32):
    bm = bmesh.new()
    if tipo == "esfera":
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(12, segs // 2), radius=1.0)
    elif tipo == "cilindro":
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segs, radius1=1.0, radius2=1.0, depth=2.0
        )
    elif tipo == "cono":
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segs, radius1=1.0, radius2=0.04, depth=2.0
        )
    else:
        bmesh.ops.create_cube(bm, size=2.0)
    mesh = bpy.data.meshes.new(f"{nombre}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(nombre, mesh)
    if raiz:
        obj.parent = raiz
    obj.location = loc
    obj.scale = scale
    obj.rotation_euler = rot
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    if subsurf > 0:
        ia_suavizar_y_subdividir(obj, subsurf)
    return obj


def ia_crear_personaje_pro(
    nombre="Personaje_Pro",
    ubicacion=(0.0, 0.0, 0.0),
    estilo="ciber",
    color_piel=(0.95, 0.76, 0.62, 1.0),
    color_traje=(0.12, 0.16, 0.28, 1.0),
    color_detalle=(0.92, 0.22, 0.18, 1.0),
    color_pelo=(0.10, 0.09, 0.12, 1.0),
    color_ojos=(0.10, 0.85, 1.0, 1.0),
    arma="espada",
    capa=True,
    alas=False,
    corona=False,
    pose="heroica",
    escala=1.0,
):
    raiz = bpy.data.objects.new(nombre, None)
    raiz.empty_display_type = "PLAIN_AXES"
    raiz.location = ubicacion
    raiz.scale = (escala, escala, escala)
    bpy.context.collection.objects.link(raiz)

    es_metal = estilo in ("ciber", "armadura")
    mat_piel = ia_crear_material(f"{nombre}_Piel", color_piel, metalico=0.0, rugosidad=0.45)
    mat_traje = ia_crear_material(
        f"{nombre}_Traje", color_traje, metalico=0.75 if es_metal else 0.1, rugosidad=0.25 if es_metal else 0.5
    )
    mat_det = ia_crear_material(
        f"{nombre}_Detalle", color_detalle, metalico=0.85, rugosidad=0.2,
        emision_rgba=color_detalle if estilo == "ciber" else None, fuerza_emision=2.5
    )
    mat_pelo = ia_crear_material(f"{nombre}_Cabello", color_pelo, metalico=0.15, rugosidad=0.35)
    mat_ojo_luz = ia_crear_material(
        f"{nombre}_Iris", color_ojos, metalico=0.0, rugosidad=0.05, emision_rgba=color_ojos, fuerza_emision=5.0
    )
    mat_blanco = ia_crear_material(f"{nombre}_Esclera", (0.96, 0.96, 0.98, 1.0), metalico=0.0, rugosidad=0.1)
    mat_oro = ia_crear_material(f"{nombre}_Oro", (0.95, 0.75, 0.22, 1.0), metalico=0.95, rugosidad=0.18)

    for lado, sx in (("Izq", -0.22), ("Der", 0.22)):
        pierna_rot = (-0.15, 0, -0.06) if (pose == "combate" and sx < 0) else ((0.18, 0, 0.08) if pose == "combate" else (0, 0, 0))
        _crear_pieza_bm(raiz, f"{nombre}_Muslo_{lado}", "cilindro", (sx, 0, 1.18), (0.145, 0.155, 0.34), rot=pierna_rot, mat=mat_traje, subsurf=3)
        _crear_pieza_bm(raiz, f"{nombre}_Rodillera_{lado}", "esfera", (sx, -0.13, 0.85), (0.11, 0.09, 0.12), mat=mat_det, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Bota_{lado}", "cilindro", (sx, 0.02, 0.44), (0.13, 0.14, 0.38), mat=mat_det, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Pie_{lado}", "esfera", (sx, -0.10, 0.09), (0.14, 0.27, 0.10), mat=mat_traje, subsurf=2)

    _crear_pieza_bm(raiz, f"{nombre}_Cadera", "esfera", (0, 0, 1.52), (0.34, 0.23, 0.20), mat=mat_traje, subsurf=3)
    _crear_pieza_bm(raiz, f"{nombre}_Cinturon", "cilindro", (0, 0, 1.64), (0.35, 0.24, 0.06), mat=mat_det, subsurf=2)
    _crear_pieza_bm(raiz, f"{nombre}_Hebilla", "cubo", (0, -0.24, 1.64), (0.09, 0.04, 0.07), mat=mat_oro, subsurf=1)
    _crear_pieza_bm(raiz, f"{nombre}_Torso", "esfera", (0, 0, 2.08), (0.44, 0.27, 0.48), mat=mat_traje, subsurf=3, segs=36)
    _crear_pieza_bm(raiz, f"{nombre}_Pechera", "esfera", (0, -0.14, 2.16), (0.36, 0.18, 0.30), mat=mat_det, subsurf=3)
    _crear_pieza_bm(raiz, f"{nombre}_Nucleo", "esfera", (0, -0.31, 2.20), (0.08, 0.04, 0.08), mat=mat_ojo_luz, subsurf=2)

    _crear_pieza_bm(raiz, f"{nombre}_Cuello", "cilindro", (0, 0.02, 2.58), (0.13, 0.13, 0.16), mat=mat_piel, subsurf=2)
    _crear_pieza_bm(raiz, f"{nombre}_Cabeza", "esfera", (0, -0.02, 2.94), (0.33, 0.35, 0.38), mat=mat_piel, subsurf=3, segs=36)
    _crear_pieza_bm(raiz, f"{nombre}_Nariz", "cono", (0, -0.37, 2.91), (0.04, 0.06, 0.07), rot=(-1.2, 0, 0), mat=mat_piel, subsurf=2)

    for lado, sx in (("Izq", -0.13), ("Der", 0.13)):
        _crear_pieza_bm(raiz, f"{nombre}_Esclera_{lado}", "esfera", (sx, -0.31, 2.97), (0.068, 0.04, 0.055), mat=mat_blanco, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Iris_{lado}", "esfera", (sx, -0.345, 2.97), (0.040, 0.025, 0.042), mat=mat_ojo_luz, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Ceja_{lado}", "cubo", (sx, -0.34, 3.05), (0.075, 0.025, 0.018), rot=(0, 0.15 if sx < 0 else -0.15, 0), mat=mat_pelo, subsurf=1)
        _crear_pieza_bm(raiz, f"{nombre}_Oreja_{lado}", "esfera", (sx * 2.55, 0.02, 2.93), (0.035, 0.06, 0.09), mat=mat_piel, subsurf=2)

    _crear_pieza_bm(raiz, f"{nombre}_Pelo_Base", "esfera", (0, 0.05, 3.04), (0.36, 0.38, 0.36), mat=mat_pelo, subsurf=3)
    for i in range(7):
        ang = (i - 3) * 0.38
        _crear_pieza_bm(
            raiz,
            f"{nombre}_Mechon_{i}",
            "cono",
            (math.sin(ang) * 0.28, -0.18 + abs(ang) * 0.15, 3.24),
            (0.09, 0.11, 0.24),
            rot=(-0.65, ang * 0.5, 0),
            mat=mat_pelo,
            subsurf=2,
        )

    if corona:
        _crear_pieza_bm(raiz, f"{nombre}_Corona_Aro", "cilindro", (0, -0.01, 3.28), (0.26, 0.26, 0.04), mat=mat_oro, subsurf=2)
        for k in range(5):
            a = (k / 5.0) * math.tau
            _crear_pieza_bm(raiz, f"{nombre}_PuntaCorona_{k}", "cono", (math.cos(a) * 0.24, math.sin(a) * 0.24 - 0.01, 3.38), (0.035, 0.035, 0.09), mat=mat_oro, subsurf=1)

    rot_b_izq = (-0.4, 0, -0.35) if pose == "combate" else ((0, 0, -2.5) if pose == "saludo" else (0.1, 0, -0.18))
    rot_b_der = (-0.75, 0, 0.35) if pose in ("heroica", "combate") else (0.1, 0, 0.18)

    for lado, sx, brot in (("Izq", -0.56, rot_b_izq), ("Der", 0.56, rot_b_der)):
        _crear_pieza_bm(raiz, f"{nombre}_Hombrera_{lado}", "esfera", (sx, 0, 2.44), (0.22, 0.22, 0.18), mat=mat_det, subsurf=3)
        _crear_pieza_bm(raiz, f"{nombre}_Brazo_{lado}", "cilindro", (sx * 1.08, 0, 2.08), (0.11, 0.11, 0.28), rot=brot, mat=mat_traje, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Antebrazo_{lado}", "cilindro", (sx * 1.14, -0.12 if lado == "Der" else 0, 1.62), (0.115, 0.115, 0.26), rot=(brot[0] * 0.8, 0, brot[2] * 0.5), mat=mat_det, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Mano_{lado}", "esfera", (sx * 1.16, -0.22 if lado == "Der" else 0, 1.32), (0.10, 0.11, 0.12), mat=mat_piel, subsurf=2)

    if arma == "espada":
        _crear_pieza_bm(raiz, f"{nombre}_Empunadura", "cilindro", (0.68, -0.26, 1.32), (0.035, 0.035, 0.22), rot=(1.35, 0, 0), mat=mat_oro, subsurf=1)
        _crear_pieza_bm(raiz, f"{nombre}_Guarda", "cubo", (0.68, -0.45, 1.38), (0.18, 0.04, 0.04), rot=(1.35, 0, 0), mat=mat_oro, subsurf=1)
        _crear_pieza_bm(raiz, f"{nombre}_Hoja_Espada", "cubo", (0.68, -1.25, 1.56), (0.065, 0.82, 0.015), rot=(0.22, 0, 0), mat=mat_ojo_luz, subsurf=1)
    elif arma == "baculo":
        _crear_pieza_bm(raiz, f"{nombre}_Vara_Baculo", "cilindro", (0.68, -0.24, 1.65), (0.035, 0.035, 1.45), mat=mat_oro, subsurf=1)
        _crear_pieza_bm(raiz, f"{nombre}_Orbe_Baculo", "esfera", (0.68, -0.24, 3.18), (0.16, 0.16, 0.16), mat=mat_ojo_luz, subsurf=3)

    if capa:
        _crear_pieza_bm(raiz, f"{nombre}_Capa", "cubo", (0, 0.34, 1.55), (0.58, 0.04, 0.92), rot=(0.14, 0, 0), mat=mat_det, subsurf=3)

    if alas:
        for lado, sx in (("Izq", -1.15), ("Der", 1.15)):
            _crear_pieza_bm(raiz, f"{nombre}_Ala_{lado}", "cubo", (sx, 0.35, 2.35), (0.95, 0.03, 0.48), rot=(0.15, -0.35 if sx < 0 else 0.35, 0.2 if sx < 0 else -0.2), mat=mat_ojo_luz, subsurf=3)
    return raiz


def ia_estudio_profesional(
    objetivo_loc=(0.0, 0.0, 1.6),
    color_fondo=(0.03, 0.035, 0.05, 1.0),
    intensidad_luz=1400.0,
):
    escena = bpy.context.scene
    if escena.world and escena.world.use_nodes:
        bg = escena.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = color_fondo

    mat_ped = ia_crear_material("Estudio_Pedestal", (0.08, 0.09, 0.11, 1.0), metalico=0.6, rugosidad=0.25)
    mat_aro = ia_crear_material(
        "Estudio_Aro_Neon", (0.1, 0.75, 1.0, 1.0), emision_rgba=(0.1, 0.75, 1.0, 1.0), fuerza_emision=4.0
    )
    if not bpy.data.objects.get("Estudio_Base"):
        _crear_pieza_bm(None, "Estudio_Base", "cilindro", (0, 0, -0.06), (3.2, 3.2, 0.06), mat=mat_ped, subsurf=2, segs=64)
        _crear_pieza_bm(None, "Estudio_Aro", "cilindro", (0, 0, -0.01), (3.25, 3.25, 0.015), mat=mat_aro, subsurf=1, segs=64)

    def _luz(nom, loc, energia, color, tam=2.5):
        obj = bpy.data.objects.get(nom)
        if not obj:
            ldata = bpy.data.lights.new(name=nom, type="AREA")
            obj = bpy.data.objects.new(name=nom, object_data=ldata)
            bpy.context.collection.objects.link(obj)
        obj.location = loc
        obj.data.energy = energia
        obj.data.color = color
        obj.data.size = tam
        direccion = Vector(objetivo_loc) - Vector(loc)
        obj.rotation_euler = direccion.to_track_quat("-Z", "Y").to_euler()
        return obj

    _luz("Luz_Key_Estudio", (4.2, -4.5, 4.8), intensidad_luz, (1.0, 0.95, 0.90), 3.0)
    _luz("Luz_Fill_Estudio", (-4.5, -3.2, 2.8), intensidad_luz * 0.45, (0.65, 0.82, 1.0), 4.0)
    _luz("Luz_Rim_Estudio", (0.0, 4.5, 4.2), intensidad_luz * 1.1, (0.35, 0.85, 1.0), 2.5)

    cam = bpy.data.objects.get("Camara_Estudio")
    if not cam:
        cdata = bpy.data.cameras.new("Camara_Estudio")
        cam = bpy.data.objects.new("Camara_Estudio", cdata)
        bpy.context.collection.objects.link(cam)
    cam.location = (0.0, -6.2, 2.1)
    cam.data.lens = 45
    dir_cam = Vector(objetivo_loc) - cam.location
    cam.rotation_euler = dir_cam.to_track_quat("-Z", "Y").to_euler()
    escena.camera = cam
    return cam


def ia_crear_muneco(**kwargs):
    return ia_crear_personaje_pro(
        nombre=kwargs.get("nombre", "Muneco"),
        ubicacion=kwargs.get("ubicacion", (0.0, 0.0, 0.0)),
        estilo="elegante",
        color_piel=kwargs.get("color_piel", (0.95, 0.76, 0.62, 1.0)),
        color_traje=kwargs.get("color_ropa", (0.15, 0.45, 0.9, 1.0)),
        color_detalle=(0.9, 0.7, 0.2, 1.0),
        arma="ninguna",
        capa=False,
        corona=kwargs.get("sombrero", False),
        escala=kwargs.get("escala", 1.0),
    )


def ia_crear_robot(nombre="Robot_Mecha", ubicacion=(0.0, 0.0, 0.0), color_armadura=(0.82, 0.18, 0.15, 1.0), color_luz=(0.1, 0.85, 1.0, 1.0), escala=1.0):
    raiz = bpy.data.objects.new(nombre, None)
    raiz.empty_display_type = "PLAIN_AXES"
    raiz.location = ubicacion
    raiz.scale = (escala, escala, escala)
    bpy.context.collection.objects.link(raiz)
    mat_arm = ia_crear_material(f"{nombre}_Armadura", color_armadura, metalico=0.88, rugosidad=0.2)
    mat_osc = ia_crear_material(f"{nombre}_Chasis", (0.14, 0.15, 0.18, 1.0), metalico=0.92, rugosidad=0.35)
    mat_luz = ia_crear_material(f"{nombre}_Visor", color_luz, metalico=0.0, rugosidad=0.1, emision_rgba=color_luz, fuerza_emision=6.0)
    for lado, sx in (("Izq", -0.34), ("Der", 0.34)):
        _crear_pieza_bm(raiz, f"{nombre}_Pie_{lado}", "cubo", (sx, -0.08, 0.12), (0.20, 0.34, 0.12), mat=mat_osc, subsurf=1)
        _crear_pieza_bm(raiz, f"{nombre}_Espinilla_{lado}", "cilindro", (sx, 0, 0.58), (0.18, 0.20, 0.42), mat=mat_arm, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Muslo_{lado}", "cilindro", (sx, 0, 1.42), (0.20, 0.22, 0.36), mat=mat_arm, subsurf=2)
    _crear_pieza_bm(raiz, f"{nombre}_Pecho", "cubo", (0, 0, 2.38), (0.64, 0.38, 0.44), mat=mat_arm, subsurf=2)
    _crear_pieza_bm(raiz, f"{nombre}_Reactor", "esfera", (0, -0.36, 2.42), (0.16, 0.10, 0.16), mat=mat_luz, subsurf=2)
    _crear_pieza_bm(raiz, f"{nombre}_Casco", "esfera", (0, 0, 3.12), (0.34, 0.36, 0.36), mat=mat_arm, subsurf=3)
    _crear_pieza_bm(raiz, f"{nombre}_Visor", "cubo", (0, -0.31, 3.14), (0.26, 0.08, 0.09), mat=mat_luz, subsurf=1)
    return raiz


def ia_crear_nave(nombre="Nave_Estelar", ubicacion=(0.0, 0.0, 1.5), color_casco=(0.86, 0.89, 0.94, 1.0), color_motor=(0.1, 0.75, 1.0, 1.0), escala=1.0):
    raiz = bpy.data.objects.new(nombre, None)
    raiz.empty_display_type = "PLAIN_AXES"
    raiz.location = ubicacion
    raiz.scale = (escala, escala, escala)
    bpy.context.collection.objects.link(raiz)
    mat_casco = ia_crear_material(f"{nombre}_Casco", color_casco, metalico=0.85, rugosidad=0.2)
    mat_motor = ia_crear_material(f"{nombre}_Motor", color_motor, metalico=0.0, rugosidad=0.1, emision_rgba=color_motor, fuerza_emision=8.0)
    _crear_pieza_bm(raiz, f"{nombre}_Fuselaje", "esfera", (0, 0, 0), (0.65, 2.4, 0.42), mat=mat_casco, subsurf=3, segs=36)
    for lado, sx in (("Izq", -1.65), ("Der", 1.65)):
        _crear_pieza_bm(raiz, f"{nombre}_Ala_{lado}", "cubo", (sx, 0.45, -0.04), (1.35, 0.75, 0.05), rot=(0, 0, 0.32 if sx < 0 else -0.32), mat=mat_casco, subsurf=2)
        _crear_pieza_bm(raiz, f"{nombre}_Fuego_{lado}", "esfera", (sx * 0.55, 2.15, 0.02), (0.20, 0.35, 0.20), mat=mat_motor, subsurf=2)
    return raiz


def ia_crear_criatura(nombre="Dragon_Organico", ubicacion=(0.0, 0.0, 0.0), color_piel=(0.16, 0.52, 0.26, 1.0), color_cresta=(0.95, 0.62, 0.12, 1.0), escala=1.0):
    return ia_esculpir_organico(nombre=nombre, ubicacion=(ubicacion[0], ubicacion[1], ubicacion[2] + 1.5), forma="busto_dragon", detalle=4, intensidad=0.35, color_rgba=color_piel, escala=escala)


def ia_crear_arquitectura(nombre="Fortaleza", ubicacion=(0.0, 0.0, 0.0), tipo="castillo", color_piedra=(0.46, 0.45, 0.43, 1.0), escala=1.0):
    raiz = bpy.data.objects.new(nombre, None)
    raiz.empty_display_type = "PLAIN_AXES"
    raiz.location = ubicacion
    raiz.scale = (escala, escala, escala)
    bpy.context.collection.objects.link(raiz)
    mat_piedra = ia_crear_material(f"{nombre}_Piedra", color_piedra, metalico=0.05, rugosidad=0.75)
    mat_techo = ia_crear_material(f"{nombre}_Tejado", (0.55, 0.14, 0.12, 1.0), metalico=0.1, rugosidad=0.45)
    _crear_pieza_bm(raiz, f"{nombre}_TorreCentral", "cubo", (0, 0, 1.8), (1.3, 1.3, 1.8), mat=mat_piedra, subsurf=1)
    _crear_pieza_bm(raiz, f"{nombre}_TechoCentral", "cono", (0, 0, 4.3), (1.55, 1.55, 0.9), mat=mat_techo, subsurf=1)
    return raiz


def ia_crear_arbol(nombre="Arbol", ubicacion=(0.0, 0.0, 0.0), color_copa=(0.14, 0.58, 0.22, 1.0), escala=1.0):
    raiz = bpy.data.objects.new(nombre, None)
    raiz.empty_display_type = "PLAIN_AXES"
    raiz.location = ubicacion
    raiz.scale = (escala, escala, escala)
    bpy.context.collection.objects.link(raiz)
    mat_tronco = ia_crear_material(f"{nombre}_Tronco", (0.28, 0.17, 0.09, 1.0), metalico=0.0, rugosidad=0.85)
    mat_hojas = ia_crear_material(f"{nombre}_Hojas", color_copa, metalico=0.05, rugosidad=0.55)
    _crear_pieza_bm(raiz, f"{nombre}_Tronco", "cilindro", (0, 0, 1.1), (0.24, 0.24, 1.1), mat=mat_tronco, subsurf=2)
    _crear_pieza_bm(raiz, f"{nombre}_Copa", "esfera", (0, 0, 2.7), (1.2, 1.2, 1.0), mat=mat_hojas, subsurf=3)
    return raiz


def ia_crear_malla_alta_densidad(nombre="Malla_Alta_Densidad", ubicacion=(0.0, 0.0, 1.5), resolucion=96, amplitud=0.35, color_rgba=(0.2, 0.65, 1.0, 1.0), metalico=0.75):
    return ia_esculpir_organico(nombre=nombre, ubicacion=ubicacion, forma="organica", detalle=4, intensidad=amplitud, color_rgba=color_rgba, metalico=metalico)


# ---- Piezas fiables para que la IA componga en vez de inventar API de bpy ----
def _malla_revolucion(perfil, n):
    # Geometria pura (sin bpy): gira un perfil [(radio, altura), ...] alrededor del eje Z.
    pts = [(float(r), float(z)) for r, z in perfil]
    verts, anillos = [], []
    for r, z in pts:
        if abs(r) < 1e-5:
            verts.append((0.0, 0.0, z))
            anillos.append([len(verts) - 1] * n)
        else:
            base = len(verts)
            for k in range(n):
                a = math.tau * k / n
                verts.append((r * math.cos(a), r * math.sin(a), z))
            anillos.append([base + k for k in range(n)])
    caras = []
    for i in range(len(pts) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            cara = [anillos[i][k], anillos[i][k2], anillos[i + 1][k2], anillos[i + 1][k]]
            cara = [v for j, v in enumerate(cara) if v not in cara[:j]]
            if len(cara) >= 3:
                caras.append(tuple(cara))
    return verts, caras


def ia_revolucion(nombre, perfil, ubicacion=(0.0, 0.0, 0.0), segmentos=48, material=None, suavizar=True):
    # Solido de revolucion: copas, jarrones, botellas, torres, columnas, cascos, lamparas.
    if len(perfil) < 2:
        raise ValueError("El perfil necesita al menos 2 puntos (radio, altura)")
    verts, caras = _malla_revolucion(perfil, max(3, int(segmentos)))
    mesh = bpy.data.meshes.new(nombre + "_Mesh")
    mesh.from_pydata(verts, [], caras)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = bool(suavizar)
    obj = bpy.data.objects.new(nombre, mesh)
    obj.location = ubicacion
    bpy.context.collection.objects.link(obj)
    if material is not None:
        obj.data.materials.append(material)
    return obj


def ia_tubo(nombre, puntos, radio=0.05, ubicacion=(0.0, 0.0, 0.0), material=None, resolucion=8):
    # Tubo curvo que sigue una lista de puntos [(x, y, z), ...]: colas, tentaculos, cables, ramas, cuernos.
    if len(puntos) < 2:
        raise ValueError("El tubo necesita al menos 2 puntos (x, y, z)")
    curva = bpy.data.curves.new(nombre + "_Curva", "CURVE")
    curva.dimensions = "3D"
    curva.bevel_depth = float(radio)
    curva.bevel_resolution = int(resolucion)
    curva.use_fill_caps = True
    curva.resolution_u = 12
    spline = curva.splines.new("NURBS")
    spline.points.add(len(puntos) - 1)
    for p, (x, y, z) in zip(spline.points, puntos):
        p.co = (float(x), float(y), float(z), 1.0)
    spline.order_u = min(4, len(puntos))
    spline.use_endpoint_u = True
    obj = bpy.data.objects.new(nombre, curva)
    obj.location = ubicacion
    bpy.context.collection.objects.link(obj)
    if material is not None:
        obj.data.materials.append(material)
    return obj


def ia_agrupar(nombre, objetos):
    # Mete los objetos en una coleccion con nombre (orden en la escena).
    col = bpy.data.collections.get(nombre)
    if col is None:
        col = bpy.data.collections.new(nombre)
        bpy.context.scene.collection.children.link(col)
    for o in objetos:
        if o is None:
            continue
        for c in list(o.users_collection):
            if c is not col:
                c.objects.unlink(o)
        if o.name not in col.objects:
            col.objects.link(o)
    return col


def ia_simetria(obj, eje="X", fusionar=True):
    # Modificador espejo: modela solo una mitad.
    mod = obj.modifiers.new(name="Simetria_IA", type="MIRROR")
    e = str(eje).upper()
    mod.use_axis[0] = "X" in e
    mod.use_axis[1] = "Y" in e
    mod.use_axis[2] = "Z" in e
    mod.use_mirror_merge = bool(fusionar)
    return mod


def ia_bisel(obj, ancho=0.02, segmentos=3):
    # Bordes biselados: da realismo a las aristas duras.
    mod = obj.modifiers.new(name="Bisel_IA", type="BEVEL")
    mod.width = float(ancho)
    mod.segments = int(segmentos)
    mod.limit_method = "ANGLE"
    return mod


def servidor_tcp():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind((HOST, PORT))
        srv.listen(8)
    except Exception as e:
        print("[IA MCP Bridge] Puerto 9876 ocupado:", e)
        return

    while True:
        try:
            conn, _ = srv.accept()
            conn.settimeout(30.0)
            datos = b""
            while True:
                trozo = conn.recv(65536)
                if not trozo:
                    break
                datos += trozo
                if b"\\n__END_IA__\\n" in datos:
                    break
            raw = datos.replace(b"\\n__END_IA__\\n", b"").decode("utf-8", errors="replace")
            peticion = json.loads(raw)
            ev = threading.Event()
            res_box = {}
            cola_comandos.put((peticion, ev, res_box))
            ev.wait(timeout=28.0)
            salida = json.dumps(
                res_box.get("resp", {"ok": False, "error": "Timeout ejecutando en Blender"}),
                ensure_ascii=False,
            )
            conn.sendall((salida + "\\n__END_IA__\\n").encode("utf-8"))
            conn.close()
        except Exception:
            try:
                conn.close()
            except Exception:
                pass


def obtener_estado_escena():
    objetos = []
    total_vertices = 0
    escena = bpy.context.scene
    if escena:
        for obj in escena.objects:
            verts = len(obj.data.vertices) if getattr(obj, "data", None) and hasattr(obj.data, "vertices") else 0
            total_vertices += verts
            if obj.parent is None:
                objetos.append({
                    "nombre": obj.name,
                    "tipo": obj.type,
                    "ubicacion": [round(float(v), 2) for v in obj.location],
                })
    return {
        "ok": True,
        "total_objetos": len(escena.objects) if escena else 0,
        "total_vertices": total_vertices,
        "principales": objetos[:35],
    }


def capturar_viewport(ruta_png, alta_calidad=False):
    try:
        escena = bpy.context.scene
        escena.render.filepath = ruta_png
        escena.render.image_settings.file_format = 'PNG'
        escena.render.resolution_percentage = 100
        if alta_calidad:
            escena.render.resolution_x = 1920
            escena.render.resolution_y = 1080
            if hasattr(escena, "eevee"):
                escena.eevee.taa_render_samples = 64
            if not escena.camera:
                ia_estudio_profesional()
            bpy.ops.render.render(write_still=True)
            return {"ok": True, "ruta": ruta_png}

        escena.render.resolution_x = 1280
        escena.render.resolution_y = 720
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == 'VIEW_3D':
                    with bpy.context.temp_override(window=window, area=area):
                        bpy.ops.render.opengl(write_still=True)
                    return {"ok": True, "ruta": ruta_png}
        bpy.ops.render.render(write_still=True)
        return {"ok": True, "ruta": ruta_png}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def limpiar_codigo(codigo):
    codigo = codigo.strip()
    m = re.match(r"^```[a-zA-Z0-9_]*\\s*\\n(.*?)```$", codigo, flags=re.S)
    if m:
        codigo = m.group(1)
    codigo = re.sub(
        r"bpy\\.ops\\.wm\\.read_factory_settings\\([^)]*\\)",
        "bpy.data.batch_remove(list(bpy.data.objects))",
        codigo,
    )
    return codigo


def procesar_en_hilo_principal():
    while not cola_comandos.empty():
        peticion, ev, res_box = cola_comandos.get()
        accion = peticion.get("accion")
        try:
            if accion == "ping":
                res_box["resp"] = {"ok": True, "mensaje": "Blender MCP conectado"}
            elif accion == "estado":
                res_box["resp"] = obtener_estado_escena()
            elif accion == "captura":
                res_box["resp"] = capturar_viewport(
                    peticion.get("ruta", ""), bool(peticion.get("alta_calidad", False))
                )
            elif accion == "ejecutar":
                codigo = limpiar_codigo(peticion.get("codigo", ""))
                buf_out = io.StringIO()
                old_stdout = sys.stdout
                sys.stdout = buf_out
                try:
                    ns = {
                        "bpy": bpy,
                        "bmesh": bmesh,
                        "math": math,
                        "random": random,
                        "Vector": Vector,
                        "Euler": Euler,
                        "noise": noise,
                        "ia_crear_material": ia_crear_material,
                        "ia_suavizar_y_subdividir": ia_suavizar_y_subdividir,
                        "ia_esculpir_organico": ia_esculpir_organico,
                        "ia_crear_personaje_pro": ia_crear_personaje_pro,
                        "ia_estudio_profesional": ia_estudio_profesional,
                        "ia_crear_muneco": ia_crear_muneco,
                        "ia_crear_robot": ia_crear_robot,
                        "ia_crear_nave": ia_crear_nave,
                        "ia_crear_criatura": ia_crear_criatura,
                        "ia_crear_arquitectura": ia_crear_arquitectura,
                        "ia_crear_arbol": ia_crear_arbol,
                        "ia_crear_malla_alta_densidad": ia_crear_malla_alta_densidad,
                        "ia_revolucion": ia_revolucion,
                        "ia_tubo": ia_tubo,
                        "ia_agrupar": ia_agrupar,
                        "ia_simetria": ia_simetria,
                        "ia_bisel": ia_bisel,
                        "__name__": "__main__",
                        "__builtins__": __builtins__,
                    }
                    exec(compile(codigo, "<ia_mcp_live>", "exec"), ns, ns)
                finally:
                    sys.stdout = old_stdout

                for window in bpy.context.window_manager.windows:
                    for area in window.screen.areas:
                        if area.type == 'VIEW_3D':
                            area.tag_redraw()

                res_box["resp"] = {
                    "ok": True,
                    "stdout": buf_out.getvalue()[-800:],
                    "estado": obtener_estado_escena(),
                }
            else:
                res_box["resp"] = {"ok": False, "error": "Acción desconocida"}
        except Exception:
            res_box["resp"] = {"ok": False, "error": traceback.format_exc()}
        finally:
            ev.set()
    return 0.03


def asegurar_timer():
    if not bpy.app.timers.is_registered(procesar_en_hilo_principal):
        bpy.app.timers.register(procesar_en_hilo_principal, first_interval=0.03, persistent=True)


@persistent
def al_cargar_escena(dummy):
    asegurar_timer()


def register():
    global _servidor_iniciado
    if not _servidor_iniciado:
        _servidor_iniciado = True
        t = threading.Thread(target=servidor_tcp, daemon=True)
        t.start()
    asegurar_timer()
    if al_cargar_escena not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(al_cargar_escena)
    print("[IA MCP Bridge] Add-on v5.0 Sculpt & Studio activo en 127.0.0.1:9876")


def unregister():
    if bpy.app.timers.is_registered(procesar_en_hilo_principal):
        bpy.app.timers.unregister(procesar_en_hilo_principal)
    if al_cargar_escena in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(al_cargar_escena)


if __name__ == "__main__":
    register()
'''


def cargar_json(ruta, defecto):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar_json(ruta, datos):
    try:
        tmp = ruta + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        os.replace(tmp, ruta)
    except Exception:
        pass


def hash_api_key(clave):
    return hashlib.sha256(clave.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
#  Localizador y Capturador Exclusivo de la Ventana del Juego (HWND)
# --------------------------------------------------------------------------
def obtener_rect_ventana_juego(nombre_parcial=""):
    """Devuelve (hwnd, titulo_real, (x1, y1, x2, y2)) recortado al área interior del juego."""
    if os.name != "nt":
        return None, "", None
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    objetivo = (nombre_parcial or "").strip().lower()
    encontrado = []

    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

    def cb(hwnd, lParam):
        if user32.IsWindowVisible(hwnd) and not user32.IsIconic(hwnd):
            largo = user32.GetWindowTextLengthW(hwnd)
            if largo > 0:
                buf = ctypes.create_unicode_buffer(largo + 1)
                user32.GetWindowTextW(hwnd, buf, largo + 1)
                titulo = buf.value.strip()
                if titulo and "Mi IA · Estudio Pro 3D" not in titulo:
                    if objetivo and objetivo in titulo.lower():
                        encontrado.append((hwnd, titulo))
                        return False
        return True

    if objetivo:
        user32.EnumWindows(EnumWindowsProc(cb), 0)

    if not encontrado:
        fg = user32.GetForegroundWindow()
        if fg:
            largo = user32.GetWindowTextLengthW(fg)
            if largo > 0:
                buf = ctypes.create_unicode_buffer(largo + 1)
                user32.GetWindowTextW(fg, buf, largo + 1)
                tit_fg = buf.value.strip()
                if tit_fg and "Mi IA · Estudio Pro 3D" not in tit_fg:
                    encontrado.append((fg, tit_fg))

    if not encontrado:
        return None, "", None

    hwnd, titulo_real = encontrado[0]
    rect = wintypes.RECT()
    pt_tl = wintypes.POINT(0, 0)
    if user32.GetClientRect(hwnd, ctypes.byref(rect)) and user32.ClientToScreen(hwnd, ctypes.byref(pt_tl)):
        x1 = pt_tl.x
        y1 = pt_tl.y
        x2 = x1 + rect.right
        y2 = y1 + rect.bottom
        if (x2 - x1) > 40 and (y2 - y1) > 40:
            return hwnd, titulo_real, (x1, y1, x2, y2)

    wrect = wintypes.RECT()
    if user32.GetWindowRect(hwnd, ctypes.byref(wrect)):
        return hwnd, titulo_real, (wrect.left, wrect.top, wrect.right, wrect.bottom)

    return hwnd, titulo_real, None


def capturar_pantalla_en_vivo(ruta_salida, nombre_ventana=""):
    """Captura EXCLUSIVAMENTE la ventana del juego si está vinculada, recortando el resto."""
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    _, titulo_ventana, bbox = obtener_rect_ventana_juego(nombre_ventana)
    try:
        from PIL import ImageGrab

        img = ImageGrab.grab(bbox=bbox) if bbox else ImageGrab.grab()
        img.thumbnail((854, 480))
        img.save(ruta_salida, format="PNG")
        return True, titulo_ventana, bbox
    except Exception:
        pass

    if os.name == "nt":
        try:
            if bbox:
                x1, y1, x2, y2 = bbox
                w, h = max(10, x2 - x1), max(10, y2 - y1)
                ps_script = (
                    "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
                    f"$bmp = New-Object System.Drawing.Bitmap({w}, {h}); "
                    "$g = [System.Drawing.Graphics]::FromImage($bmp); "
                    f"$g.CopyFromScreen({x1}, {y1}, 0, 0, $bmp.Size); "
                    "$bmp.Save($env:IA_SCR_OUT, [System.Drawing.Imaging.ImageFormat]::Png); "
                    "$g.Dispose(); $bmp.Dispose()"
                )
            else:
                ps_script = (
                    "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
                    "$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; "
                    "$bmp = New-Object System.Drawing.Bitmap($b.Width, $b.Height); "
                    "$g = [System.Drawing.Graphics]::FromImage($bmp); "
                    "$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size); "
                    "$bmp.Save($env:IA_SCR_OUT, [System.Drawing.Imaging.ImageFormat]::Png); "
                    "$g.Dispose(); $bmp.Dispose()"
                )
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
                env={**os.environ, "IA_SCR_OUT": ruta_salida},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                timeout=3.0,
                check=True,
            )
            return os.path.isfile(ruta_salida), titulo_ventana, bbox
        except Exception:
            return False, titulo_ventana, bbox
    return False, titulo_ventana, bbox


def buscar_blender(ruta_guardada=""):
    if ruta_guardada and os.path.isfile(ruta_guardada):
        return ruta_guardada
    en_path = shutil.which("blender")
    if en_path:
        return en_path
    if os.name == "nt":
        patrones = [
            r"C:\Program Files\Blender Foundation\Blender*\blender.exe",
            r"C:\Program Files (x86)\Blender Foundation\Blender*\blender.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Blender Foundation\Blender*\blender.exe"),
        ]
        encontrados = []
        for pat in patrones:
            encontrados.extend(glob.glob(pat))
        if encontrados:
            encontrados.sort(reverse=True)
            return encontrados[0]
    elif sys.platform == "darwin":
        mac = "/Applications/Blender.app/Contents/MacOS/Blender"
        if os.path.isfile(mac):
            return mac
    return None


def instalar_addon_en_blender():
    os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
    with open(SCRIPT_PUENTE_BLENDER, "w", encoding="utf-8") as f:
        f.write(CODIGO_ADDON_BLENDER)

    carpetas_config = []
    if os.name == "nt":
        base = os.path.expandvars(r"%APPDATA%\Blender Foundation\Blender")
        if os.path.isdir(base):
            carpetas_config = glob.glob(os.path.join(base, "*"))
    elif sys.platform == "darwin":
        base = os.path.expanduser("~/Library/Application Support/Blender")
        if os.path.isdir(base):
            carpetas_config = glob.glob(os.path.join(base, "*"))
    else:
        base = os.path.expanduser("~/.config/blender")
        if os.path.isdir(base):
            carpetas_config = glob.glob(os.path.join(base, "*"))

    for ver_dir in carpetas_config:
        if os.path.isdir(ver_dir):
            addons_dir = os.path.join(ver_dir, "scripts", "addons")
            os.makedirs(addons_dir, exist_ok=True)
            destino = os.path.join(addons_dir, "ia_mcp_bridge.py")
            with open(destino, "w", encoding="utf-8") as f:
                f.write(CODIGO_ADDON_BLENDER)


def escribir_modulos_control():
    """Genera ia_web_control.py e ia_game_control.py con enfoque exclusivo en ventana de juego y bucle reactivo."""
    os.makedirs(CARPETA_PROYECTOS, exist_ok=True)

    ruta_web = os.path.join(CARPETA_PROYECTOS, "ia_web_control.py")
    contenido_web = '''# -*- coding: utf-8 -*-
"""Controlador Web Automático para scripts generados por Mi IA Pro."""
import time
import urllib.request
import webbrowser


def controlar_pagina(url, acciones=None, headless=False):
    acciones = acciones or []
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            page = browser.new_page()
            page.goto(url, timeout=20000)
            for act in acciones:
                tipo = act[0]
                if tipo == "click":
                    page.click(act[1])
                elif tipo == "fill":
                    page.fill(act[1], act[2])
                elif tipo == "press":
                    page.press(act[1], act[2])
                elif tipo == "wait":
                    time.sleep(float(act[1]))
                elif tipo == "screenshot":
                    page.screenshot(path=act[1])
            titulo = page.title()
            if not headless:
                time.sleep(4)
            browser.close()
            return titulo
    except ImportError:
        webbrowser.open(url)
        with urllib.request.urlopen(url, timeout=10) as r:
            return f"HTTP {r.status} - {url}"
'''
    with open(ruta_web, "w", encoding="utf-8") as f:
        f.write(contenido_web)

    ruta_game = os.path.join(CARPETA_PROYECTOS, "ia_game_control.py")
    contenido_game = f'''# -*- coding: utf-8 -*-
"""Controlador Exclusivo de Ventana de Videojuego + Visión Reactiva en Tiempo Real (Freno ALT)."""
import base64
import ctypes
from ctypes import wintypes
import http.client
import io
import json
import os
import re
import subprocess
import sys
import time

ARCHIVO_CONFIG = r"{ARCHIVO_CONFIG}"
SENAL_STOP = r"{SENAL_STOP_CONTROL}"
CAPTURA_TEMP = r"{CAPTURA_PANTALLA_PNG}"

TECLAS_DI = {{
    "esc": 0x01, "1": 0x02, "2": 0x03, "3": 0x04, "4": 0x05, "5": 0x06,
    "6": 0x07, "7": 0x08, "8": 0x09, "9": 0x0A, "0": 0x0B,
    "tab": 0x0F, "q": 0x10, "w": 0x11, "e": 0x12, "r": 0x13, "t": 0x14,
    "y": 0x15, "u": 0x16, "i": 0x17, "o": 0x18, "p": 0x19,
    "enter": 0x1C, "ctrl": 0x1D, "a": 0x1E, "s": 0x1F, "d": 0x20, "f": 0x21,
    "g": 0x22, "h": 0x23, "j": 0x24, "k": 0x25, "l": 0x26,
    "shift": 0x2A, "z": 0x2C, "x": 0x2D, "c": 0x2E, "v": 0x2F, "b": 0x30,
    "n": 0x31, "m": 0x32, "space": 0x39, "espacio": 0x39,
    "f1": 0x3B, "f2": 0x3C, "f3": 0x3D, "f5": 0x3F,
}}

_detenido = False
_overlay_proc = None
_hwnd_objetivo = None
_titulo_objetivo = ""

if os.name == "nt":
    user32 = ctypes.windll.user32
    PUL = ctypes.POINTER(ctypes.c_ulong)

    class KeyBdInput(ctypes.Structure):
        _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort), ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong), ("dwExtraInfo", PUL)]

    class MouseInput(ctypes.Structure):
        _fields_ = [("dx", ctypes.c_long), ("dy", ctypes.c_long), ("mouseData", ctypes.c_ulong), ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong), ("dwExtraInfo", PUL)]

    class HardwareInput(ctypes.Structure):
        _fields_ = [("uMsg", ctypes.c_ulong), ("wParamL", ctypes.c_short), ("wParamH", ctypes.c_ushort)]

    class Input_I(ctypes.Union):
        _fields_ = [("ki", KeyBdInput), ("mi", MouseInput), ("hi", HardwareInput)]

    class Input(ctypes.Structure):
        _fields_ = [("type", ctypes.c_ulong), ("ii", Input_I)]


def _leer_cfg():
    try:
        with open(ARCHIVO_CONFIG, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {{"control_juegos_permitido": True, "mostrar_banner_alt": True, "modelo": "qwen2.5:7b"}}


def debe_detenerse():
    global _detenido
    if _detenido or os.path.isfile(SENAL_STOP):
        _detenido = True
        return True
    if os.name == "nt":
        if user32.GetAsyncKeyState(0x12) & 0x8000:
            _detenido = True
            return True
    return False


def _lanzar_mini_banner_alt(titulo_juego=""):
    global _overlay_proc
    cfg = _leer_cfg()
    if not cfg.get("mostrar_banner_alt", True):
        return
    etq = f"🎮 Enfocado en: {{titulo_juego[:26]}} · Presiona [ALT] para detener" if titulo_juego else "🎮 IA jugando · Presiona [ALT] para dejar de controlar"
    codigo_banner = """
import ctypes, os, tkinter as tk
root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
try:
    root.attributes("-alpha", 0.92)
except Exception:
    pass
root.configure(bg="#141418")
sw = root.winfo_screenwidth()
root.geometry(f"490x38+{{(sw - 490)//2}}+10")
frm = tk.Frame(root, bg="#141418", highlightbackground="#e07a5f", highlightthickness=1)
frm.pack(fill="both", expand=True)
tk.Label(frm, text=%r, bg="#141418", fg="#f2f0eb", font=("Segoe UI", 9, "bold")).pack(side="left", padx=10)
def vigilar():
    if os.path.isfile(r"%s") or (os.name == "nt" and (ctypes.windll.user32.GetAsyncKeyState(0x12) & 0x8000)):
        with open(r"%s", "w") as f: f.write("stop")
        root.destroy()
        return
    root.after(35, vigilar)
root.after(35, vigilar)
root.mainloop()
""" % (etq, SENAL_STOP, SENAL_STOP)
    try:
        _overlay_proc = subprocess.Popen(
            [PYTHON_EXE, "-c", codigo_banner],
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except Exception:
        pass


def iniciar_sesion_control(nombre_ventana=""):
    global _detenido
    cfg = _leer_cfg()
    if not cfg.get("control_juegos_permitido", True):
        raise RuntimeError("El control de videojuegos/mouse está desactivado en la barra de la IA.")
    _detenido = False
    if os.path.isfile(SENAL_STOP):
        try:
            os.remove(SENAL_STOP)
        except Exception:
            pass
    if nombre_ventana:
        fijar_ventana_objetivo(nombre_ventana)
    _lanzar_mini_banner_alt(_titulo_objetivo or nombre_ventana)


def finalizar_sesion_control():
    global _overlay_proc
    try:
        with open(SENAL_STOP, "w") as f:
            f.write("done")
    except Exception:
        pass
    if _overlay_proc and _overlay_proc.poll() is None:
        try:
            _overlay_proc.terminate()
        except Exception:
            pass


def fijar_ventana_objetivo(nombre_parcial):
    """Bloquea el foco y las coordenadas exclusivamente en la pestaña/ventana elegida."""
    global _hwnd_objetivo, _titulo_objetivo
    if os.name != "nt":
        return False
    objetivo = (nombre_parcial or "").strip().lower()
    encontrado = []
    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

    def cb(hwnd, lParam):
        if user32.IsWindowVisible(hwnd):
            largo = user32.GetWindowTextLengthW(hwnd)
            if largo > 0:
                buf = ctypes.create_unicode_buffer(largo + 1)
                user32.GetWindowTextW(hwnd, buf, largo + 1)
                tit = buf.value.strip()
                if tit and "Mi IA · Estudio Pro 3D" not in tit:
                    if not objetivo or objetivo in tit.lower():
                        encontrado.append((hwnd, tit))
                        return False
        return True

    user32.EnumWindows(EnumWindowsProc(cb), 0)
    if encontrado:
        _hwnd_objetivo, _titulo_objetivo = encontrado[0]
        user32.ShowWindow(_hwnd_objetivo, 9)
        user32.SetForegroundWindow(_hwnd_objetivo)
        time.sleep(0.12)
        return True
    return False


def enfocar_juego(nombre_parcial):
    return fijar_ventana_objetivo(nombre_parcial)


def obtener_caja_ventana():
    """Devuelve (x1, y1, x2, y2) exclusivos de la ventana del juego elegido."""
    global _hwnd_objetivo
    if os.name != "nt":
        return (0, 0, 1920, 1080)
    hwnd = _hwnd_objetivo or user32.GetForegroundWindow()
    if hwnd and not user32.IsWindow(hwnd):
        _hwnd_objetivo = None
        hwnd = user32.GetForegroundWindow()
    rect = wintypes.RECT()
    pt = wintypes.POINT(0, 0)
    if hwnd and user32.GetClientRect(hwnd, ctypes.byref(rect)) and user32.ClientToScreen(hwnd, ctypes.byref(pt)):
        if rect.right > 40 and rect.bottom > 40:
            return (pt.x, pt.y, pt.x + rect.right, pt.y + rect.bottom)
    return (0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1))


def asegurar_foco_en_juego():
    if os.name == "nt" and _hwnd_objetivo and user32.IsWindow(_hwnd_objetivo):
        if user32.GetForegroundWindow() != _hwnd_objetivo:
            user32.SetForegroundWindow(_hwnd_objetivo)
            time.sleep(0.05)


def mover_mouse_ventana(rx, ry, suave=True, pasos=14):
    """Mueve el mouse usando coordenadas relativas (0.0 a 1.0) EXCLUSIVAMENTE dentro del juego."""
    if debe_detenerse() or os.name != "nt":
        return
    asegurar_foco_en_juego()
    x1, y1, x2, y2 = obtener_caja_ventana()
    rx = max(0.01, min(0.99, float(rx)))
    ry = max(0.01, min(0.99, float(ry)))
    tx = int(x1 + (x2 - x1) * rx)
    ty = int(y1 + (y2 - y1) * ry)
    mover_mouse(tx, ty, suave=suave, pasos=pasos)


def mover_mouse(x, y, suave=True, pasos=14):
    """Mueve el mouse asegurando que jamás salga de la ventana del juego fijada."""
    if debe_detenerse() or os.name != "nt":
        return
    asegurar_foco_en_juego()
    x1, y1, x2, y2 = obtener_caja_ventana()
    x = max(x1 + 2, min(x2 - 2, int(x)))
    y = max(y1 + 2, min(y2 - 2, int(y)))
    if not suave:
        user32.SetCursorPos(x, y)
        return
    pt = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    x0, y0 = pt.x, pt.y
    for i in range(1, pasos + 1):
        if debe_detenerse():
            return
        t = i / pasos
        user32.SetCursorPos(int(x0 + (x - x0) * t), int(y0 + (y - y0) * t))
        time.sleep(0.008)


def clic_mouse(boton="izquierdo", doble=False):
    if debe_detenerse() or os.name != "nt":
        return
    asegurar_foco_en_juego()
    down, up = (0x0002, 0x0004) if boton == "izquierdo" else (0x0008, 0x0010)
    extra = ctypes.c_ulong(0)
    for _ in range(2 if doble else 1):
        if debe_detenerse():
            return
        ii1 = Input_I()
        ii1.mi = MouseInput(0, 0, 0, down, 0, ctypes.pointer(extra))
        user32.SendInput(1, ctypes.pointer(Input(0, ii1)), ctypes.sizeof(Input))
        time.sleep(0.025)
        ii2 = Input_I()
        ii2.mi = MouseInput(0, 0, 0, up, 0, ctypes.pointer(extra))
        user32.SendInput(1, ctypes.pointer(Input(0, ii2)), ctypes.sizeof(Input))
        time.sleep(0.03)


def arrastrar_mouse(x1, y1, x2, y2):
    if debe_detenerse() or os.name != "nt":
        return
    mover_mouse(x1, y1, suave=True)
    extra = ctypes.c_ulong(0)
    ii1 = Input_I()
    ii1.mi = MouseInput(0, 0, 0, 0x0002, 0, ctypes.pointer(extra))
    user32.SendInput(1, ctypes.pointer(Input(0, ii1)), ctypes.sizeof(Input))
    mover_mouse(x2, y2, suave=True, pasos=20)
    ii2 = Input_I()
    ii2.mi = MouseInput(0, 0, 0, 0x0004, 0, ctypes.pointer(extra))
    user32.SendInput(1, ctypes.pointer(Input(0, ii2)), ctypes.sizeof(Input))


def presionar_tecla(tecla, duracion=0.10):
    if debe_detenerse() or os.name != "nt":
        return
    asegurar_foco_en_juego()
    sc = TECLAS_DI.get(tecla.lower())
    if sc is None:
        return
    extra = ctypes.c_ulong(0)
    ii1 = Input_I()
    ii1.ki = KeyBdInput(0, sc, 0x0008, 0, ctypes.pointer(extra))
    user32.SendInput(1, ctypes.pointer(Input(1, ii1)), ctypes.sizeof(Input))
    fin = time.time() + float(duracion)
    while time.time() < fin:
        if debe_detenerse():
            break
        time.sleep(0.015)
    ii2 = Input_I()
    ii2.ki = KeyBdInput(0, sc, 0x0008 | 0x0002, 0, ctypes.pointer(extra))
    user32.SendInput(1, ctypes.pointer(Input(1, ii2)), ctypes.sizeof(Input))


def escribir_texto(texto, intervalo=0.0):
    """Escritura Unicode acelerada: envía bloques de caracteres en una sola llamada a Windows."""
    if debe_detenerse() or os.name != "nt" or not texto:
        return
    asegurar_foco_en_juego()
    extra = ctypes.c_ulong(0)
    contenido = str(texto)[:2000]
    tam_lote = 96
    for inicio in range(0, len(contenido), tam_lote):
        if debe_detenerse():
            break
        lote = contenido[inicio:inicio + tam_lote]
        eventos = (Input * (len(lote) * 2))()
        for indice, caracter in enumerate(lote):
            codigo = ord(caracter)
            down = Input_I()
            down.ki = KeyBdInput(0, codigo, 0x0004, 0, ctypes.pointer(extra))
            up = Input_I()
            up.ki = KeyBdInput(0, codigo, 0x0004 | 0x0002, 0, ctypes.pointer(extra))
            eventos[indice * 2] = Input(1, down)
            eventos[indice * 2 + 1] = Input(1, up)
        enviados = user32.SendInput(len(eventos), eventos, ctypes.sizeof(Input))
        if enviados != len(eventos):
            # Respaldo carácter a carácter si Windows no acepta el lote completo.
            for caracter in lote:
                if debe_detenerse():
                    break
                codigo = ord(caracter)
                down = Input_I()
                down.ki = KeyBdInput(0, codigo, 0x0004, 0, ctypes.pointer(extra))
                up = Input_I()
                up.ki = KeyBdInput(0, codigo, 0x0004 | 0x0002, 0, ctypes.pointer(extra))
                user32.SendInput(1, ctypes.pointer(Input(1, down)), ctypes.sizeof(Input))
                user32.SendInput(1, ctypes.pointer(Input(1, up)), ctypes.sizeof(Input))
        if intervalo:
            time.sleep(max(0.0, float(intervalo)))


def mantener_teclas(teclas, duracion=0.25, intervalo=0.015):
    """Mantiene varias teclas simultáneamente; libera todas incluso al detenerse."""
    if debe_detenerse() or os.name != "nt":
        return
    asegurar_foco_en_juego()
    if isinstance(teclas, str):
        teclas = [x.strip() for x in teclas.replace("+", ",").split(",") if x.strip()]
    codigos = list(dict.fromkeys(TECLAS_DI[x.lower()] for x in teclas if x.lower() in TECLAS_DI))
    if not codigos:
        return
    extra = ctypes.c_ulong(0)
    pulsadas = []
    try:
        for sc in codigos:
            if debe_detenerse():
                break
            ii = Input_I()
            ii.ki = KeyBdInput(0, sc, 0x0008, 0, ctypes.pointer(extra))
            user32.SendInput(1, ctypes.pointer(Input(1, ii)), ctypes.sizeof(Input))
            pulsadas.append(sc)
        fin = time.monotonic() + max(0.03, min(float(duracion), 8.0))
        while time.monotonic() < fin and not debe_detenerse():
            time.sleep(max(0.005, float(intervalo)))
    finally:
        for sc in reversed(pulsadas):
            ii = Input_I()
            ii.ki = KeyBdInput(0, sc, 0x0008 | 0x0002, 0, ctypes.pointer(extra))
            user32.SendInput(1, ctypes.pointer(Input(1, ii)), ctypes.sizeof(Input))


def mover_wasd(direccion="w", duracion=0.35, correr=False):
    """Camina con WASD; admite diagonales como ['w','a'] y sprint con Shift."""
    if isinstance(direccion, str):
        teclas = [x.strip().lower() for x in direccion.replace("+", ",").split(",") if x.strip()]
    else:
        teclas = [str(x).lower() for x in direccion]
    validas = [x for x in teclas if x in ("w", "a", "s", "d")]
    if not validas:
        return
    if correr:
        validas.append("shift")
    mantener_teclas(validas, duracion=duracion)


def caminar(direccion="w", duracion=0.5):
    mover_wasd(direccion, duracion, correr=False)


def correr(direccion="w", duracion=0.5):
    mover_wasd(direccion, duracion, correr=True)


def combo_teclas(teclas, duracion=0.25):
    if debe_detenerse() or os.name != "nt":
        return
    asegurar_foco_en_juego()
    extra = ctypes.c_ulong(0)
    codigos = [TECLAS_DI[t.lower()] for t in teclas if t.lower() in TECLAS_DI]
    for sc in codigos:
        ii = Input_I()
        ii.ki = KeyBdInput(0, sc, 0x0008, 0, ctypes.pointer(extra))
        user32.SendInput(1, ctypes.pointer(Input(1, ii)), ctypes.sizeof(Input))
    fin = time.time() + float(duracion)
    while time.time() < fin:
        if debe_detenerse():
            break
        time.sleep(0.015)
    for sc in reversed(codigos):
        ii = Input_I()
        ii.ki = KeyBdInput(0, sc, 0x0008 | 0x0002, 0, ctypes.pointer(extra))
        user32.SendInput(1, ctypes.pointer(Input(1, ii)), ctypes.sizeof(Input))


def capturar_solo_juego_b64():
    """Captura exclusivamente el rectángulo interior de la ventana del juego."""
    bbox = obtener_caja_ventana()
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab(bbox=bbox)
        img.thumbnail((640, 360))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=75)
        raw = buf.getvalue()
        return base64.b64encode(raw).decode("ascii"), raw
    except Exception:
        return None, None


def _detectar_modelo_vision(modelo_defecto):
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=2)
        conn.request("GET", "/api/tags")
        data = json.loads(conn.getresponse().read().decode("utf-8"))
        conn.close()
        for m in data.get("models", []):
            nom = m.get("name", "")
            if any(v in nom.lower() for v in ("vl", "llava", "vision", "moondream", "minicpm-v")):
                return nom
    except Exception:
        pass
    return modelo_defecto


def jugar_en_tiempo_real(nombre_ventana="", instruccion="Juega activamente según lo que ves en pantalla", max_segundos=3600, pausa_evento=None):
    """Bucle continuo de visión exclusiva; permite pausa/reanudación y freno ALT."""
    if nombre_ventana:
        fijar_ventana_objetivo(nombre_ventana)
    cfg = _leer_cfg()
    modelo = _detectar_modelo_vision(cfg.get("modelo", "qwen2.5:7b"))
    fin = time.time() + float(max_segundos)
    firma_anterior = None

    while time.time() < fin and not debe_detenerse():
        if pausa_evento is not None:
            while pausa_evento.is_set() and not debe_detenerse():
                time.sleep(0.08)
        if debe_detenerse():
            break
        asegurar_foco_en_juego()
        b64, raw = capturar_solo_juego_b64()
        if not b64:
            time.sleep(0.05)
            continue

        # Muestreo ultrarrápido de cambio visual para reaccionar al instante
        firma_actual = hash(raw[::32])
        if firma_actual == firma_anterior:
            time.sleep(0.01)
            continue
        firma_anterior = firma_actual

        prompt_vis = (
            f"Estás viendo EXCLUSIVAMENTE la ventana del juego '{{_titulo_objetivo}}'. Objetivo: {{instruccion}}. "
            "Interpreta la interfaz y el estado del juego: si aparece un menú, identifica y pulsa Jugar/Start/Play/Continuar; "
            "si hay tutorial, sigue las instrucciones visibles; reconoce botones, objetivos, obstáculos y peligros. "
            "Haz clic en el centro del botón correcto usando rx/ry. Si hay un campo de texto visible, puedes escribir "
            "una respuesta breve. Usa WASD, diagonales, Shift para correr y Space para saltar. "
            "No mantengas teclas más de 0.8 s por decisión. Responde SOLO JSON válido: "
            '{{"rx":0.5,"ry":0.5,"clic":"izquierdo|derecho|ninguno","teclas":["w"],"tecla":"ninguna",'
            '"texto":"","correr":false,"duracion":0.35,"observacion":"qué ves y qué harás"}}' 
        )
        try:
            conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=15)
            msg = {{"role": "user", "content": prompt_vis, "images": [b64]}}
            body = json.dumps({{"model": modelo, "messages": [msg], "stream": False, "options": {{"temperature": 0.1, "num_predict": 90}}}}).encode("utf-8")
            conn.request("POST", "/api/chat", body=body, headers={{"Content-Type": "application/json"}})
            resp = json.loads(conn.getresponse().read().decode("utf-8"))
            conn.close()
            txt = resp.get("message", {{}}).get("content", "")
            m = re.search(r"\\{{.*?\\}}", txt, flags=re.S)
            if m and not debe_detenerse():
                act = json.loads(m.group(0))
                if "rx" in act and "ry" in act:
                    mover_mouse_ventana(act["rx"], act["ry"], suave=True, pasos=8)
                if act.get("clic") in ("izquierdo", "derecho"):
                    clic_mouse(act["clic"])
                texto_entrada = str(act.get("texto", "") or "")
                if texto_entrada and not debe_detenerse():
                    escribir_texto(texto_entrada, intervalo=0.001)
                dur = max(0.05, min(float(act.get("duracion", 0.3)), 0.8))
                teclas_mov = act.get("teclas") or []
                if isinstance(teclas_mov, str):
                    teclas_mov = [x.strip() for x in teclas_mov.replace("+", ",").split(",") if x.strip()]
                if teclas_mov:
                    mover_wasd(teclas_mov, duracion=dur, correr=bool(act.get("correr", False)))
                elif act.get("tecla") and act["tecla"] != "ninguna":
                    presionar_tecla(act["tecla"], dur)
        except Exception:
            time.sleep(0.05)
'''
    with open(ruta_game, "w", encoding="utf-8") as f:
        f.write(contenido_game)


# --------------------------------------------------------------------------
#  Servidor API Local Compatible con OpenAI (/v1/chat/completions y /v1/models)
# --------------------------------------------------------------------------
class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class ManejadorAPILocal(http.server.BaseHTTPRequestHandler):
    app_ref = None

    def log_message(self, format, *args):
        pass

    def _enviar_json(self, codigo, datos):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.end_headers()

    def _verificar_auth(self):
        app = self.app_ref
        if not app or not app.cfg.get("api_activa", True):
            self._enviar_json(503, {"error": {"message": "Servidor API local desactivado."}})
            return False
        hash_guardado = app.cfg.get("api_key_hash", "")
        if not hash_guardado:
            self._enviar_json(
                401,
                {"error": {"message": "No hay ninguna API Key generada. Créala desde el botón '🔑 Generar API'."}},
            )
            return False
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            self._enviar_json(401, {"error": {"message": "Falta cabecera 'Authorization: Bearer <API_KEY>'."}})
            return False
        token = auth[7:].strip()
        if not secrets.compare_digest(hash_api_key(token), hash_guardado):
            self._enviar_json(401, {"error": {"message": "API Key inválida o revocada."}})
            return False
        return True

    def do_GET(self):
        if self.path.rstrip("/") in ("/v1/models", "/models"):
            if not self._verificar_auth():
                return
            app = self.app_ref
            modelos = app.modelos if (app and app.modelos) else [MODELO_DEFECTO]
            lista = [
                {"id": m, "object": "model", "created": int(time.time()), "owned_by": "mi-ia-local"}
                for m in modelos
            ]
            self._enviar_json(200, {"object": "list", "data": lista})
        else:
            self._enviar_json(200, {"status": "ok", "service": "Mi IA Local API v1"})

    def do_POST(self):
        if self.path.rstrip("/") not in ("/v1/chat/completions", "/chat/completions"):
            self._enviar_json(404, {"error": {"message": "Endpoint no encontrado. Usa /v1/chat/completions"}})
            return
        if not self._verificar_auth():
            return

        try:
            largo = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(largo).decode("utf-8", errors="replace")
            body = json.loads(raw) if raw else {}
        except Exception:
            self._enviar_json(400, {"error": {"message": "JSON mal formado."}})
            return

        app = self.app_ref
        modelo = body.get("model") or (app.cfg.get("modelo") if app else MODELO_DEFECTO)
        mensajes = body.get("messages") or []
        temp = float(body.get("temperature", 0.5))

        try:
            conn = http.client.HTTPConnection(OLLAMA_HOST, OLLAMA_PORT, timeout=180)
            payload_ollama = json.dumps({
                "model": modelo,
                "messages": mensajes,
                "stream": False,
                "options": {"temperature": temp},
            }).encode("utf-8")
            conn.request("POST", "/api/chat", body=payload_ollama, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            conn.close()

            texto_resp = data.get("message", {}).get("content", "")
            respuesta_openai = {
                "id": f"chatcmpl-{secrets.token_hex(12)}",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": modelo,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": texto_resp},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0),
                    "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0),
                },
            }
            self._enviar_json(200, respuesta_openai)
        except Exception as e:
            self._enviar_json(502, {"error": {"message": f"Error conectando con Ollama: {e}"}})


# --------------------------------------------------------------------------
#  Motor de Inspección y Control de Páginas Web (DOM + Acciones)
# --------------------------------------------------------------------------
def analizar_pagina_web(fuente):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "es-MX,es;q=0.9,en;q=0.8",
    }
    raw_html = ""
    titulo = fuente

    if os.path.isfile(fuente):
        with open(fuente, "r", encoding="utf-8", errors="replace") as f:
            raw_html = f.read()
        titulo = os.path.basename(fuente)
    else:
        url = fuente if fuente.startswith(("http://", "https://")) else "https://" + fuente
        fuente = url
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw_html = resp.read().decode("utf-8", errors="replace")

    m_tit = re.search(r"<title[^>]*>(.*?)</title>", raw_html, flags=re.S | re.I)
    if m_tit:
        titulo = re.sub(r"\s+", " ", html.unescape(m_tit.group(1))).strip()

    enlaces = []
    for href, txt in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', raw_html, flags=re.S | re.I):
        limpio = re.sub(r"<[^>]+>", "", html.unescape(txt)).strip()
        if limpio and len(limpio) < 80:
            enlaces.append({"texto": limpio, "href": href})
        if len(enlaces) >= 25:
            break

    botones = []
    for btxt in re.findall(r"<button[^>]*>(.*?)</button>", raw_html, flags=re.S | re.I):
        limpio = re.sub(r"<[^>]+>", "", html.unescape(btxt)).strip()
        if limpio and len(limpio) < 60:
            botones.append(limpio)
        if len(botones) >= 20:
            break

    inputs = []
    for tag in re.findall(r"<input[^>]+>", raw_html, flags=re.I):
        nombre = re.search(r'(?:name|id|placeholder)=["\']([^"\']+)["\']', tag, flags=re.I)
        tipo = re.search(r'type=["\']([^"\']+)["\']', tag, flags=re.I)
        inputs.append({
            "campo": nombre.group(1) if nombre else "input",
            "tipo": tipo.group(1) if tipo else "text",
        })
        if len(inputs) >= 15:
            break

    texto_limpio = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.S | re.I)
    texto_limpio = re.sub(r"<[^>]+>", " ", texto_limpio)
    texto_limpio = re.sub(r"\s+", " ", html.unescape(texto_limpio)).strip()[:3500]

    return {
        "fuente": fuente,
        "titulo": titulo,
        "botones": botones,
        "inputs": inputs,
        "enlaces": enlaces,
        "texto": texto_limpio,
    }


# --------------------------------------------------------------------------
#  Cliente Puente MCP en Vivo hacia Blender
# --------------------------------------------------------------------------
def consultar_puente_blender(payload_dict, timeout=3.0):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((BLENDER_BRIDGE_HOST, BLENDER_BRIDGE_PORT))
        mensaje = (json.dumps(payload_dict, ensure_ascii=False) + "\n__END_IA__\n").encode("utf-8")
        s.sendall(mensaje)
        datos = b""
        while True:
            trozo = s.recv(65536)
            if not trozo:
                break
            datos += trozo
            if b"\n__END_IA__\n" in datos:
                break
        s.close()
        raw = datos.replace(b"\n__END_IA__\n", b"").decode("utf-8", errors="replace")
        return json.loads(raw)
    except Exception as e:
        return {"ok": False, "error": str(e)}


def blender_en_linea():
    res = consultar_puente_blender({"accion": "ping"}, timeout=0.35)
    return bool(res.get("ok"))


# --------------------------------------------------------------------------
#  Motor de Búsqueda en Google y YouTube (sin API)
# --------------------------------------------------------------------------
def buscar_google_y_youtube(consulta, progreso_cb=None):
    resultados_web = []
    resultados_yt = []
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "es-MX,es;q=0.9,en;q=0.8",
    }

    def tarea_google_web():
        vistos = set()
        try:
            q_enc = urllib.parse.quote_plus(consulta)
            req_g = urllib.request.Request(
                f"https://www.google.com/search?q={q_enc}&hl=es&num=12", headers=headers
            )
            with urllib.request.urlopen(req_g, timeout=4) as resp:
                pag = resp.read().decode("utf-8", errors="replace")
            for href, tit in re.findall(
                r'<a[^>]+href="(https?://[^"&]+)"[^>]*><h3[^>]*>(.*?)</h3>', pag, flags=re.S
            ):
                if "google.com" in href or href in vistos:
                    continue
                vistos.add(href)
                limpio_t = re.sub(r"<[^>]+>", "", html.unescape(tit)).strip()
                if limpio_t:
                    resultados_web.append((limpio_t, href, ""))
        except Exception:
            pass

    def tarea_youtube():
        try:
            q_yt = urllib.parse.quote_plus(consulta)
            req = urllib.request.Request(
                f"https://www.youtube.com/results?search_query={q_yt}", headers=headers
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                html_yt = resp.read().decode("utf-8", errors="replace")

            ids_vistos = set()
            patron = re.findall(
                r'"videoRenderer":\{"videoId":"([a-zA-Z0-9_-]{11})".*?"title":\{"runs":\[\{"text":"(.*?)"\}',
                html_yt,
                flags=re.S,
            )
            for vid_id, raw_tit in patron:
                if vid_id in ids_vistos:
                    continue
                ids_vistos.add(vid_id)
                titulo_vid = raw_tit.encode("utf-8").decode("unicode_escape", errors="ignore")
                resultados_yt.append(
                    (titulo_vid, f"https://www.youtube.com/watch?v={vid_id}")
                )
                if len(resultados_yt) >= 8:
                    break
        except Exception:
            pass

    if progreso_cb:
        progreso_cb("🌐 Consultando Google y YouTube…")

    t1 = threading.Thread(target=tarea_google_web, daemon=True)
    t2 = threading.Thread(target=tarea_youtube, daemon=True)
    t1.start()
    t2.start()
    t1.join(timeout=4.5)
    t2.join(timeout=4.5)

    return resultados_web[:12], resultados_yt[:8]


# --------------------------------------------------------------------------
#  Aplicación Principal
# --------------------------------------------------------------------------
# --------------------------------------------------------------------------
#  Modo ayuda: escucha por micrófono con la palabra de activación «JC»
#  (usa el reconocimiento de voz que ya trae Windows; no hay que instalar nada)
# --------------------------------------------------------------------------
SCRIPT_ESCUCHA = r'''# -*- coding: utf-8 -*-
import json, os, queue, re, sys, time, unicodedata

def emitir(t):
    sys.stdout.write(t + "\n")
    sys.stdout.flush()

try:
    import sounddevice as sd
    from vosk import Model, KaldiRecognizer, SetLogLevel
    SetLogLevel(-1)
except Exception as e:
    emitir(f"ERROR|Faltan librerias de voz (vosk/sounddevice): {e}")
    sys.exit(2)

ruta_modelo = os.environ.get("IA_VOSK_MODEL", "")
if not ruta_modelo or not os.path.isdir(ruta_modelo):
    emitir(f"ERROR|No encontre la carpeta del modelo Vosk en: {ruta_modelo}")
    sys.exit(3)

try:
    modelo = Model(ruta_modelo)
except Exception as e:
    emitir(f"ERROR|No pude cargar el modelo Vosk: {e}")
    sys.exit(3)

ctrl = os.environ.get("IA_CTRL", "")
tdic = float(os.environ.get("IA_TDICT", "7"))
frases_raw = [x.strip().lower() for x in os.environ.get("IA_FRASES", "jota ce|jc").split("|") if x.strip()]
variantes_wake = set(frases_raw + ["jc", "j c", "jota ce", "jota c", "jota se", "jay see", "yei si", "jey si"])

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9\s]", "", s).strip()

q_audio = queue.Queue()
def callback_audio(indata, frames, time_info, status):
    q_audio.put(bytes(indata))

try:
    samplerate = int(sd.query_devices(None, "input")["default_samplerate"])
except Exception:
    samplerate = 16000

rec = KaldiRecognizer(modelo, samplerate)
modo_dictado = False
t_limite_dictado = 0.0

try:
    with sd.RawInputStream(samplerate=samplerate, blocksize=4000, dtype="int16", channels=1, callback=callback_audio):
        emitir("LISTO|es-Vosk")
        while True:
            accion = ""
            if ctrl and os.path.exists(ctrl):
                try:
                    with open(ctrl, "r", encoding="utf-8") as f:
                        accion = f.read().strip()
                    os.remove(ctrl)
                except Exception:
                    pass

            if accion == "SALIR":
                break
            if accion == "DICTAR" and not modo_dictado:
                modo_dictado = True
                t_limite_dictado = time.time() + tdic
                rec.Reset()
                emitir("ESCUCHANDO")

            try:
                data = q_audio.get(timeout=0.15)
            except queue.Empty:
                if modo_dictado and time.time() > t_limite_dictado:
                    res = json.loads(rec.FinalResult()).get("text", "").strip()
                    emitir(f"TEXTO|{res}" if res else "NADA")
                    modo_dictado = False
                    rec.Reset()
                continue

            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result()).get("text", "").strip()
                if not res:
                    if modo_dictado and time.time() > t_limite_dictado:
                        emitir("NADA")
                        modo_dictado = False
                    continue

                limpio = norm(res)
                if not modo_dictado:
                    if any(v in limpio for v in variantes_wake):
                        resto = limpio
                        for v in sorted(variantes_wake, key=len, reverse=True):
                            resto = re.sub(rf"^{re.escape(v)}\b\s*", "", resto).strip()
                        if len(resto) >= 3:
                            emitir("WAKE")
                            emitir(f"TEXTO|{resto}")
                        else:
                            emitir("WAKE")
                            modo_dictado = True
                            t_limite_dictado = time.time() + tdic
                            emitir("ESCUCHANDO")
                else:
                    emitir(f"TEXTO|{res}")
                    modo_dictado = False
            else:
                if not modo_dictado:
                    parc = norm(json.loads(rec.PartialResult()).get("partial", ""))
                    if any(parc == v or parc.startswith(v + " ") for v in variantes_wake):
                        emitir("WAKE")
                        modo_dictado = True
                        t_limite_dictado = time.time() + tdic
                        rec.Reset()
                        emitir("ESCUCHANDO")
                elif time.time() > t_limite_dictado:
                    res = json.loads(rec.FinalResult()).get("text", "").strip()
                    emitir(f"TEXTO|{res}" if res else "NADA")
                    modo_dictado = False
                    rec.Reset()
except Exception as e:
    emitir(f"ERROR|No pude abrir el microfono: {e}")
    sys.exit(4)
'''


class InsigniaAyuda(tk.Toplevel):
    """Logo flotante «JC», siempre encima de todo y arriba a la derecha de la pantalla.
    Indica que el Modo ayuda está activo y en qué estado está (escuchando, pensando, hablando...)."""

    CLAVE = "#010203"          # color que se vuelve transparente en Windows
    ANCHO, ALTO = 96, 106
    ESTADOS = {
        "iniciando": ("#8a8a93", "iniciando"),
        "escuchando": ("#2ea043", "di «JC»"),
        "activado": ("#e07a5f", "te escucho"),
        "pensando": ("#4c8dff", "pensando"),
        "hablando": ("#9d65ff", "hablando"),
        "error": ("#ff5555", "error · clic"),
    }

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.estado = "iniciando"
        self._fase = 0.0
        self._toast = None
        self._toast_lbl = None
        self._toast_id = None
        self._vars = []
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        try:
            self.attributes("-transparentcolor", self.CLAVE)
        except Exception:
            pass
        self.configure(bg=self.CLAVE)
        self.lienzo = tk.Canvas(self, width=self.ANCHO, height=self.ALTO, bg=self.CLAVE,
                                highlightthickness=0, cursor="hand2")
        self.lienzo.pack()
        self.lienzo.bind("<Button-1>", lambda e: app.ayuda_clic())
        self.lienzo.bind("<Button-3>", self._menu)
        self.colocar()
        self._animar()
        self.after(1500, self._mantener)

    def colocar(self):
        try:
            self.update_idletasks()
            x = self.winfo_screenwidth() - self.ANCHO - 12
            self.geometry(f"{self.ANCHO}x{self.ALTO}+{x}+2")
        except Exception:
            pass

    def _animar(self):
        try:
            if not self.winfo_exists():
                return
            color, etiqueta = self.ESTADOS.get(self.estado, self.ESTADOS["iniciando"])
            vel = {"escuchando": 0.07, "activado": 0.35, "pensando": 0.25, "hablando": 0.3}.get(self.estado, 0.0)
            self._fase += vel
            pulso = (math.sin(self._fase) + 1) / 2 if vel else 0.0
            c = self.lienzo
            c.delete("all")
            cx, cy = self.ANCHO // 2, 40
            r_halo = 30 + 7 * pulso
            c.create_oval(cx - r_halo, cy - r_halo, cx + r_halo, cy + r_halo, outline=color, width=2)
            c.create_oval(cx - 27, cy - 27, cx + 27, cy + 27, fill=color, outline="#ffffff", width=2)
            c.create_text(cx, cy - 1, text="JC", fill="#ffffff", font=(FUENTE, 17, "bold"))
            c.create_rectangle(cx - 42, 80, cx + 42, 100, fill="#1b1b1f", outline=color)
            c.create_text(cx, 90, text=etiqueta, fill="#f2f0eb", font=(FUENTE, 8, "bold"))
            self.after(70, self._animar)
        except Exception:
            return

    def _mantener(self):
        """Lo mantiene visible y por encima de todo, aunque la app esté minimizada."""
        try:
            if not self.winfo_exists():
                return
            if self.state() != "normal":
                self.deiconify()
            self.attributes("-topmost", True)
            self.lift()
            self.after(1500, self._mantener)
        except Exception:
            return

    def mostrar_texto(self, texto, ms=7000):
        """Globo de texto bajo el logo (lo que escuchó / lo que respondió)."""
        try:
            if self._toast is None or not self._toast.winfo_exists():
                top = tk.Toplevel(self)
                top.overrideredirect(True)
                top.attributes("-topmost", True)
                top.configure(bg="#2b2b30")
                self._toast_lbl = tk.Label(top, text="", bg="#2b2b30", fg="#f2f0eb",
                                           font=(FUENTE, 10), justify="left", wraplength=320,
                                           padx=14, pady=10)
                self._toast_lbl.pack()
                self._toast = top
            self._toast_lbl.config(text=texto)
            self._toast.update_idletasks()
            x = self.winfo_screenwidth() - self._toast.winfo_reqwidth() - 12
            self._toast.geometry(f"+{x}+{self.ALTO + 4}")
            self._toast.deiconify()
            self._toast.lift()
            if self._toast_id:
                self.after_cancel(self._toast_id)
            self._toast_id = self.after(ms, self._ocultar_texto)
        except Exception:
            pass

    def _ocultar_texto(self):
        try:
            if self._toast is not None and self._toast.winfo_exists():
                self._toast.withdraw()
        except Exception:
            pass

    def _menu(self, e):
        a = self.app
        t = a.t
        m = tk.Menu(self, tearoff=0, bg=t["panel"], fg=t["texto"], activebackground=t["acento"],
                    activeforeground=t["acento_txt"], font=(FUENTE, 10), bd=0)
        self._vars = [
            tk.BooleanVar(master=self, value=bool(a.cfg.get("ayuda_voz", True))),
            tk.BooleanVar(master=self, value=bool(a.cfg.get("ayuda_seguimiento", True))),
            tk.StringVar(master=self, value=a.cfg.get("ayuda_sensibilidad", "media")),
        ]
        v_voz, v_seg, v_sens = self._vars
        m.add_command(label="🎤  Hablar ahora", command=a.ayuda_clic)
        m.add_command(label="🪟  Mostrar la app", command=a.ayuda_mostrar_app)
        m.add_separator()
        m.add_checkbutton(label="🔊  Responder en voz alta", variable=v_voz,
                          command=lambda: a.ayuda_ajuste("ayuda_voz", bool(v_voz.get())))
        m.add_checkbutton(label="💬  Seguimiento: seguir conversando sin repetir «JC»", variable=v_seg,
                          command=lambda: a.ayuda_ajuste("ayuda_seguimiento", bool(v_seg.get())))
        sub = tk.Menu(m, tearoff=0, bg=t["panel"], fg=t["texto"], activebackground=t["acento"],
                      activeforeground=t["acento_txt"], font=(FUENTE, 10), bd=0)
        for nombre in ("baja", "media", "alta"):
            sub.add_radiobutton(label=nombre.capitalize(), variable=v_sens, value=nombre,
                                command=lambda n=nombre: a.ayuda_ajuste("ayuda_sensibilidad", n, reiniciar=True))
        m.add_cascade(label="🎚  Sensibilidad de «JC»", menu=sub)
        m.add_separator()
        m.add_command(label="⏻  Desactivar modo ayuda", command=a.alternar_modo_ayuda)
        m.add_command(label="✖  Salir del todo", command=a.ayuda_salir_total)
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mi IA · Estudio Pro 3D + Visión Exclusiva de Juego + Control ALT v8.1")
        self.geometry("1360x840")
        self.minsize(1140, 640)
        try:
            self.iconbitmap(_ruta_recurso("icono.ico"))
        except Exception:
            pass
        self.after(1500, lambda: verificar_actualizaciones(self))

        instalar_addon_en_blender()
        escribir_modulos_control()

        cfg = cargar_json(ARCHIVO_CONFIG, {})
        self.cfg = {**CONFIG_DEFECTO, **(cfg if isinstance(cfg, dict) else {})}
        if self.cfg["tema"] not in TEMAS:
            self.cfg["tema"] = "oscuro"
        if self.cfg.get("nivel") not in NIVELES:
            self.cfg["nivel"] = "turbo"

        if self.cfg.get("modo") == "ultra5gb" and not ULTRA_PERMITIDO:
            self.cfg["modo"] = "inteligente"

        chats = cargar_json(ARCHIVO_CHATS, [])
        self.chats = chats if isinstance(chats, list) else []

        apps = cargar_json(ARCHIVO_APPS, [])
        self.apps_guardadas = apps if isinstance(apps, list) else []

        self.playlists = cargar_json(
            ARCHIVO_PLAYLISTS,
            [
                {
                    "nombre": "Mi Playlist de Enfoque",
                    "descripcion": "Música instrumental para programar y crear",
                    "pistas": [
                        "Daft Punk - Veridis Quo | Electrónica | 5:45",
                        "Hans Zimmer - Time | Banda Sonora | 4:35",
                    ],
                }
            ],
        )

        self.t = TEMAS[self.cfg["tema"]]
        self.var_modelo = tk.StringVar(value=self.cfg["modelo"])
        self.estado = tk.StringVar(value="Conectando con Ollama…")
        self.modelos = []
        self.ollama_ok = None

        self.modo = self.cfg["modo"] if self.cfg.get("modo") in MODOS else "inteligente"
        self.modo_resp = self.modo
        self.pills = {}
        self.vista = []
        self.var_busca = tk.StringVar()
        self.var_busca.trace_add("write", lambda *a: self.refrescar_lista())

        self.chat_actual = None
        self.cola = queue.Queue()
        self.generando = False
        self.detener = threading.Event()
        self.conn_activa = None

        self.buffer = ""
        self.mostrado = 0
        self.pensando = False
        self.t_inicio_gen = 0.0
        self.t_inicio_razon = 0.0
        self.duracion_razon = 0.0
        self.tokens_gen = 0

        self.adjunto_nombre = None
        self.adjunto_contenido = None
        self.pagina_web_activa = None
        self.app_local_activa = None
        self.forzar_web_ultra = False
        self.forzar_vista_blender = False
        self.vision_pantalla_vivo = bool(self.cfg.get("vision_pantalla_activa", False))
        self.blender_conectado = False
        self.lanzando_blender = False
        self._imagenes_tk = []
        self.banner_alt_win = None

        self.btn_regen = None
        self.btn_playlists = None
        self.btn_web100 = None
        self.btn_blender_vivo = None
        self.btn_ver_blender = None
        self.btn_render_img = None
        self.btn_vision_vivo = None
        self.btn_control_juego = None
        self.var_nivel = tk.StringVar(value=NIVELES[self.cfg["nivel"]]["nombre"])
        self.voz_proc = None
        self.btn_voz = None
        self._prefijo = ""
        self.procesos = []
        self._confirmado_ejecucion = False
        self._n_ejec = 0
        self._pid = 0
        self._margen = -1
        self.srv_api = None
        self.ventana_panel_juego = None
        self.hilo_ia_juego = None
        self.pausa_ia_juego = threading.Event()
        self.stop_ia_juego = threading.Event()
        self.modulo_game_control = None
        self.var_ventana_juego = tk.StringVar(value="")
        self.var_objetivo_juego = tk.StringVar(value="Explora el juego, aprende sus controles, inicia la partida y completa el objetivo evitando morir.")
        self.lbl_estado_juego = None
        self.btn_iniciar_juego = None
        self.btn_pausar_juego = None

        self._iniciar_servidor_api_local()

        self.construir()
        self.nuevo_chat()
        self.refrescar_lista()
        self._actualizar_controles_ultra()

        self.bind("<Control-n>", lambda e: self.nuevo_chat())
        self.bind("<Control-o>", lambda e: self.adjuntar_archivo())
        self.bind("<Control-p>", lambda e: self.abrir_gestor_playlists())
        self.bind("<Control-w>", lambda e: self.abrir_cargador_web())
        self.bind("<Control-k>", lambda e: self.enfocar_busqueda_chats())
        self.bind("<Control-l>", lambda e: self.entrada.focus_set())
        self.bind("<Control-comma>", lambda e: self.abrir_ajustes())
        self.bind("<Control-Shift-O>", lambda e: self.abrir_gestor_apps())
        self.bind("<Control-Shift-P>", lambda e: self.abrir_gestor_playlists())
        self.bind("<Control-Shift-W>", lambda e: self.abrir_cargador_web())
        self.bind("<Control-Shift-A>", lambda e: self.abrir_atajos_rapidos())
        self.bind("<Control-Shift-G>", lambda e: self.abrir_panel_juego())
        self.bind("<Escape>", lambda e: self.parar() if self.generando else None)
        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self._ayuda_estado_inicial()

        self.after(8, self.procesar_cola)
        self.after(1800, self.ayuda_autoiniciar)
        self.after(120, self._barra_titulo)
        self.after(800, self._vigilar_puente_blender)
        self.after(150, self._vigilar_tecla_alt_global)
        threading.Thread(target=self._hilo_modelos, daemon=True).start()
        threading.Thread(target=self._precargar_modelo, args=(self.cfg["modelo"],), daemon=True).start()

    # ------------------------------------------------------------------
    #  Vigilancia Global de Tecla ALT y Mini Banner Transparente
    # ------------------------------------------------------------------
    def _vigilar_tecla_alt_global(self):
        try:
            if os.name == "nt":
                import ctypes
                if ctypes.windll.user32.GetAsyncKeyState(0x12) & 0x8000:
                    if self.procesos or (self.banner_alt_win is not None):
                        self.detener_control_externo(por_alt=True)
        except Exception:
            pass
        self.after(50, self._vigilar_tecla_alt_global)

    def mostrar_mini_banner_control(self):
        if not self.cfg.get("mostrar_banner_alt", True):
            return
        self.ocultar_mini_banner_control()
        w = tk.Toplevel(self)
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        try:
            w.attributes("-alpha", 0.92)
        except Exception:
            pass
        w.configure(bg="#141418")
        sw = self.winfo_screenwidth()
        w.geometry(f"510x40+{(sw - 510)//2}+12")
        frm = tk.Frame(w, bg="#141418", highlightbackground=self.t["acento"], highlightthickness=1)
        frm.pack(fill="both", expand=True)
        nom_j = self.app_local_activa["nombre"] if self.app_local_activa else "Ventana del Juego"
        tk.Label(
            frm,
            text=f"🎮 Enfocado solo en: {nom_j[:24]}  ·  Presiona [ALT] para detener",
            bg="#141418",
            fg="#f2f0eb",
            font=(FUENTE, 9, "bold"),
        ).pack(side="left", padx=10)
        tk.Button(
            frm,
            text="Detener",
            bg=self.t["error"],
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=8,
            pady=2,
            command=lambda: self.detener_control_externo(por_alt=True),
        ).pack(side="right", padx=6)
        self.banner_alt_win = w

    def ocultar_mini_banner_control(self):
        if self.banner_alt_win is not None:
            try:
                self.banner_alt_win.destroy()
            except Exception:
                pass
            self.banner_alt_win = None

    def detener_control_externo(self, por_alt=False):
        try:
            os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
            with open(SENAL_STOP_CONTROL, "w") as f:
                f.write("stop")
        except Exception:
            pass
        self.ocultar_mini_banner_control()
        for p in self.procesos:
            try:
                p.terminate()
            except Exception:
                pass
        self.procesos.clear()
        if por_alt:
            self.estado.set("🛑 Control de juego/mouse detenido por tecla ALT.")

    def alternar_control_juegos(self):
        actual = bool(self.cfg.get("control_juegos_permitido", True))
        self.cfg["control_juegos_permitido"] = not actual
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        self._actualizar_botones_vision_y_juego()
        if self.cfg["control_juegos_permitido"]:
            self.estado.set("🎮 Control exclusivo de juego/mouse HABILITADO (freno con ALT).")
        else:
            self.detener_control_externo(por_alt=False)
            self.estado.set("🔒 Control de juegos y mouse DESACTIVADO.")

    def _pedir_permiso_juego_y_pantalla(self, nombre_juego="", parent=None):
        """Pide confirmación explícita antes de que la IA vea la pantalla o controle un juego."""
        objetivo = (nombre_juego or "").strip()
        if not objetivo and self.app_local_activa:
            objetivo = self.app_local_activa.get("nombre", "")
        if not objetivo and self.var_ventana_juego.get().strip():
            objetivo = self.var_ventana_juego.get().strip()
        if not objetivo:
            _, tit_detectado, _ = obtener_rect_ventana_juego("")
            objetivo = tit_detectado or "la ventana activa en pantalla"

        return messagebox.askyesno(
            "Permiso de Visión y Control de Juego",
            f"¿Quieres permitir que la IA acceda a lo que estás viendo y al juego que estás jugando?\n\n"
            f"🎮 Juego / Ventana detectada: {objetivo}\n"
            f"👁️ Permiso: Ver la captura de esa ventana y enviar controles de teclado/mouse.\n\n"
            f"(Puedes presionar [ALT] en cualquier momento para detenerla.)",
            parent=parent or self,
        )

    def alternar_vision_pantalla_vivo(self):
        if not self.vision_pantalla_vivo:
            if not self._pedir_permiso_juego_y_pantalla():
                self.estado.set("🔒 Permiso denegado: la IA no accederá a lo que estás viendo.")
                return
        self.vision_pantalla_vivo = not self.vision_pantalla_vivo
        self.cfg["vision_pantalla_activa"] = self.vision_pantalla_vivo
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        self._actualizar_botones_vision_y_juego()
        if self.vision_pantalla_vivo:
            self.estado.set("👁️ Visión exclusiva de ventana de juego ACTIVADA.")
        else:
            self.estado.set("👁️ Visión de ventana desactivada.")

    def _actualizar_botones_vision_y_juego(self):
        if self.btn_vision_vivo:
            if self.vision_pantalla_vivo:
                self.btn_vision_vivo.config(text="🟢 Pantalla en Vivo", bg=self.t["ok"], fg="#111111")
            else:
                self.btn_vision_vivo.config(text="👁️ Ver Pantalla", bg=self.t["burbuja"], fg=self.t["texto"])
        if self.btn_control_juego:
            if self.cfg.get("control_juegos_permitido", True):
                self.btn_control_juego.config(text="🎮 Juego/Mouse: ON", bg=self.t["ultra"], fg="#ffffff")
            else:
                self.btn_control_juego.config(text="🎮 Juego/Mouse: OFF", bg=self.t["burbuja"], fg=self.t["suave"])

    # ------------------------------------------------------------------
    #  Servidor API Local y Generador de API Key (Visualización Única)
    # ------------------------------------------------------------------
    def _iniciar_servidor_api_local(self):
        try:
            ManejadorAPILocal.app_ref = self
            self.srv_api = ThreadingHTTPServer((API_LOCAL_HOST, API_LOCAL_PORT), ManejadorAPILocal)
            threading.Thread(target=self.srv_api.serve_forever, daemon=True).start()
        except Exception:
            self.srv_api = None

    def abrir_generador_api(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("🔑 Generar API Key Local (Estándar OpenAI / Juegos / Apps)")
        d.configure(bg=t["bg"])
        d.geometry("680x560")
        d.resizable(False, False)
        d.transient(self)
        d.grab_set()

        tk.Label(
            d,
            text="🔑 Clave de Acceso API (Endpoint Local Compatible con OpenAI)",
            bg=t["bg"],
            fg=t["texto"],
            font=(FUENTE, 12, "bold"),
            anchor="w",
        ).pack(fill="x", padx=22, pady=(16, 4))

        tk.Label(
            d,
            text=f"URL Base:  http://{API_LOCAL_HOST}:{API_LOCAL_PORT}/v1   ·   Ruta Chat:  /v1/chat/completions",
            bg=t["bg"],
            fg=t["suave"],
            font=(MONO, 9),
            anchor="w",
        ).pack(fill="x", padx=22, pady=(0, 12))

        aviso = tk.Frame(d, bg=t["burbuja"], highlightbackground=t["error"], highlightthickness=1, padx=14, pady=10)
        aviso.pack(fill="x", padx=22, pady=(0, 12))
        tk.Label(
            aviso,
            text="⚠️ AVISO DE SEGURIDAD — NO SE PUEDE COMPARTIR NI REVELAR DE NUEVO",
            bg=t["burbuja"],
            fg=t["error"],
            font=(FUENTE, 9, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            aviso,
            text=(
                "• Por seguridad, tu API Key se mostrará COMPLETA UNA SOLA VEZ al generarla.\n"
                "• No la pases a nadie, no la subas a internet ni la pegues en chats públicos.\n"
                "• Si cierras esta ventana sin copiarla, no podrá recuperarse y deberás generar una nueva."
            ),
            bg=t["burbuja"],
            fg=t["texto"],
            font=(FUENTE, 9),
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

        marco_estado = tk.Frame(d, bg=t["panel"], highlightbackground=t["borde"], highlightthickness=1, padx=14, pady=10)
        marco_estado.pack(fill="x", padx=22, pady=(0, 10))

        lbl_estado_key = tk.Label(marco_estado, bg=t["panel"], fg=t["texto"], font=(FUENTE, 9, "bold"), anchor="w")
        lbl_estado_key.pack(fill="x")

        def refrescar_estado_key():
            if self.cfg.get("api_key_hash"):
                pref = self.cfg.get("api_key_prefijo", "sk-ia-local-****")
                creada = self.cfg.get("api_key_creada", "")
                lbl_estado_key.config(
                    text=f"🟢 Clave activa:  {pref}••••••••••••••••••••••••  (Creada: {creada}) — Oculta por seguridad",
                    fg=t["ok"],
                )
            else:
                lbl_estado_key.config(
                    text="⚪ Aún no has generado ninguna API Key.",
                    fg=t["suave"],
                )

        refrescar_estado_key()

        zona_revelar = tk.Frame(d, bg=t["bg"])
        zona_revelar.pack(fill="x", padx=22, pady=(0, 10))

        marco_revelar = tk.Frame(zona_revelar, bg=t["codigo_bg"], highlightbackground=t["acento"], highlightthickness=1, padx=14, pady=10)
        tk.Label(
            marco_revelar,
            text="🔒 GUARDA ESTA CLAVE AHORA (NO SE VOLVERÁ A MOSTRAR NUNCA MÁS):",
            bg=t["codigo_bg"],
            fg=t["acento"],
            font=(FUENTE, 9, "bold"),
            anchor="w",
        ).pack(fill="x")

        fila_key = tk.Frame(marco_revelar, bg=t["codigo_bg"])
        fila_key.pack(fill="x", pady=(6, 0))
        var_clave_unica = tk.StringVar(value="")
        ent_clave = tk.Entry(
            fila_key,
            textvariable=var_clave_unica,
            state="readonly",
            readonlybackground=t["input_bg"],
            fg=t["ok"],
            font=(MONO, 10, "bold"),
            bd=0,
            highlightthickness=1,
            highlightbackground=t["borde"],
        )
        ent_clave.pack(side="left", fill="x", expand=True, ipady=6)

        btn_copiar_key = tk.Button(
            fila_key,
            text="📋 Copiar API Key",
            bg=t["acento"],
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            font=(FUENTE, 9, "bold"),
            padx=14,
            pady=6,
            command=lambda: (
                self.clipboard_clear(),
                self.clipboard_append(var_clave_unica.get()),
                btn_copiar_key.config(text="✔ ¡Copiada!"),
            ),
        )
        btn_copiar_key.pack(side="right", padx=(10, 0))

        ejemplo = (
            f'import urllib.request, json\n'
            f'req = urllib.request.Request(\n'
            f'    "http://{API_LOCAL_HOST}:{API_LOCAL_PORT}/v1/chat/completions",\n'
            f'    data=json.dumps({{"model": "{self.cfg["modelo"]}", "messages": [{{"role": "user", "content": "Hola"}}]}}).encode(),\n'
            f'    headers={{"Content-Type": "application/json", "Authorization": "Bearer TU_API_KEY"}}\n'
            f')\n'
            f'print(json.loads(urllib.request.urlopen(req).read())["choices"][0]["message"]["content"])'
        )
        tk.Label(d, text="Ejemplo de conexión para tus juegos, mods o programas:", bg=t["bg"], fg=t["suave"], font=(FUENTE, 9), anchor="w").pack(fill="x", padx=22, pady=(2, 4))
        txt_ej = tk.Text(d, height=6, bg=t["codigo_bg"], fg=t["codigo_fg"], font=(MONO, 8), bd=0, highlightthickness=1, highlightbackground=t["borde"], padx=10, pady=8)
        txt_ej.pack(fill="x", padx=22)
        txt_ej.insert("1.0", ejemplo)
        txt_ej.config(state="disabled")

        def generar_nueva_clave():
            if self.cfg.get("api_key_hash"):
                if not messagebox.askyesno(
                    "Regenerar API Key",
                    "Ya existe una API Key activa.\nSi generas una nueva, la anterior dejará de funcionar inmediatamente.\n\n¿Continuar?",
                    parent=d,
                ):
                    return
            nueva_clave = "sk-ia-local-" + secrets.token_urlsafe(32)
            self.cfg["api_key_hash"] = hash_api_key(nueva_clave)
            self.cfg["api_key_prefijo"] = nueva_clave[:16]
            self.cfg["api_key_creada"] = datetime.now().strftime("%d/%m/%Y %H:%M")
            self.cfg["api_activa"] = True
            guardar_json(ARCHIVO_CONFIG, self.cfg)

            var_clave_unica.set(nueva_clave)
            btn_copiar_key.config(text="📋 Copiar API Key")
            marco_revelar.pack(fill="x")
            refrescar_estado_key()
            self.estado.set("🔑 Nueva API Key generada. Cópiala ahora; no se volverá a mostrar.")

        def revocar_clave():
            if not self.cfg.get("api_key_hash"):
                return
            if messagebox.askyesno("Revocar API Key", "¿Desactivar y eliminar la API Key actual?", parent=d):
                self.cfg["api_key_hash"] = ""
                self.cfg["api_key_prefijo"] = ""
                self.cfg["api_key_creada"] = ""
                guardar_json(ARCHIVO_CONFIG, self.cfg)
                marco_revelar.pack_forget()
                refrescar_estado_key()
                self.estado.set("🔒 API Key revocada.")

        pie = tk.Frame(d, bg=t["bg"])
        pie.pack(fill="x", padx=22, pady=14)
        self._boton(
            pie,
            "🔑 Generar Nueva API Key",
            generar_nueva_clave,
            fondo=t["acento"],
            fg="#ffffff",
            anchor="center",
            pady=7,
        ).pack(side="left")
        self._boton(
            pie,
            "🗑 Revocar Clave",
            revocar_clave,
            fondo=t["burbuja"],
            fg=t["error"],
            anchor="center",
            pady=7,
        ).pack(side="left", padx=10)
        self._boton(
            pie,
            "Entendido, cerrar",
            d.destroy,
            fondo=t["burbuja"],
            anchor="center",
            pady=7,
        ).pack(side="right")

    # ------------------------------------------------------------------
    #  Selector y Lanzador Exclusivo de Ventana del Juego
    # ------------------------------------------------------------------
    def _lanzar_ruta_sistema(self, ruta):
        try:
            if os.name == "nt":
                os.startfile(ruta)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", ruta])
            else:
                subprocess.Popen(["xdg-open", ruta])
            return True, ""
        except Exception as e:
            return False, str(e)

    def abrir_app_predefinida(self, clave):
        """Abre herramientas comunes del sistema sin depender de rutas configuradas."""
        try:
            if clave == "navegador":
                webbrowser.open("https://www.google.com")
            elif os.name == "nt":
                comandos = {
                    "explorador": ["explorer.exe"],
                    "bloc": ["notepad.exe"],
                    "calculadora": ["calc.exe"],
                    "paint": ["mspaint.exe"],
                    "terminal": ["powershell.exe"],
                    "tareas": ["taskmgr.exe"],
                    "configuracion": ["cmd", "/c", "start", "ms-settings:"],
                }
                cmd = comandos.get(clave)
                if not cmd:
                    return
                subprocess.Popen(cmd, shell=False)
            elif sys.platform == "darwin":
                comandos = {
                    "explorador": ["open", os.path.expanduser("~")],
                    "bloc": ["open", "-a", "TextEdit"],
                    "calculadora": ["open", "-a", "Calculator"],
                    "paint": ["open", "-a", "Preview"],
                    "terminal": ["open", "-a", "Terminal"],
                    "tareas": ["open", "-a", "Activity Monitor"],
                    "configuracion": ["open", "-a", "System Settings"],
                }
                if clave in comandos:
                    subprocess.Popen(comandos[clave])
            else:
                comandos = {
                    "explorador": ["xdg-open", os.path.expanduser("~")],
                    "bloc": ["gedit"],
                    "calculadora": ["gnome-calculator"],
                    "paint": ["pinta"],
                    "terminal": [os.environ.get("SHELL", "x-terminal-emulator")],
                    "tareas": ["gnome-system-monitor"],
                    "configuracion": ["gnome-control-center"],
                }
                if clave in comandos:
                    subprocess.Popen(comandos[clave])
            self.estado.set("⚡ Herramienta abierta.")
        except Exception as e:
            self.estado.set(f"No se pudo abrir la herramienta: {e}")

    def abrir_atajos_rapidos(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("⚡ Atajos rápidos y aplicaciones")
        d.configure(bg=t["bg"])
        d.geometry("520x500")
        d.transient(self)
        d.grab_set()
        tk.Label(d, text="APLICACIONES INTEGRADAS", bg=t["bg"], fg=t["suave"],
                 font=(FUENTE, 9, "bold"), anchor="w").pack(fill="x", padx=18, pady=(16, 8))
        apps = [
            ("🌐 Navegador / Google", "navegador"),
            ("📁 Explorador de archivos", "explorador"),
            ("📝 Bloc de notas / Editor", "bloc"),
            ("🧮 Calculadora", "calculadora"),
            ("🎨 Paint / Vista previa", "paint"),
            ("⌨️ Terminal", "terminal"),
            ("📊 Administrador de tareas", "tareas"),
            ("⚙️ Configuración del sistema", "configuracion"),
        ]
        grid = tk.Frame(d, bg=t["bg"])
        grid.pack(fill="x", padx=14)
        for idx, (label, key) in enumerate(apps):
            self._boton(grid, label, lambda k=key: self.abrir_app_predefinida(k),
                        fondo=t["panel"], pady=8).grid(row=idx // 2, column=idx % 2,
                        sticky="ew", padx=4, pady=4)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        tk.Frame(d, bg=t["borde"], height=1).pack(fill="x", padx=18, pady=12)
        tk.Label(d, text="ATAJOS DE TECLADO", bg=t["bg"], fg=t["suave"],
                 font=(FUENTE, 9, "bold"), anchor="w").pack(fill="x", padx=18, pady=(0, 6))
        atajos = [
            ("Ctrl + N", "Nueva conversación"),
            ("Ctrl + K", "Buscar en tus chats"),
            ("Ctrl + L", "Ir al cuadro de mensaje"),
            ("Ctrl + O", "Adjuntar archivo"),
            ("Ctrl + Shift + O", "Elegir juego o aplicación"),
            ("Ctrl + Shift + P", "Abrir playlists"),
            ("Ctrl + Shift + W", "Cargar página web"),
            ("Ctrl + ,", "Ajustes y seguridad"),
            ("Esc", "Detener generación"),
            ("Alt", "Detener control del juego"),
        ]
        for tecla, desc in atajos:
            fila = tk.Frame(d, bg=t["bg"])
            fila.pack(fill="x", padx=22, pady=2)
            tk.Label(fila, text=tecla, bg=t["burbuja"], fg=t["acento"],
                     font=(MONO, 9, "bold"), width=17, anchor="w", padx=6).pack(side="left")
            tk.Label(fila, text=desc, bg=t["bg"], fg=t["texto"],
                     font=(FUENTE, 9), anchor="w").pack(side="left", padx=10)
        self._boton(d, "Cerrar", d.destroy, fondo=t["acento"], fg="#ffffff",
                    anchor="center", pady=6).pack(fill="x", padx=18, pady=14)

    def enfocar_busqueda_chats(self):
        """Enfoca el buscador lateral sin borrar la consulta existente."""
        try:
            self.entrada_busqueda.focus_set()
            self.entrada_busqueda.select_range(0, "end")
        except Exception:
            self.estado.set("No se pudo enfocar el buscador de conversaciones.")

    def _cargar_modulo_control_juego(self):
        """Genera y carga el controlador local de juego."""
        escribir_modulos_control()
        ruta = os.path.join(CARPETA_PROYECTOS, "ia_game_control.py")
        import importlib.util
        spec = importlib.util.spec_from_file_location("ia_game_control", ruta)
        if spec is None or spec.loader is None:
            raise RuntimeError("No se pudo cargar el módulo de control de juegos.")
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        self.modulo_game_control = modulo
        return modulo

    def _ventanas_windows(self):
        """Lista ventanas visibles de Windows para elegir el juego exacto."""
        if os.name != "nt":
            return []
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        resultados = []
        callback_t = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        def callback(hwnd, _):
            if user32.IsWindowVisible(hwnd) and user32.GetWindowTextLengthW(hwnd) > 0:
                n = user32.GetWindowTextLengthW(hwnd)
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                titulo = buf.value.strip()
                if titulo and "Mi IA" not in titulo and titulo not in resultados:
                    resultados.append(titulo)
            return True
        user32.EnumWindows(callback_t, 0)
        return sorted(resultados, key=str.lower)

    def abrir_panel_juego(self):
        """Abre el menú gráfico para que la IA pueda iniciar y controlar un juego."""
        if self.ventana_panel_juego is not None and self.ventana_panel_juego.winfo_exists():
            self.ventana_panel_juego.lift()
            return
        t = self.t
        d = tk.Toplevel(self)
        self.ventana_panel_juego = d
        d.title("Centro de Control de Juegos · Mi IA Pro")
        d.geometry("690x590")
        d.minsize(610, 520)
        d.configure(bg=t["bg"])
        d.transient(self)
        d.protocol("WM_DELETE_WINDOW", lambda: (setattr(self, "ventana_panel_juego", None), d.destroy()))

        tk.Label(d, text="🕹️ Centro de Control de Juegos", bg=t["bg"], fg=t["texto"],
                 font=(FUENTE, 17, "bold")).pack(anchor="w", padx=20, pady=(18, 3))
        tk.Label(d, text="Selecciona la ventana del juego. La IA podrá mirar, mover, hacer clic y pulsar teclas.",
                 bg=t["bg"], fg=t["suave"], font=(FUENTE, 9), wraplength=640).pack(anchor="w", padx=20, pady=(0, 14))

        marco = tk.Frame(d, bg=t["panel"], padx=14, pady=12)
        marco.pack(fill="x", padx=18, pady=5)
        tk.Label(marco, text="VENTANA OBJETIVO", bg=t["panel"], fg=t["suave"],
                 font=(FUENTE, 8, "bold")).pack(anchor="w")
        fila = tk.Frame(marco, bg=t["panel"])
        fila.pack(fill="x", pady=(6, 0))
        combo = ttk.Combobox(fila, textvariable=self.var_ventana_juego, state="normal")
        combo.pack(side="left", fill="x", expand=True, padx=(0, 8))
        def refrescar():
            vals = self._ventanas_windows()
            combo["values"] = vals
            if vals and not self.var_ventana_juego.get():
                self.var_ventana_juego.set(vals[0])
            self.estado.set(f"Se encontraron {len(vals)} ventanas visibles.")
        tk.Button(fila, text="↻ Actualizar", command=refrescar, bg=t["burbuja"], fg=t["texto"],
                  bd=0, cursor="hand2", padx=12, pady=7).pack(side="right")
        tk.Label(marco, text="También puedes escribir una parte del título (por ejemplo: Minecraft, Roblox, Steam).",
                 bg=t["panel"], fg=t["suave"], font=(FUENTE, 8)).pack(anchor="w", pady=(6, 0))

        objetivo = tk.Frame(d, bg=t["bg"])
        objetivo.pack(fill="x", padx=18, pady=(10, 4))
        tk.Label(objetivo, text="MISIÓN / INSTRUCCIÓN PARA LA IA", bg=t["bg"], fg=t["suave"],
                 font=(FUENTE, 8, "bold")).pack(anchor="w")
        entrada_obj = tk.Text(objetivo, height=3, wrap="word", bg=t["input_bg"], fg=t["texto"],
                              insertbackground=t["texto"], bd=0, font=(FUENTE, 9), padx=9, pady=7)
        entrada_obj.pack(fill="x", pady=(5, 0))
        entrada_obj.insert("1.0", self.var_objetivo_juego.get())

        controles = tk.Frame(d, bg=t["panel"], padx=12, pady=12)
        controles.pack(fill="x", padx=18, pady=10)
        # Controles principales simplificados: iniciar y detener.
        # La pausa se conserva internamente, pero no ocupa un botón visible.
        for c in range(2):
            controles.columnconfigure(c, weight=1)
        self.btn_pausar_juego = None
        self.btn_iniciar_juego = tk.Button(controles, text="▶ INICIAR IA", bg=t["ok"], fg="#ffffff",
                                           font=(FUENTE, 10, "bold"), bd=0, cursor="hand2",
                                           command=lambda: iniciar())
        self.btn_iniciar_juego.grid(row=0, column=0, sticky="ew", padx=4, pady=4, ipady=7)
        tk.Button(controles, text="■ DETENER", bg=t["error"], fg="#ffffff",
                  font=(FUENTE, 10, "bold"), bd=0, cursor="hand2",
                  command=self.detener_ia_juego).grid(row=0, column=1, sticky="ew", padx=4, pady=4, ipady=7)

        tk.Label(d, text="ACCIONES MANUALES (prueba de botones y controles)", bg=t["bg"], fg=t["suave"],
                 font=(FUENTE, 8, "bold")).pack(anchor="w", padx=20, pady=(6, 3))
        manual = tk.Frame(d, bg=t["bg"])
        manual.pack(fill="x", padx=18)
        def accion_manual(fn):
            try:
                mod = self._cargar_modulo_control_juego()
                titulo = self.var_ventana_juego.get().strip()
                if titulo:
                    mod.iniciar_sesion_control(titulo)
                    mod.fijar_ventana_objetivo(titulo)
                fn(mod)
                self.estado.set("Acción enviada a la ventana del juego.")
            except Exception as e:
                messagebox.showerror("Control de juego", str(e), parent=d)
            finally:
                try:
                    if self.modulo_game_control:
                        self.modulo_game_control.finalizar_sesion_control()
                except Exception:
                    pass
        def boton(texto, fn, r, c):
            tk.Button(manual, text=texto, command=lambda: accion_manual(fn), bg=t["burbuja"],
                      fg=t["texto"], bd=0, cursor="hand2", font=(FUENTE, 9, "bold"),
                      padx=12, pady=8).grid(row=r, column=c, sticky="ew", padx=3, pady=3)
        for c in range(3):
            manual.columnconfigure(c, weight=1)
        boton("↑ W", lambda m: m.mover_wasd("w", .18), 0, 1)
        boton("← A", lambda m: m.mover_wasd("a", .18), 1, 0)
        boton("↓ S", lambda m: m.mover_wasd("s", .18), 1, 1)
        boton("→ D", lambda m: m.mover_wasd("d", .18), 1, 2)
        boton("🖱 Clic izquierdo", lambda m: m.clic_mouse("izquierdo"), 2, 0)
        boton("🖱 Clic derecho", lambda m: m.clic_mouse("derecho"), 2, 1)
        boton("␣ Saltar", lambda m: m.presionar_tecla("space", .12), 2, 2)
        boton("↵ Enter / iniciar", lambda m: m.presionar_tecla("enter", .12), 3, 0)
        boton("Esc", lambda m: m.presionar_tecla("esc", .12), 3, 1)
        boton("Shift · correr", lambda m: m.mover_wasd("w", .25, correr=True), 3, 2)

        self.lbl_estado_juego = tk.Label(d, text="● IA detenida · ALT también detiene el control",
                                         bg=t["bg"], fg=t["suave"], font=(FUENTE, 9, "bold"))
        self.lbl_estado_juego.pack(anchor="w", padx=22, pady=(10, 2))
        tk.Label(d, text="Seguridad: el control se limita a la ventana elegida. ALT o DETENER corta la sesión.",
                 bg=t["bg"], fg=t["suave"], font=(FUENTE, 8)).pack(anchor="w", padx=22, pady=(0, 12))
        refrescar()

        def iniciar():
            titulo = self.var_ventana_juego.get().strip()
            mision = entrada_obj.get("1.0", "end-1c").strip()
            if not titulo:
                messagebox.showwarning("Falta ventana", "Elige o escribe el título de la ventana del juego.", parent=d)
                return
            if self.hilo_ia_juego and self.hilo_ia_juego.is_alive():
                messagebox.showinfo("IA en ejecución", "La IA ya está ejecutándose.", parent=d)
                return
            if os.name != "nt":
                messagebox.showwarning("Sistema no compatible", "El control directo de teclado y mouse está implementado para Windows.", parent=d)
                return
            if not self._pedir_permiso_juego_y_pantalla(nombre_juego=titulo, parent=d):
                self.estado.set("🔒 Permiso denegado: la IA no accederá a tu pantalla ni al juego.")
                return
            self.var_objetivo_juego.set(mision)
            self.pausa_ia_juego.clear()
            self.stop_ia_juego.clear()
            def worker():
                try:
                    mod = self._cargar_modulo_control_juego()
                    ok = mod.fijar_ventana_objetivo(titulo)
                    if not ok:
                        raise RuntimeError("No encontré esa ventana. Comprueba el título y pulsa Actualizar.")
                    mod.iniciar_sesion_control(titulo)
                    mod.jugar_en_tiempo_real(nombre_ventana=titulo, instruccion=mision,
                                             max_segundos=36000, pausa_evento=self.pausa_ia_juego)
                except Exception as exc:
                    self.cola.put(("estado", f"Error en control de juego: {exc}"))
                finally:
                    try:
                        if self.modulo_game_control:
                            self.modulo_game_control.finalizar_sesion_control()
                    except Exception:
                        pass
                    self.cola.put(("estado_juego", "● IA detenida"))
            self.hilo_ia_juego = threading.Thread(target=worker, daemon=True)
            self.hilo_ia_juego.start()
            self.lbl_estado_juego.config(text="● IA iniciando…")
            self.estado.set("IA de juego iniciando. La ventana elegida recibirá el control.")

    def alternar_pausa_ia_juego(self):
        if not self.hilo_ia_juego or not self.hilo_ia_juego.is_alive():
            self.estado.set("No hay una sesión de juego activa.")
            return
        if self.pausa_ia_juego.is_set():
            self.pausa_ia_juego.clear()
            if self.btn_pausar_juego:
                self.btn_pausar_juego.config(text="Ⅱ PAUSAR")
            if self.lbl_estado_juego:
                self.lbl_estado_juego.config(text="● IA reanudada")
        else:
            self.pausa_ia_juego.set()
            if self.btn_pausar_juego:
                self.btn_pausar_juego.config(text="▶ REANUDAR")
            if self.lbl_estado_juego:
                self.lbl_estado_juego.config(text="Ⅱ IA pausada")

    def detener_ia_juego(self):
        self.stop_ia_juego.set()
        self.pausa_ia_juego.clear()
        try:
            if self.modulo_game_control:
                self.modulo_game_control.finalizar_sesion_control()
        except Exception:
            pass
        if self.lbl_estado_juego:
            self.lbl_estado_juego.config(text="■ Deteniendo IA…")
        self.estado.set("Orden de detener enviada. ALT también funciona como freno de emergencia.")

    def elegir_app_desde_archivos(self):
        ruta = filedialog.askopenfilename(
            title="Elige el videojuego o ventana que la IA debe controlar exclusivamente",
            filetypes=[
                ("Juegos, Apps y Scripts", "*.exe *.bat *.cmd *.ps1 *.py *.pyw *.lnk *.app *.sh *.jar"),
                ("Todos los archivos", "*.*"),
            ],
        )
        if not ruta:
            return
        nombre = os.path.splitext(os.path.basename(ruta))[0]
        app_info = {"nombre": nombre, "ruta": ruta}
        if not any(a["ruta"] == ruta for a in self.apps_guardadas):
            self.apps_guardadas.insert(0, app_info)
            guardar_json(ARCHIVO_APPS, self.apps_guardadas)
        self.vincular_app_local(app_info, abrir_ahora=True)

    def vincular_app_local(self, app_info, abrir_ahora=True):
        self.app_local_activa = app_info
        self.lbl_app_activa.config(
            text=f"🎯 Ventana exclusiva fijada: {app_info['nombre']}  (la IA ignorará todo lo demás)"
        )
        self.barra_app_activa.pack(fill="x", pady=(0, 6), before=self.caja_input)
        if abrir_ahora:
            ok, err = self._lanzar_ruta_sistema(app_info["ruta"])
            if ok:
                self.estado.set(f"🚀 Abriendo «{app_info['nombre']}» — enfoque exclusivo activado.")
            else:
                self.estado.set(f"⚠ Error abriendo app: {err}")
        else:
            self.estado.set(f"🎯 «{app_info['nombre']}» fijado como ventana única para jugar.")

    def quitar_app_local(self):
        self.app_local_activa = None
        self.barra_app_activa.pack_forget()

    def abrir_gestor_apps(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("🚀 Juegos y Ventanas Exclusivas")
        d.configure(bg=t["bg"])
        d.geometry("700x450")
        d.transient(self)
        d.grab_set()

        cab = tk.Frame(d, bg=t["bg"])
        cab.pack(fill="x", padx=20, pady=(16, 10))
        tk.Label(
            cab,
            text="Elige el juego o ventana en el que la IA debe enfocarse exclusivamente:",
            bg=t["bg"],
            fg=t["texto"],
            font=(FUENTE, 10, "bold"),
        ).pack(side="left")

        def agregar_nueva():
            d.destroy()
            self.elegir_app_desde_archivos()

        self._boton(
            cab,
            "📂 Elegir desde mis archivos…",
            agregar_nueva,
            fondo=t["acento"],
            fg="#ffffff",
            anchor="center",
            pady=6,
        ).pack(side="right")

        lista_f = tk.Frame(d, bg=t["bg"])
        lista_f.pack(fill="both", expand=True, padx=20, pady=6)

        if not self.apps_guardadas:
            tk.Label(
                lista_f,
                text="Aún no has elegido ningún juego.\nPulsa «📂 Elegir desde mis archivos…» para fijar esa única pestaña/ventana.",
                bg=t["bg"],
                fg=t["suave"],
                font=(FUENTE, 10),
                justify="center",
            ).pack(expand=True)
        else:
            for idx, app_item in enumerate(self.apps_guardadas):
                card = tk.Frame(lista_f, bg=t["panel"], highlightbackground=t["borde"], highlightthickness=1, pady=8, padx=12)
                card.pack(fill="x", pady=4)
                tk.Label(
                    card, text=f"🎯 {app_item['nombre']}", bg=t["panel"], fg=t["acento"], font=(FUENTE, 10, "bold")
                ).pack(side="left")
                tk.Label(
                    card, text=f"  ·  {app_item['ruta']}", bg=t["panel"], fg=t["suave"], font=(FUENTE, 8)
                ).pack(side="left")

                def borrar(i=idx):
                    self.apps_guardadas.pop(i)
                    guardar_json(ARCHIVO_APPS, self.apps_guardadas)
                    d.destroy()
                    self.abrir_gestor_apps()

                def abrir_y_vincular(item=app_item):
                    d.destroy()
                    self.vincular_app_local(item, abrir_ahora=True)

                tk.Button(
                    card, text="🗑", command=borrar, bg=t["panel"], fg=t["error"], bd=0, cursor="hand2", font=(FUENTE, 9), padx=8
                ).pack(side="right")
                tk.Button(
                    card, text="▶ Fijar y Abrir", command=abrir_y_vincular, bg=t["web"], fg="#ffffff", bd=0, cursor="hand2", font=(FUENTE, 8, "bold"), padx=10, pady=4
                ).pack(side="right", padx=6)

    # ------------------------------------------------------------------
    #  Subir / Controlar Página Web en Vivo y Páginas de Apoyo
    # ------------------------------------------------------------------
    def abrir_cargador_web(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("🌐 Subir y Controlar Página Web")
        d.configure(bg=t["bg"])
        d.geometry("640x340")
        d.transient(self)
        d.grab_set()

        tk.Label(
            d,
            text="Pega una URL o sube un archivo HTML local para que la IA lo lea y lo controle:",
            bg=t["bg"],
            fg=t["texto"],
            font=(FUENTE, 10, "bold"),
            anchor="w",
        ).pack(fill="x", padx=22, pady=(18, 8))

        fila_url = tk.Frame(d, bg=t["bg"])
        fila_url.pack(fill="x", padx=22)
        var_url = tk.StringVar(value=self.pagina_web_activa["fuente"] if self.pagina_web_activa else "https://")
        ent = tk.Entry(
            fila_url,
            textvariable=var_url,
            bg=t["input_bg"],
            fg=t["texto"],
            insertbackground=t["texto"],
            font=(FUENTE, 10),
            bd=0,
            highlightthickness=1,
            highlightbackground=t["borde"],
        )
        ent.pack(side="left", fill="x", expand=True, ipady=6)
        ent.focus_set()

        def subir_html():
            ruta = filedialog.askopenfilename(title="Seleccionar archivo HTML", filetypes=[("Páginas Web", "*.html *.htm"), ("Todos", "*.*")])
            if ruta:
                var_url.set(ruta)

        self._boton(fila_url, "📂 Subir HTML", subir_html, fondo=t["burbuja"], anchor="center", pady=5).pack(side="right", padx=(8, 0))

        tk.Label(
            d,
            text="Acción automática al cargar (opcional):",
            bg=t["bg"],
            fg=t["suave"],
            font=(FUENTE, 9),
            anchor="w",
        ).pack(fill="x", padx=22, pady=(12, 4))
        var_accion = tk.StringVar(value="Analiza esta página, muestra sus botones/formularios y crea un script para controlarla.")
        tk.Entry(
            d,
            textvariable=var_accion,
            bg=t["input_bg"],
            fg=t["texto"],
            insertbackground=t["texto"],
            font=(FUENTE, 9),
            bd=0,
            highlightthickness=1,
            highlightbackground=t["borde"],
        ).pack(fill="x", padx=22, ipady=5)

        def cargar_y_controlar(ejecutar_prompt=True):
            target = var_url.get().strip()
            if not target or target == "https://":
                return
            d.destroy()
            self.estado.set(f"🌐 Leyendo DOM y controles de {target}…")

            def tarea():
                try:
                    info = analizar_pagina_web(target)
                    self.cola.put(("pagina_web_lista", (info, var_accion.get().strip() if ejecutar_prompt else "")))
                except Exception as e:
                    self.cola.put(("error", f"No se pudo leer la página web: {e}"))

            threading.Thread(target=tarea, daemon=True).start()

        pie = tk.Frame(d, bg=t["bg"])
        pie.pack(fill="x", padx=22, pady=18)
        self._boton(
            pie,
            "🚀 Cargar y Controlar con IA",
            lambda: cargar_y_controlar(True),
            fondo=t["web"],
            fg="#ffffff",
            anchor="center",
            pady=7,
        ).pack(side="right")
        self._boton(
            pie,
            "Solo Vincular Página",
            lambda: cargar_y_controlar(False),
            fondo=t["burbuja"],
            anchor="center",
            pady=7,
        ).pack(side="right", padx=10)

    def quitar_pagina_web(self):
        self.pagina_web_activa = None
        self.barra_web_activa.pack_forget()

    def abrir_paginas_apoyo(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("📚 Páginas de Apoyo Técnico para la IA")
        d.configure(bg=t["bg"])
        d.geometry("700x470")
        d.transient(self)
        d.grab_set()

        tk.Label(
            d,
            text="Fuentes técnicas en las que la IA puede apoyarse (clic para abrir o cargar en contexto):",
            bg=t["bg"],
            fg=t["texto"],
            font=(FUENTE, 10, "bold"),
        ).pack(fill="x", padx=20, pady=(16, 10))

        lista_f = tk.Frame(d, bg=t["bg"])
        lista_f.pack(fill="both", expand=True, padx=20)

        for pag in self.cfg.get("paginas_apoyo", PAGINAS_APOYO_DEFECTO):
            card = tk.Frame(lista_f, bg=t["panel"], highlightbackground=t["borde"], highlightthickness=1, pady=8, padx=12)
            card.pack(fill="x", pady=4)
            tk.Label(card, text=pag["nombre"], bg=t["panel"], fg=t["acento"], font=(FUENTE, 10, "bold")).pack(side="left")
            tk.Label(card, text=f"  ·  {pag['tema']}", bg=t["panel"], fg=t["suave"], font=(FUENTE, 9)).pack(side="left")

            def usar_esta(u=pag["url"], nom=pag["nombre"]):
                d.destroy()
                self.estado.set(f"📚 Cargando documentación de apoyo: {nom}…")

                def tarea():
                    try:
                        info = analizar_pagina_web(u)
                        self.cola.put(("pagina_web_lista", (info, "")))
                    except Exception as e:
                        self.cola.put(("error", f"No se pudo cargar {nom}: {e}"))

                threading.Thread(target=tarea, daemon=True).start()

            tk.Button(
                card, text="⚡ Vincular a IA", command=usar_esta, bg=t["web"], fg="#ffffff", bd=0, cursor="hand2", font=(FUENTE, 8, "bold"), padx=10, pady=4
            ).pack(side="right", padx=6)
            tk.Button(
                card, text="🌐 Abrir", command=lambda u=pag["url"]: webbrowser.open(u), bg=t["burbuja"], fg=t["texto"], bd=0, cursor="hand2", font=(FUENTE, 8), padx=10, pady=4
            ).pack(side="right")

    # ------------------------------------------------------------------
    #  Vigilancia, Conexión y Renderizado HD con Blender MCP
    # ------------------------------------------------------------------
    def _vigilar_puente_blender(self):
        def check():
            ok = blender_en_linea()
            self.cola.put(("estado_blender", ok))

        threading.Thread(target=check, daemon=True).start()
        self.after(2000, self._vigilar_puente_blender)

    def conectar_blender_en_vivo(self):
        if self.lanzando_blender:
            return
        if blender_en_linea():
            self.blender_conectado = True
            self._actualizar_botones_blender()
            self.estado.set("🟢 Blender MCP v5.0 Sculpt & Studio ya está conectado.")
            return

        exe = buscar_blender(self.cfg.get("blender_exe", ""))
        if not exe:
            if messagebox.askyesno(
                "Blender no encontrado",
                "No encontré blender.exe automáticamente.\n\n¿Quieres buscarlo manualmente?",
            ):
                exe = filedialog.askopenfilename(
                    title="Seleccionar blender.exe",
                    filetypes=[("Blender", "blender.exe blender *")],
                )
                if exe:
                    self.cfg["blender_exe"] = exe
                    guardar_json(ARCHIVO_CONFIG, self.cfg)
        if not exe:
            return

        instalar_addon_en_blender()
        self.lanzando_blender = True
        self.estado.set("🧊 Abriendo Blender y activando Add-on MCP v5.0 Sculpt…")
        if self.btn_blender_vivo:
            self.btn_blender_vivo.config(state="disabled", text="⏳ Conectando…")

        def lanzar_y_esperar():
            try:
                subprocess.Popen(
                    [exe, "--enable-autoexec", "--addons", "ia_mcp_bridge", "--python", SCRIPT_PUENTE_BLENDER],
                    cwd=CARPETA_PROYECTOS,
                )
            except Exception as e:
                self.cola.put(("fin_conexion_blender", False))
                self.cola.put(("error", f"No se pudo abrir Blender: {e}"))
                return

            conectado = False
            for _ in range(40):
                time.sleep(0.5)
                if blender_en_linea():
                    conectado = True
                    break
            self.cola.put(("fin_conexion_blender", conectado))

        threading.Thread(target=lanzar_y_esperar, daemon=True).start()

    def _actualizar_botones_blender(self):
        if not self.btn_blender_vivo:
            return
        if self.blender_conectado:
            self.btn_blender_vivo.config(text="🟢 Blender MCP", bg=self.t["ok"], fg="#111111")
        else:
            self.btn_blender_vivo.config(
                text="🧊 Conectar Blender", bg=self.t["blender"], fg="#ffffff"
            )

    def generar_imagen_estudio(self):
        if not blender_en_linea():
            self.conectar_blender_en_vivo()
            return
        self.estado.set("🎨 Renderizando imagen Full HD (1920x1080) desde Blender…")

        def tarea():
            os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
            ruta_out = os.path.join(
                CARPETA_PROYECTOS, f"render_hd_{datetime.now():%H%M%S}.png"
            )
            res = consultar_puente_blender(
                {"accion": "captura", "ruta": ruta_out, "alta_calidad": True}, timeout=28.0
            )
            self.cola.put(("imagen_generada", res))

        threading.Thread(target=tarea, daemon=True).start()

    def _mostrar_imagen_en_chat(self, ruta_png):
        try:
            img = tk.PhotoImage(file=ruta_png)
            if img.width() > 720:
                factor = max(1, round(img.width() / 720))
                img = img.subsample(factor, factor)
            self._imagenes_tk.append(img)
            self._bienvenida(False)
            self._ins("\n🖼 Imagen Renderizada Full HD (1920×1080):\n", "rol_ia")
            self.txt.config(state="normal")
            self.txt.image_create("end", image=img)
            self.txt.insert("end", "  ")
            btn_ver = tk.Button(
                self.txt,
                text="🔍 Abrir en Alta Resolución",
                font=(FUENTE, 8, "bold"),
                bg=self.t["burbuja"],
                fg=self.t["acento"],
                bd=0,
                cursor="hand2",
                padx=8,
                pady=3,
                command=lambda r=ruta_png: self._lanzar_ruta_sistema(r),
            )
            self.txt.window_create("end", window=btn_ver)
            self.txt.config(state="disabled")
            self._ins(f"\nArchivo: {ruta_png}\n\n", "suave")
            self.txt.see("end")
            self.estado.set(f"🎨 Render HD listo: {os.path.basename(ruta_png)}")
        except Exception as e:
            self.estado.set(f"⚠ No se pudo mostrar la imagen: {e}")

    def inspeccionar_escena_blender(self):
        if not blender_en_linea():
            self.conectar_blender_en_vivo()
            return
        self.forzar_vista_blender = True
        if not self.entrada.get("1.0", "end-1c").strip():
            self.enviar("Inspecciona mi escena actual de Blender y sugiere mejoras profesionales.")
        else:
            self.enviar()

    def inyectar_en_blender_vivo(self, codigo, auto_reparar=True):
        if not blender_en_linea():
            self.blender_conectado = False
            self._actualizar_botones_blender()
            self.estado.set("⚠ Blender MCP no está conectado. Pulsa «🧊 Conectar Blender».")
            self.bell()
            return

        self.estado.set("⚡ Esculpiendo y construyendo en Blender…")

        def tarea():
            res = consultar_puente_blender({"accion": "ejecutar", "codigo": codigo}, timeout=25.0)
            self.cola.put(("resultado_blender_vivo", (res, codigo, auto_reparar)))

        threading.Thread(target=tarea, daemon=True).start()

    # ------------------------------------------------------------------
    #  Estilos e Interfaz
    # ------------------------------------------------------------------
    def _estilos(self):
        t = self.t
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(
            "TCombobox",
            fieldbackground=t["input_bg"],
            background=t["input_bg"],
            foreground=t["texto"],
            arrowcolor=t["suave"],
            bordercolor=t["borde"],
            lightcolor=t["input_bg"],
            darkcolor=t["input_bg"],
            padding=6,
        )
        s.map(
            "TCombobox",
            fieldbackground=[("readonly", t["input_bg"])],
            foreground=[("readonly", t["texto"])],
            selectbackground=[("readonly", t["input_bg"])],
            selectforeground=[("readonly", t["texto"])],
        )
        s.configure(
            "Vertical.TScrollbar",
            background=t["borde"],
            troughcolor=t["bg"],
            bordercolor=t["bg"],
            arrowcolor=t["suave"],
            lightcolor=t["borde"],
            darkcolor=t["borde"],
            gripcount=0,
        )
        s.map("Vertical.TScrollbar", background=[("active", t["suave"])])
        self.option_add("*TCombobox*Listbox.background", t["input_bg"])
        self.option_add("*TCombobox*Listbox.foreground", t["texto"])
        self.option_add("*TCombobox*Listbox.selectBackground", t["acento"])
        self.option_add("*TCombobox*Listbox.selectForeground", t["acento_txt"])
        self.option_add("*TCombobox*Listbox.font", (FUENTE, 10))

    def _boton(
        self, padre, texto, cmd, fondo=None, fg=None, hover=None, fuente=None, anchor="w", pady=7
    ):
        t = self.t
        fondo = fondo or t["lado"]
        fg = fg or t["texto"]
        hover = hover or t["sel"]
        b = tk.Button(
            padre,
            text=texto,
            command=cmd,
            bg=fondo,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            bd=0,
            relief="flat",
            cursor="hand2",
            font=fuente or (FUENTE, 10),
            padx=12,
            pady=pady,
            anchor=anchor,
            highlightthickness=0,
        )
        b.bind("<Enter>", lambda e: b.config(bg=hover))
        b.bind("<Leave>", lambda e: b.config(bg=fondo))
        return b

    def construir(self):
        t = self.t
        oscuro = self.cfg["tema"] == "oscuro"
        self.configure(bg=t["bg"])
        self._estilos()

        lado = tk.Frame(self, bg=t["lado"], width=278)
        lado.pack(side="left", fill="y")
        lado.pack_propagate(False)

        cab_lado = tk.Frame(lado, bg=t["lado"])
        cab_lado.pack(fill="x", padx=18, pady=(18, 12))
        tk.Label(
            cab_lado,
            text="✦  Mi IA Pro",
            bg=t["lado"],
            fg=t["acento"],
            font=(FUENTE, 17, "bold"),
            anchor="w",
        ).pack(side="left")

        ram_txt = f"{RAM_SISTEMA_GB:.1f} GB" if RAM_SISTEMA_GB > 0 else "N/D"
        tk.Label(
            cab_lado,
            text=ram_txt,
            bg=t["burbuja"],
            fg=t["ok"] if ULTRA_PERMITIDO else t["suave"],
            font=(FUENTE, 8, "bold"),
            padx=8,
            pady=3,
        ).pack(side="right")

        self._boton(
            lado,
            "＋  Nueva conversación",
            self.nuevo_chat,
            fondo=t["acento"],
            fg=t["acento_txt"],
            hover=t["acento_h"],
            fuente=(FUENTE, 10, "bold"),
            pady=10,
        ).pack(fill="x", padx=16, pady=(0, 14))

        tk.Label(
            lado,
            text="BUSCAR EN TUS CHATS",
            bg=t["lado"],
            fg=t["suave"],
            font=(FUENTE, 8, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18)
        self.entrada_busqueda = tk.Entry(
            lado,
            textvariable=self.var_busca,
            bg=t["input_bg"],
            fg=t["texto"],
            insertbackground=t["texto"],
            bd=0,
            relief="flat",
            highlightthickness=1,
            highlightbackground=t["borde"],
            highlightcolor=t["acento"],
            font=(FUENTE, 10),
        )
        self.entrada_busqueda.pack(fill="x", padx=16, pady=(5, 14), ipady=6)

        tk.Label(
            lado,
            text="CONVERSACIONES RECIENTES",
            bg=t["lado"],
            fg=t["suave"],
            font=(FUENTE, 8, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(0, 4))

        pie = tk.Frame(lado, bg=t["lado"])
        pie.pack(side="bottom", fill="x", padx=14, pady=12)
        tk.Frame(pie, bg=t["borde"], height=1).pack(fill="x", pady=(0, 8))
        self._boton(pie, "🔑   Generar API Key", self.abrir_generador_api, fg=t["acento"], fuente=(FUENTE, 10, "bold"), pady=6).pack(fill="x", pady=2)
        self._boton(pie, "🚀   Mis Juegos y Apps", self.abrir_gestor_apps, pady=6).pack(fill="x", pady=2)
        self._boton(pie, "🕹️   Centro de Control de Juegos", self.abrir_panel_juego,
                    fg=t["ultra"], fuente=(FUENTE, 9, "bold"), pady=7).pack(fill="x", pady=2)
        self._boton(pie, "🌐   Subir / Controlar Web", self.abrir_cargador_web, pady=6).pack(fill="x", pady=2)
        self._boton(pie, "📚   Páginas de Apoyo", self.abrir_paginas_apoyo, pady=6).pack(fill="x", pady=2)
        self._boton(pie, "🩺   Diagnóstico de funciones", self.abrir_diagnostico, pady=6).pack(fill="x", pady=2)
        self.btn_ayuda = self._boton(pie, self._texto_ayuda(), self.alternar_modo_ayuda, pady=6,
                                     fg=t["acento"], fuente=(FUENTE, 10, "bold"))
        self.btn_ayuda.pack(fill="x", pady=2)
        self.btn_voz = self._boton(pie, self._texto_voz(), self.alternar_voz_auto, pady=6)
        self.btn_voz.pack(fill="x", pady=2)
        self._boton(
            pie, "☀   Modo claro" if oscuro else "🌙   Modo oscuro", self.cambiar_tema, pady=6
        ).pack(fill="x", pady=2)
        self._boton(pie, "⚙   Ajustes y Seguridad", self.abrir_ajustes, pady=6).pack(fill="x", pady=2)

        marco = tk.Frame(lado, bg=t["lado"])
        marco.pack(fill="both", expand=True, padx=10, pady=4)
        self.lista = tk.Listbox(
            marco,
            bg=t["lado"],
            fg=t["texto"],
            selectbackground=t["sel"],
            selectforeground=t["texto"],
            bd=0,
            highlightthickness=0,
            activestyle="none",
            font=(FUENTE, 10),
            relief="flat",
            exportselection=False,
        )
        self.lista.pack(fill="both", expand=True)
        self.lista.bind("<<ListboxSelect>>", self.al_elegir_chat)
        self.lista.bind("<Button-3>", self.menu_chat)
        self.lista.bind("<Delete>", lambda e: self.eliminar_chat())

        tk.Frame(self, bg=t["borde"], width=1).pack(side="left", fill="y")

        self.principal = tk.Frame(self, bg=t["bg"])
        self.principal.pack(side="left", fill="both", expand=True)

        cab = tk.Frame(self.principal, bg=t["bg"])
        cab.pack(fill="x", padx=28, pady=(14, 12))
        self.lbl_titulo = tk.Label(
            cab,
            text="Nueva conversación",
            bg=t["bg"],
            fg=t["texto"],
            font=(FUENTE, 12, "bold"),
            anchor="w",
        )
        self.lbl_titulo.pack(side="left")

        self.combo = ttk.Combobox(
            cab,
            textvariable=self.var_modelo,
            state="readonly",
            width=22,
            values=self.modelos or [self.cfg["modelo"]],
            postcommand=lambda: threading.Thread(target=self._hilo_modelos, daemon=True).start(),
        )
        self.combo.pack(side="right")
        self.combo.bind("<<ComboboxSelected>>", self.al_elegir_modelo)

        self.combo_nivel = ttk.Combobox(
            cab,
            textvariable=self.var_nivel,
            state="readonly",
            width=12,
            values=[v["nombre"] for v in NIVELES.values()],
        )
        self.combo_nivel.pack(side="right", padx=(0, 12))
        self.combo_nivel.bind("<<ComboboxSelected>>", self.al_elegir_nivel)
        tk.Label(cab, text="Nivel:", bg=t["bg"], fg=t["suave"], font=(FUENTE, 9, "bold")).pack(
            side="right", padx=(0, 6)
        )

        tk.Frame(self.principal, bg=t["borde"], height=1).pack(fill="x")

        pie_in = tk.Frame(self.principal, bg=t["bg"])
        pie_in.pack(side="bottom", fill="x")
        tk.Label(
            pie_in, textvariable=self.estado, bg=t["bg"], fg=t["suave"], font=(FUENTE, 9)
        ).pack(side="bottom", pady=(4, 10))

        self.caja_ext = tk.Frame(pie_in, bg=t["bg"])
        self.caja_ext.pack(side="bottom", fill="x", padx=40, pady=(10, 0))

        # Cuadrícula de Modos (2x4)
        fila_modos = tk.Frame(self.caja_ext, bg=t["bg"])
        fila_modos.pack(fill="x", pady=(0, 8))
        for col in range(4):
            fila_modos.columnconfigure(col, weight=1, uniform="modos")

        self.pills = {}
        for idx_m, (clave, m) in enumerate(MODOS.items()):
            etq_btn = m["nombre"]
            if clave == "ultra5gb" and not ULTRA_PERMITIDO:
                etq_btn = "🔒 Ultra 5GB"
            b = tk.Button(
                fila_modos,
                text=etq_btn,
                bd=0,
                relief="flat",
                cursor="hand2",
                font=(FUENTE, 9, "bold"),
                padx=8,
                pady=6,
                highlightthickness=0,
                command=lambda c=clave: self.elegir_modo(c),
            )
            r_grid, c_grid = divmod(idx_m, 4)
            b.grid(row=r_grid, column=c_grid, sticky="ew", padx=3, pady=3)
            self.pills[clave] = b
        self._pintar_pills()

        # Cuadrícula de Herramientas Ultra Pro (2x5)
        self.barra_ultra = tk.Frame(
            self.caja_ext, bg=t["panel"], highlightbackground=t["borde"], highlightthickness=1, padx=6, pady=6
        )
        for col in range(5):
            self.barra_ultra.columnconfigure(col, weight=1, uniform="ultra_tools")

        self.btn_vision_vivo = tk.Button(
            self.barra_ultra,
            text="👁️ Ver Pantalla",
            command=self.alternar_vision_pantalla_vivo,
            bg=t["burbuja"],
            fg=t["texto"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_vision_vivo.grid(row=0, column=0, sticky="ew", padx=3, pady=2)

        self.btn_control_juego = tk.Button(
            self.barra_ultra,
            text="🎮 Juego/Mouse: ON",
            command=self.alternar_control_juegos,
            bg=t["ultra"],
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_control_juego.grid(row=0, column=1, sticky="ew", padx=3, pady=2)

        self.btn_blender_vivo = tk.Button(
            self.barra_ultra,
            text="🧊 Conectar Blender",
            command=self.conectar_blender_en_vivo,
            bg=t["blender"],
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_blender_vivo.grid(row=0, column=2, sticky="ew", padx=3, pady=2)

        self.btn_render_img = tk.Button(
            self.barra_ultra,
            text="🎨 Imagen HD 1080p",
            command=self.generar_imagen_estudio,
            bg=t["acento"],
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_render_img.grid(row=0, column=3, sticky="ew", padx=3, pady=2)

        tk.Button(
            self.barra_ultra,
            text="🔑 Generar API",
            command=self.abrir_generador_api,
            bg=t["burbuja"],
            fg=t["acento"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        ).grid(row=0, column=4, sticky="ew", padx=3, pady=2)

        tk.Button(
            self.barra_ultra,
            text="🚀 Elegir Juego/App",
            command=self.elegir_app_desde_archivos,
            bg=t["burbuja"],
            fg=t["texto"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        ).grid(row=1, column=0, sticky="ew", padx=3, pady=2)

        tk.Button(
            self.barra_ultra,
            text="🌐 Cargar Web",
            command=self.abrir_cargador_web,
            bg=t["web"],
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        ).grid(row=1, column=1, sticky="ew", padx=3, pady=2)

        self.btn_ver_blender = tk.Button(
            self.barra_ultra,
            text="👁️ Ver Escena 3D",
            command=self.inspeccionar_escena_blender,
            bg=t["burbuja"],
            fg=t["texto"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_ver_blender.grid(row=1, column=2, sticky="ew", padx=3, pady=2)

        self.btn_web100 = tk.Button(
            self.barra_ultra,
            text="🔎 Google + YT",
            command=self.enviar_con_google_yt,
            bg=t["burbuja"],
            fg=t["texto"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_web100.grid(row=1, column=3, sticky="ew", padx=3, pady=2)

        self.btn_playlists = tk.Button(
            self.barra_ultra,
            text="🎵 Playlists",
            command=self.abrir_gestor_playlists,
            bg=t["burbuja"],
            fg=t["texto"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 8, "bold"),
            padx=6,
            pady=5,
        )
        self.btn_playlists.grid(row=1, column=4, sticky="ew", padx=3, pady=2)

# Se elimina el acceso grande del Centro de Control de Juegos de la barra superior.
        self._actualizar_botones_vision_y_juego()

        # Indicadores de contexto activo
        self.barra_app_activa = tk.Frame(self.caja_ext, bg=t["burbuja"], highlightbackground=t["ultra"], highlightthickness=1)
        self.lbl_app_activa = tk.Label(
            self.barra_app_activa, text="", bg=t["burbuja"], fg=t["ultra"], font=(FUENTE, 9, "bold"), padx=10
        )
        self.lbl_app_activa.pack(side="left", pady=4)
        tk.Button(
            self.barra_app_activa,
            text="✕",
            command=self.quitar_app_local,
            bg=t["burbuja"],
            fg=t["suave"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 9, "bold"),
            padx=10,
        ).pack(side="right")

        self.barra_web_activa = tk.Frame(self.caja_ext, bg=t["burbuja"], highlightbackground=t["web"], highlightthickness=1)
        self.lbl_web_activa = tk.Label(
            self.barra_web_activa, text="", bg=t["burbuja"], fg=t["ok"], font=(FUENTE, 9, "bold"), padx=10
        )
        self.lbl_web_activa.pack(side="left", pady=4)
        tk.Button(
            self.barra_web_activa,
            text="✕",
            command=self.quitar_pagina_web,
            bg=t["burbuja"],
            fg=t["suave"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 9, "bold"),
            padx=10,
        ).pack(side="right")

        self.barra_adjunto = tk.Frame(self.caja_ext, bg=t["burbuja"], highlightbackground=t["borde"], highlightthickness=1)
        self.lbl_adjunto = tk.Label(
            self.barra_adjunto, text="", bg=t["burbuja"], fg=t["texto"], font=(FUENTE, 9), padx=10
        )
        self.lbl_adjunto.pack(side="left", pady=4)
        tk.Button(
            self.barra_adjunto,
            text="✕",
            command=self.quitar_adjunto,
            bg=t["burbuja"],
            fg=t["suave"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 9, "bold"),
            padx=10,
        ).pack(side="right")

        # Caja de entrada
        caja = tk.Frame(
            self.caja_ext,
            bg=t["input_bg"],
            highlightthickness=1,
            highlightbackground=t["borde"],
            highlightcolor=t["acento"],
        )
        caja.pack(fill="x", pady=(2, 0))
        self.caja_input = caja

        tk.Button(
            caja,
            text="📎",
            command=self.adjuntar_archivo,
            bg=t["input_bg"],
            fg=t["suave"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 12),
            width=3,
        ).pack(side="left", padx=(8, 2), pady=8, anchor="s")

        tk.Button(
            caja,
            text="👁️",
            command=self.alternar_vision_pantalla_vivo,
            bg=t["input_bg"],
            fg=t["ok"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 12),
            width=3,
        ).pack(side="left", padx=2, pady=8, anchor="s")

        tk.Button(
            caja,
            text="🎮",
            command=self.elegir_app_desde_archivos,
            bg=t["input_bg"],
            fg=t["ultra"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 12),
            width=3,
        ).pack(side="left", padx=(2, 6), pady=8, anchor="s")

        self.btn_enviar = tk.Button(
            caja,
            text="➤",
            command=self.enviar,
            bg=t["acento"],
            fg=t["acento_txt"],
            activebackground=t["acento_h"],
            activeforeground=t["acento_txt"],
            bd=0,
            cursor="hand2",
            font=(FUENTE, 12, "bold"),
            width=4,
        )
        self.btn_enviar.pack(side="right", padx=8, pady=8, anchor="s")

        self.entrada = tk.Text(
            caja,
            height=1,
            wrap="word",
            bg=t["input_bg"],
            fg=t["texto"],
            insertbackground=t["texto"],
            bd=0,
            highlightthickness=0,
            font=(FUENTE, 11),
            padx=8,
            pady=12,
            undo=True,
            selectbackground=t["acento"],
            selectforeground=t["acento_txt"],
        )
        self.entrada.pack(side="left", fill="both", expand=True)
        self.entrada.bind("<Return>", self._enter)
        self.entrada.bind("<Shift-Return>", lambda e: None)
        self.entrada.bind("<KeyRelease>", self._ajustar)

        zona = tk.Frame(self.principal, bg=t["bg"])
        zona.pack(fill="both", expand=True)
        self.sb = ttk.Scrollbar(zona, orient="vertical")
        self.sb.pack(side="right", fill="y")
        self.txt = tk.Text(
            zona,
            wrap="word",
            bg=t["bg"],
            fg=t["texto"],
            bd=0,
            highlightthickness=0,
            font=(FUENTE, 11),
            padx=40,
            pady=12,
            cursor="arrow",
            state="disabled",
            yscrollcommand=self.sb.set,
            selectbackground=t["acento"],
            selectforeground=t["acento_txt"],
            inactiveselectbackground=t["sel"],
        )
        self.txt.pack(side="left", fill="both", expand=True)
        self.sb.config(command=self.txt.yview)
        self._tags()

        self.bienvenida = tk.Frame(zona, bg=t["bg"])
        tk.Label(
            self.bienvenida, text="✦", bg=t["bg"], fg=t["acento"], font=(FUENTE, 42)
        ).pack()
        self.lbl_saludo = tk.Label(
            self.bienvenida, text="", bg=t["bg"], fg=t["texto"], font=(FUENTE, 21, "bold")
        )
        self.lbl_saludo.pack(pady=(0, 18))
        for idx_s, sug in enumerate(SUGERENCIAS):
            if idx_s == 3:
                self._boton(
                    self.bienvenida,
                    sug,
                    self.elegir_app_desde_archivos,
                    fondo=t["burbuja"],
                    anchor="center",
                    pady=9,
                ).pack(fill="x", pady=5)
            else:
                modo_sug = "ultra5gb" if ULTRA_PERMITIDO else "programacion"
                self._boton(
                    self.bienvenida,
                    sug,
                    lambda s=sug, ms=modo_sug: self._enviar_sugerencia(s, ms),
                    fondo=t["burbuja"],
                    anchor="center",
                    pady=9,
                ).pack(fill="x", pady=5)

        self.principal.bind("<Configure>", self._centrar)
        self._boton_envio()

    def _actualizar_controles_ultra(self):
        if self.modo == "ultra5gb" and ULTRA_PERMITIDO:
            self.barra_ultra.pack(fill="x", pady=(0, 8), before=self.caja_input)
            self._actualizar_botones_blender()
            self._actualizar_botones_vision_y_juego()
        else:
            self.barra_ultra.pack_forget()

    def _enviar_sugerencia(self, texto, modo_sug=None):
        if modo_sug and modo_sug in MODOS:
            self.elegir_modo(modo_sug)
        self.enviar(texto)

    def _tags(self):
        t = self.t
        x = self.txt
        x.tag_configure("rol_u", font=(FUENTE, 9, "bold"), foreground=t["suave"], spacing1=18, spacing3=4)
        x.tag_configure("rol_ia", font=(FUENTE, 9, "bold"), foreground=t["acento"], spacing1=18, spacing3=4)
        x.tag_configure("usuario", background=t["burbuja"], lmargin1=14, lmargin2=14, rmargin=14, spacing1=6, spacing2=4, spacing3=6)
        x.tag_configure("ia", spacing1=2, spacing2=4, spacing3=2)
        x.tag_configure("negrita", font=(FUENTE, 11, "bold"))
        x.tag_configure("titulo", font=(FUENTE, 13, "bold"), spacing1=8, spacing3=3)
        x.tag_configure("inline", font=(MONO, 10), background=t["codigo_bg"], foreground=t["codigo_fg"])
        x.tag_configure("cod_cab", font=(FUENTE, 8, "bold"), foreground=t["suave"], background=t["codigo_bg"], lmargin1=12, lmargin2=12, spacing1=8)
        x.tag_configure("codigo", font=(MONO, 10), foreground=t["codigo_fg"], background=t["codigo_bg"], lmargin1=16, lmargin2=16, rmargin=16, spacing1=2, spacing3=2)
        x.tag_configure("suave", foreground=t["suave"])
        x.tag_configure("error", foreground=t["error"], spacing1=6, spacing3=6)

    def _centrar(self, e):
        m = max(24, (e.width - 960) // 2)
        if m == self._margen:
            return
        self._margen = m
        self.txt.config(padx=m)
        self.caja_ext.pack_configure(padx=m)

    def _barra_titulo(self):
        try:
            import ctypes

            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            valor = ctypes.c_int(1 if self.cfg["tema"] == "oscuro" else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(valor), ctypes.sizeof(valor)
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    #  Gestor y Creador Guiado de Playlists
    # ------------------------------------------------------------------
    def abrir_gestor_playlists(self):
        if not ULTRA_PERMITIDO:
            messagebox.showwarning("Modo Ultra 5GB bloqueado", f"RAM detectada: {RAM_SISTEMA_GB:.1f} GB (se requieren > 8.0 GB).")
            return
        t = self.t
        d = tk.Toplevel(self)
        d.title("👑 Ultra 5GB · Gestor de Playlists")
        d.configure(bg=t["bg"])
        d.geometry("760x500")
        d.transient(self)
        d.grab_set()

        cuerpo = tk.Frame(d, bg=t["bg"])
        cuerpo.pack(fill="both", expand=True, padx=20, pady=16)

        izq = tk.Frame(cuerpo, bg=t["lado"], width=230)
        izq.pack(side="left", fill="y", padx=(0, 14))
        izq.pack_propagate(False)

        lb = tk.Listbox(izq, bg=t["lado"], fg=t["texto"], selectbackground=t["ultra"], selectforeground="#ffffff", bd=0, highlightthickness=0, font=(FUENTE, 10))
        lb.pack(fill="both", expand=True, padx=6, pady=6)

        der = tk.Frame(cuerpo, bg=t["panel"])
        der.pack(side="left", fill="both", expand=True)

        var_nom = tk.StringVar()
        tk.Entry(der, textvariable=var_nom, bg=t["input_bg"], fg=t["texto"], insertbackground=t["texto"], font=(FUENTE, 11, "bold"), bd=0, highlightthickness=1, highlightbackground=t["borde"]).pack(fill="x", padx=12, pady=(12, 6), ipady=5)

        txt_pistas = tk.Text(der, bg=t["input_bg"], fg=t["texto"], insertbackground=t["texto"], font=(MONO, 10), bd=0, highlightthickness=1, highlightbackground=t["borde"], padx=10, pady=8)
        txt_pistas.pack(fill="both", expand=True, padx=12, pady=6)

        sel_actual = [0]

        def cargar_lista():
            lb.delete(0, "end")
            for p in self.playlists:
                lb.insert("end", f" 🎵 {p['nombre']} ({len(p.get('pistas', []))})")
            if self.playlists:
                idx = min(sel_actual[0], len(self.playlists) - 1)
                lb.selection_set(idx)
                mostrar_pl(idx)

        def mostrar_pl(idx):
            if idx < 0 or idx >= len(self.playlists):
                return
            sel_actual[0] = idx
            pl = self.playlists[idx]
            var_nom.set(pl["nombre"])
            txt_pistas.delete("1.0", "end")
            txt_pistas.insert("1.0", "\n".join(pl.get("pistas", [])))

        lb.bind("<<ListboxSelect>>", lambda e: lb.curselection() and mostrar_pl(lb.curselection()[0]))

        def guardar_cambios():
            if not self.playlists:
                return
            idx = sel_actual[0]
            self.playlists[idx]["nombre"] = var_nom.get().strip() or "Playlist sin nombre"
            self.playlists[idx]["pistas"] = [ln.strip() for ln in txt_pistas.get("1.0", "end-1c").splitlines() if ln.strip()]
            guardar_json(ARCHIVO_PLAYLISTS, self.playlists)
            cargar_lista()

        def nueva_pl():
            self.playlists.append({"nombre": f"Nueva Playlist #{len(self.playlists) + 1}", "pistas": []})
            sel_actual[0] = len(self.playlists) - 1
            guardar_json(ARCHIVO_PLAYLISTS, self.playlists)
            cargar_lista()

        pie_d = tk.Frame(d, bg=t["bg"])
        pie_d.pack(fill="x", padx=20, pady=12)
        self._boton(pie_d, "＋ Nueva", nueva_pl, fondo=t["burbuja"], anchor="center", pady=6).pack(side="left")
        self._boton(pie_d, "Guardar", guardar_cambios, fondo=t["acento"], fg="#ffffff", anchor="center", pady=6).pack(side="right")
        cargar_lista()

    def guardar_bloque_playlist(self, contenido):
        pistas = [ln.strip() for ln in contenido.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        if not pistas:
            return
        nombre = f"Playlist IA ({datetime.now():%d/%m %H:%M})"
        self.playlists.append({"nombre": nombre, "pistas": pistas})
        guardar_json(ARCHIVO_PLAYLISTS, self.playlists)
        self.estado.set(f"🎵 Guardada como «{nombre}».")

    # ------------------------------------------------------------------
    #  Adjuntar archivos locales
    # ------------------------------------------------------------------
    def adjuntar_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[("Código y texto", "*.py *.txt *.md *.json *.csv *.js *.ts *.html *.css *.sql"), ("Todos", "*.*")],
        )
        if not ruta:
            return
        try:
            with open(ruta, "r", encoding="utf-8", errors="replace") as f:
                contenido = f.read()
            self.adjunto_nombre = os.path.basename(ruta)
            self.adjunto_contenido = contenido
            self.lbl_adjunto.config(text=f"📄 {self.adjunto_nombre} ({len(contenido)} chars)")
            self.barra_adjunto.pack(fill="x", pady=(0, 6), before=self.caja_input)
            self.entrada.focus_set()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def quitar_adjunto(self):
        self.adjunto_nombre = None
        self.adjunto_contenido = None
        self.barra_adjunto.pack_forget()

    # ------------------------------------------------------------------
    #  Tema, ajustes y estado
    # ------------------------------------------------------------------
    def cambiar_tema(self):
        if self.generando:
            return
        self.cfg["tema"] = "claro" if self.cfg["tema"] == "oscuro" else "oscuro"
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        self.t = TEMAS[self.cfg["tema"]]
        pendiente = self.entrada.get("1.0", "end-1c")
        for w in self.winfo_children():
            w.destroy()
        self._margen = -1
        self.construir()
        self.entrada.insert("1.0", pendiente)
        self._ajustar()
        self._actualizar_controles_ultra()
        self.refrescar_lista()
        self.mostrar_chat()
        self._estado_modelo()
        self.update_idletasks()
        self._barra_titulo()
        self.ayuda_restaurar_ui()

    def al_elegir_modelo(self, e=None):
        self.cfg["modelo"] = self.var_modelo.get()
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        self._estado_modelo()
        threading.Thread(target=self._precargar_modelo, args=(self.cfg["modelo"],), daemon=True).start()

    # ------------------------------------------------------------------
    #  🎧 Modo ayuda: logo «JC» siempre visible + micrófono con palabra de activación
    # ------------------------------------------------------------------
    SENSIBILIDAD = {"baja": 0.8, "media": 0.62, "alta": 0.45}

    def _ayuda_estado_inicial(self):
        self.insignia = None
        self.ayuda_proc = None
        self._ayuda_token = 0
        self._ayuda_ctrl = os.path.join(tempfile.gettempdir(), "ia_ayuda_ctrl.txt")
        self._ayuda_listo = False
        self._ayuda_dictando = False
        self._ayuda_error = False
        self._ayuda_esperando = False
        self._ayuda_seguir_pendiente = False
        self._ayuda_ignorar = False
        self._ayuda_origen = "wake"
        self._ayuda_n_msgs = 0
        self._ayuda_ultima = ""
        self._ayuda_ruido = []

    def _texto_ayuda(self):
        return "🎧   Modo ayuda: " + ("activo" if self.cfg.get("modo_ayuda") else "no")

    def _refrescar_btn_ayuda(self):
        try:
            self.btn_ayuda.config(text=self._texto_ayuda())
        except Exception:
            pass

    def insignia_viva(self):
        try:
            return self.insignia is not None and bool(self.insignia.winfo_exists())
        except Exception:
            return False

    def _ayuda_asegurar_insignia(self):
        if not self.insignia_viva():
            self.insignia = InsigniaAyuda(self)

    def alternar_modo_ayuda(self):
        if self.cfg.get("modo_ayuda"):
            self.cfg["modo_ayuda"] = False
            guardar_json(ARCHIVO_CONFIG, self.cfg)
            self.ayuda_detener()
            self.estado.set("Modo ayuda desactivado.")
        else:
            self.cfg["modo_ayuda"] = True
            guardar_json(ARCHIVO_CONFIG, self.cfg)
            self.ayuda_iniciar()
        self._refrescar_btn_ayuda()

    def ayuda_autoiniciar(self):
        if self.cfg.get("modo_ayuda"):
            self.ayuda_iniciar()

    def ayuda_restaurar_ui(self):
        """Tras cambiar de tema se destruyen las ventanas hijas: se recrea el logo si hace falta."""
        self._refrescar_btn_ayuda()
        if self.cfg.get("modo_ayuda") and self.ayuda_proc is not None:
            self._ayuda_asegurar_insignia()

    def ayuda_iniciar(self):
        self.ayuda_detener(solo_proceso=True)
        self._ayuda_asegurar_insignia()
        self.insignia.estado = "iniciando"
        self.insignia.mostrar_texto("Iniciando modo ayuda offline (Vosk)…", 5000)
        self._ayuda_error = False
        self._ayuda_listo = False
        self._ayuda_ruido = []
        try:
            os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
            ruta = os.path.join(CARPETA_PROYECTOS, "ia_escucha_vosk.py")
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(SCRIPT_ESCUCHA)
            if os.path.exists(self._ayuda_ctrl):
                os.remove(self._ayuda_ctrl)

            ruta_modelo = os.path.join(CARPETA, "model")
            if not os.path.isdir(ruta_modelo):
                sub = [os.path.join(CARPETA, d) for d in os.listdir(CARPETA)
                       if d.startswith("vosk-model") and os.path.isdir(os.path.join(CARPETA, d))]
                if sub:
                    ruta_modelo = sub[0]

            env = {
                **os.environ,
                "PYTHONIOENCODING": "utf-8",
                "IA_CTRL": self._ayuda_ctrl,
                "IA_VOSK_MODEL": ruta_modelo,
                "IA_TDICT": "7",
                "IA_FRASES": "|".join(self.cfg.get("ayuda_frases") or []),
            }
            p = subprocess.Popen(
                [PYTHON_EXE, "-u", ruta],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception as e:
            self._ayuda_fallo(f"No pude iniciar el modo ayuda: {e}")
            return
        self.ayuda_proc = p
        threading.Thread(target=self._hilo_lectura_ayuda, args=(p,), daemon=True).start()
        self.after(250, lambda t=self._ayuda_token: self._ayuda_vigilar(t))

    def _hilo_lectura_ayuda(self, p):
        try:
            for linea in p.stdout:
                linea = linea.strip()
                if not linea:
                    continue
                clave = linea.split("|", 1)[0]
                if clave in ("LISTO", "WAKE", "ESCUCHANDO", "TEXTO", "NADA", "ERROR"):
                    self.cola.put(("ayuda", linea))
                else:
                    self.cola.put(("ayuda", "RUIDO|" + linea[:200]))
        except Exception:
            pass
        try:
            codigo = p.wait(timeout=3)
        except Exception:
            codigo = "?"
        if p is self.ayuda_proc:               # se detuvo solo (no fue a propósito)
            self.cola.put(("ayuda", f"FIN|{codigo}"))

    def ayuda_detener(self, solo_proceso=False):
        self._ayuda_token += 1
        p, self.ayuda_proc = self.ayuda_proc, None
        if p is not None:
            try:
                p.terminate()
            except Exception:
                pass
        self._ayuda_listo = False
        self._ayuda_dictando = False
        self._ayuda_esperando = False
        self._ayuda_seguir_pendiente = False
        if not solo_proceso:
            self._ayuda_error = False
            if self.insignia_viva():
                try:
                    self.insignia.destroy()
                except Exception:
                    pass
            self.insignia = None

    def ayuda_mostrar_app(self):
        try:
            self.deiconify()
            self.lift()
            self.focus_force()
        except Exception:
            pass

    def ayuda_salir_total(self):
        self.cerrar(forzar=True)

    def ayuda_ajuste(self, clave, valor, reiniciar=False):
        self.cfg[clave] = valor
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        if reiniciar and self.cfg.get("modo_ayuda"):
            self.ayuda_iniciar()

    def _ayuda_enviar_ctrl(self, orden):
        try:
            with open(self._ayuda_ctrl, "w", encoding="utf-8") as f:
                f.write(orden)
        except Exception:
            pass

    def _ayuda_beep(self):
        if os.name == "nt":
            def pitar():
                try:
                    import winsound
                    winsound.Beep(1100, 70)
                except Exception:
                    pass
            threading.Thread(target=pitar, daemon=True).start()

    def _ayuda_fallo(self, mensaje):
        self._ayuda_error = True
        self._ayuda_listo = False
        self.estado.set("🎧 " + mensaje)
        if self.insignia_viva():
            self.insignia.estado = "error"
            self.insignia.mostrar_texto(mensaje + "\nHaz clic en el logo para reintentar.", 12000)

    def ayuda_clic(self):
        """Clic en el logo: habla ahora sin decir «JC» (o reintenta si hubo un error)."""
        if not self.cfg.get("modo_ayuda"):
            return
        if self._ayuda_error or self.ayuda_proc is None or self.ayuda_proc.poll() is not None:
            self.ayuda_iniciar()
            return
        if self.voz_activa():
            self.parar_voz()
        if self.generando:
            self.parar()
        self._ayuda_origen = "clic"
        self._ayuda_seguir_pendiente = False
        self._ayuda_enviar_ctrl("DICTAR")
        self._ayuda_beep()
        if self.insignia_viva():
            self.insignia.mostrar_texto("Te escucho…", 3000)

    def _ayuda_evento(self, linea):
        try:
            self._ayuda_evento_interno(linea)
        except Exception as e:
            self.estado.set(f"🎧 Modo ayuda: {e}")

    def _ayuda_evento_interno(self, linea):
        partes = linea.split("|", 1)
        clave, dato = partes[0], (partes[1] if len(partes) > 1 else "")
        if clave == "RUIDO":
            self._ayuda_ruido = (self._ayuda_ruido + [dato])[-3:]
        elif clave == "LISTO":
            self._ayuda_listo = True
            self._ayuda_error = False
            self.estado.set(f"🎧 Modo ayuda activo ({dato}) · di «JC» o haz clic en el logo")
            if self.insignia_viva():
                self.insignia.mostrar_texto("Modo ayuda activo.\nDi «JC» y haz tu pregunta.", 6000)
        elif clave == "WAKE":
            if self.voz_activa() or self._ayuda_esperando or self.generando:
                self._ayuda_ignorar = True         # eco de la propia voz de la IA: se descarta
                return
            self._ayuda_origen = "wake"
            self._ayuda_dictando = True
            self._ayuda_beep()
            if self.insignia_viva():
                self.insignia.mostrar_texto("Te escucho…", 4000)
        elif clave == "ESCUCHANDO":
            self._ayuda_dictando = True
        elif clave == "TEXTO":
            self._ayuda_dictando = False
            if self._ayuda_ignorar:
                self._ayuda_ignorar = False
                return
            if self.insignia_viva():
                self.insignia.mostrar_texto("🎤 " + dato, 5000)
            self._ayuda_procesar(dato)
        elif clave == "NADA":
            self._ayuda_dictando = False
            ignorado, self._ayuda_ignorar = self._ayuda_ignorar, False
            if not ignorado and self._ayuda_origen != "seguimiento" and self.insignia_viva():
                self.insignia.mostrar_texto("No te escuché. Di «JC» y repite.", 3500)
        elif clave == "ERROR":
            self._ayuda_fallo(dato)
        elif clave == "FIN":
            detalle = (" " + " · ".join(self._ayuda_ruido)) if self._ayuda_ruido else ""
            self._ayuda_fallo(f"El reconocimiento de voz se detuvo (código {dato}).{detalle}")

    # ---- interpretar lo que dijo el usuario ----
    def _norm(self, s):
        import unicodedata
        s = unicodedata.normalize("NFD", s.lower())
        s = "".join(c for c in s if unicodedata.category(c) != "Mn")
        return s.strip(" .,;:!?¿¡\"'")

    def _ayuda_decir(self, texto):
        """Respuesta local (sin IA): se muestra y se dice en voz alta."""
        self._ayuda_ultima = texto
        if self.insignia_viva():
            self.insignia.mostrar_texto(texto, 7000)
        if self.cfg.get("ayuda_voz", True):
            self.hablar(texto)
        self._ayuda_seguir_pendiente = bool(self.cfg.get("ayuda_seguimiento", True))

    def _ayuda_comando(self, t):
        """Órdenes rápidas que no necesitan a la IA. Devuelve True si la orden se atendió."""
        if re.search(r"\b(para|detente|deten|callate|silencio|basta|cancela)\b", t):
            self.parar_voz()
            if self.generando:
                self.parar()
            self._ayuda_esperando = False
            self._ayuda_seguir_pendiente = False
            return True
        if re.search(r"\b(desactiva|desactivate|apagate|apaga)\b", t) or re.search(r"\badios jc\b", t):
            self._ayuda_decir("De acuerdo, desactivo el modo ayuda.")
            self.after(2500, lambda: self.cfg.get("modo_ayuda") and self.alternar_modo_ayuda())
            self._ayuda_seguir_pendiente = False
            return True
        if re.search(r"\b(nueva|nuevo)\b.*\b(conversacion|chat)\b", t):
            self._ayuda_nuevo_chat()
            self._ayuda_decir("Listo, empezamos una conversación nueva.")
            return True
        if re.search(r"\bque hora es\b|\bdime la hora\b|\bhora actual\b", t):
            ahora = datetime.now()
            self._ayuda_decir(f"Son las {ahora.hour} horas con {ahora.minute} minutos.")
            return True
        if re.search(r"\bque (dia|fecha) es\b|\bfecha de hoy\b|\bque dia es hoy\b", t):
            dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
            meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                     "septiembre", "octubre", "noviembre", "diciembre"]
            h = datetime.now()
            self._ayuda_decir(f"Hoy es {dias[h.weekday()]} {h.day} de {meses[h.month - 1]} de {h.year}.")
            return True
        if re.search(r"\b(repite|repitelo|repetir|otra vez)\b", t) and self._ayuda_ultima:
            self._ayuda_decir(self._ayuda_ultima)
            return True
        m = re.search(r"\bmodo (rapido|inteligente|razonamiento|programacion|proyecto|creativo|blender)\b", t)
        if m:
            clave = m.group(1)
            self.elegir_modo(clave)
            self._ayuda_decir(f"Modo {MODOS[clave]['nombre'].split(' ', 1)[-1]} activado.")
            return True
        return False

    def _ayuda_nuevo_chat(self):
        for c in self.chats:
            if c.get("ayuda"):
                c["mensajes"] = []
        if self.chat_actual is not None and self.chat_actual.get("ayuda"):
            self.chat_actual["mensajes"] = []
            self.mostrar_chat()

    def _ayuda_asegurar_chat(self):
        """Las conversaciones por voz viven en un chat propio, para no mezclarlas con las tuyas."""
        if self.chat_actual is not None and self.chat_actual.get("ayuda"):
            return
        for c in self.chats:
            if c.get("ayuda"):
                self.chat_actual = c
                self.mostrar_chat()
                self.refrescar_lista()
                return
        self.nuevo_chat()
        self.chat_actual["ayuda"] = True

    def _ayuda_procesar(self, texto):
        t = self._norm(texto)
        t = re.sub(r"^(jota ce|jota c|jota se|jay si|jay see|yei si|jey si|jc|j c)\b[,\s]*", "", t).strip()
        if not t:
            self._ayuda_seguir_pendiente = bool(self.cfg.get("ayuda_seguimiento", True))
            return
        if self._ayuda_comando(t):
            return
        if self.generando:
            self._ayuda_decir("Un momento, sigo con la respuesta anterior.")
            return
        self._ayuda_asegurar_chat()
        self._ayuda_esperando = True
        self._ayuda_n_msgs = len(self.chat_actual["mensajes"]) + 2
        modo = self.cfg.get("ayuda_modo", "rapido")
        limpio = re.sub(r"^(jota ce|jota c|jota se|jay si|jay see|yei si|jey si|jc|j c)\b[,\s]*", "", texto.strip(), flags=re.I).strip()
        self.enviar(limpio or texto, modo=modo if modo in MODOS else "rapido")
        if not self.generando:
            self._ayuda_esperando = False
            self._ayuda_decir("No pude empezar la respuesta. Revisa que Ollama esté abierto.")

    # ---- vigilante: estado del logo, lectura de la respuesta y seguimiento ----
    def _ayuda_vigilar(self, token):
        if token != self._ayuda_token or not self.cfg.get("modo_ayuda"):
            return
        try:
            hablando = self.voz_activa()
            if self._ayuda_esperando and not self.generando:
                self._ayuda_esperando = False
                msgs = self.chat_actual["mensajes"] if self.chat_actual else []
                if len(msgs) >= self._ayuda_n_msgs and msgs[-1].get("role") == "assistant":
                    texto = self._sin_pensar(msgs[-1]["content"])
                    self._ayuda_ultima = texto
                    if self.insignia_viva():
                        self.insignia.mostrar_texto(texto[:300] + ("…" if len(texto) > 300 else ""), 10000)
                    if self.cfg.get("ayuda_voz", True) and not self.cfg.get("voz"):
                        self.hablar(texto)
                        hablando = True
                    elif self.cfg.get("voz"):
                        hablando = True            # la voz automática ya la está leyendo
                elif self.insignia_viva():
                    self.insignia.mostrar_texto("No pude responder. Revisa que Ollama esté abierto.", 6000)
                self._ayuda_seguir_pendiente = bool(self.cfg.get("ayuda_seguimiento", True))
            if self._ayuda_seguir_pendiente and not hablando and not self._ayuda_esperando and not self.generando:
                self._ayuda_seguir_pendiente = False
                self._ayuda_origen = "seguimiento"
                self._ayuda_enviar_ctrl("DICTAR")
            if self.insignia_viva():
                if self._ayuda_error:
                    est = "error"
                elif hablando:
                    est = "hablando"
                elif self._ayuda_esperando or self.generando:
                    est = "pensando"
                elif self._ayuda_dictando:
                    est = "activado"
                elif self._ayuda_listo:
                    est = "escuchando"
                else:
                    est = "iniciando"
                self.insignia.estado = est
        except Exception:
            pass
        self.after(250, lambda: self._ayuda_vigilar(token))

    def _precargar_modelo(self, modelo):
        """Carga el modelo en memoria con el MISMO num_ctx que usará el chat (si no, Ollama lo recarga)."""
        try:
            conn = http.client.HTTPConnection(OLLAMA_HOST, OLLAMA_PORT, timeout=180)
            body = json.dumps({
                "model": modelo, "keep_alive": "60m",
                "options": {"num_ctx": CTX_UNICO.get(self.cfg.get("nivel", "alto"), 8192)},
            })
            conn.request("POST", "/api/generate", body, {"Content-Type": "application/json"})
            conn.getresponse().read()
            conn.close()
        except Exception:
            pass

    def _pintar_pills(self):
        t = self.t
        for clave, b in self.pills.items():
            if clave == self.modo:
                color_activo = t["blender"] if clave == "blender" else (t["ultra"] if clave == "ultra5gb" else t["acento"])
                b.config(bg=color_activo, fg=t["acento_txt"], activebackground=color_activo, activeforeground=t["acento_txt"])
            else:
                fg_pill = t["suave"] if (clave == "ultra5gb" and not ULTRA_PERMITIDO) else t["texto"]
                b.config(bg=t["burbuja"], fg=fg_pill, activebackground=t["sel"], activeforeground=t["texto"])

    def al_elegir_nivel(self, e=None):
        for k, v in NIVELES.items():
            if v["nombre"] == self.var_nivel.get():
                self.cfg["nivel"] = k
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        nv = NIVELES[self.cfg["nivel"]]
        self.estado.set(f"Nivel {nv['nombre']}: {nv['desc']} (ctx {CTX_UNICO.get(self.cfg['nivel'], nv['ctx'])})")
        threading.Thread(target=self._precargar_modelo, args=(self._modelo_para(self.modo),), daemon=True).start()

    def elegir_modo(self, clave):
        if clave == "ultra5gb" and not ULTRA_PERMITIDO:
            messagebox.showwarning("RAM insuficiente", f"RAM detectada: {RAM_SISTEMA_GB:.1f} GB (se requieren > 8.0 GB).")
            return
        self.modo = clave
        self.cfg["modo"] = clave
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        self._pintar_pills()
        self._actualizar_controles_ultra()
        self._estado_modelo()
        self.entrada.focus_set()

    def _modelo_para(self, clave, con_imagen=False):
        if con_imagen:
            for n in self.modelos:
                low = n.lower()
                if any(v in low for v in ("vl", "llava", "vision", "moondream", "minicpm-v")):
                    return n
        base = self.var_modelo.get()
        if clave == "rapido":        # modelo pequeño (1-3B) si está instalado: responde mucho más rápido
            for n in self.modelos:
                low = n.lower()
                if re.search(r"(?<![\d.])(0\.5|1\.5|1|2|3)b", low) and not any(
                        v in low for v in ("vl", "llava", "vision", "embed", "coder")):
                    return n
        if MODOS[clave].get("coder") and "coder" not in base.lower():
            for n in self.modelos:
                if "coder" in n.lower():
                    return n
        return base

    def _estado_modelo(self):
        modo = MODOS[self.modo]
        m = self._modelo_para(self.modo)
        if self.ollama_ok is None:
            self.estado.set("Conectando con Ollama…")
        elif not self.ollama_ok:
            self.estado.set("Ollama no responde. Ejecuta:  ollama serve")
        elif m not in self.modelos and f"{m}:latest" not in self.modelos:
            self.estado.set(f"Falta el modelo. Ejecuta:  ollama pull {m}")
        else:
            extra = ""
            if self.modo == "ultra5gb":
                bl_est = "🟢 Blender MCP" if self.blender_conectado else "⚪ Blender MCP"
                vis_est = "👁️ Ventana Juego ON" if self.vision_pantalla_vivo else "👁️ Ventana OFF"
                extra = f"  ·  {bl_est}  ·  {vis_est}"
            self.estado.set(f"●  {m}  ·  {modo['nombre']}: {modo['desc']}{extra}")

    def abrir_ajustes(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("Ajustes, Seguridad y Control de Juegos")
        d.configure(bg=t["bg"])
        d.geometry("560x640")
        d.resizable(False, False)
        d.transient(self)
        d.grab_set()

        def etiqueta(txt):
            tk.Label(d, text=txt, bg=t["bg"], fg=t["texto"], font=(FUENTE, 10, "bold"), anchor="w").pack(fill="x", padx=22, pady=(14, 4))

        etiqueta("Modelo principal (Ollama)")
        var_m = tk.StringVar(value=self.cfg["modelo"])
        ttk.Combobox(d, textvariable=var_m, values=self.modelos or [self.cfg["modelo"]]).pack(fill="x", padx=22)

        etiqueta("Ejecutable de Blender")
        fila_bl = tk.Frame(d, bg=t["bg"])
        fila_bl.pack(fill="x", padx=22)
        var_bl = tk.StringVar(value=self.cfg.get("blender_exe") or buscar_blender() or "")
        tk.Entry(fila_bl, textvariable=var_bl, bg=t["input_bg"], fg=t["texto"], insertbackground=t["texto"], bd=0, highlightthickness=1, highlightbackground=t["borde"], font=(FUENTE, 9)).pack(side="left", fill="x", expand=True, ipady=5)

        def examinar_bl():
            f = filedialog.askopenfilename(title="Seleccionar blender.exe", filetypes=[("Ejecutable", "*.exe blender* *")])
            if f:
                var_bl.set(f)

        self._boton(fila_bl, "Buscar…", examinar_bl, fondo=t["burbuja"], anchor="center", pady=4).pack(side="right", padx=(8, 0))

        var_ctrl_juego = tk.BooleanVar(value=bool(self.cfg.get("control_juegos_permitido", True)))
        tk.Checkbutton(d, text="Permitir que la IA juegue videojuegos y mueva el mouse cuando lo pidas", variable=var_ctrl_juego, bg=t["bg"], fg=t["texto"], selectcolor=t["input_bg"], activebackground=t["bg"], font=(FUENTE, 9)).pack(fill="x", padx=22, pady=(10, 0))

        var_banner_alt = tk.BooleanVar(value=bool(self.cfg.get("mostrar_banner_alt", True)))
        tk.Checkbutton(d, text="Mostrar mini mensaje flotante: «Presiona [ALT] para dejar de controlar»", variable=var_banner_alt, bg=t["bg"], fg=t["texto"], selectcolor=t["input_bg"], activebackground=t["bg"], font=(FUENTE, 9)).pack(fill="x", padx=22, pady=(6, 0))

        var_bl_auto = tk.BooleanVar(value=bool(self.cfg.get("blender_auto_ejecutar", True)))
        tk.Checkbutton(d, text="Ejecutar automáticamente en Blender MCP al terminar cada código", variable=var_bl_auto, bg=t["bg"], fg=t["texto"], selectcolor=t["input_bg"], activebackground=t["bg"], font=(FUENTE, 9)).pack(fill="x", padx=22, pady=(6, 0))

        var_web_auto = tk.BooleanVar(value=bool(self.cfg.get("web_auto_ultra", True)))
        tk.Checkbutton(d, text="Consultar Google y YouTube automáticamente al detectar búsquedas", variable=var_web_auto, bg=t["bg"], fg=t["texto"], selectcolor=t["input_bg"], activebackground=t["bg"], font=(FUENTE, 9)).pack(fill="x", padx=22, pady=(6, 0))

        etiqueta("Instrucciones del sistema")
        sis = tk.Text(d, height=5, wrap="word", bg=t["input_bg"], fg=t["texto"], insertbackground=t["texto"], bd=0, highlightthickness=1, highlightbackground=t["borde"], font=(FUENTE, 10), padx=10, pady=8)
        sis.pack(fill="x", padx=22)
        sis.insert("1.0", self.cfg["sistema"])

        def guardar():
            self.cfg["modelo"] = var_m.get().strip() or MODELO_DEFECTO
            self.cfg["blender_exe"] = var_bl.get().strip()
            self.cfg["control_juegos_permitido"] = bool(var_ctrl_juego.get())
            self.cfg["mostrar_banner_alt"] = bool(var_banner_alt.get())
            self.cfg["blender_auto_ejecutar"] = bool(var_bl_auto.get())
            self.cfg["web_auto_ultra"] = bool(var_web_auto.get())
            self.cfg["sistema"] = sis.get("1.0", "end-1c").strip() or SISTEMA
            guardar_json(ARCHIVO_CONFIG, self.cfg)
            self.var_modelo.set(self.cfg["modelo"])
            self._actualizar_botones_vision_y_juego()
            self._estado_modelo()
            d.destroy()

        fila = tk.Frame(d, bg=t["bg"])
        fila.pack(fill="x", padx=22, pady=16)
        self._boton(fila, "Guardar", guardar, fondo=t["acento"], fg=t["acento_txt"], anchor="center").pack(side="right")
        self._boton(fila, "Cancelar", d.destroy, fondo=t["burbuja"], anchor="center").pack(side="right", padx=10)

    # ------------------------------------------------------------------
    #  Gestión de Conversaciones
    # ------------------------------------------------------------------
    def nuevo_chat(self):
        if self.generando:
            return
        self.chat_actual = {"id": str(int(time.time() * 1000)), "titulo": "Nueva conversación", "mensajes": []}
        self.lista.selection_clear(0, "end")
        self.mostrar_chat()
        self.entrada.focus_set()

    def refrescar_lista(self):
        q = self.var_busca.get().strip().lower()
        self.vista = [c for c in self.chats if not q or q in c.get("titulo", "").lower() or any(q in m.get("content", "").lower() for m in c.get("mensajes", []))]
        self.lista.delete(0, "end")
        for c in self.vista:
            self.lista.insert("end", "   " + c.get("titulo", "Sin título"))
        for i, c in enumerate(self.vista):
            if c is self.chat_actual:
                self.lista.selection_set(i)

    def al_elegir_chat(self, e=None):
        sel = self.lista.curselection()
        if not sel or self.generando:
            return
        chat = self.vista[sel[0]]
        if chat is not self.chat_actual:
            self.chat_actual = chat
            self.mostrar_chat()

    def menu_chat(self, e):
        idx = self.lista.nearest(e.y)
        if idx < 0 or idx >= len(self.vista):
            return
        t = self.t
        self.lista.selection_clear(0, "end")
        self.lista.selection_set(idx)
        m = tk.Menu(self, tearoff=0, bg=t["panel"], fg=t["texto"], bd=0, activebackground=t["acento"], activeforeground=t["acento_txt"], font=(FUENTE, 10))
        m.add_command(label="✏️  Renombrar", command=lambda: self.renombrar_chat(idx))
        m.add_command(label="📄  Exportar a Markdown", command=lambda: self.exportar_chat(idx))
        m.add_separator()
        m.add_command(label="🗑️  Eliminar", command=lambda: self.eliminar_chat(idx))
        m.tk_popup(e.x_root, e.y_root)

    def renombrar_chat(self, idx):
        chat = self.vista[idx]
        t = self.t
        d = tk.Toplevel(self)
        d.title("Renombrar")
        d.configure(bg=t["bg"])
        d.geometry("380x130")
        d.transient(self)
        d.grab_set()
        var = tk.StringVar(value=chat["titulo"])
        ent = tk.Entry(d, textvariable=var, bg=t["input_bg"], fg=t["texto"], insertbackground=t["texto"], font=(FUENTE, 11), bd=0, highlightthickness=1, highlightbackground=t["acento"])
        ent.pack(fill="x", padx=20, pady=(20, 12), ipady=6)
        ent.focus_set()

        def ok(ev=None):
            nuevo = var.get().strip()
            if nuevo:
                chat["titulo"] = nuevo
                guardar_json(ARCHIVO_CHATS, self.chats)
                self.refrescar_lista()
                if chat is self.chat_actual:
                    self.lbl_titulo.config(text=nuevo)
            d.destroy()

        ent.bind("<Return>", ok)
        self._boton(d, "Guardar", ok, fondo=t["acento"], fg=t["acento_txt"], anchor="center", pady=5).pack(side="right", padx=20)

    def exportar_chat(self, idx):
        chat = self.vista[idx]
        ruta = filedialog.asksaveasfilename(defaultextension=".md", initialfile=re.sub(r"[^\w\- ]", "", chat["titulo"]).strip()[:40] + ".md", filetypes=[("Markdown", "*.md")])
        if ruta:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(f"# {chat['titulo']}\n\n")
                for m in chat["mensajes"]:
                    rol = "Usuario" if m["role"] == "user" else "Asistente"
                    f.write(f"## {rol}\n\n{self._sin_pensar(m['content'])}\n\n---\n\n")

    def eliminar_chat(self, idx=None):
        if idx is None:
            sel = self.lista.curselection()
            if not sel:
                return
            idx = sel[0]
        if self.generando:
            return
        chat = self.vista[idx]
        if messagebox.askyesno("Eliminar", f"¿Eliminar «{chat['titulo']}»?"):
            self.chats[:] = [c for c in self.chats if c is not chat]
            guardar_json(ARCHIVO_CHATS, self.chats)
            if chat is self.chat_actual:
                self.nuevo_chat()
            self.refrescar_lista()

    # ------------------------------------------------------------------
    #  Dibujo y Renderizado Markdown
    # ------------------------------------------------------------------
    def _ins(self, texto, *tags):
        self.txt.config(state="normal")
        self.txt.insert("end", texto, tags)
        self.txt.config(state="disabled")

    def _bienvenida(self, mostrar):
        if mostrar:
            self.lbl_saludo.config(text="¿Qué jugamos, esculpimos o vemos hoy?")
            self.bienvenida.place(relx=0.5, rely=0.46, anchor="center")
            self.bienvenida.lift()
        else:
            self.bienvenida.place_forget()

    def mostrar_chat(self):
        self.btn_regen = None
        self.txt.config(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.config(state="disabled")
        msgs = self.chat_actual["mensajes"]
        self.lbl_titulo.config(text=self.chat_actual["titulo"])
        self._bienvenida(not msgs)
        ultimo = len(msgs) - 1
        for i, m in enumerate(msgs):
            if m["role"] == "user":
                self._msg_usuario(m["content"])
            else:
                self._msg_ia(m["content"], m.get("modo"), i == ultimo, m.get("tiempo_razon", 0))
        self.txt.see("end")

    def _msg_usuario(self, texto):
        self._ins("Tú\n", "rol_u")
        self._ins(texto + "\n", "usuario")

    def _msg_ia(self, texto, modo=None, ultimo=False, tiempo_razon=0):
        nombre = MODOS.get(modo, {}).get("nombre")
        self._ins("✦ Asistente" + (f"  ·  {nombre}" if nombre else "") + "\n", "rol_ia")
        self._render_md(texto, tiempo_razon)
        self._acciones(texto, ultimo)

    def _visible(self, b):
        s = b.lstrip()
        for etq in ("pensamiento", "think", "plan", "web", "escena", "dom", "app", "pantalla"):
            ab, ce = f"<{etq}>", f"</{etq}>"
            if s.startswith(ab):
                i = s.find(ce)
                if i == -1:
                    return "", True, len(s) - len(ab)
                return s[i + len(ce) :].lstrip("\n"), False, i - len(ab)
            if len(s) < len(ab) and ab.startswith(s):
                return "", False, 0
        return b, False, 0

    def _sin_pensar(self, texto):
        return re.sub(r"^\s*<(pensamiento|think|plan|web|escena|dom|app|pantalla)>.*?(?:</\1>|$)\s*", "", texto, count=5, flags=re.S).strip()

    def _render_pensamiento(self, cuerpo, etq="pensamiento", segundos=0):
        t = self.t
        nombres = {
            "plan": "plan",
            "web": "resultados Google y YouTube",
            "escena": "estado leído de Blender MCP",
            "dom": "estructura DOM de página web cargada",
            "app": "juego / ventana exclusiva vinculada",
            "pantalla": "captura recortada exclusivamente de la ventana del juego",
            "pensamiento": "razonamiento",
        }
        iconos = {"plan": "📋", "web": "🌐", "escena": "🧊", "dom": "🕸️", "app": "🎯", "pantalla": "👁️", "pensamiento": "⚡"}
        nom = nombres.get(etq, "razonamiento")
        ico = iconos.get(etq, "⚡")
        sufijo = f" ({segundos:.1f}s)" if segundos > 0.05 and etq not in ("web", "escena", "dom", "app", "pantalla") else ""
        self._pid += 1
        tag = f"pensar_{self._pid}"
        self.txt.tag_configure(tag, elide=True, foreground=t["suave"], font=(FUENTE, 10, "italic"), lmargin1=18, lmargin2=18)
        estado = {"abierto": False}
        b = tk.Button(self.txt, text=f"{ico}  Mostrar {nom}{sufijo}", font=(FUENTE, 9), bg=t["burbuja"], fg=t["suave"], bd=0, cursor="hand2", padx=10, pady=4)

        def alternar():
            estado["abierto"] = not estado["abierto"]
            self.txt.tag_configure(tag, elide=not estado["abierto"])
            b.config(text=f"{ico}  Ocultar {nom}{sufijo}" if estado["abierto"] else f"{ico}  Mostrar {nom}{sufijo}")

        b.config(command=alternar)
        self.txt.config(state="normal")
        self.txt.window_create("end", window=b)
        self.txt.config(state="disabled")
        self._ins("\n", "ia")
        self._ins(cuerpo.strip() + "\n", tag)

    def _acciones(self, texto, ultimo):
        t = self.t
        limpio = self._sin_pensar(texto)

        def mk(txt):
            return tk.Button(self.txt, text=txt, font=(FUENTE, 8), bg=t["bg"], fg=t["suave"], bd=0, cursor="hand2", padx=6, pady=2)

        bc = mk("📋 Copiar")
        bc.config(command=lambda: (self.clipboard_clear(), self.clipboard_append(limpio), bc.config(text="¡Copiado!")))
        bv = mk("🔊 Escuchar")
        bv.config(command=lambda: self.parar_voz() if self.voz_activa() else self.hablar(limpio))
        self.txt.config(state="normal")
        self.txt.window_create("end", window=bc, padx=2)
        self.txt.window_create("end", window=bv, padx=2)
        if ultimo:
            br = mk("🔄 Regenerar")
            br.config(command=self.regenerar)
            self.txt.window_create("end", window=br, padx=2)
            self.btn_regen = br
        self.txt.config(state="disabled")
        self._ins("\n", "ia")

    def _render_md(self, texto, tiempo_razon=0):
        while True:
            m = re.match(r"\s*<(pensamiento|think|plan|web|escena|dom|app|pantalla)>(.*?)(?:</\1>|$)", texto, flags=re.S)
            if not m:
                break
            self._render_pensamiento(m.group(2), m.group(1), tiempo_razon)
            texto = texto[m.end() :]
        texto = texto.lstrip("\n")
        partes = re.split(r"```([^\n`]*)\n?(.*?)```", texto, flags=re.S)
        i = 0
        while i < len(partes):
            if i % 3 == 0:
                self._render_texto(partes[i])
                i += 1
            else:
                self._render_codigo(partes[i].strip(), partes[i + 1].rstrip("\n"))
                i += 2

    def _render_texto(self, seg):
        seg = seg.strip("\n")
        if not seg.strip():
            return
        lineas = seg.split("\n")
        for n, ln in enumerate(lineas):
            m = re.match(r"^\s{0,3}#{1,6}\s+(.*)", ln)
            if m:
                self._ins(m.group(1), "ia", "titulo")
            else:
                ln = re.sub(r"^(\s*)[-*]\s+", r"\1•  ", ln)
                self._inline(ln)
            if n < len(lineas) - 1:
                self._ins("\n", "ia")
        self._ins("\n", "ia")

    def _inline(self, ln):
        for p in re.split(r"(\*\*[^*]+\*\*|`[^`\n]+`)", ln):
            if not p:
                continue
            if p.startswith("**") and p.endswith("**") and len(p) > 4:
                self._ins(p[2:-2], "ia", "negrita")
            elif p.startswith("`") and p.endswith("`") and len(p) > 2:
                self._ins(p[1:-1], "ia", "inline")
            else:
                self._ins(p, "ia")

    def _render_codigo(self, leng, codigo):
        t = self.t
        es_blender = "import bpy" in codigo or "from bpy" in codigo or "bpy." in codigo or "ia_crear_" in codigo or "ia_estudio_" in codigo or "ia_esculpir_" in codigo
        es_game_ctrl = "ia_game_control" in codigo or "mover_mouse" in codigo or "presionar_tecla" in codigo or "jugar_en_tiempo_real" in codigo
        es_web_ctrl = "ia_web_control" in codigo or "playwright" in codigo or "controlar_pagina" in codigo
        es_playlist = leng.lower() in ("playlist", "m3u")
        etiqueta_leng = (
            "python · Blender Sculpt & Studio"
            if es_blender
            else ("python · Control Exclusivo Ventana Juego (ALT frena)" if es_game_ctrl else ("python · Control Web" if es_web_ctrl else ("🎵 Playlist" if es_playlist else (leng or "código"))))
        )
        self._ins("  " + etiqueta_leng + "   ", "cod_cab")

        b = tk.Button(self.txt, text="Copiar", font=(FUENTE, 8), bg=t["codigo_bg"], fg=t["suave"], bd=0, cursor="hand2", padx=6, pady=2)
        b.config(command=lambda c=codigo, boton=b: (self.clipboard_clear(), self.clipboard_append(c), boton.config(text="¡Copiado!")))
        extra = [("💾 Guardar", lambda: self.guardar_codigo(leng, codigo), t["acento"])]

        if es_playlist:
            extra.insert(0, ("🎵 Guardar Playlist", lambda: self.guardar_bloque_playlist(codigo), t["ultra"]))
        elif leng.lower() in ("python", "py", "python3") or es_blender or es_game_ctrl or es_web_ctrl:
            if es_blender:
                extra.insert(0, ("⚡ Enviar a Blender en Vivo", lambda: self.inyectar_en_blender_vivo(codigo), t["ok"]))
            elif es_game_ctrl:
                extra.insert(0, ("🎮 Jugar en Ventana (ALT frena)", lambda: self.ejecutar_codigo(codigo, confirmar=False, es_control=True), t["ultra"]))
            elif es_web_ctrl:
                extra.insert(0, ("🌐 Ejecutar Control Web", lambda: self.ejecutar_codigo(codigo, confirmar=False), t["web"]))
            else:
                extra.insert(0, ("▶ Ejecutar", lambda: self.ejecutar_codigo(codigo), t["acento"]))

        self.txt.config(state="normal")
        self.txt.window_create("end", window=b, padx=6)
        for texto, cmd, color_btn in extra:
            bx = tk.Button(self.txt, text=texto, command=cmd, font=(FUENTE, 8, "bold"), bg=t["codigo_bg"], fg=color_btn, bd=0, cursor="hand2", padx=6, pady=2)
            self.txt.window_create("end", window=bx, padx=6)
        self.txt.config(state="disabled")
        self._ins("\n", "cod_cab")
        self._ins(codigo + "\n", "codigo")
        self._ins("\n", "ia")

    # ------------------------------------------------------------------
    #  Entrada y Envío
    # ------------------------------------------------------------------
    def _enter(self, e):
        self.enviar()
        return "break"

    def _ajustar(self, e=None):
        try:
            r = self.entrada.count("1.0", "end-1c", "displaylines")
            n = (r[0] if r else 0) + 1
        except Exception:
            n = int(self.entrada.index("end-1c").split(".")[0])
        self.entrada.config(height=max(1, min(n, 8)))

    def _boton_envio(self):
        if self.generando:
            self.btn_enviar.config(text="■", command=self.parar)
        else:
            self.btn_enviar.config(text="➤", command=self.enviar)

    def parar(self):
        self.detener.set()
        if self.conn_activa is not None:
            try:
                self.conn_activa.close()
            except Exception:
                pass

    def enviar_con_google_yt(self):
        self.forzar_web_ultra = True
        self.enviar()

    def enviar(self, texto=None, modo=None):
        if self.generando:
            return
        if texto is None:
            texto = self.entrada.get("1.0", "end-1c")
        texto = texto.strip()
        if not texto and not self.adjunto_contenido:
            self.forzar_web_ultra = False
            self.forzar_vista_blender = False
            return

        if self.adjunto_contenido:
            ext = os.path.splitext(self.adjunto_nombre)[1].lstrip(".") or "txt"
            texto = (texto or f"Analiza {self.adjunto_nombre}:") + f"\n\n[{self.adjunto_nombre}]\n```{ext}\n{self.adjunto_contenido}\n```"
            self.quitar_adjunto()

        self.entrada.delete("1.0", "end")
        self._ajustar()

        chat = self.chat_actual
        primero = not chat["mensajes"]
        chat["mensajes"].append({"role": "user", "content": texto})
        if primero:
            titulo = texto.split("\n")[0].strip()
            chat["titulo"] = (titulo[:38] + "…") if len(titulo) > 38 else titulo
            self.chats.insert(0, chat)
            self.lbl_titulo.config(text=chat["titulo"])
            self.refrescar_lista()
            self._bienvenida(False)
        guardar_json(ARCHIVO_CHATS, self.chats)

        self._msg_usuario(texto)
        self.txt.see("end")
        self._iniciar_generacion(modo)

    def _recortar_historial(self, mensajes, max_chars):
        if not mensajes:
            return []
        total = sum(len(m["content"]) for m in mensajes)
        if total <= max_chars:
            return mensajes
        resultado = [mensajes[0]]
        acumulado = len(mensajes[0]["content"])
        recientes = []
        for m in reversed(mensajes[1:]):
            tam = len(m["content"])
            if acumulado + tam > max_chars and recientes:
                break
            recientes.append(m)
            acumulado += tam
        return resultado + list(reversed(recientes))

    def _necesita_busqueda_web(self, texto):
        t_low = texto.lower()
        return any(k in t_low for k in ("google", "youtube", "busca", "buscar", "investiga", "video", "enlace", "noticias", "internet", "web", "2026"))

    def _es_peticion_3d(self, texto):
        t_low = texto.lower()
        return any(k in t_low for k in (
            "blender", "3d", "cubo", "esfera", "malla", "escena", "color", "material", "luz", "cámara",
            "muñeco", "muneco", "personaje", "guerrero", "hechicera", "robot", "nave", "dragón", "dragon",
            "castillo", "templo", "árbol", "arbol", "escultura", "esculpe", "moldea", "modela", "modelo",
            "render", "imagen", "armadura", "espada", "alas", "capa", "corona", "estudio", "busto",
        ))

    def _es_peticion_vision_pantalla(self, texto):
        t_low = texto.lower()
        return self.vision_pantalla_vivo or any(k in t_low for k in (
            "mi pantalla", "tiempo real", "ves en", "mira la pantalla", "qué hay en pantalla",
            "que hay en pantalla", "juega", "jugar", "mueve el mouse", "controla el mouse", "haz clic", "pestaña", "ventana",
        ))

    def _iniciar_generacion(self, modo=None):
        clave = modo if modo in MODOS else self.modo
        if clave == "ultra5gb" and not ULTRA_PERMITIDO:
            clave = "inteligente"

        m = MODOS[clave]
        nv = NIVELES[self.cfg["nivel"]]
        self.modo_resp = clave
        self.buffer = ""
        self.mostrado = 0
        self.tokens_gen = 0
        self.t_inicio_gen = time.perf_counter()
        self.t_inicio_razon = 0.0
        self.duracion_razon = 0.0
        self.generando = True
        self.detener.clear()
        self._boton_envio()
        self._abrir_ia()

        sistema = self.cfg["sistema"] + ("\n\n" + m["extra"] if m["extra"] else "")
        temp = self.cfg["temperatura"] if m["temp"] is None else m["temp"]
        modelo = self._modelo_para(clave)

        historial_completo = [
            {"role": x["role"], "content": self._sin_pensar(x["content"]) if x["role"] == "assistant" else x["content"]}
            for x in self.chat_actual["mensajes"]
        ]

        ctx = max(4096, nv["ctx"]) if clave == "ultra5gb" else (nv["ctx"] if self.cfg["nivel"] == "turbo" else max(m["ctx"], nv["ctx"]))
        historial = self._recortar_historial(historial_completo, int(ctx * 2.2))

        ultimo_txt = historial[-1]["content"] if historial else ""
        usar_web = clave == "ultra5gb" and (
            self.forzar_web_ultra or (bool(self.cfg.get("web_auto_ultra", True)) and self._necesita_busqueda_web(ultimo_txt))
        )
        usar_vista = self.forzar_vista_blender
        usar_pantalla = self._es_peticion_vision_pantalla(ultimo_txt)
        if usar_pantalla and not self.vision_pantalla_vivo:
            if not self._pedir_permiso_juego_y_pantalla():
                usar_pantalla = False
                self.estado.set("🔒 Permiso denegado: respondiendo sin ver tu pantalla ni el juego.")
        self.forzar_web_ultra = False
        self.forzar_vista_blender = False

        self._prefijo = ""
        self.parar_voz()
        base = (modelo, sistema, float(temp), ctx, historial)
        if clave == "ultra5gb":
            objetivo, args = self._hilo_ultra, base + (usar_web, usar_vista, usar_pantalla)
        elif clave == "blender":
            objetivo, args = self._hilo_blender, base
        elif m.get("fases") and self.cfg["nivel"] != "turbo":
            objetivo, args = self._hilo_proyecto, base
        else:
            objetivo, args = self._hilo_chat, base + (bool(m.get("coder")),)
        threading.Thread(target=objetivo, args=args, daemon=True).start()

    def regenerar(self):
        if self.generando:
            return
        msgs = self.chat_actual["mensajes"]
        if msgs and msgs[-1]["role"] == "assistant":
            msgs.pop()
        if msgs and msgs[-1]["role"] == "user":
            guardar_json(ARCHIVO_CHATS, self.chats)
            self.mostrar_chat()
            self._iniciar_generacion()

    def _abrir_ia(self):
        if self.btn_regen is not None:
            try:
                self.btn_regen.destroy()
            except Exception:
                pass
            self.btn_regen = None
        self.txt.mark_set("cab_ia", "end-1c")
        self.txt.mark_gravity("cab_ia", "left")
        self._ins("✦ Asistente  ·  " + MODOS[self.modo_resp]["nombre"] + "\n", "rol_ia")
        self.txt.mark_set("ini_ia", "end-1c")
        self.txt.mark_gravity("ini_ia", "left")
        self._ins("⚡ Procesando a velocidad máxima…", "suave")
        self.pensando = True
        self.txt.see("end")

    def _quitar_pensando(self):
        if self.pensando:
            self.txt.config(state="normal")
            self.txt.delete("ini_ia", "end-1c")
            self.txt.config(state="disabled")
            self.pensando = False

    def _cerrar_respuesta(self):
        self.txt.config(state="normal")
        if self.buffer.strip():
            self.txt.delete("ini_ia", "end-1c")
            self.txt.config(state="disabled")
            self._render_md(self.buffer, self.duracion_razon)
            self._acciones(self.buffer, True)
            self.chat_actual["mensajes"].append(
                {"role": "assistant", "content": self.buffer, "modo": self.modo_resp, "tiempo_razon": round(self.duracion_razon, 2)}
            )
            guardar_json(ARCHIVO_CHATS, self.chats)

            dt = max(0.05, time.perf_counter() - self.t_inicio_gen)
            tps = self.tokens_gen / dt
            if self.tokens_gen > 0:
                self.estado.set(f"✔  {dt:.1f}s ({tps:.1f} tok/s)  ·  {MODOS[self.modo_resp]['nombre']}")

            if self.modo_resp == "ultra5gb" and not self.detener.is_set():
                bloques = re.findall(r"```(?:python|py|python3)[ \t]*\n(.*?)```", self.buffer, flags=re.S)
                if bloques:
                    cod_bl = max(bloques, key=len)
                    if (
                        self.cfg.get("blender_auto_ejecutar", True)
                        and blender_en_linea()
                        and any(k in cod_bl for k in ("import bpy", "bpy.", "ia_crear_", "ia_estudio_", "ia_esculpir_"))
                    ):
                        self.inyectar_en_blender_vivo(cod_bl, auto_reparar=True)
                    elif (
                        self.cfg.get("control_juegos_permitido", True)
                        and any(k in cod_bl for k in ("ia_game_control", "mover_mouse", "presionar_tecla", "clic_mouse", "jugar_en_tiempo_real"))
                    ):
                        self.ejecutar_codigo(cod_bl, confirmar=False, es_control=True)

            if self.cfg.get("voz") and not self.detener.is_set():
                self.hablar(self._sin_pensar(self.buffer))
        else:
            self.txt.delete("cab_ia", "end-1c")
            self.txt.config(state="disabled")
        self.pensando = False
        self.generando = False
        self._boton_envio()
        self.txt.see("end")

    # ------------------------------------------------------------------
    #  Comunicación Ultrarrápida con Ollama
    # ------------------------------------------------------------------
    def _con_instruccion(self, historial, instruccion):
        h = [dict(x) for x in historial]
        if h and h[-1]["role"] == "user":
            h[-1]["content"] += "\n\n" + instruccion
        else:
            h.append({"role": "user", "content": instruccion})
        return h

    def _llamar(self, modelo, mensajes, temp, ctx, alimentar):
        nv = NIVELES[self.cfg["nivel"]]
        ctx = CTX_UNICO.get(self.cfg["nivel"], ctx)      # mismo num_ctx siempre: evita recargar el modelo
        max_tokens = (4096 if self.modo_resp == "blender" else 3072) if self.modo_resp in ("ultra5gb", "blender") else (1200 if self.cfg["nivel"] == "turbo" else (4096 if self.cfg["nivel"] == "alto" else 6144))
        batch_size = (1024 if self.modo_resp == "blender" else 1536) if self.modo_resp in ("ultra5gb", "blender") else nv["batch"]
        top_k = 16 if self.modo_resp in ("ultra5gb", "blender") else nv["top_k"]
        if self.modo_resp == "rapido":
            max_tokens = min(max_tokens, 900)
            batch_size = max(batch_size, 1024)
        if self.modo_resp in ("programacion", "proyecto") and self.cfg["nivel"] != "turbo":
            # el código largo no se debe cortar: tope según el nivel, siempre dejando sitio al prompt
            max_tokens = max(max_tokens, nv.get("tokens", 6144))
            max_tokens = min(max_tokens, max(1024, ctx - 2500))

        payload = json.dumps(
            {
                "model": modelo,
                "messages": mensajes,
                "stream": True,
                "keep_alive": "60m",
                "options": {
                    "temperature": temp,
                    "num_ctx": ctx,
                    "num_predict": max_tokens,
                    "num_batch": batch_size,
                    "top_k": top_k,
                    "top_p": 0.85,
                    "repeat_penalty": 1.05,
                },
            }
        ).encode("utf-8")

        conn = http.client.HTTPConnection(OLLAMA_HOST, OLLAMA_PORT, timeout=900)
        self.conn_activa = conn
        partes = []
        en_thinking_nativo = False

        try:
            conn.request("POST", "/api/chat", body=payload, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            if resp.status == 404:
                raise FileNotFoundError(modelo)
            if resp.status >= 400:
                raise RuntimeError(f"HTTP {resp.status}: {resp.reason}")

            while not self.detener.is_set():
                linea = resp.readline()
                if not linea:
                    break
                if not linea.strip():
                    continue
                d = json.loads(linea.decode("utf-8"))
                if "error" in d:
                    raise RuntimeError(d["error"])

                msg = d.get("message", {})
                razon_nativa = msg.get("thinking", "")
                if razon_nativa:
                    if not en_thinking_nativo:
                        en_thinking_nativo = True
                        partes.append("<pensamiento>")
                        alimentar("<pensamiento>")
                    partes.append(razon_nativa)
                    alimentar(razon_nativa)

                trozo = msg.get("content", "")
                if trozo:
                    if en_thinking_nativo:
                        en_thinking_nativo = False
                        partes.append("</pensamiento>\n\n")
                        alimentar("</pensamiento>\n\n")
                    partes.append(trozo)
                    alimentar(trozo)

                if d.get("done"):
                    if en_thinking_nativo:
                        partes.append("</pensamiento>\n\n")
                        alimentar("</pensamiento>\n\n")
                    eval_count = d.get("eval_count", 0)
                    if eval_count:
                        self.tokens_gen += eval_count
                    break
        finally:
            self.conn_activa = None
            try:
                conn.close()
            except Exception:
                pass

        return "".join(partes)

    def _ejecutar_hilo(self, trabajo, modelo):
        try:
            trabajo()
            self.cola.put(("fin", None))
        except FileNotFoundError:
            self.cola.put(("error", f"Falta el modelo. Ejecuta:  ollama pull {modelo}"))
        except ConnectionRefusedError:
            self.cola.put(("error", "Ollama no responde. Ejecuta:  ollama serve"))
        except Exception as e:
            if not self.detener.is_set():
                self.cola.put(("error", f"Error: {e}"))
            else:
                self.cola.put(("fin", None))

    # ---- Hilo dedicado para Modo Ultra 5GB (Enfoque Exclusivo Ventana Juego + Visión + Blender + Web) ----
    def _hilo_ultra(self, modelo, sistema, temp, ctx, historial, usar_web, usar_vista, usar_pantalla):
        def trabajo():
            sis = {"role": "system", "content": sistema}
            h_trabajo = [dict(x) for x in historial]
            ultimo_txt = h_trabajo[-1]["content"] if h_trabajo else ""
            prefijos_acumulados = []
            modelo_usar = modelo
            nombre_juego = self.app_local_activa["nombre"] if self.app_local_activa else ""

            if self.app_local_activa:
                app_json = json.dumps(self.app_local_activa, ensure_ascii=False)
                prefijos_acumulados.append(f"<app>{app_json}</app>")
                h_trabajo[-1]["content"] += f"\n\n[VENTANA EXCLUSIVA DEL JUEGO]: {app_json}"

            if usar_pantalla:
                self.cola.put(("fase", f"👁️ Capturando exclusivamente la ventana {nombre_juego or 'activa'}…"))
                ok_cap, tit_cap, bbox_cap = capturar_pantalla_en_vivo(CAPTURA_PANTALLA_PNG, nombre_ventana=nombre_juego)
                if ok_cap and os.path.isfile(CAPTURA_PANTALLA_PNG):
                    h_trabajo[-1]["content"] += f"\n[VENTANA DETECTADA]: '{tit_cap}' (recortada exclusivamente a {bbox_cap})"
                    m_vis = self._modelo_para("ultra5gb", con_imagen=True)
                    if m_vis != modelo:
                        modelo_usar = m_vis
                        with open(CAPTURA_PANTALLA_PNG, "rb") as img_f:
                            b64 = base64.b64encode(img_f.read()).decode("ascii")
                        h_trabajo[-1]["images"] = [b64]
                        prefijos_acumulados.append(
                            f"<pantalla>Recorte exclusivo de '{tit_cap}' enviado a ({m_vis})</pantalla>"
                        )
                    else:
                        prefijos_acumulados.append(
                            f"<pantalla>Ventana '{tit_cap}' capturada exclusivamente. Instala `ollama pull qwen2.5vl:7b` para análisis visual directo.</pantalla>"
                        )

            if self.pagina_web_activa:
                pw = self.pagina_web_activa
                resumen_dom = json.dumps(
                    {
                        "url": pw["fuente"],
                        "titulo": pw["titulo"],
                        "botones": pw["botones"],
                        "inputs": pw["inputs"],
                        "enlaces": pw["enlaces"][:15],
                    },
                    ensure_ascii=False,
                )
                prefijos_acumulados.append(f"<dom>{resumen_dom}\n\nTEXTO:\n{pw['texto'][:1500]}</dom>")
                h_trabajo[-1]["content"] += f"\n\n[PAGINA WEB CARGADA]: {resumen_dom}\nCONTENIDO:\n{pw['texto'][:2200]}"

            if blender_en_linea() and (usar_vista or self._es_peticion_3d(ultimo_txt)):
                est = consultar_puente_blender({"accion": "estado"}, timeout=1.5)
                if est.get("ok"):
                    resumen_escena = json.dumps(est, ensure_ascii=False)
                    prefijos_acumulados.append(f"<escena>{resumen_escena}</escena>")
                    h_trabajo[-1]["content"] += f"\n\n[ESTADO BLENDER]: {resumen_escena}"

                if usar_vista:
                    os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
                    cap = consultar_puente_blender({"accion": "captura", "ruta": CAPTURA_BLENDER_PNG}, timeout=5.0)
                    if cap.get("ok") and os.path.isfile(CAPTURA_BLENDER_PNG):
                        m_vis = self._modelo_para("ultra5gb", con_imagen=True)
                        if m_vis != modelo:
                            modelo_usar = m_vis
                            with open(CAPTURA_BLENDER_PNG, "rb") as img_f:
                                b64 = base64.b64encode(img_f.read()).decode("ascii")
                            h_trabajo[-1]["images"] = [b64]

            if usar_web and ultimo_txt and len(ultimo_txt) < 600:
                consulta = ultimo_txt.split("\n")[0][:140]
                res_web, res_yt = buscar_google_y_youtube(
                    consulta, progreso_cb=lambda msg_f: self.cola.put(("fase", msg_f))
                )
                if self.detener.is_set():
                    return
                if res_web or res_yt:
                    bloque_contexto = []
                    bloque_plegado = []
                    if res_web:
                        bloque_contexto.append("GOOGLE:")
                        bloque_plegado.append("=== GOOGLE ===")
                        for i, (tit, url, snip) in enumerate(res_web, 1):
                            bloque_contexto.append(f"[{i}] {tit} ({url}) {snip}")
                            bloque_plegado.append(f"{i}. {tit} — {url}")
                    if res_yt:
                        bloque_contexto.append("\nYOUTUBE:")
                        bloque_plegado.append("\n=== YOUTUBE ===")
                        for i, (tit, url) in enumerate(res_yt, 1):
                            bloque_contexto.append(f"[YT-{i}] {tit} -> {url}")
                            bloque_plegado.append(f"▶ {tit} — {url}")

                    prefijos_acumulados.append("<web>" + "\n".join(bloque_plegado) + "</web>")
                    h_trabajo[-1]["content"] += "\n\n[GOOGLE Y YOUTUBE]:\n" + "\n".join(bloque_contexto)[:8000]

            if prefijos_acumulados:
                self.cola.put(("prefijo", "\n".join(prefijos_acumulados) + "\n\n"))

            final = self._llamar(modelo_usar, [sis] + h_trabajo, temp, ctx, lambda t: self.cola.put(("trozo", t)))
            if self.detener.is_set():
                return

            problema = self._problema_codigo(final)
            if problema and not self.detener.is_set():
                self.cola.put(("reiniciar", f"🔧 Ajustando sintaxis… ({problema[:50]})"))
                h_fix = h_trabajo + [
                    {"role": "assistant", "content": final},
                    {"role": "user", "content": PROMPT_ARREGLO.format(problema=problema)},
                ]
                self._llamar(modelo_usar, [sis] + h_fix, temp, ctx, lambda t: self.cola.put(("trozo", t)))

        self._ejecutar_hilo(trabajo, modelo)

    # ---- Comprobación AST ----
    def _problema_codigo(self, texto):
        bloques = re.findall(r"```(?:python|py|python3)[ \t]*\n(.*?)```", texto, flags=re.S)
        if not bloques:
            return None
        codigo = max(bloques, key=len)
        try:
            arbol = ast.parse(codigo, "programa.py")
        except SyntaxError as e:
            linea = (e.text or "").strip()
            return f"Error de sintaxis: {e.msg} (línea {e.lineno}): {linea}"
        definidos = set(dir(builtins)) | {
            "__file__", "__name__", "__doc__", "bpy", "bmesh", "mathutils", "math", "random", "Vector", "Euler", "noise", "C", "D",
            "ia_crear_material", "ia_suavizar_y_subdividir", "ia_esculpir_organico",
            "ia_crear_personaje_pro", "ia_estudio_profesional",
            "ia_crear_muneco", "ia_crear_robot", "ia_crear_nave",
            "ia_crear_criatura", "ia_crear_arquitectura", "ia_crear_arbol",
            "ia_crear_malla_alta_densidad", "ia_revolucion", "ia_tubo", "ia_agrupar", "ia_simetria", "ia_bisel",
            "ia_web_control", "controlar_pagina",
            "ia_game_control", "gc", "iniciar_sesion_control", "finalizar_sesion_control",
            "debe_detenerse", "fijar_ventana_objetivo", "enfocar_juego", "mover_mouse",
            "mover_mouse_ventana", "clic_mouse", "arrastrar_mouse", "presionar_tecla",
            "combo_teclas", "jugar_en_tiempo_real",
        }
        usados = set()
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.ImportFrom) and any(a.name == "*" for a in nodo.names):
                return None
            if isinstance(nodo, (ast.Import, ast.ImportFrom)):
                for a in nodo.names:
                    definidos.add((a.asname or a.name).split(".")[0])
            elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                definidos.add(nodo.name)
            elif isinstance(nodo, ast.arg):
                definidos.add(nodo.arg)
            elif isinstance(nodo, ast.ExceptHandler) and nodo.name:
                definidos.add(nodo.name)
            elif isinstance(nodo, (ast.Global, ast.Nonlocal)):
                definidos.update(nodo.names)
            elif isinstance(nodo, ast.Name):
                if isinstance(nodo.ctx, (ast.Store, ast.Del)):
                    definidos.add(nodo.id)
                else:
                    usados.add(nodo.id)
        faltan = sorted(usados - definidos)
        if faltan:
            return "Nombres no definidos: " + ", ".join(faltan[:6])
        return None

    def _verificar_y_arreglar(self, modelo, sis, historial, final, temp, ctx):
        for _ in range(NIVELES[self.cfg["nivel"]]["intentos"]):
            if self.detener.is_set():
                break
            problema = self._problema_codigo(final)
            if not problema:
                break
            self.cola.put(("reiniciar", f"🔧 Corrigiendo automáticamente… ({problema[:60]})"))
            h = [dict(x) for x in historial] + [
                {"role": "assistant", "content": final},
                {"role": "user", "content": PROMPT_ARREGLO.format(problema=problema)},
            ]
            final = self._llamar(modelo, [sis] + h, temp, ctx, lambda t: self.cola.put(("trozo", t)))
        return final

    def _hilo_blender(self, modelo, sistema, temp, ctx, historial):
        """Generación 3D con contexto de escena y ejecución automática en Blender."""
        def trabajo():
            sis = {"role": "system", "content": sistema}
            h = [dict(x) for x in historial]
            if not h or h[-1].get("role") != "user":
                h.append({"role": "user", "content": "Ayúdame con mi escena de Blender."})

            self.cola.put(("fase", "🧊 Analizando la escena de Blender…"))
            estado = consultar_puente_blender({"accion": "estado"}, timeout=2.0)
            contexto = []
            if estado.get("ok"):
                contexto.append(
                    "[ESTADO REAL DE BLENDER]\n" +
                    json.dumps(estado, ensure_ascii=False)[:12000]
                )
            else:
                contexto.append(
                    "[BLENDER NO CONECTADO]\n"
                    "Genera un script bpy completo que el usuario pueda ejecutar después; "
                    "no afirmes que ya modificaste la escena."
                )

            modelo_usar = modelo
            if estado.get("ok"):
                os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
                captura = consultar_puente_blender(
                    {"accion": "captura", "ruta": CAPTURA_BLENDER_PNG},
                    timeout=7.0
                )
                if captura.get("ok") and os.path.isfile(CAPTURA_BLENDER_PNG):
                    vision_modelo = self._modelo_para("ultra5gb", con_imagen=True)
                    if vision_modelo in self.modelos:
                        try:
                            with open(CAPTURA_BLENDER_PNG, "rb") as f:
                                imagen_b64 = base64.b64encode(f.read()).decode("ascii")
                            h_vision = [dict(x) for x in h]
                            h_vision[-1]["images"] = [imagen_b64]
                            h_vision[-1]["content"] += (
                                "\nDescribe únicamente lo que se ve en el viewport: "
                                "objetos, formas, encuadre, materiales aparentes, iluminación "
                                "y defectos visuales. No escribas código; sé concreto."
                            )
                            self.cola.put(("fase", "👁️ Revisando visualmente el viewport…"))
                            descripcion_visual = self._llamar(
                                vision_modelo, [sis] + h_vision, 0.1, 4096, lambda _trozo: None
                            )
                            if descripcion_visual.strip():
                                contexto.append(
                                    "[ANÁLISIS VISUAL DEL VIEWPORT]\n" +
                                    self._sin_pensar(descripcion_visual)[:5000]
                                )
                        except Exception as exc:
                            contexto.append(f"[ANÁLISIS VISUAL NO DISPONIBLE: {exc}]")
            h[-1]["content"] += (
                "\n\n" + "\n\n".join(contexto) +
                "\n\n[REQUISITOS DE ENTREGA BLENDER PRO] "
                "Devuelve el script bpy completo en un solo bloque Python. "
                "Respeta los objetos existentes y modifica solo lo necesario. "
                "Si hay un error de API o de versión, usa alternativas compatibles y no inventes funciones. "
                "Prefiere los helpers ia_* (ia_revolucion, ia_tubo, ia_esculpir_organico...) a primitivas apiladas. "
                "Incluye validaciones básicas y un print final."
            )
            # Niveles Alto y Ultra: primero se diseña el modelo (partes, medidas, materiales) y luego se programa
            if self.cfg["nivel"] in ("alto", "maximo") and not self.detener.is_set():
                self.cola.put(("fase", "📐 Diseñando el modelo: partes, medidas y materiales…"))
                h_plan = [dict(x) for x in h]
                h_plan[-1]["content"] += "\n\n" + PROMPT_FICHA_3D
                ficha = self._sin_pensar(
                    self._llamar(modelo_usar, [sis] + h_plan, 0.2, max(ctx, 8192), lambda _t: None)
                ).strip()
                if ficha and not self.detener.is_set():
                    self.cola.put(("prefijo", f"<plan>{ficha}</plan>\n\n"))
                    h[-1]["content"] += "\n\n[FICHA DE DISEÑO: SÍGUELA AL PIE DE LA LETRA]\n" + ficha
            self.cola.put(("fase", "⚙️ Generando el modelo 3D…"))
            final = self._llamar(
                modelo_usar, [sis] + h, temp, max(ctx, 8192),
                lambda trozo: self.cola.put(("trozo", trozo))
            )
            if self.detener.is_set() or not final.strip():
                return
            problema = self._problema_codigo(final)
            if problema:
                self.cola.put(("fase", f"🔧 Revisando el script 3D… {problema[:70]}"))
                h_fix = h + [
                    {"role": "assistant", "content": final},
                    {"role": "user", "content":
                     "Corrige el siguiente problema de Python sin cambiar el objetivo 3D. "
                     f"Problema: {problema}. Devuelve el script completo corregido en un bloque ```python."}
                ]
                final = self._llamar(
                    modelo_usar, [sis] + h_fix, temp, max(ctx, 8192),
                    lambda trozo: self.cola.put(("trozo", trozo))
                )
            if self.detener.is_set():
                return
            bloques = re.findall(r"```(?:python|py|python3)?[ \t]*\n(.*?)```", final, flags=re.S)
            if bloques and self.cfg.get("blender_auto_ejecutar", True):
                codigo = max(bloques, key=len).strip()
                if blender_en_linea():
                    self.cola.put(("fase", "🚀 Ejecutando el modelo dentro de Blender…"))
                    self.inyectar_en_blender_vivo(codigo, auto_reparar=True)
                else:
                    self.cola.put(("fase", "ℹ️ Blender no está conectado: el script quedó en el chat para ejecutarlo manualmente."))
        self._ejecutar_hilo(trabajo, modelo)

    def _hilo_chat(self, modelo, sistema, temp, ctx, historial, verificar=False):
        def trabajo():
            sis = {"role": "system", "content": sistema}
            final = self._llamar(modelo, [sis] + historial, temp, ctx, lambda t: self.cola.put(("trozo", t)))
            if verificar and not self.detener.is_set():
                self._verificar_y_arreglar(modelo, sis, historial, final, temp, ctx)

        self._ejecutar_hilo(trabajo, modelo)

    def _hilo_proyecto(self, modelo, sistema, temp, ctx, historial):
        def trabajo():
            sis = {"role": "system", "content": sistema}
            cuenta = [0]

            def progreso(t):
                antes = cuenta[0]
                cuenta[0] += len(t)
                if cuenta[0] // 80 != antes // 80:
                    self.cola.put(("fase", f"📝 Planificando… ({cuenta[0]} caracteres)"))

            plan = self._llamar(modelo, [sis] + self._con_instruccion(historial, PROMPT_PLAN), temp, ctx, progreso).strip()
            if self.detener.is_set() or not plan:
                return
            self.cola.put(("prefijo", f"<plan>{plan}</plan>\n\n"))
            self.cola.put(("fase", "⌨️  Escribiendo código…"))
            h2 = self._con_instruccion(historial, PROMPT_CODIGO.format(plan=plan))
            stream = lambda t: self.cola.put(("trozo", t))
            final = self._llamar(modelo, [sis] + h2, temp, ctx, stream)
            if self.detener.is_set():
                return
            # Solo nivel Ultra: la IA revisa su propio código contra el plan (añade una pasada completa)
            if self.cfg["nivel"] == "maximo":
                self.cola.put(("reiniciar", "🔎 Revisando el código contra el plan…"))
                h3 = [dict(x) for x in historial] + [
                    {"role": "assistant", "content": final},
                    {"role": "user", "content": PROMPT_REVISION.format(plan=plan)},
                ]
                rev = self._llamar(modelo, [sis] + h3, temp, ctx, stream)
                if self.detener.is_set():
                    return
                if "```" in rev:
                    final = rev
                else:                      # la revisión no trajo código: se conserva el original
                    self.cola.put(("reiniciar", "Conservando la versión original…"))
                    self.cola.put(("trozo", final))
            self._verificar_y_arreglar(modelo, sis, historial, final, temp, ctx)

        self._ejecutar_hilo(trabajo, modelo)

    # ------------------------------------------------------------------
    #  Diagnóstico: comprueba en TU PC cada función que promete la app
    # ------------------------------------------------------------------
    def abrir_diagnostico(self):
        t = self.t
        d = tk.Toplevel(self)
        d.title("Diagnóstico de funciones")
        d.configure(bg=t["bg"])
        d.geometry("780x640")
        d.transient(self)
        tk.Label(d, text="🩺  Diagnóstico: ¿puede tu PC cumplir cada función?", bg=t["bg"], fg=t["texto"],
                 font=(FUENTE, 13, "bold"), anchor="w").pack(fill="x", padx=20, pady=(16, 2))
        tk.Label(d, text="Comprueba Ollama, modelos, Blender, control de juegos, voz y librerías, "
                         "y te dice exactamente qué instalar si falta algo.",
                 bg=t["bg"], fg=t["suave"], font=(FUENTE, 9), anchor="w", wraplength=720,
                 justify="left").pack(fill="x", padx=20, pady=(0, 10))
        pie = tk.Frame(d, bg=t["bg"])
        pie.pack(side="bottom", fill="x", padx=20, pady=12)
        caja = tk.Text(d, wrap="word", bg=t["codigo_bg"], fg=t["texto"], bd=0, highlightthickness=0,
                       font=(FUENTE, 10), padx=16, pady=12, state="disabled", cursor="arrow")
        caja.pack(fill="both", expand=True, padx=20)
        caja.tag_configure("ok", foreground=t["ok"], font=(FUENTE, 10, "bold"), spacing1=8)
        caja.tag_configure("aviso", foreground="#e0a800", font=(FUENTE, 10, "bold"), spacing1=8)
        caja.tag_configure("mal", foreground=t["error"], font=(FUENTE, 10, "bold"), spacing1=8)
        caja.tag_configure("det", foreground=t["suave"], lmargin1=22, lmargin2=22)
        caja.tag_configure("res", font=(FUENTE, 11, "bold"), spacing1=14)
        caja.config(state="normal")
        caja.insert("end", "Comprobando…  (tarda unos segundos)", "det")
        caja.config(state="disabled")
        self._diag_txt = caja
        self._diag_informe = ""

        def copiar():
            self.clipboard_clear()
            self.clipboard_append(self._diag_informe)

        self._boton(pie, "📋 Copiar informe", copiar, fondo=t["burbuja"], anchor="center").pack(side="left")
        self._boton(pie, "Cerrar", d.destroy, fondo=t["acento"], fg=t["acento_txt"], hover=t["acento_h"],
                    anchor="center").pack(side="right")
        threading.Thread(target=self._hilo_diagnostico, daemon=True).start()

    def _hilo_diagnostico(self):
        items = []

        def add(estado, titulo, detalle=""):
            items.append((estado, titulo, detalle))

        def hay(modulo):
            try:
                import importlib.util as iu
                return iu.find_spec(modulo) is not None
            except Exception:
                return False

        # --- Ollama y modelos ---
        modelos, ollama_ok = [], False
        try:
            with urllib.request.urlopen(f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/tags", timeout=4) as r:
                modelos = [x["name"] for x in json.loads(r.read().decode("utf-8")).get("models", [])]
            ollama_ok = True
        except Exception:
            pass

        def tiene(nombre):
            return any(n == nombre or n == nombre + ":latest" for n in modelos)

        if ollama_ok:
            add("ok", "Ollama funciona", f"{len(modelos)} modelo(s) instalado(s).")
        else:
            add("mal", "Ollama no responde",
                "Abre la app de Ollama o ejecuta en una terminal:  ollama serve")
        principal = self.cfg.get("modelo", MODELO_DEFECTO)
        if ollama_ok:
            if tiene(principal):
                add("ok", f"Modelo principal: {principal}")
            else:
                add("mal", f"Falta el modelo principal: {principal}", f"Ejecuta:  ollama pull {principal}")
            coder = [n for n in modelos if "coder" in n.lower()]
            if coder:
                add("ok", f"Modelo de programación: {coder[0]}",
                    "Los modos Programación, Proyecto y Ultra lo usan automáticamente.")
            else:
                sug = "qwen2.5-coder:14b" if RAM_SISTEMA_GB >= 15 else "qwen2.5-coder:7b"
                add("aviso", "No tienes un modelo especializado en código",
                    f"Es lo que más mejora la programación. Ejecuta:  ollama pull {sug}")
            vision = [n for n in modelos if any(v in n.lower() for v in ("vl", "llava", "vision", "moondream", "minicpm-v"))]
            if vision:
                add("ok", f"Modelo de visión: {vision[0]}", "Sirve para ver la pantalla, el juego y Blender.")
            else:
                add("aviso", "No tienes modelo de visión",
                    "Sin él la IA no puede 'ver' el juego ni la escena de Blender. "
                    "Ejecuta:  ollama pull qwen2.5vl:7b")
        # --- velocidad: ¿el modelo corre en GPU o en CPU? ---
        if ollama_ok:
            try:
                with urllib.request.urlopen(f"http://{OLLAMA_HOST}:{OLLAMA_PORT}/api/ps", timeout=4) as r:
                    cargados = json.loads(r.read().decode("utf-8")).get("models", [])
                if not cargados:
                    add("aviso", "Ningún modelo está cargado ahora mismo",
                        "Haz una pregunta en el chat y abre el diagnóstico otra vez: así veo si usa la GPU o la CPU.")
                for mdl in cargados:
                    tam = mdl.get("size", 0) or 1
                    pct = int(100 * (mdl.get("size_vram", 0) or 0) / tam)
                    nombre = mdl.get("name", "modelo")
                    if pct >= 90:
                        add("ok", f"{nombre} corre en la GPU ({pct}%)", "Es lo más rápido posible con este modelo.")
                    elif pct == 0:
                        add("mal", f"{nombre} corre solo en la CPU",
                            "Esta es la causa principal de que escriba lento. Actualiza los drivers de tu tarjeta "
                            "gráfica o usa un modelo más pequeño (ollama pull qwen2.5:3b) en el modo Rápido.")
                    else:
                        add("aviso", f"{nombre} se reparte entre GPU ({pct}%) y CPU",
                            "No cabe entero en la memoria de la GPU; con un modelo más pequeño iría mucho más rápido.")
            except Exception:
                pass
            if not any(re.search(r"(?<![\d.])(0\.5|1\.5|1|2|3)b", n.lower()) for n in modelos):
                add("aviso", "No tienes un modelo ligero para respuestas rápidas",
                    "Con uno pequeño el modo Rápido y el Modo ayuda responden 2-3 veces más rápido. "
                    "Ejecuta:  ollama pull qwen2.5:3b")
            add("aviso", "Acelerador de Ollama (opcional)",
                "En una terminal de Windows ejecuta:  setx OLLAMA_FLASH_ATTENTION 1   y   "
                "setx OLLAMA_KV_CACHE_TYPE q8_0   y reinicia Ollama. Acelera el contexto largo y ahorra memoria.")
        # --- hardware ---
        if RAM_SISTEMA_GB:
            if ULTRA_PERMITIDO:
                add("ok", f"Memoria RAM: {RAM_SISTEMA_GB:.1f} GB", "Suficiente para el modo Ultra 5GB.")
            else:
                add("aviso", f"Memoria RAM: {RAM_SISTEMA_GB:.1f} GB",
                    "El modo Ultra 5GB se bloquea con 8 GB o menos. El nivel Ultra puede ir lento.")
        # --- librerías para ejecutar lo que genera la IA ---
        if hay("pygame"):
            add("ok", "pygame instalado", "Los juegos 2D que genera la IA (Pacman, etc.) pueden ejecutarse.")
        else:
            add("mal", "Falta pygame", "Los juegos 2D no abrirán. Ejecuta:  pip install pygame")
        if hay("PIL"):
            add("ok", "Pillow instalado", "Captura de pantalla rápida para la visión.")
        else:
            add("aviso", "Falta Pillow", "La captura usa un método más lento. Recomendado:  pip install pillow")
        if hay("playwright"):
            add("ok", "Playwright instalado", "Control de páginas web con navegador.")
        else:
            add("aviso", "Falta Playwright (opcional)",
                "Para controlar páginas web: pip install playwright  y luego  playwright install chromium")
        # --- control de juegos ---
        if os.name == "nt":
            ruta_gc = os.path.join(CARPETA_PROYECTOS, "ia_game_control.py")
            if os.path.isfile(ruta_gc):
                add("ok", "Control de juegos listo", "Módulo generado. El freno ALT está activo.")
            else:
                add("aviso", "Módulo de control de juegos aún no generado",
                    "Se crea al iniciar la app; reiníciala si no aparece.")
        else:
            add("mal", "Control de juegos solo funciona en Windows",
                "Usa ventanas y teclas de Windows; en este sistema no estará disponible.")
        # --- Blender ---
        exe = buscar_blender(self.cfg.get("blender_exe", ""))
        if exe:
            add("ok", "Blender encontrado", exe)
            ping = consultar_puente_blender({"accion": "ping"}, timeout=2.0)
            if ping.get("ok"):
                add("ok", "Puente con Blender conectado", "La IA puede crear y ver tu escena 3D.")
                self._probar_piezas_3d(add)
            else:
                add("aviso", "Blender instalado pero sin conexión con la IA",
                    "Abre Blender y activa el add-on «IA MCP Bridge» "
                    "(Edit > Preferences > Add-ons). La app ya lo copió a la carpeta de Blender.")
        else:
            add("mal", "No se encontró Blender",
                "Instálalo desde blender.org o indica su ruta en Ajustes (blender_exe).")
        # --- voz ---
        try:
            if os.name == "nt":
                p = subprocess.run(
                    ["powershell", "-NoProfile", "-Command",
                     "Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer)"
                     ".GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name + '|' + $_.VoiceInfo.Culture.Name }"],
                    capture_output=True, text=True, timeout=10,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                voces = [x.strip() for x in p.stdout.splitlines() if x.strip()]
                es = [v for v in voces if v.split("|")[-1].lower().startswith("es")]
                if es:
                    add("ok", f"Voz en español: {es[0].split('|')[0]}", "El botón 🔊 Escuchar funcionará.")
                elif voces:
                    add("aviso", "No hay voz en español instalada",
                        "Leerá con otra voz. Instálala en Configuración > Hora e idioma > Voz.")
                else:
                    add("aviso", "No se detectó ninguna voz", "Revisa Configuración > Accesibilidad > Narrador.")
            elif sys.platform == "darwin":
                add("ok" if shutil.which("say") else "mal", "Voz del sistema (say)")
            else:
                ok = bool(shutil.which("espeak-ng") or shutil.which("espeak"))
                add("ok" if ok else "mal", "Voz (espeak)", "" if ok else "Instala espeak-ng.")
        except Exception as e:
            add("aviso", "No pude comprobar la voz", str(e))
        # --- reconocimiento de voz (Modo ayuda con «JC» vía Vosk) ---
        ruta_modelo_vosk = os.path.join(CARPETA, "model")
        if not os.path.isdir(ruta_modelo_vosk):
            sub_m = [os.path.join(CARPETA, d) for d in os.listdir(CARPETA)
                     if d.startswith("vosk-model") and os.path.isdir(os.path.join(CARPETA, d))]
            if sub_m:
                ruta_modelo_vosk = sub_m[0]

        if hay("vosk") and hay("sounddevice"):
            if os.path.isdir(ruta_modelo_vosk):
                add("ok", "Reconocimiento de voz offline (Vosk) listo",
                    f"Modelo detectado en: {ruta_modelo_vosk}")
            else:
                add("mal", "Falta la carpeta del modelo Vosk en español",
                    f"Descarga vosk-model-small-es-0.42 y descomprímelo como '{os.path.join(CARPETA, 'model')}'.")
        else:
            add("mal", "Faltan librerías para el Modo ayuda (Vosk)",
                "Ejecuta en terminal:  python -m pip install vosk sounddevice")
        # --- guardado ---
        try:
            os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
            prueba = os.path.join(CARPETA_PROYECTOS, ".prueba_escritura")
            with open(prueba, "w") as f:
                f.write("ok")
            os.remove(prueba)
            add("ok", "Carpeta de proyectos con permiso de escritura", CARPETA_PROYECTOS)
        except Exception as e:
            add("mal", "No puedo escribir en la carpeta de proyectos", str(e))
        self.cola.put(("diagnostico", items))

    def _probar_piezas_3d(self, add):
        """Ejecuta cada pieza 3D en el Blender real del usuario (con objetos temporales que se borran)."""
        piezas = [
            ("ia_revolucion", "ia_revolucion('IA_Prueba_Rev', [(0.0, 0.0), (0.4, 0.0), (0.1, 0.5), (0.3, 1.0)], segmentos=16)"),
            ("ia_tubo", "ia_tubo('IA_Prueba_Tubo', [(0, 0, 0), (0.5, 0, 0.5), (1, 0, 0.2)], radio=0.05)"),
            ("ia_simetria + ia_bisel", "(ia_simetria(bpy.data.objects['IA_Prueba_Rev'], 'X'), ia_bisel(bpy.data.objects['IA_Prueba_Rev'], 0.01, 2))"),
            ("ia_agrupar", "ia_agrupar('IA_Prueba_Col', [bpy.data.objects.get('IA_Prueba_Rev'), bpy.data.objects.get('IA_Prueba_Tubo')])"),
            ("ia_esculpir_organico", "ia_esculpir_organico('IA_Prueba_Escul', detalle=2)"),
            ("ia_crear_personaje_pro", "ia_crear_personaje_pro('IA_Prueba_Pers')"),
            ("ia_crear_robot", "ia_crear_robot('IA_Prueba_Robot')"),
            ("ia_crear_nave", "ia_crear_nave('IA_Prueba_Nave')"),
        ]
        lineas = [
            "import bpy",
            "def _t(n, f):",
            "    try:",
            "        f()",
            "        print('OK ' + n)",
            "    except Exception as e:",
            "        print('FALLO ' + n + ': ' + str(e)[:110].replace(chr(10), ' '))",
        ]
        for nombre, expr in piezas:
            lineas.append(f"_t({nombre!r}, lambda: {expr})")
        lineas += [
            "for o in list(bpy.data.objects):",
            "    if o.name.startswith('IA_Prueba'): bpy.data.objects.remove(o, do_unlink=True)",
            "for coleccion in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.collections):",
            "    for x in list(coleccion):",
            "        if x.name.startswith('IA_Prueba'): coleccion.remove(x)",
        ]
        res = consultar_puente_blender({"accion": "ejecutar", "codigo": "\n".join(lineas)}, timeout=26.0)
        if not res.get("ok"):
            add("aviso", "No pude probar las piezas 3D en Blender", str(res.get("error", ""))[-200:])
            return
        salida = [x.strip() for x in str(res.get("stdout", "")).splitlines() if x.strip()]
        buenas = [x[3:] for x in salida if x.startswith("OK ")]
        malas = [x[6:] for x in salida if x.startswith("FALLO ")]
        if any("is not defined" in x and ("ia_revolucion" in x or "ia_tubo" in x or "ia_simetria" in x) for x in malas):
            add("aviso", "El add-on de Blender es la versión anterior",
                "En Blender: Edit > Preferences > Add-ons, desactiva y vuelve a activar «IA MCP Bridge» "
                "(o reinicia Blender) para cargar las piezas nuevas y repite el diagnóstico.")
            return
        if not malas:
            add("ok", "Piezas 3D probadas en tu Blender", ", ".join(buenas) + "  (objetos de prueba ya borrados)")
        else:
            if buenas:
                add("ok", "Piezas 3D que funcionan", ", ".join(buenas))
            for x in malas:
                add("mal", "Pieza 3D con error en tu versión de Blender", x)

    def _mostrar_diagnostico(self, items):
        caja = getattr(self, "_diag_txt", None)
        try:
            if caja is None or not caja.winfo_exists():
                return
        except Exception:
            return
        iconos = {"ok": "✔", "aviso": "⚠", "mal": "✖"}
        ok = sum(1 for e, _, _ in items if e == "ok")
        informe = []
        caja.config(state="normal")
        caja.delete("1.0", "end")
        caja.insert("end", f"{ok} de {len(items)} comprobaciones correctas\n", "res")
        informe.append(f"{ok} de {len(items)} comprobaciones correctas")
        for estado, titulo, detalle in items:
            caja.insert("end", f"\n{iconos[estado]}  {titulo}\n", estado)
            informe.append(f"{iconos[estado]} {titulo}")
            if detalle:
                caja.insert("end", detalle + "\n", "det")
                informe.append("    " + detalle)
        caja.config(state="disabled")
        self._diag_informe = "\n".join(informe)

    # ------------------------------------------------------------------
    #  Síntesis de Voz
    # ------------------------------------------------------------------
    def _texto_voz(self):
        return "🔊   Voz automática: " + ("sí" if self.cfg.get("voz") else "no")

    def alternar_voz_auto(self):
        self.cfg["voz"] = not self.cfg.get("voz")
        guardar_json(ARCHIVO_CONFIG, self.cfg)
        self.btn_voz.config(text=self._texto_voz())
        if not self.cfg["voz"]:
            self.parar_voz()

    def _texto_para_voz(self, texto):
        texto = re.sub(r"```.*?```", " (código ejecutado) ", texto, flags=re.S)
        texto = re.sub(r"</?(pensamiento|think|plan|web|escena|dom|app|pantalla)>", " ", texto)
        texto = re.sub(r"[`*#_>]+", "", texto)
        texto = re.sub(r"^\s*[-•]\s+", "", texto, flags=re.M)
        texto = re.sub(r"[\U00010000-\U0010ffff☀-➿⬀-⯿←-⇿]", "", texto)
        return re.sub(r"\s+", " ", texto).strip()[:4000]

    def voz_activa(self):
        return self.voz_proc is not None and self.voz_proc.poll() is None

    def parar_voz(self):
        p, self.voz_proc = self.voz_proc, None
        if p is not None and p.poll() is None:
            try:
                p.terminate()
            except Exception:
                pass

    def hablar(self, texto):
        self.parar_voz()
        texto = self._texto_para_voz(texto)
        if not texto:
            return
        plano = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if os.name == "nt":
                ruta = os.path.join(tempfile.gettempdir(), "ia_menu_voz.txt")
                with open(ruta, "w", encoding="utf-8-sig") as f:
                    f.write(texto)
                script = (
                    "Add-Type -AssemblyName System.Speech; "
                    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    "$s.Rate = 1; "
                    "$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'es*' } | Select-Object -First 1; "
                    "if ($v) { $s.SelectVoice($v.VoiceInfo.Name) }; "
                    "$s.Speak((Get-Content -Raw -Encoding UTF8 -LiteralPath $env:IA_TXT))"
                )
                self.voz_proc = subprocess.Popen(
                    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script],
                    env={**os.environ, "IA_TXT": ruta},
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    **plano,
                )
            elif sys.platform == "darwin" and shutil.which("say"):
                self.voz_proc = subprocess.Popen(["say", "-v", "Paulina", texto], **plano)
            else:
                motor = shutil.which("espeak-ng") or shutil.which("espeak")
                if motor:
                    self.voz_proc = subprocess.Popen([motor, "-v", "es", texto], **plano)
        except Exception:
            pass

    # ------------------------------------------------------------------
    #  Guardado y Ejecución Local (Con Banner Flotante ALT)
    # ------------------------------------------------------------------
    def guardar_codigo(self, leng, codigo):
        ext = EXT.get(leng.lower(), ".txt")
        os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
        prefijo_nombre = "modelo_blender" if ("import bpy" in codigo or "ia_crear_" in codigo or "ia_esculpir_" in codigo) else "programa"
        ruta = filedialog.asksaveasfilename(initialdir=CARPETA_PROYECTOS, initialfile=f"{prefijo_nombre}_{datetime.now():%H%M%S}{ext}", defaultextension=ext)
        if ruta:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(codigo + "\n")
            self.estado.set(f"💾  Guardado en {ruta}")

    def ejecutar_codigo(self, codigo, confirmar=True, es_control=False):
        if es_control and not self.cfg.get("control_juegos_permitido", True):
            self.estado.set("🔒 El control de juegos y mouse está desactivado en la barra superior.")
            return
        if es_control and not self._pedir_permiso_juego_y_pantalla():
            self.estado.set("🔒 Permiso denegado: no se ejecutó el control sobre el juego.")
            return
        if confirmar and not self._confirmado_ejecucion:
            if not messagebox.askyesno("Ejecutar Python", "Este código se ejecutará localmente. ¿Continuar?"):
                return
            self._confirmado_ejecucion = True
        os.makedirs(CARPETA_PROYECTOS, exist_ok=True)
        escribir_modulos_control()
        if es_control:
            if os.path.isfile(SENAL_STOP_CONTROL):
                try:
                    os.remove(SENAL_STOP_CONTROL)
                except Exception:
                    pass
            self.mostrar_mini_banner_control()
            self.estado.set("🎮 IA enfocada exclusivamente en el juego… (Presiona [ALT] para detener)")
        else:
            self.estado.set("▶  Ejecutando…")

        self._n_ejec += 1
        ruta = os.path.join(CARPETA_PROYECTOS, f"ejecucion_{datetime.now():%H%M%S}_{self._n_ejec}.py")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(codigo + "\n")
        threading.Thread(target=self._hilo_ejecutar, args=(ruta, es_control), daemon=True).start()

    def _hilo_ejecutar(self, ruta, es_control=False):
        try:
            env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": CARPETA_PROYECTOS}
            p = subprocess.Popen(
                [PYTHON_EXE, ruta],
                cwd=CARPETA_PROYECTOS,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            self.procesos.append(p)
            salida, err = p.communicate()
            self.cola.put(("ejecucion", (p.returncode, salida, err, es_control)))
        except Exception as e:
            self.cola.put(("ejecucion", (-1, "", str(e), es_control)))

    def _resultado_ejecucion(self, rc, salida, err, es_control=False):
        self.procesos = [p for p in self.procesos if p.poll() is None]
        if es_control:
            self.ocultar_mini_banner_control()
        if rc == 0:
            self.estado.set("✔  Sesión de juego/mouse finalizada." if es_control else "✔  Programa finalizado correctamente.")
            if (salida or "").strip() and not self.generando:
                self._ins("\n📤 Salida:\n", "suave")
                self._ins(salida[-1200:] + "\n", "codigo")
                self.txt.see("end")
        elif (err or "").strip() and not self.generando:
            self.estado.set("⚠  Error de ejecución.")
            self._ins("\n⚠  Error:\n", "error")
            self._ins(err[-1200:] + "\n", "codigo")
            self.txt.see("end")

    def _hilo_modelos(self):
        try:
            conn = http.client.HTTPConnection(OLLAMA_HOST, OLLAMA_PORT, timeout=3)
            conn.request("GET", "/api/tags")
            datos = json.loads(conn.getresponse().read().decode("utf-8"))
            conn.close()
            self.cola.put(("modelos", [m["name"] for m in datos.get("models", [])]))
        except Exception:
            self.cola.put(("sin_ollama", None))

    # ------------------------------------------------------------------
    #  Bucle Principal de Renderizado por Lotes (120 FPS)
    # ------------------------------------------------------------------
    def procesar_cola(self):
        trozos_acumulados = []
        evento_final = None
        evento_error = None

        try:
            while True:
                tipo, dato = self.cola.get_nowait()
                if tipo == "trozo":
                    trozos_acumulados.append(dato)
                elif tipo == "prefijo":
                    self._prefijo = dato
                    self.buffer += dato
                elif tipo == "reiniciar":
                    trozos_acumulados.clear()
                    self.buffer = self._prefijo
                    self.mostrado = 0
                    self.txt.config(state="normal")
                    self.txt.delete("ini_ia", "end-1c")
                    self.txt.config(state="disabled")
                    self._ins(dato, "suave")
                    self.pensando = True
                elif tipo == "estado_juego":
                    if self.lbl_estado_juego and self.lbl_estado_juego.winfo_exists():
                        self.lbl_estado_juego.config(text=dato)
                elif tipo == "fase":
                    if self.pensando and self.generando:
                        self.txt.config(state="normal")
                        self.txt.delete("ini_ia", "end-1c")
                        self.txt.config(state="disabled")
                        self._ins(dato, "suave")
                elif tipo == "pagina_web_lista":
                    info, prompt_auto = dato
                    self.pagina_web_activa = info
                    self.lbl_web_activa.config(
                        text=f"🌐 Web vinculada: {info['titulo'][:45]} ({len(info['botones'])} botones, {len(info['inputs'])} campos)"
                    )
                    self.barra_web_activa.pack(fill="x", pady=(0, 6), before=self.caja_input)
                    self.estado.set(f"🌐 Página lista para control de la IA: {info['titulo']}")
                    if prompt_auto and not self.generando:
                        self.enviar(prompt_auto, modo="ultra5gb" if ULTRA_PERMITIDO else "programacion")
                elif tipo == "estado_blender":
                    if dato != self.blender_conectado:
                        self.blender_conectado = dato
                        self._actualizar_botones_blender()
                        if not self.generando and self.modo == "ultra5gb":
                            self._estado_modelo()
                elif tipo == "fin_conexion_blender":
                    self.lanzando_blender = False
                    if self.btn_blender_vivo:
                        self.btn_blender_vivo.config(state="normal")
                    self.blender_conectado = bool(dato)
                    self._actualizar_botones_blender()
                    self.estado.set("🟢 ¡Conectado! Blender Sculpt & Studio v5.0 listo." if dato else "⚠ Pulsa «🧊 Conectar Blender».")
                elif tipo == "imagen_generada":
                    if dato.get("ok") and os.path.isfile(dato.get("ruta", "")):
                        self._mostrar_imagen_en_chat(dato["ruta"])
                    else:
                        self.estado.set(f"⚠ Error renderizando imagen: {dato.get('error', '')}")
                elif tipo == "resultado_blender_vivo":
                    res, codigo_enviado, auto_reparar = dato
                    if res.get("ok"):
                        self._reparos_blender = 0
                        est = res.get("estado", {})
                        total = est.get("total_objetos", "?")
                        verts = est.get("total_vertices", 0)
                        self.estado.set(f"🟢 Modelo 3D creado en Blender ({total} objetos · {verts:,} vértices).")
                    else:
                        err_b = str(res.get("error", ""))[-900:]
                        usados = getattr(self, "_reparos_blender", 0)
                        if auto_reparar and not self.generando and usados < 2:
                            self._reparos_blender = usados + 1
                            self.estado.set(f"🔧 Corrigiendo el modelo según el error de Blender (intento {usados + 1}/2)…")
                            self.enviar(
                                "Tu script falló en Blender con este error:\n```\n" + err_b + "\n```\n"
                                "Corrige la causa exacta y entrega el script COMPLETO corregido en un solo bloque ```python. "
                                "Usa los helpers ia_* cuando puedas y no inventes funciones de bpy.",
                                modo="blender")
                        else:
                            self._reparos_blender = 0
                            self.estado.set("⚠ Blender no pudo ejecutar el script tras los reintentos.")
                            self._ins("\n⚠ Error reportado por Blender:\n", "error")
                            self._ins(err_b + "\n", "codigo")
                elif tipo == "ayuda":
                    self._ayuda_evento(dato)
                elif tipo == "diagnostico":
                    self._mostrar_diagnostico(dato)
                elif tipo == "ejecucion":
                    self._resultado_ejecucion(*dato)
                elif tipo == "fin":
                    evento_final = True
                elif tipo == "error":
                    evento_error = dato
                elif tipo == "modelos":
                    self.ollama_ok = True
                    self.modelos = dato
                    self.combo.config(values=dato or [self.cfg["modelo"]])
                    if not self.generando:
                        self._estado_modelo()
                elif tipo == "sin_ollama":
                    self.ollama_ok = False
                    if not self.generando:
                        self._estado_modelo()
        except queue.Empty:
            pass

        if trozos_acumulados:
            self.buffer += "".join(trozos_acumulados)
            visible, razonando, chars_razon = self._visible(self.buffer)

            if razonando:
                if self.t_inicio_razon == 0.0:
                    self.t_inicio_razon = time.perf_counter()
                dt_r = time.perf_counter() - self.t_inicio_razon
                if self.pensando:
                    self.txt.config(state="normal")
                    self.txt.delete("ini_ia", "end-1c")
                    self.txt.insert("end", f"⚡ Analizando… ({dt_r:.1f}s · {chars_razon} chars)", "suave")
                    self.txt.config(state="disabled")
            else:
                if self.t_inicio_razon > 0.0 and self.duracion_razon == 0.0:
                    self.duracion_razon = time.perf_counter() - self.t_inicio_razon

                nuevo = visible[self.mostrado :]
                if nuevo:
                    self._quitar_pensando()
                    abajo = self.txt.yview()[1] > 0.96
                    self._ins(nuevo, "ia")
                    self.mostrado = len(visible)
                    if abajo:
                        self.txt.see("end")

        if evento_error is not None:
            self._quitar_pensando()
            self._cerrar_respuesta()
            self._ins("⚠  " + evento_error + "\n", "error")
            self.txt.see("end")
        elif evento_final:
            self._cerrar_respuesta()

        self.after(8, self.procesar_cola)

    def cerrar(self, forzar=False):
        if not forzar and self.cfg.get("modo_ayuda") and self.insignia_viva() and self.ayuda_proc is not None:
            self.iconify()           # el modo ayuda sigue escuchando en segundo plano
            self.insignia.mostrar_texto("Sigo en segundo plano: di «JC».\nPara salir del todo: clic derecho en el logo → Salir.", 7000)
            return
        self.ayuda_detener()
        self.parar()
        self.parar_voz()
        self.detener_control_externo(por_alt=False)
        if self.srv_api:
            try:
                self.srv_api.shutdown()
            except Exception:
                pass
        guardar_json(ARCHIVO_CHATS, self.chats)
        self.destroy()


if __name__ == "__main__":
    try:
        import ctypes

        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()