"""
generar_diapositivas.py
Genera los materiales de la exposicion desde una sola fuente:
  - EXPO/Diapositivas.pptx     : diapositivas (mucho grafico, poco texto)
  - EXPO/Texto_para_decir.pdf  : guion a leer, por diapositiva
Ademas deja copia en docs/ para el repositorio.

Paleta corta (se repite en todo el material): azul, teal, ambar, rojo, violeta.
Edita la lista SLIDES y vuelve a ejecutar:  python docs/generar_diapositivas.py
"""
import shutil
import textwrap
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "figures"
DOCS = RAIZ / "docs"
EXPO = RAIZ.parent / "EXPO"
EXPO.mkdir(exist_ok=True, parents=True)

# --- paleta corta y repetida --------------------------------------------
AZUL = RGBColor(0x1F, 0x38, 0x64)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
AMBAR = RGBColor(0xE9, 0xA1, 0x3B)
ROJO = RGBColor(0xC8, 0x55, 0x3D)
VIOLETA = RGBColor(0x6C, 0x5B, 0x7B)
NEGRO = RGBColor(0x1A, 0x1A, 0x1A)
GRIS = RGBColor(0x59, 0x59, 0x59)
GRIS_LINEA = RGBColor(0xD9, 0xD9, 0xD9)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
SERIE = [AZUL, TEAL, AMBAR, ROJO, VIOLETA]

# color estable por bloque de la exposicion
BLOQUE_COLOR = {
    "Presentación": AZUL,
    "Conceptos": TEAL,
    "Métodos globales": AMBAR,
    "Métodos locales": ROJO,
    "Caso Puno": VIOLETA,
    "Cierre": AZUL,
}

REPO = "github.com/Jefry-Erick/Interpretabilidad_de_modelos"
AUTOR = "Jefry Quispe"

