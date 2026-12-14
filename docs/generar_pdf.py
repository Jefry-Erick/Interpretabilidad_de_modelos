"""
generar_pdf.py
Genera el PDF de 1 página (resumen para el aula virtual) a partir de la
información del trabajo. Edita los campos de abajo y vuelve a ejecutar:

    python docs/generar_pdf.py
"""
import sys
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt

ACCENT = "#1F3864"

# --- campos editables -----------------------------------------------------
NOMBRE = "Jefry Erick Quispe Ramos"
CODIGO = "230799"
ESCUELA = "Ingeniería Estadística e Informática (FINESI) - UNAP"
CURSO = "Ciencia de Datos (2026-II)"
TEMA = "Interpretabilidad de modelos"
TITULO = ("Interpretabilidad de modelos aplicada al rendimiento "
          "de cultivos andinos en Puno (datos ENA 2024)")
PREGUNTA = ("¿Qué factores climáticos, de manejo y de la parcela explican el "
            "rendimiento de los principales cultivos alimentarios en Puno, y cómo actúan?")
RESUMEN = (
    "Se entrenó un bosque aleatorio (modelo de caja negra) para predecir el rendimiento "
    "(kg/ha) de los principales cultivos de Puno, usando microdatos reales de la Encuesta "
    "Nacional Agropecuaria (ENA) 2024 del INEI. Luego se aplicaron métodos de "
    "interpretabilidad post hoc: importancia por impureza y por permutación, efecto "
    "Rashomon, PDP/ICE, efectos locales acumulados (ALE), interacciones (estadístico H), "
    "valores de Shapley (SHAP), LIME y análisis contrafactual. Los resultados muestran que "
    "el cultivo, la superficie y los eventos climáticos (heladas, plagas) son los factores "
    "que más influyen, y que el daño por heladas es heterogéneo: muy fuerte en la papa "
    "nativa y casi nulo en la quinua."
)
VIDEO = "https://youtu.be/PENDIENTE"
REPO = "https://github.com/Jefry-Erick/Interpretabilidad_de_modelos"
HERRAMIENTAS = ("Python (pandas, scikit-learn, matplotlib, SHAP, LIME), Positron. "
                "Reproducible: pip install -r requirements.txt y ejecutar src/01_... a src/07_...")
DATOS = "INEI - Encuesta Nacional Agropecuaria (ENA) 2024, Puno (CCDD = 21)."
PALABRAS = "Interpretabilidad · SHAP · LIME · efecto Rashomon · PDP/ALE · ENA 2024 · Puno"
# --------------------------------------------------------------------------


def bloque(fig, y, etiqueta, texto, ancho=95, salto=0.026):
    """Dibuja una sección (etiqueta en acento + texto envuelto). Devuelve la nueva 'y'."""
    fig.text(0.09, y, etiqueta.upper(), fontsize=10, fontweight="bold", color=ACCENT)
    y -= 0.022
    for linea in textwrap.wrap(texto, ancho):
        fig.text(0.09, y, linea, fontsize=9.5, color="black")
        y -= salto
    return y - 0.012


def main():
    salida = Path(__file__).resolve().parent / "resumen_1pagina.pdf"
    fig = plt.figure(figsize=(8.27, 11.69))  # A4 vertical
    fig.patch.set_facecolor("white")

    # barra de acento superior
    fig.patches.append(plt.Rectangle((0, 0.975), 1, 0.025, transform=fig.transFigure,
                                     facecolor=ACCENT, edgecolor="none"))

    fig.text(0.09, 0.935, "RESUMEN DE LA EXPOSICIÓN", fontsize=17,
             fontweight="bold", color=ACCENT)
    fig.text(0.09, 0.912, TEMA, fontsize=12, color="black")

    y = 0.865
    for et in (f"Estudiante: {NOMBRE}   |   Código: {CODIGO}",
               ESCUELA, CURSO):
        fig.text(0.09, y, et, fontsize=9.5, color="black")
        y -= 0.022

    y -= 0.010
    y = bloque(fig, y, "Título del trabajo", TITULO)
    y = bloque(fig, y, "Pregunta de investigación", PREGUNTA)
    y = bloque(fig, y, "Resumen", RESUMEN)
    y = bloque(fig, y, "Datos", DATOS)
    y = bloque(fig, y, "Herramientas", HERRAMIENTAS)
    y = bloque(fig, y, "Enlaces", f"Video (YouTube): {VIDEO}   |   Repositorio (GitHub): {REPO}")
    y = bloque(fig, y, "Palabras clave", PALABRAS)

    fig.text(0.09, 0.045, "Uso académico. Microdatos del INEI - ENA 2024.",
             fontsize=8, color="0.4")

    fig.savefig(salida, facecolor="white")
    plt.close(fig)
    print(f"[OK] PDF generado: {salida}")


if __name__ == "__main__":
    main()
