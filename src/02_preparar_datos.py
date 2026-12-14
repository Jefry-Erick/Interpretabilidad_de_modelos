"""
02_preparar_datos.py
Construye el dataset de trabajo a partir de los microdatos de la ENA 2024.

- Filtra el departamento de Puno (CCDD = 21).
- Conserva los principales cultivos alimentarios de la sierra.
- Calcula el rendimiento (kg/ha) = producción total (kg) / superficie cosechada (ha).
- Construye los predictores (manejo, riego, eventos climáticos reportados).

Salida: data/processed/cultivos_puno_2024.csv
Uso:    python src/02_preparar_datos.py
"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import DIR_PROCESADOS, DIR_RAW, PUNO_CCDD  # noqa: E402

MODULO = "973-Modulo1895"
CSV_INTERNO = f"{MODULO}/03_CAP200AB.csv"

# Cultivos alimentarios principales de Puno (nombres tal como los codifica el INEI)
CULTIVOS = [
    "PAPA NATIVA", "PAPA BLANCA", "PAPA AMARGA",
    "QUINUA", "CAÑIHUA", "HABA GRANO SECO",
    "CEBADA GRANO", "AVENA GRANO", "OCA", "TRIGO",
]
# renombres cortos y consistentes para tablas y figuras
ETIQUETA = {
    "PAPA NATIVA": "papa nativa", "PAPA BLANCA": "papa blanca",
    "PAPA AMARGA": "papa amarga", "QUINUA": "quinua", "CAÑIHUA": "cañihua",
    "HABA GRANO SECO": "haba", "CEBADA GRANO": "cebada",
    "AVENA GRANO": "avena", "OCA": "oca", "TRIGO": "trigo",
}


def cargar() -> pd.DataFrame:
    """Lee el módulo Cap200AB desde el ZIP descargado."""
    zip_ruta = DIR_RAW / f"{MODULO}.zip"
    if not zip_ruta.exists():
        sys.exit(f"[X] No existe {zip_ruta}. Ejecuta primero src/01_descargar_datos.py")
    with zipfile.ZipFile(zip_ruta) as zf:
        df = pd.read_csv(zf.open(CSV_INTERNO), sep=",", encoding="utf-8",
                         dtype=str, low_memory=False)
    return df


def si_no(serie: pd.Series) -> pd.Series:
    """Convierte una marca '1' en 1 y el resto en 0 (preguntas de factores)."""
    return (serie.fillna("").astype(str).str.strip() == "1").astype(int)


def preparar() -> pd.DataFrame:
    df = cargar()
    n0 = len(df)

    # 1) Puno y principales cultivos alimentarios
    df = df[df["CCDD"].astype(str).str.zfill(2) == PUNO_CCDD].copy()
    df = df[df["P204_NOM"].isin(CULTIVOS)].copy()

    # 2) Producción en kg: cantidad (entero + decimal/1000) * equivalencia en kg
    cant1 = pd.to_numeric(df["P219_CANT_1"], errors="coerce").fillna(0)
    cant2 = pd.to_numeric(df["P219_CANT_2"], errors="coerce").fillna(0)
    equiv = pd.to_numeric(df["P219_EQUIV_KG"], errors="coerce")
    superficie = pd.to_numeric(df["P217_SUP_ha"], errors="coerce")
    df["produccion_kg"] = (cant1 + cant2 / 1000.0) * equiv
    df["superficie_ha"] = superficie
    df["rendimiento_kg_ha"] = df["produccion_kg"] / df["superficie_ha"]

    # 3) Predictores
    df["cultivo"] = df["P204_NOM"].replace(ETIQUETA)
    df["tipo_cultivo"] = df["P204_TIPO"].map(
        {"1": "transitorio", "2": "permanente estacional", "3": "permanente continuo"})
    df["conduccion"] = df["P208"].map(
        {"1": "homogéneo", "2": "asociado", "3": "disperso", "4": "vergel"})
    # P212 = fuente de agua para riego; 1 = lluvia (secano)
    df["riego"] = np.where(df["P212"].fillna("1").astype(str) == "1", "secano", "riego")
    df["semilla_certificada"] = si_no(df["P214"])

    # eventos climáticos y sanitarios reportados (capítulo 223B)
    df["afectada"] = si_no(df["P223A"])
    df["sequia"] = si_no(df["P223B_1"])
    df["bajas_temperaturas"] = si_no(df["P223B_2"])
    df["heladas"] = si_no(df["P223B_3"])
    df["granizo"] = si_no(df["P223B_4"])
    df["friaje"] = si_no(df["P223B_5"])
    df["lluvias_destiempo"] = si_no(df["P223B_6"])
    df["plagas"] = si_no(df["P223B_7"])
    df["n_eventos_climaticos"] = (df[["sequia", "heladas", "granizo",
                                      "friaje", "lluvias_destiempo"]].sum(axis=1))
    df["provincia"] = df["NOMBREPV"].str.title()

    # 4) Depuración: valores válidos y físicamente plausibles
    num_cols = df.select_dtypes(include=[np.number]).columns
    df[num_cols] = df[num_cols].replace([np.inf, -np.inf], np.nan)
    df = df.dropna(subset=["rendimiento_kg_ha", "produccion_kg", "superficie_ha"])
    df = df[(df["superficie_ha"] > 0) & (df["produccion_kg"] > 0)]
    df = df[(df["rendimiento_kg_ha"] >= 100) & (df["rendimiento_kg_ha"] <= 30000)]

    columnas = [
        "cultivo", "tipo_cultivo", "conduccion", "riego", "semilla_certificada",
        "superficie_ha", "afectada", "sequia", "bajas_temperaturas", "heladas",
        "granizo", "friaje", "lluvias_destiempo", "plagas", "n_eventos_climaticos",
        "provincia", "rendimiento_kg_ha",
    ]
    df = df[columnas].reset_index(drop=True)

    print(f"[i] Registros nacionales en Cap200AB : {n0:,}")
    print(f"[i] Registros Puno, cultivos elegidos: {len(df):,}")
    print(df["cultivo"].value_counts().to_string())
    return df


def main():
    DIR_PROCESADOS.mkdir(parents=True, exist_ok=True)
    df = preparar()
    salida = DIR_PROCESADOS / "cultivos_puno_2024.csv"
    df.to_csv(salida, index=False, encoding="utf-8")
    print(f"[OK] Guardado: {salida.relative_to(salida.parents[2])}")


if __name__ == "__main__":
    main()