# ======================================================================
#  CONTENIDO  ·  tipo: portada | seccion | bullets | figura | doble |
#              figura_texto | pdr | taxonomia | cierre
#  bloque: etiqueta de seccion  ·  seg: segundos estimados
# ======================================================================
SLIDES = [
    dict(tipo="portada", bloque="Presentación", seg=20,
         titulo="Interpretabilidad de modelos",
         sub="Aplicada al rendimiento de cultivos andinos en Puno",
         pie="Jefry Erick Quispe Ramos  ·  Ciencia de Datos  ·  UNAP",
         nota="Hola, soy Jefry Quispe, del curso de Ciencia de Datos. Hoy me toca el tema de "
              "interpretabilidad de modelos, y no lo voy a ver en el aire: lo aplico a datos "
              "reales de cultivos en Puno."),

    dict(tipo="seccion", bloque="Presentación", seg=50,
         titulo="¿Por qué me importa?",
         big="¿Qué hace que una parcela de Puno rinda más o menos?",
         chico="heladas · riego · superficie · cultivo",
         nota="Un modelo puede predecir bien y aun así no entenderse. Mi pregunta es simple: qué "
              "hace que una parcela de Puno rinda más o menos. Pueden ser las heladas, el riego, "
              "la superficie o el cultivo."),

    dict(tipo="bullets", bloque="Presentación", seg=30,
         titulo="¿Qué vas a ver?",
         items=["Conceptos", "Métodos globales", "Métodos locales",
                "Datos reales: ENA 2024", "Resultados en Puno"],
         nota="Voy en este orden: primero los conceptos, después los métodos globales y locales, "
              "luego los datos y al final los resultados. Todo el código está en mi GitHub."),

    dict(tipo="seccion", bloque="Conceptos", seg=45,
         titulo="¿Qué es interpretabilidad?",
         big="Explicar lo que el modelo hace, de forma que una persona lo entienda.",
         chico="qué variables usa y cómo",
         nota="Interpretar un modelo es poder explicar lo que hace, de forma que una persona lo "
              "entienda. No es magia: es decir qué variables usa y cómo las usa."),

    dict(tipo="pdr", bloque="Conceptos", seg=60,
         titulo="El marco PDR (Murdoch et al., 2019)",
         tri=["Predictiva", "Descriptiva", "Relevante"],
         desc=["Sirve para predecir.", "Dice algo real, no solo números.",
               "Apunta a lo que nos interesa."],
         nota="Murdoch y su equipo propusieron tres criterios. Predictiva: sirve para predecir. "
              "Descriptiva: dice algo real del fenómeno, no solo números. Relevante: apunta a lo "
              "que nos interesa. Mi trabajo es predictivo pero también descriptivo: quiero "
              "entender el rendimiento."),

    dict(tipo="taxonomia", bloque="Conceptos", seg=65,
         titulo="Cómo se clasifican las explicaciones",
         cards=[("Según el momento", "Intrínseca   ·   Post hoc"),
                ("Según el alcance", "Global   ·   Local"),
                ("Según el modelo", "Específica   ·   Agnóstica")],
         pie="Mi caso:  post hoc  ·  agnóstica  ·  global y local",
         nota="Las explicaciones se clasifican según el momento —intrínseca o post hoc—, según el "
              "alcance —global o local— y según el modelo —específica o agnóstica. En mi caso uso "
              "explicaciones post hoc, agnósticas, globales y locales, porque mi modelo es una "
              "caja negra."),

    dict(tipo="bullets", bloque="Conceptos", seg=30,
         titulo="El plan",
         items=["Bosque aleatorio  =  caja negra",
                "Lo explico post hoc",
                "Global (todo Puno)  y  local (una parcela)"],
         nota="Yo mezclo los dos mundos. Uso un bosque aleatorio, que es caja negra, y lo explico "
              "con métodos post hoc, globales y locales. Vamos."),

    dict(tipo="figura", bloque="Métodos globales", seg=60,
         titulo="Importancia por impureza",
         img="fig_importancia_impureza_ruido.png",
         cap="Una variable de puro ruido se cuela arriba de heladas y plagas.",
         nota="Lo más clásico: cuánto usó el modelo cada variable para separar. El problema es que "
              "es sesgada. Metí una columna de puro ruido y miren: el ruido queda arriba de "
              "heladas y plagas. Por eso no me fío solo de esto."),

    dict(tipo="figura", bloque="Métodos globales", seg=60,
         titulo="Importancia por permutación",
         img="fig_importancia_permutacion.png",
         cap="Desordeno una variable y mido cuánto empeora el modelo.",
         nota="Mejor idea: desordeno una variable y veo cuánto empeora el modelo, con barras de "
              "error. Aquí sí queda claro: el cultivo manda, luego la superficie, y ahí aparecen "
              "heladas y plagas."),

    dict(tipo="figura", bloque="Métodos globales", seg=50,
         titulo="Efecto Rashomon",
         img="fig_rashomon.png",
         cap="Dos modelos que predicen casi igual pueden explicar distinto.",
         nota="Ojo con esto: dos modelos que predicen casi igual pueden explicar distinto. Se "
              "llama efecto Rashomon. Por eso una explicación no es la verdad, es la foto de un "
              "modelo."),

    dict(tipo="figura", bloque="Métodos globales", seg=65,
         titulo="PDP e ICE: el efecto de las heladas",
         img="fig_ice_heladas_por_cultivo.png",
         cap="Bajan el rendimiento en promedio… pero el daño no es parejo.",
         nota="PDP es el efecto promedio de una variable; ICE es el detalle caso por caso. Miren "
              "las heladas: en promedio bajan el rendimiento, pero en la papa nativa el golpe es "
              "enorme y en la quinua casi nada."),

    dict(tipo="figura", bloque="Métodos globales", seg=55,
         titulo="ALE: el efecto de la superficie",
         img="fig_pdp_ale_superficie.png",
         cap="El efecto es real, pero no es lineal.",
         nota="La PDP falla cuando las variables están correlacionadas. ALE lo corrige yendo por "
              "tramos locales. Aquí ven que la superficie tiene un efecto real, pero no es lineal."),

    dict(tipo="figura", bloque="Métodos globales", seg=55,
         titulo="Interacciones entre variables (estadístico H)",
         img="fig_interacciones_H.png",
         cap="Riego × heladas ≈ 0.99: el clima y el manejo se pelean.",
         nota="El estadístico H mide si dos variables se afectan entre sí. Cerca de 1 es "
              "interacción fuerte. Miren: riego y heladas van juntos, y heladas con sequía. El "
              "clima y el manejo se pelean entre ellos."),

    dict(tipo="figura", bloque="Métodos locales", seg=50,
         titulo="SHAP: importancia global",
         img="fig_shap_importancia.png",
         cap="Reparte el crédito de cada variable (teoría de juegos).",
         nota="SHAP viene de la teoría de juegos: reparte el crédito de cada variable. Arriba, la "
              "importancia global: el cultivo otra vez de lejos."),

    dict(tipo="figura", bloque="Métodos locales", seg=50,
         titulo="SHAP: el caso de una parcela",
         img="fig_shap_local.png",
         cap="Cuánto suma y resta cada dato para esa predicción.",
         nota="Y aquí, una sola parcela. Vean cuánto suma y resta cada dato para llegar a su "
              "predicción. Esto es una explicación local."),

    dict(tipo="figura", bloque="Métodos locales", seg=45,
         titulo="LIME",
         img="fig_lime_local.png",
         cap="Un modelo simple alrededor de esa parcela.",
         nota="LIME hace algo parecido pero distinto: ajusta un modelo simple alrededor de esa "
              "parcela. Es más rápido y fácil de explicar, aunque menos estable que SHAP."),

    dict(tipo="figura", bloque="Métodos locales", seg=65,
         titulo="Contrafactual: ¿y si…?",
         img="fig_contrafactual.png",
         cap="¿Qué cambia si modifico una condición de la parcela?",
         nota="Esto es lo más aterrizado: ¿y si cambiara algo? A esta parcela, si le quito las "
              "heladas, le sube el rendimiento bastante. Con riego también sube. La semilla "
              "certificada, en cambio, casi no mueve la aguja aquí."),

    dict(tipo="figura_texto", bloque="Caso Puno", seg=50,
         titulo="Datos y método",
         img="fig_rendimiento_distribucion_por_cultivo.png",
         items=["ENA 2024 del INEI  (datos reales)",
                "Puno  ·  6 747 parcelas",
                "Python  ·  reproducible con un comando"],
         nota="Los datos son reales: la Encuesta Nacional Agropecuaria 2024 del INEI. Filtro solo "
              "Puno y me quedo con 6 747 parcelas de los cultivos principales. Todo está en "
              "Python y se reproduce con un comando."),

    dict(tipo="figura", bloque="Caso Puno", seg=50,
         titulo="El modelo",
         img="fig_comparacion_modelos.png",
         cap="Gana el bosque aleatorio: R² ≈ 0.72 en prueba.",
         nota="Probé cuatro modelos. Ganó el bosque aleatorio, con un R² cercano a 0.72. Es decir, "
              "explica como el 70% de la variación del rendimiento. Para datos de encuesta, está bien."),

    dict(tipo="doble", bloque="Caso Puno", seg=60,
         titulo="Lo que encontramos",
         imgs=["fig_rendimiento_distribucion_por_cultivo.png", "fig_eventos_climaticos.png"],
         cap="Primero el cultivo; el clima reaparece (heladas, plagas).",
         nota="Primero, el cultivo es lo que más pesa: no es lo mismo papa que cañihua. Y en "
              "segundo lugar el clima: heladas y plagas aparecen una y otra vez en los datos."),

    dict(tipo="figura", bloque="Caso Puno", seg=60,
         titulo="La historia",
         img="fig_rendimiento_riego_heladas.png",
         cap="El efecto cambia cuando se combinan riego y heladas.",
         nota="Lo interesante: el daño no es parejo. Una helada golpea fuerte a la papa, pero la "
              "quinua aguanta. Y si combinas riego con heladas, el efecto cambia."),

    dict(tipo="bullets", bloque="Cierre", seg=50,
         titulo="Conclusiones",
         items=["Predecir bien no es entender.",
                "Ningún método basta solo: hay que combinarlos.",
                "En Puno, manejo y clima pesan tanto como el cultivo."],
         nota="Tres ideas para llevar. Uno: predecir bien no es entender. Dos: hay que usar varios "
              "métodos, porque ninguno es perfecto. Tres: con datos reales de Puno, el manejo y el "
              "clima pesan tanto como el cultivo."),

    dict(tipo="cierre", bloque="Cierre", seg=30,
         titulo="Gracias",
         items=[f"Repositorio:  {REPO}", "Video:  (enlace pendiente)"],
         nota="Todo el código y los datos están en mi GitHub. Se reproduce con un comando. Gracias "
              "por ver, y cualquier pregunta me la dejan en los comentarios."),
]

