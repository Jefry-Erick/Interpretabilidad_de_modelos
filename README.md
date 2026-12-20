# Interpretabilidad de modelos aplicada al rendimiento de cultivos andinos en Puno

Repositorio del ejemplo original para la exposición del curso **Ciencia de Datos (2026-II, FINESI - UNAP)**.

**Tema asignado:** Interpretabilidad de modelos
**Estudiante:** Jefry Erick Quispe Ramos (código 230799)

## Pregunta de investigación

¿Qué factores climáticos, de manejo y de la parcela explican el rendimiento de los
principales cultivos alimentarios (papa, quinua, cañihua, haba, cebada, avena, oca)
en el departamento de Puno, y **cómo** actúan?

Se usan **microdatos reales** de la **Encuesta Nacional Agropecuaria (ENA) 2024** del
INEI, filtrando el departamento de Puno (CCDD = 21). La variable respuesta es el
rendimiento en kg/ha, calculado como producción total (kg) / superficie cosechada (ha).

## Estructura del repositorio

```
expo_interpretabilidad/
├── data/
│   ├── raw/                 # microdatos ENA 2024 descargados del INEI (no versionado)
│   └── processed/           # dataset limpio usado en el análisis (sí versionado)
├── src/
│   ├── comun.py                     # utilidades y estilo de figuras
│   ├── 01_descargar_datos.py        # descarga de microdatos ENA 2024 (INEI)
│   ├── 02_preparar_datos.py         # limpieza y construcción del dataset
│   ├── 03_analisis_exploratorio.py  # EDA y figuras
│   ├── 04_modelos.py                # modelos predictivos y evaluación
│   ├── 05_importancia.py            # importancia por impureza y permutación
│   ├── 06_efectos.py                # PDP, ICE, ALE e interacciones (H)
│   └── 07_explicaciones_locales.py  # SHAP, LIME y contrafactuales
├── figures/                 # figuras generadas (paleta corta de 5 colores)
├── docs/
│   ├── diapositivas.pptx        # diapositivas de la exposición
│   ├── diapositivas_texto.pdf   # texto a decir en cada diapositiva
│   ├── guion_video.md           # guion de la exposición (slide por slide)
│   ├── generar_diapositivas.py  # genera las diapositivas y el texto a decir
│   ├── generar_dossier.py       # genera el dossier de resultados (PDF)
│   └── resumen_1pagina.md       # datos personales, tema y enlaces
├── requirements.txt
└── README.md
```

## Reproducción

Requisitos: Python 3.10+ (probado en 3.13).

```bash
# 1. crear entorno e instalar dependencias
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

# 2. descargar los microdatos de la ENA 2024 (INEI)
python src/01_descargar_datos.py

# 3. construir el dataset procesado
python src/02_preparar_datos.py

# 4. análisis (cada script guarda sus figuras en figures/)
python src/03_analisis_exploratorio.py
python src/04_modelos.py
python src/05_importancia.py
python src/06_efectos.py
python src/07_explicaciones_locales.py
```

Todo el pipeline es reproducible desde cero. La semilla aleatoria está fijada
(`random_state = 1`) en cada paso.

## Fuente de datos

- Instituto Nacional de Estadística e Informática (INEI). *Encuesta Nacional
  Agropecuaria (ENA) 2024*. Capítulo 200, sección 200AB (superficie cosechada,
  superficie sembrada, producción y destino de los cultivos cosechados).
- Portal de microdatos: https://iinei.inei.gob.pe/microdatos/

## Métodos de interpretabilidad aplicados

- Sustituto global (árbol de decisión) y su fidelidad.
- Importancia por impureza (con variable de ruido) e importancia por permutación
  con intervalos de incertidumbre.
- Efecto Rashomon (comparación entre modelos con desempeño similar).
- Dependencia parcial (PDP), curvas ICE, efectos locales acumulados (ALE) e
  interacciones con el estadístico H de Friedman y Popescu.
- Explicaciones locales: SHAP (TreeExplainer), LIME y contrafactuales.

## Licencia

Uso académico. Los microdatos pertenecen al INEI.
