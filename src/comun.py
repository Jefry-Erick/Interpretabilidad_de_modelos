"""
comun.py
Utilidades compartidas: rutas del proyecto y estilo sobrio de las figuras.
Paleta: blanco y negro con un único color de acento (#1F3864).
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

# --- rutas ---------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
DIR_DATOS = RAIZ / "data"
DIR_RAW = DIR_DATOS / "raw"
DIR_PROCESADOS = DIR_DATOS / "processed"
DIR_FIGURAS = RAIZ / "figures"
DIR_FIGURAS.mkdir(exist_ok=True, parents=True)

# --- constantes del estudio ---------------------------------------------
PUNO_CCDD = "21"
SEMILLA = 1
ACCENT = "#1F3864"


def estilo():
    """Configura un estilo de figuras limpio, en blanco y negro con un acento."""
    mpl.rcParams.update({
        "figure.dpi": 120,
        "savefig.dpi": 200,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "black",
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#DDDDDD",
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "legend.frameon": False,
        "font.family": "DejaVu Sans",
        "text.color": "black",
        "axes.labelcolor": "black",
        "xtick.color": "black",
        "ytick.color": "black",
    })


def guardar(fig, nombre):
    """Guarda una figura en figures/ con fondo blanco y la cierra."""
    ruta = DIR_FIGURAS / nombre
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  figura guardada: {ruta.relative_to(RAIZ)}")