W, H = 13.333, 7.5


# ======================================================================
#  Utilidades de dibujo (PPTX)
# ======================================================================
def caja_texto(slide, l, t, w, h, lineas, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, espacio=6):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, (texto, size, color, bold) in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(espacio)
        r = p.add_run(); r.text = texto
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
        r.font.name = "Calibri"
    return tb


def barra(slide, l, t, w, h, color):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = color; sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def tarjeta(slide, l, t, w, h, relleno, borde):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t),
                                Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = relleno
    sh.line.color.rgb = borde; sh.line.width = Pt(1)
    sh.shadow.inherit = False
    sh.adjustments[0] = 0.08
    return sh


def banda(slide, l, t, w, h, color, texto):
    """Franja de color con un texto corto centrado (pie de figura)."""
    sh = tarjeta(slide, l, t, w, h, color, color)
    tf = sh.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = texto
    r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = BLANCO; r.font.name = "Calibri"


def etiqueta(slide, texto, color):
    """Pill con el nombre del bloque, arriba a la derecha."""
    w = 0.40 + 0.105 * len(texto)
    sh = tarjeta(slide, 12.65 - w, 0.42, w, 0.36, color, color)
    tf = sh.text_frame; tf.word_wrap = False
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = texto
    r.font.size = Pt(11); r.font.bold = True; r.font.color.rgb = BLANCO; r.font.name = "Calibri"


