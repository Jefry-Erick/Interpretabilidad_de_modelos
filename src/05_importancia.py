"""
05_importancia.py
Importancia de las variables:
  (a) importancia por impureza (MDI) tras añadir una variable de puro ruido;
  (b) importancia por permutación en datos de prueba, con incertidumbre;
  (c) estabilidad bajo remuestreo bootstrap;
  (d) efecto Rashomon: la importancia depende del modelo (lineal vs bosque vs boosting).

Genera:
  figures/fig_importancia_permutacion.png
  figures/fig_importancia_impureza_ruido.png
  figures/fig_rashomon.png
Uso: python src/05_importancia.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelado as M  # noqa: E402
from comun import ACCENT, AMBAR, ROJO, SEMILLA, TEAL, estilo, guardar  # noqa: E402


def agrupar(nombres, valores):
    """Suma las importancias de las columnas one-hot hacia su variable original."""
    acum = {}
    for n, v in zip(nombres, valores):
        base = n if n in M.VARIABLES or n == "ruido" else None
        if base is None:
            for cat in M.CATEGORICAS:
                if n.startswith(cat):
                    base = cat
                    break
        base = base or n
        acum[base] = acum.get(base, 0.0) + float(v)
    return pd.Series(acum)


def impureza_con_ruido(X_ent, y_ent):
    """MDI de un bosque al que se le añade una columna de ruido uniforme."""
    rng = np.random.default_rng(SEMILLA)
    Xr = X_ent.copy()
    Xr["ruido"] = rng.uniform(size=len(Xr))
    prep = ColumnTransformer(
        [("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), M.CATEGORICAS)],
        remainder="passthrough", verbose_feature_names_out=False)
    pipe = Pipeline([("prep", prep), ("rf", M.bosque_aleatorio()["rf"])]).fit(Xr, y_ent)
    nombres = list(prep.get_feature_names_out())
    imp = agrupar(nombres, pipe.named_steps["rf"].feature_importances_)
    return imp.sort_values(ascending=False)


def main():
    estilo()
    df = M.cargar()
    X, y = M.separar(df)
    X_ent, X_pru, y_ent, y_pru = M.partir(X, y)

    bosque = M.bosque_aleatorio().fit(X_ent, y_ent)

    # (a) impureza con ruido
    imp_imp = impureza_con_ruido(X_ent, y_ent)
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    colores = [ROJO if k == "ruido" else ACCENT for k in imp_imp.index]
    ax.barh([M.ETIQUETA.get(k, "ruido (sin efecto)") for k in imp_imp.index][::-1],
            imp_imp.values[::-1], color=colores[::-1])
    ax.set_title("Importancia por impureza (con variable de ruido)")
    ax.set_xlabel("Importancia (MDI)")
    fig.tight_layout()
    guardar(fig, "fig_importancia_impureza_ruido.png")
    print("[i] Impureza (top):")
    print(imp_imp.head(6).round(3).to_string())

    # (b) permutación en prueba
    imp = permutation_importance(bosque, X_pru, y_pru, n_repeats=30,
                                 random_state=SEMILLA,
                                 scoring="neg_root_mean_squared_error")
    tabla = pd.DataFrame({"media": imp.importances_mean, "de": imp.importances_std},
                         index=X.columns).sort_values("media", ascending=False)
    from matplotlib.colors import LinearSegmentedColormap
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    valores = tabla["media"][::-1].values
    cmap = LinearSegmentedColormap.from_list("imp", [ACCENT, TEAL])
    colores = [cmap(i / max(len(valores) - 1, 1)) for i in range(len(valores))]
    ax.barh([M.ETIQUETA.get(k, k) for k in tabla.index][::-1], valores,
            xerr=tabla["de"][::-1], color=colores, error_kw=dict(ecolor="black", lw=0.8))
    ax.set_title("Importancia por permutación (prueba, 30 repeticiones)")
    ax.set_xlabel("Aumento del RMSE al permutar (kg/ha)")
    fig.tight_layout()
    guardar(fig, "fig_importancia_permutacion.png")
    print("\n[i] Permutación (media ± de, kg/ha):")
    print(tabla.round(1).to_string())

    # (c) estabilidad de la variable principal bajo bootstrap
    principal = tabla.index[0]
    rng = np.random.default_rng(SEMILLA)
    valores = []
    for _ in range(15):
        idx = rng.integers(0, len(X_ent), len(X_ent))
        b = M.bosque_aleatorio(n_estimadores=300).fit(X_ent.iloc[idx], y_ent.iloc[idx])
        r = permutation_importance(b, X_pru, y_pru, n_repeats=5,
                                   random_state=SEMILLA,
                                   scoring="neg_root_mean_squared_error")
        valores.append(r.importances_mean[list(X.columns).index(principal)])
    valores = np.array(valores)
    print(f"\n[i] Estabilidad de '{principal}' en 15 remuestras: "
          f"p5={np.percentile(valores,5):.0f}, p50={np.percentile(valores,50):.0f}, "
          f"p95={np.percentile(valores,95):.0f} kg/ha")

    # (d) efecto Rashomon
    modelos = {
        "Lineal": Pipeline([("prep", M.preprocesador()), ("m", LinearRegression())]),
        "Bosque": M.bosque_aleatorio(),
        "Boosting": Pipeline([("prep", M.preprocesador()),
                              ("m", GradientBoostingRegressor(n_estimators=300, learning_rate=0.05,
                                                              max_depth=3, random_state=SEMILLA))]),
    }
    comparar = ["cultivo", "superficie_ha", "heladas"]
    comparar = [c for c in comparar if c in X.columns]
    rash = {}
    for nombre, est in modelos.items():
        est.fit(X_ent, y_ent)
        r = permutation_importance(est, X_pru, y_pru, n_repeats=20, random_state=SEMILLA,
                                   scoring="neg_root_mean_squared_error")
        rash[nombre] = pd.Series(r.importances_mean, index=X.columns)[comparar]
    rash = pd.DataFrame(rash)
    print("\n[i] Efecto Rashomon (kg/ha):")
    print(rash.round(0).to_string())

    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    xpos = np.arange(len(comparar))
    ancho = 0.25
    tonos = [ACCENT, TEAL, AMBAR]
    for i, (nombre, col) in enumerate(rash.items()):
        ax.bar(xpos + (i - 1) * ancho, col.values, width=ancho, label=nombre, color=tonos[i])
    ax.set_xticks(xpos); ax.set_xticklabels([M.ETIQUETA.get(c, c) for c in comparar])
    ax.set_ylabel("Importancia por permutación (kg/ha)")
    ax.set_title("Efecto Rashomon: la importancia depende del modelo")
    ax.legend()
    fig.tight_layout()
    guardar(fig, "fig_rashomon.png")
    print("[OK] Importancias calculadas.")


if __name__ == "__main__":
    main()
