# Resumen de la exposición — Interpretabilidad de modelos

**Estudiante:** Jefry Erick Quispe Ramos
**Código:** 230799
**Escuela:** Ingeniería Estadística e Informática (FINESI) — UNAP
**Curso:** Ciencia de Datos
**Semestre:** 2026-II
**Tema asignado:** Interpretabilidad de modelos

---

## Título del trabajo

*Interpretabilidad de modelos aplicada al rendimiento de cultivos andinos en Puno (datos ENA 2024).*

## Pregunta de investigación

¿Qué factores climáticos, de manejo y de la parcela explican el rendimiento de los
principales cultivos alimentarios en Puno, y **cómo** actúan?

## Resumen

Se entrenó un **bosque aleatorio** (modelo de caja negra) para predecir el rendimiento
(kg/ha) de los principales cultivos de Puno, usando **microdatos reales de la Encuesta
Nacional Agropecuaria (ENA) 2024 del INEI**. Luego se aplicaron métodos de
**interpretabilidad post hoc**: importancia por impureza y por permutación, efecto
Rashomon, PDP/ICE, efectos locales acumulados (ALE), interacciones (estadístico H),
valores de Shapley (SHAP), LIME y análisis contrafactual. Los resultados muestran que
el **cultivo**, la **superficie** y los **eventos climáticos (heladas, plagas)** son los
factores que más influyen, y que el daño por heladas es **heterogéneo**: muy fuerte en
la papa nativa y casi nulo en la quinua.

## Enlaces

- **Video (YouTube):** https://youtu.be/PENDIENTE
- **Repositorio (GitHub):** https://github.com/Jefry-Erick/Interpretabilidad_de_modelos

## Datos y herramientas

- Fuente: INEI — Encuesta Nacional Agropecuaria (ENA) 2024, Puno (CCDD = 21).
- Software: Python (pandas, scikit-learn, matplotlib, SHAP, LIME), Positron.
- Reproducible: `pip install -r requirements.txt` y ejecutar `src/01_...` a `src/07_...`.

## Palabras clave

Interpretabilidad · SHAP · LIME · efecto Rashomon · PDP/ALE · ENA 2024 · Puno