def cabecera(slide, s, i):
    col = BLOQUE_COLOR[s["bloque"]]
    barra(slide, 0.65, 0.50, 0.16, 0.54, col)
    caja_texto(slide, 0.95, 0.36, 9.3, 0.8, [(s["titulo"], 25, AZUL, True)])
    barra(slide, 0.67, 1.12, 12.0, 0.02, GRIS_LINEA)
    etiqueta(slide, s["bloque"], col)
    caja_texto(slide, 0.65, 7.02, 7.0, 0.4,
               [(f"Interpretabilidad de modelos  ·  {AUTOR}", 9, GRIS, False)])
    caja_texto(slide, 11.4, 6.98, 1.3, 0.4, [(str(i), 11, AZUL, True)], align=PP_ALIGN.RIGHT)


def imagen_ajustada(slide, path, l, t, w, h):
    iw, ih = Image.open(path).size
    r = iw / ih
    if w / h > r:
        H_, W_ = h, h * r
    else:
        W_, H_ = w, w / r
    slide.shapes.add_picture(str(path), Inches(l + (w - W_) / 2), Inches(t + (h - H_) / 2),
                             width=Inches(W_), height=Inches(H_))


# ======================================================================
#  Tipos de diapositiva
# ======================================================================
def build_portada(slide, s, i):
    barra(slide, 0, 0, W, 0.30, AZUL)
    barra(slide, 0, H - 0.20, W, 0.20, AZUL)
    for k, c in enumerate(SERIE):
        barra(slide, 5.60 + k * 0.52, 1.95, 0.52, 0.13, c)
    barra(slide, 1.10, 2.65, 0.09, 1.6, AZUL)
    caja_texto(slide, 1.45, 2.55, 11.0, 1.0, [(s["titulo"], 46, AZUL, True)])
    caja_texto(slide, 1.45, 3.75, 11.0, 0.6, [(s["sub"], 19, GRIS, False)])
    caja_texto(slide, 1.45, 6.35, 11.0, 0.5, [(s["pie"], 14, AZUL, True)])


def build_seccion(slide, s, i):
    col = BLOQUE_COLOR[s["bloque"]]
    cabecera(slide, s, i)
    barra(slide, 0.90, 2.35, 0.12, 2.1, col)
    caja_texto(slide, 1.30, 2.30, 11.0, 2.2,
               [(s["big"], 34, AZUL, True)], anchor=MSO_ANCHOR.MIDDLE)
    caja_texto(slide, 1.32, 4.70, 11.0, 0.6, [(s["chico"], 18, col, True)])


