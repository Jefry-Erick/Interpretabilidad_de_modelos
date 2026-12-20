"""
generar_dossier.py
Genera docs/resumen_exposicion.pdf: un dossier (A4 horizontal) con los graficos
y resultados de la exposicion "Interpretabilidad de modelos" (ENA 2024 - Puno).

Es el material de respaldo de la exposicion. Edita FIGURAS y vuelve a ejecutar:
  python docs/generar_dossier.py
"""
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "figures"
DOCS = RAIZ / "docs"

ACCENT = "#1F3864"
GRIS = "#595959"

TITULO = "Interpretabilidad de modelos"
SUBTITULO = "Aplicada al rendimiento de cultivos andinos en Puno"
AUTOR = "Jefry Erick Quispe Ramos  ·  Codigo 230799"
CURSO = "Ciencia de Datos  ·  2026-II  ·  FINESI - UNAP"
REPO = "github.com/Jefry-Erick/Interpretabilidad_de_modelos"
CANAL = "https://www.youtube.com/channel/UCoMp3e9rYZputG0Xm5Mt22w"

PW, PH = 11.69, 8.27  # A4 horizontal

# (archivo, seccion, descripcion)
FIGURAS = [
    ("fig_rendimiento_distribucion_por_cultivo.png", "Datos reales",
     "Rendimiento por cultivo: no rinde igual la papa que la canihua."),
    ("fig_eventos_climaticos.png", "Datos reales",
     "Eventos climaticos reportados: heladas, sequias y plagas."),
    ("fig_rendimiento_riego_heladas.png", "Datos reales",
     "Rendimiento segun riego y heladas: el efecto cambia al combinarse."),
    ("fig_comparacion_modelos.png", "El modelo",
     "Comparacion de modelos. Gana el bosque aleatorio (R2 cercano a 0.72)."),
    ("fig_importancia_impureza_ruido.png", "Metodos globales",
     "Importancia por impureza: sesgada (una columna de ruido aparece arriba)."),
    ("fig_importancia_permutacion.png", "Metodos globales",
     "Importancia por permutacion, con barras de error."),
    ("fig_rashomon.png", "Metodos globales",
     "Efecto Rashomon: modelos que predicen casi igual explican distinto."),
    ("fig_ice_heladas_por_cultivo.png", "Metodos globales",
     "PDP e ICE: efecto de las heladas, distinto segun el cultivo."),
    ("fig_pdp_ale_superficie.png", "Metodos globales",
     "PDP y ALE de la superficie: ALE corrige la correlacion."),
    ("fig_interacciones_H.png", "Metodos globales",
     "Interacciones con el estadistico H (riego x heladas ~ 0.99)."),
    ("fig_shap_importancia.png", "Metodos locales",
     "SHAP: importancia global, reparte el credito de cada variable."),
    ("fig_shap_local.png", "Metodos locales",
     "SHAP local: cuanto suma y resta cada dato para una parcela."),
    ("fig_lime_local.png", "Metodos locales",
     "LIME: modelo simple alrededor de una parcela concreta."),
    ("fig_contrafactual.png", "Metodos locales",
     "Contrafactual: que pasa si cambia una condicion de la parcela."),
]

CONCLUSIONES = [
    "Predecir bien no es entender: un modelo puede acertar y seguir siendo opaco.",
    "Ningun metodo basta solo; hay que combinarlos (globales y locales).",
    "En Puno, el manejo y el clima pesan tanto como el tipo de cultivo.",
]


def encabezado(fig, seccion, titulo):
    fig.patches.append(plt.Rectangle((0, 0.955), 1, 0.045, transform=fig.transFigure,
                                     facecolor=ACCENT, edgecolor="none"))
    fig.text(0.04, 0.895, seccion.upper(), fontsize=11, fontweight="bold", color=ACCENT)
    fig.text(0.04, 0.835, titulo, fontsize=15, color="black")
    fig.patches.append(plt.Rectangle((0.04, 0.805), 0.92, 0.004, transform=fig.transFigure,
                                     facecolor="#D9D9D9", edgecolor="none"))


def colocar_imagen(fig, ruta, x0, width, y0, height):
    """Coloca la imagen respetando su proporcion dentro de un recuadro (fracciones)."""
    iw, ih = Image.open(ruta).size
    r = iw / ih
    w = width
    h = w * (PW / PH) / r
    if h > height:
        h = height
        w = h * r * (PH / PW)
    l = x0 + (width - w) / 2
    t = y0 + (height - h) / 2
    fig.add_axes([l, t, w, h]).imshow(Image.open(ruta))
    plt.axis("off")


