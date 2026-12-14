"""
04_modelos.py
Ajusta y evalúa modelos predictivos del rendimiento (kg/ha).

Modelos: regresión lineal, árbol de decisión (prof. 3), bosque aleatorio y
gradient boosting. Se reporta R2 (entrenamiento, validación cruzada y prueba)
y RMSE en prueba. El objetivo es tener un modelo preciso, aunque no legible,
sobre el cual aplicar los métodos de interpretabilidad.

Genera: figures/fig_comparacion_modelos.png  y  data/processed/metricas_modelos.csv
Uso:    python src/04_modelos.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelado as M  # noqa: E402
from comun import ACCENT, DIR_PROCESADOS, estilo, guardar  # noqa: E402


def evaluar(nombre, estimador, X_ent, X_pru, y_ent, y_pru):
    est = estimador.fit(X_ent, y_ent)
    r2_ent = est.score(X_ent, y_ent)
    cv = cross_val_score(estimador, X_ent, y_ent, cv=5, scoring="r2").mean()
    y_hat = est.predict(X_pru)
    r2_pru = r2_score(y_pru, y_hat)
    rmse = mean_squared_error(y_pru, y_hat) ** 0.5
    print(f"  {nombre:<22} R2 entren. {r2_ent:5.3f} | CV {cv:5.3f} "
          f"| R2 prueba {r2_pru:5.3f} | RMSE {rmse:6.1f}")
    return {"modelo": nombre, "r2_entrenamiento": r2_ent, "r2_cv": cv,
            "r2_prueba": r2_pru, "rmse_prueba": rmse}


def main():
    estilo()
    df = M.cargar()
    X, y = M.separar(df)
    X_ent, X_pru, y_ent, y_pru = M.partir(X, y)
    print(f"[i] entrenamiento {len(X_ent)} | prueba {len(X_pru)} | variables {len(M.VARIABLES)}")

    modelos = {
        "Regresión lineal": Pipeline([("prep", M.preprocesador()),
                                      ("lr", LinearRegression())]),
        "Árbol (prof. 3)": Pipeline([("prep", M.preprocesador()),
                                     ("dt", DecisionTreeRegressor(max_depth=3, random_state=1))]),
        "Bosque aleatorio": M.bosque_aleatorio(),
        "Gradient boosting": Pipeline([("prep", M.preprocesador()),
                                       ("gb", GradientBoostingRegressor(
                                           n_estimators=300, learning_rate=0.05,
                                           max_depth=3, random_state=1))]),
    }

    filas = [evaluar(n, est, X_ent, X_pru, y_ent, y_pru) for n, est in modelos.items()]
    metricas = pd.DataFrame(filas)
    metricas.to_csv(DIR_PROCESADOS / "metricas_modelos.csv", index=False)

    # figura comparativa
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    x = np.arange(len(metricas))
    ax.bar(x - 0.2, metricas["r2_cv"], width=0.4, label="Validación cruzada", color="#BFBFBF")
    ax.bar(x + 0.2, metricas["r2_prueba"], width=0.4, label="Prueba", color=ACCENT)
    for i, v in enumerate(metricas["r2_prueba"]):
        ax.text(i + 0.2, v + 0.01, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(metricas["modelo"], rotation=15)
    ax.set_ylabel("R²"); ax.set_ylim(0, 1)
    ax.set_title("Desempeño de los modelos (R²)")
    ax.legend(loc="lower right")
    fig.tight_layout()
    guardar(fig, "fig_comparacion_modelos.png")
    print("[OK] Modelos evaluados.")


if __name__ == "__main__":
    main()