def build_bullets(slide, s, i):
    cabecera(slide, s, i)
    y = 2.05
    for j, it in enumerate(s["items"]):
        barra(slide, 1.15, y + 0.16, 0.20, 0.20, SERIE[j % len(SERIE)])
        caja_texto(slide, 1.62, y, 11.0, 0.8, [(it, 24, NEGRO, False)])
        y += 0.95


def build_cierre(slide, s, i):
    cabecera(slide, s, i)
    y = 2.40
    for j, it in enumerate(s["items"]):
        barra(slide, 1.15, y + 0.14, 0.20, 0.20, SERIE[j % len(SERIE)])
        caja_texto(slide, 1.62, y, 11.0, 0.8, [(it, 20, NEGRO, False)])
        y += 0.90


def build_figura(slide, s, i):
    cabecera(slide, s, i)
    imagen_ajustada(slide, FIG / s["img"], 0.55, 1.30, 12.23, 4.85)
    banda(slide, 0.55, 6.30, 12.23, 0.62, BLOQUE_COLOR[s["bloque"]], s["cap"])


def build_doble(slide, s, i):
    cabecera(slide, s, i)
    imagen_ajustada(slide, FIG / s["imgs"][0], 0.55, 1.32, 6.00, 4.60)
    imagen_ajustada(slide, FIG / s["imgs"][1], 6.78, 1.32, 6.00, 4.60)
    banda(slide, 0.55, 6.10, 12.23, 0.62, BLOQUE_COLOR[s["bloque"]], s["cap"])


def build_figura_texto(slide, s, i):
    cabecera(slide, s, i)
    imagen_ajustada(slide, FIG / s["img"], 0.55, 1.35, 7.15, 4.90)
    col = BLOQUE_COLOR[s["bloque"]]
    y = 2.10
    for it in s["items"]:
        barra(slide, 7.95, y + 0.16, 0.20, 0.20, col)
        caja_texto(slide, 8.40, y, 4.45, 1.1, [(it, 18, NEGRO, False)])
        y += 1.15


def build_pdr(slide, s, i):
    cabecera(slide, s, i)
    cols = [AZUL, TEAL, AMBAR]
    for j in range(3):
        l = 0.9 + j * 4.05
        tarjeta(slide, l, 2.25, 3.55, 3.0, cols[j], cols[j])
        caja_texto(slide, l, 2.80, 3.55, 0.7, [(s["tri"][j], 25, BLANCO, True)],
                   align=PP_ALIGN.CENTER)
        caja_texto(slide, l + 0.28, 3.70, 3.0, 1.4, [(s["desc"][j], 14, BLANCO, False)],
                   align=PP_ALIGN.CENTER)


def build_taxonomia(slide, s, i):
    cabecera(slide, s, i)
    cols = [AZUL, ROJO, VIOLETA]
    for j, (tit, val) in enumerate(s["cards"]):
        l = 0.9 + j * 4.05
        tarjeta(slide, l, 2.25, 3.55, 2.6, cols[j], cols[j])
        caja_texto(slide, l + 0.2, 2.60, 3.15, 0.6, [(tit, 15, BLANCO, True)],
                   align=PP_ALIGN.CENTER)
        caja_texto(slide, l + 0.2, 3.40, 3.15, 1.2, [(val, 17, BLANCO, True)],
                   align=PP_ALIGN.CENTER)
    caja_texto(slide, 0.9, 5.35, 12.0, 0.6, [(s["pie"], 18, AZUL, True)], align=PP_ALIGN.CENTER)


CONSTRUCTORES = {"portada": build_portada, "seccion": build_seccion, "bullets": build_bullets,
                 "cierre": build_cierre, "figura": build_figura, "doble": build_doble,
                 "figura_texto": build_figura_texto, "pdr": build_pdr,
                 "taxonomia": build_taxonomia}