def pagina_portada(pdf):
    fig = plt.figure(figsize=(PW, PH)); fig.patch.set_facecolor("white")
    fig.patches.append(plt.Rectangle((0, 0.955), 1, 0.045, transform=fig.transFigure,
                                     facecolor=ACCENT, edgecolor="none"))
    fig.patches.append(plt.Rectangle((0, 0.0), 1, 0.025, transform=fig.transFigure,
                                     facecolor=ACCENT, edgecolor="none"))
    fig.text(0.07, 0.72, TITULO, fontsize=40, fontweight="bold", color=ACCENT)
    fig.text(0.07, 0.645, SUBTITULO, fontsize=16, color=GRIS)
    fig.patches.append(plt.Rectangle((0.075, 0.60), 0.22, 0.006, transform=fig.transFigure,
                                     facecolor=ACCENT, edgecolor="none"))
    fig.text(0.07, 0.50, AUTOR, fontsize=14, color="black")
    fig.text(0.07, 0.455, CURSO, fontsize=13, color=GRIS)
    fig.text(0.07, 0.34, "REPOSITORIO", fontsize=10, fontweight="bold", color=ACCENT)
    fig.text(0.07, 0.30, REPO, fontsize=13, color="black")
    fig.text(0.07, 0.22, "LINK DEL VIDEO   (pendiente de subir a mi canal)", fontsize=10,
             fontweight="bold", color=ACCENT)
    fig.text(0.07, 0.18, CANAL, fontsize=11, color="black")
    fig.text(0.07, 0.06, "Dossier de resultados - material de respaldo de la exposicion.",
             fontsize=9, color="#8C8C8C")
    pdf.savefig(fig); plt.close(fig)


def pagina_figura(pdf, idx, archivo, seccion, desc):
    fig = plt.figure(figsize=(PW, PH)); fig.patch.set_facecolor("white")
    titulo = f"Figura {idx} - {desc}"
    titulo = textwrap.fill(titulo, 95)
    encabezado(fig, seccion, titulo)
    colocar_imagen(fig, FIG / archivo, x0=0.05, width=0.90, y0=0.11, height=0.66)
    fig.text(0.05, 0.055, desc, fontsize=11, color=GRIS, style="italic")
    fig.text(0.05, 0.02, "Interpretabilidad de modelos  ·  Jefry Quispe",
             fontsize=8, color="#8C8C8C")
    pdf.savefig(fig); plt.close(fig)


def pagina_conclusiones(pdf):
    fig = plt.figure(figsize=(PW, PH)); fig.patch.set_facecolor("white")
    encabezado(fig, "Cierre", "Conclusiones y enlaces")
    y = 0.68
    for c in CONCLUSIONES:
        fig.text(0.06, y, "\u25aa", fontsize=12, color=ACCENT)
        fig.text(0.09, y, textwrap.fill(c, 78), fontsize=14, color="black")
        y -= 0.09
    fig.patches.append(plt.Rectangle((0.04, 0.36), 0.92, 0.004, transform=fig.transFigure,
                                     facecolor="#D9D9D9", edgecolor="none"))
    fig.text(0.05, 0.29, "Repositorio (codigo y datos)", fontsize=13, fontweight="bold",
             color=ACCENT)
    fig.text(0.05, 0.24, REPO, fontsize=14, color="black")
    fig.text(0.05, 0.17, "Link del video (pendiente de subir al canal)", fontsize=12,
             fontweight="bold", color=ACCENT)
    fig.text(0.05, 0.12, CANAL, fontsize=12, color="black")
    fig.text(0.05, 0.05, "Fuente: INEI - Encuesta Nacional Agropecuaria (ENA) 2024.",
             fontsize=10, color=GRIS)
    pdf.savefig(fig); plt.close(fig)


def main():
    salida = DOCS / "resumen_exposicion.pdf"
    with PdfPages(salida) as pdf:
        pagina_portada(pdf)
        for i, (archivo, seccion, desc) in enumerate(FIGURAS, start=1):
            pagina_figura(pdf, i, archivo, seccion, desc)
        pagina_conclusiones(pdf)
    print(f"[OK] Dossier: {salida} ({2 + len(FIGURAS)} paginas)")


if __name__ == "__main__":
    main()
