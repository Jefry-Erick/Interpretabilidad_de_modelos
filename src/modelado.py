"""
modelado.py
Definición compartida del problema de aprendizaje: variables, preprocesamiento,
modelos y partición de datos. La usan los scripts 04 a 07.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import DIR_PROCESADOS, SEMILLA  # noqa: E402

# variable respuesta
OBJETIVO = "rendimiento_kg_ha"

# predictores
CATEGORICAS = ["cultivo", "tipo_cultivo", "conduccion", "riego"]
BINARIAS = ["semilla_certificada", "sequia", "bajas_temperaturas", "heladas",
            "granizo", "friaje", "lluvias_destiempo", "plagas"]
NUMERICAS = ["superficie_ha"]
VARIABLES = CATEGORICAS + BINARIAS + NUMERICAS

# nombres legibles para figuras
ETIQUETA = {
    "cultivo": "cultivo", "tipo_cultivo": "tipo de cultivo",
    "conduccion": "conducción", "riego": "riego",
    "semilla_certificada": "semilla certificada",
    "sequia": "sequía", "bajas_temperaturas": "bajas temperaturas",
    "heladas": "heladas", "granizo": "granizo", "friaje": "friaje",
    "lluvias_destiempo": "lluvias a destiempo", "plagas": "plagas",
    "superficie_ha": "superficie (ha)",
}


def cargar() -> pd.DataFrame:
    return pd.read_csv(DIR_PROCESADOS / "cultivos_puno_2024.csv")


def separar(df: pd.DataFrame):
    """Devuelve (X, y) con las columnas de trabajo."""
    return df[VARIABLES].copy(), df[OBJETIVO].copy()


def preprocesador() -> ColumnTransformer:
    """Codifica las categóricas (one-hot) y deja pasar las numéricas."""
    return ColumnTransformer(
        [("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), CATEGORICAS)],
        remainder="passthrough",
        verbose_feature_names_out=False,
    )


def partir(X, y):
    """Partición 75% entrenamiento / 25% prueba, reproducible."""
    from sklearn.model_selection import train_test_split
    return train_test_split(X, y, test_size=0.25, random_state=SEMILLA)


def bosque_aleatorio(n_estimadores=500):
    """Bosque aleatorio dentro de un pipeline (preprocesamiento + modelo)."""
    from sklearn.ensemble import RandomForestRegressor
    return Pipeline([
        ("prep", preprocesador()),
        ("rf", RandomForestRegressor(
            n_estimators=n_estimadores, max_features=0.5,
            min_samples_leaf=3, random_state=SEMILLA, n_jobs=-1)),
    ])


def nombres_codificados(bosque) -> list:
    """Nombres de las columnas tras el one-hot (para SHAP y tablas)."""
    return list(bosque["prep"].get_feature_names_out())
