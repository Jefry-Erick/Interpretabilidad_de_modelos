"""
03_analisis_exploratorio.py
Análisis exploratorio del rendimiento de cultivos andinos en Puno (ENA 2024).

Genera:
  figures/fig_rendimiento_distribucion.png
  figures/fig_rendimiento_por_cultivo.png
  figures/fig_eventos_climaticos.png

Uso: python src/03_analisis_exploratorio.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import ACCENT, PALETA, ROJO, TEAL, DIR_PROCESADOS, estilo, guardar  # noqa: E402


def cargar() -> pd.DataFrame:
    return pd.read_csv(DIR_PROCESADOS / "cultivos_puno_2024.csv")


def main():
    estilo()
    df = cargar()
    print(f"[i] Registros: {len(df)} | cultivos: {df['cultivo'].nunique()}")
    print(df["rendimiento_kg_ha"].describe().round(1).to_string())

    # --- Figura 1: distribución general del rendimiento ---
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    ax[0].hist(df["rendimiento_kg_ha"], bins=40, color=ACCENT, edgecolor="white")
    ax[0].set_title("Distribución del rendimiento")
    ax[0].set_xlabel("kg/ha"); ax[0].set_ylabel("N° de parcelas")
    med = df["rendimiento_kg_ha"].mean()
    ax[0].axvline(med, color="black", ls="--", lw=1)
    ax[0].text(med, ax[0].get_ylim()[1]*0.92, f" media {med:,.0f}", fontsize=8)

    orden = df.groupby("cultivo")["rendimiento_kg_ha"].median().sort_values().index
    sns.boxplot(data=df, y="cultivo", x="rendimiento_kg_ha", order=orden,
                hue="cultivo", palette=PALETA, legend=False,
                fliersize=1.5, linewidth=0.7, ax=ax[1])
    ax[1].set_title("Rendimiento por cultivo (mediana)")
    ax[1].set_xlabel("kg/ha"); ax[1].set_ylabel("")
    fig.tight_layout()
    guardar(fig, "fig_rendimiento_distribucion_por_cultivo.png")

    # --- Figura 2: frecuencia de eventos climáticos ---
    eventos = ["sequia", "bajas_temperaturas", "heladas", "granizo",
               "friaje", "lluvias_destiempo", "plagas"]
    etiquetas = ["Sequía", "Bajas temp.", "Heladas", "Granizo",
                 "Friaje", "Lluvias a destiempo", "Plagas"]
    freq = (df[eventos].mean() * 100).values
    orden_idx = np.argsort(freq)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    colores = [PALETA[i % len(PALETA)] for i in range(len(orden_idx))]
    ax.barh([etiquetas[i] for i in orden_idx], freq[orden_idx], color=colores)
    for i, v in enumerate(freq[orden_idx]):
        ax.text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=8)
    ax.set_title("Eventos reportados que afectaron la producción")
    ax.set_xlabel("% de parcelas")
    fig.tight_layout()
    guardar(fig, "fig_eventos_climaticos.png")

    # --- Figura 3: rendimiento medio según riego y heladas ---
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
    sns.barplot(data=df, x="riego", y="rendimiento_kg_ha", ax=ax[0],
                color=TEAL, errorbar="ci", capsize=.08)
    ax[0].set_title("Rendimiento según riego"); ax[0].set_ylabel("kg/ha"); ax[0].set_xlabel("")
    sns.barplot(data=df, x="heladas", y="rendimiento_kg_ha", ax=ax[1],
                color=ROJO, errorbar="ci", capsize=.08)
    ax[1].set_title("Rendimiento según heladas reportadas")
    ax[1].set_ylabel(""); ax[1].set_xlabel("0 = sin heladas, 1 = con heladas")
    fig.tight_layout()
    guardar(fig, "fig_rendimiento_riego_heladas.png")

    # resumen textual
    print("\n[i] Rendimiento medio por riego:")
    print(df.groupby("riego")["rendimiento_kg_ha"].mean().round(0).to_string())
    print("\n[i] Rendimiento medio con/sin heladas:")
    print(df.groupby("heladas")["rendimiento_kg_ha"].mean().round(0).to_string())


if __name__ == "__main__":
    main()