# ======================================================================
#  PPTX
# ======================================================================
def generar_pptx():
    prs = Presentation()
    prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    try:
        prs.core_properties.author = "Jefry Erick Quispe Ramos"
        prs.core_properties.title = "Interpretabilidad de modelos"
    except Exception:
        pass
    blanco = prs.slide_layouts[6]
    for i, s in enumerate(SLIDES, start=1):
        slide = prs.slides.add_slide(blanco)
        CONSTRUCTORES[s["tipo"]](slide, s, i)
        slide.notes_slide.notes_text_frame.text = s["nota"]
    for destino in (DOCS / "diapositivas.pptx", EXPO / "Diapositivas.pptx"):
        prs.save(str(destino))
        print(f"[OK] PPTX: {destino} ({len(SLIDES)} diapositivas)")


# ======================================================================
#  PDF con el texto a decir
# ======================================================================
def en_pantalla(s):
    t = s["tipo"]
    if t == "portada":
        return [s["titulo"], s["sub"]]
    if t == "seccion":
        return [s["big"], s["chico"]]
    if t in ("bullets", "cierre"):
        return s["items"]
    if t == "figura":
        return ["[figura a pantalla completa]", s["cap"]]
    if t == "doble":
        return ["[dos figuras]", s["cap"]]
    if t == "figura_texto":
        return ["[figura a la izquierda]"] + s["items"]
    if t == "pdr":
        return [f"{a}: {b}" for a, b in zip(s["tri"], s["desc"])]
    if t == "taxonomia":
        return [f"{a}: {b}" for a, b in s["cards"]]
    return []


def mmss(seg):
    return f"{seg // 60:02d}:{seg % 60:02d}"


def generar_pdf_texto():
    salida = EXPO / "Texto_para_decir.pdf"
    total = sum(s["seg"] for s in SLIDES)
    acumulado = 0
    with PdfPages(salida) as pdf:
        for i, s in enumerate(SLIDES, start=1):
            inicio = acumulado; acumulado += s["seg"]
            col = BLOQUE_COLOR[s["bloque"]]
            hexcol = "#%02X%02X%02X" % (col[0], col[1], col[2])
            fig = plt.figure(figsize=(8.27, 11.69)); fig.patch.set_facecolor("white")
            fig.patches.append(plt.Rectangle((0, 0.975), 1, 0.025, transform=fig.transFigure,
                                             facecolor=hexcol, edgecolor="none"))
            fig.text(0.91, 0.947, s["bloque"].upper(), fontsize=9, fontweight="bold",
                     color="white", ha="right",
                     bbox=dict(boxstyle="round,pad=0.35", fc=hexcol, ec="none"))
            fig.text(0.09, 0.947, f"DIAPOSITIVA {i} de {len(SLIDES)}",
                     fontsize=10, fontweight="bold", color="#1F3864")
            fig.text(0.09, 0.925, f"min {mmss(inicio)}  –  {mmss(acumulado)}   (~{s['seg']} s)",
                     fontsize=9, color="#595959")
            fig.text(0.09, 0.898, s["titulo"], fontsize=16, color="black")
            fig.patches.append(plt.Rectangle((0.09, 0.885), 0.82, 0.004, transform=fig.transFigure,
                                             facecolor="#D9D9D9", edgecolor="none"))

            y = 0.862
            fig.text(0.09, y, "EN PANTALLA", fontsize=9, fontweight="bold", color="#595959")
            y -= 0.021
            for ln in en_pantalla(s):
                for sub in textwrap.wrap(ln, 92) or [""]:
                    fig.text(0.11, y, "· " + sub, fontsize=10, color="#595959")
                    y -= 0.020
            y -= 0.012
            fig.text(0.09, y, "LO QUE DIGO", fontsize=10, fontweight="bold", color=hexcol)
            y -= 0.03
            for ln in textwrap.wrap(s["nota"], 58):
                fig.text(0.09, y, ln, fontsize=16.5, color="black")
                y -= 0.0345

            fig.text(0.09, 0.04, f"Interpretabilidad de modelos  ·  Jefry Quispe  ·  "
                                 f"total ≈ {mmss(total)}", fontsize=8, color="#8C8C8C")
            pdf.savefig(fig); plt.close(fig)
    shutil.copyfile(salida, DOCS / "diapositivas_texto.pdf")
    print(f"[OK] PDF de texto: {salida} ({len(SLIDES)} paginas, total ≈ {mmss(total)})")


if __name__ == "__main__":
    generar_pptx()
    generar_pdf_texto()
