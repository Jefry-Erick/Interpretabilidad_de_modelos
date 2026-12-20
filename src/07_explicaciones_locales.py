"""
07_explicaciones_locales.py
Explicaciones locales del modelo, parcela por parcela:
  - valores de Shapley (SHAP): importancia global y explicación de una parcela;
  - LIME: pesos locales para la misma parcela;
  - análisis contrafactual: "que pasaria si..." cambiamos una condicion.

Genera:
  figures/fig_shap_importancia.png
  figures/fig_shap_local.png
  figures/fig_lime_local.png
  figures/fig_contrafactual.png
Salida: data/processed/contrafactual_parcela.csv
Uso: python src/07_explicaciones_locales.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelado as M  # noqa: E402
from comun import ACCENT, AMBAR, DIR_PROCESADOS, NEGATIVO, POSITIVO, SEMILLA, estilo, guardar  # noqa: E402


def variable_de(nombre, categoricas):
    """Devuelve la variable original de una columna codificada (one-hot)."""
    for c in categoricas:
        if nombre.startswith(c + "_"):
            return c
    return nombre


def elegir_parcela(bosque, X, mascara):
    """Indice de la parcela con menor rendimiento predicho que cumple la mascara."""
    pred = bosque.predict(X)
    idx = np.where(np.asarray(mascara))[0]
    if idx.size == 0:
        return int(np.argmin(pred))
    return int(idx[np.argmin(pred[idx])])


def main():
    estilo()
    df = M.cargar()
    X, y = M.separar(df)
    # las binarias a float (0.0 / 1.0) para que el modelo y los graficos sean consistentes
    X = X.astype({b: float for b in M.BINARIAS})
    X_ent, X_pru, y_ent, y_pru = M.partir(X, y)
    bosque = M.bosque_aleatorio().fit(X_ent, y_ent)
    prep = bosque.named_steps["prep"]
    rf = bosque.named_steps["rf"]
    nombres = M.nombres_codificados(bosque)

    Z_ent = prep.transform(X_ent)
    Z_pru = prep.transform(X_pru)

    # ------------------------------------------------------------------ SHAP
    import shap
    explicador = shap.TreeExplainer(rf)
    shap_pru = np.asarray(explicador.shap_values(Z_pru))  # (n, p)

    # (a) importancia global agrupada por variable original
    imp = np.abs(shap_pru).mean(axis=0)
    grupos = {}
    for nm, v in zip(nombres, imp):
        g = variable_de(nm, M.CATEGORICAS)
        grupos[g] = grupos.get(g, 0.0) + float(v)
    ser = pd.Series(grupos).sort_values()
    ser.index = [M.ETIQUETA.get(i, i) for i in ser.index]

    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.barh(ser.index, ser.values, color=ACCENT)
    for i, v in enumerate(ser.values):
        ax.text(v + max(ser.values) * 0.01, i, f"{v:.0f}", va="center", fontsize=8)
    ax.set_xlabel("media de |valor SHAP| (kg/ha)")
    ax.set_title("Importancia global por valores de Shapley")
    fig.tight_layout()
    guardar(fig, "fig_shap_importancia.png")
    print("[i] SHAP global (kg/ha):")
    for k, v in ser.sort_values(ascending=False).items():
        print(f"   {k:<22} {v:8.0f}")

    # (b) explicacion local de una parcela con heladas (papa nativa si se puede)
    cond = (X_pru["heladas"] == 1.0) & (X_pru["cultivo"] == "papa nativa")
    if not cond.any():
        cond = X_pru["heladas"] == 1.0
    i = elegir_parcela(bosque, X_pru, cond)

    base = float(np.ravel(explicador.expected_value)[0])
    pred_i = float(bosque.predict(X_pru.iloc[[i]])[0])
    fila = pd.Series(shap_pru[i], index=nombres)
    aporte = fila.reindex(fila.abs().sort_values(ascending=False).index).head(8)[::-1]

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    colores = [POSITIVO if v > 0 else NEGATIVO for v in aporte.values]
    ax.barh(range(len(aporte)), aporte.values, color=colores)
    ax.set_yticks(range(len(aporte)))
    ax.set_yticklabels([f"{n} = {X_pru.iloc[i][variable_de(n, M.CATEGORICAS)]}"
                        for n in aporte.index], fontsize=8)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("aporte al rendimiento (kg/ha)")
    ax.set_title(f"SHAP local de una parcela (prediccion = {pred_i:.0f} kg/ha)")
    fig.tight_layout()
    guardar(fig, "fig_shap_local.png")
    print(f"[i] Parcela #{i}: predicho = {pred_i:.0f} kg/ha, media del modelo = {base:.0f} kg/ha")

    # ------------------------------------------------------------------- LIME
    # LIME trabaja con datos numericos: usamos la matriz codificada (one-hot)
    from lime.lime_tabular import LimeTabularExplainer
    limero = LimeTabularExplainer(
        training_data=np.asarray(Z_ent),
        feature_names=nombres,
        mode="regression",
        random_state=SEMILLA,
        discretize_continuous=True,
    )
    exp = limero.explain_instance(np.asarray(Z_pru[i]), rf.predict, num_features=8)
    pesos = exp.as_list()
    etiquetas = [p[0] for p in pesos]
    valores = [p[1] for p in pesos]

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    colores = [POSITIVO if v > 0 else NEGATIVO for v in valores]
    ax.barh(range(len(pesos)), valores, color=colores)
    ax.set_yticks(range(len(pesos)))
    ax.set_yticklabels(etiquetas, fontsize=8)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("peso local (kg/ha)")
    ax.set_title("Explicacion LIME de la misma parcela")
    fig.tight_layout()
    guardar(fig, "fig_lime_local.png")
    print("[i] LIME (pesos locales):")
    for e, v in pesos:
        print(f"   {e:<40} {v:8.0f}")

    # --------------------------------------------------------- contrafactual
    original = X_pru.iloc[[i]].copy()
    escenarios = {"actual": original.copy()}
    s = original.copy(); s["heladas"] = 0.0; escenarios["sin heladas"] = s
    s = original.copy(); s["riego"] = "riego"; escenarios["con riego"] = s
    s = original.copy(); s["semilla_certificada"] = 1.0; escenarios["semilla certificada"] = s
    s = original.copy(); s["superficie_ha"] = s["superficie_ha"] * 2.0; escenarios["doble superficie"] = s

    preds = {k: float(bosque.predict(v)[0]) for k, v in escenarios.items()}
    tabla = pd.DataFrame({"escenario": list(preds), "rendimiento_kg_ha": list(preds.values())})
    tabla.to_csv(DIR_PROCESADOS / "contrafactual_parcela.csv", index=False)

    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    colores = [ACCENT] + [AMBAR] * (len(preds) - 1)
    ax.bar(tabla["escenario"], tabla["rendimiento_kg_ha"], color=colores)
    for j, v in enumerate(tabla["rendimiento_kg_ha"]):
        ax.text(j, v, f"{v:.0f}", ha="center", va="bottom", fontsize=8)
    ax.set_ylabel("rendimiento predicho (kg/ha)")
    ax.set_title("Contrafactual: que pasaria si cambiamos una condicion")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right", fontsize=8)
    fig.tight_layout()
    guardar(fig, "fig_contrafactual.png")
    print("[i] Contrafactuales (kg/ha):")
    for k, v in preds.items():
        print(f"   {k:<22} {v:8.0f}  ({v - preds['actual']:+.0f})")
    print("[OK] Explicaciones locales calculadas.")


if __name__ == "__main__":
    main()
