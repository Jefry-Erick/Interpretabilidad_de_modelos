"""
06_efectos.py
Efectos de las variables sobre el rendimiento predicho:
  - dependencia parcial (PDP) de las heladas;
  - curvas ICE centradas, por cultivo (heterogeneidad del efecto);
  - PDP y efectos locales acumulados (ALE) de la superficie de la parcela;
  - interacciones cuantificadas con el estadístico H de Friedman y Popescu.

Genera:
  figures/fig_ice_heladas_por_cultivo.png
  figures/fig_pdp_ale_superficie.png
  figures/fig_interacciones_H.png
Uso: python src/06_efectos.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import partial_dependence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelado as M  # noqa: E402
from comun import ACCENT, AMBAR, PALETA, ROJO, estilo, guardar  # noqa: E402


def pdp_linea(modelo, X, variable, valores):
    """PDP y curvas ICE de una variable, evaluadas en una malla dada."""
    r = partial_dependence(modelo, X, [variable], kind="both",
                           custom_values={variable: valores}, grid_resolution=len(valores))
    return np.asarray(r["average"][0]), np.asarray(r["individual"][0])


def ale(modelo, X, variable, K=12):
    """Efectos locales acumulados (Apley y Zhu, 2020) por intervalos de cuantiles."""
    q = np.unique(np.quantile(X[variable], np.linspace(0, 1, K + 1)))
    efecto = []
    for k in range(len(q) - 1):
        m = X[variable].between(q[k], q[k + 1], inclusive="both" if k == 0 else "right")
        bajo, alto = X[m].copy(), X[m].copy()
        bajo[variable], alto[variable] = q[k], q[k + 1]
        efecto.append((modelo.predict(alto) - modelo.predict(bajo)).mean())
    return q, np.concatenate([[0], np.cumsum(efecto)])


def estadistico_H(modelo, X, var_i, grid_i, var_j, grid_j):
    """Estadístico H (Friedman y Popescu, 2008) para un par de variables."""
    def fij(a):
        Xc = X.copy(); Xc[var_i] = a
        return modelo.predict(Xc).mean()

    def fjk(a, b):
        Xc = X.copy(); Xc[var_i] = a; Xc[var_j] = b
        return modelo.predict(Xc).mean()

    fi = np.array([fij(a) for a in grid_i]); fi -= fi.mean()

    def fjb(b):
        Xc = X.copy(); Xc[var_j] = b
        return modelo.predict(Xc).mean()
    fj = np.array([fjb(b) for b in grid_j]); fj -= fj.mean()

    num = den = 0.0
    for a, fia in zip(grid_i, fi):
        for b, fjb_ in zip(grid_j, fj):
            v = fjk(a, b)
            num += (v - fia - fjb_) ** 2
            den += v ** 2
    return num / den if den else 0.0


def main():
    estilo()
    df = M.cargar()
    X, y = M.separar(df)
    # las binarias a float (0.0 / 1.0): evita el aviso de sklearn al variar la malla
    X = X.astype({b: float for b in M.BINARIAS})
    X_ent, X_pru, y_ent, y_pru = M.partir(X, y)
    bosque = M.bosque_aleatorio().fit(X_ent, y_ent)

    # --- (1) ICE de heladas, centradas en 0, por cultivo ---
    grid = [0.0, 1.0]
    pdp_h, ice = pdp_linea(bosque, X_ent, "heladas", grid)
    ice_c = ice - ice[:, [0]]  # centradas en heladas = 0
    print(f"[i] PDP heladas (0 -> 1): {pdp_h[0]:.0f} -> {pdp_h[1]:.0f} kg/ha")

    top_cultivos = X_ent["cultivo"].value_counts().head(6).index.tolist()
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    for j, c in enumerate(top_cultivos):
        m = (X_ent["cultivo"] == c).values
        ax.plot(grid, ice_c[m].mean(axis=0), marker="o", lw=2,
                color=PALETA[j % len(PALETA)], label=c)
    for i, c in enumerate(top_cultivos):
        m = (X_ent["cultivo"] == c).values
        ax.plot(grid, ice_c[m].T, color="0.75", lw=0.5, alpha=0.35)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(grid); ax.set_xticklabels(["sin heladas", "con heladas"])
    ax.set_ylabel("cambio en el rendimiento (kg/ha)")
    ax.set_title("ICE de las heladas, por cultivo (centradas en 0 heladas)")
    ax.legend(ncol=2, fontsize=8)
    fig.tight_layout()
    guardar(fig, "fig_ice_heladas_por_cultivo.png")
    print("[i] Caída media 0->1 heladas por cultivo (kg/ha):")
    for c in top_cultivos:
        m = (X_ent["cultivo"] == c).values
        print(f"   {c:<14} {ice_c[m].mean(axis=0)[1]:8.0f}")

    # --- (2) PDP y ALE de la superficie ---
    sup_grid = np.quantile(X_ent["superficie_ha"], np.linspace(0.02, 0.98, 14))
    pdp_s, _ = pdp_linea(bosque, X_ent, "superficie_ha", list(np.unique(sup_grid.round(3))))
    q, ale_c = ale(bosque, X_ent, "superficie_ha", K=12)
    pdp_s = pdp_s - pdp_s.mean()
    ale_c = ale_c - ale_c.mean()

    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    ax.plot(q[1:], ale_c[1:], marker="o", color=ACCENT, lw=2, label="ALE")
    gx = np.unique(sup_grid.round(3))
    ax.plot(gx, (pdp_s[:len(gx)] - pdp_s[:len(gx)].mean()), marker="s", ms=4,
            color=AMBAR, lw=1.8, ls="--", label="PDP")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xscale("log")
    ax.set_xlabel("superficie de la parcela (ha)"); ax.set_ylabel("efecto centrado (kg/ha)")
    ax.set_title("Efecto de la superficie: PDP y ALE")
    ax.legend()
    fig.tight_layout()
    guardar(fig, "fig_pdp_ale_superficie.png")
    print(f"[i] Rango del efecto ALE de la superficie: {ale_c.max()-ale_c.min():.0f} kg/ha")

    # --- (3) interacciones con el estadístico H ---
    pares = [
        ("cultivo", top_cultivos, "heladas", [0.0, 1.0]),
        ("riego", ["secano", "riego"], "heladas", [0.0, 1.0]),
        ("heladas", [0.0, 1.0], "sequia", [0.0, 1.0]),
        ("heladas", [0.0, 1.0], "granizo", [0.0, 1.0]),
        ("riego", ["secano", "riego"], "superficie_ha", list(np.quantile(X_ent["superficie_ha"], [.1, .9]))),
    ]
    filas = []
    for vi, gi, vj, gj in pares:
        h = estadistico_H(bosque, X_ent, vi, gi, vj, gj)
        filas.append({"par": f"{M.ETIQUETA.get(vi,vi)} × {M.ETIQUETA.get(vj,vj)}", "H": h})
        print(f"   H({vi} × {vj}) = {h:.3f}")
    inter = pd.DataFrame(filas).sort_values("H")

    from matplotlib.colors import LinearSegmentedColormap
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    cmap = LinearSegmentedColormap.from_list("h", [ACCENT, ROJO])
    colores = [cmap(min(max(v, 0.0), 1.0)) for v in inter["H"]]
    ax.barh(inter["par"], inter["H"], color=colores)
    for i, v in enumerate(inter["H"]):
        ax.text(v + 0.005, i, f"{v:.2f}", va="center", fontsize=8)
    ax.set_title("Interacciones entre variables (estadístico H)")
    ax.set_xlabel("H (0 = sin interacción, 1 = interacción pura)")
    fig.tight_layout()
    guardar(fig, "fig_interacciones_H.png")
    print("[OK] Efectos calculados.")


if __name__ == "__main__":
    main()
