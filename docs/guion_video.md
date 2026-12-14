# Guion del video — Interpretabilidad de modelos

**Duración objetivo:** 15–20 min · **Cámara encendida** (obligatorio)
**Tono:** relajado, como si lo explicaras a un compañero. Lee *poco* y mira a la cámara.
**Tip:** ten este texto cerca de la cámara, pero no leas palabra por palabra. Si te trabas, sigue.

> Regla de oro: en pantalla manda la figura; tú pones la historia.

---

## Bloque 1 — Presentación (0:00 – 2:00)

### Slide 1 — Portada (0:00 – 0:30)
**En pantalla:** título del tema + tu nombre + curso.
**Dices:**
- "Hola, soy Jefry Quispe, del curso de Ciencia de Datos."
- "Hoy le toca a mi tema: *interpretabilidad de modelos*."
- "Y no lo voy a ver en el aire: lo voy a aplicar a datos reales de cultivos en Puno."

### Slide 2 — ¿Por qué me importa? (0:30 – 1:20)
**En pantalla:** pregunta de investigación.
**Dices:**
- "Un modelo puede predecir bien y aun así no entender por qué."
- "Mi pregunta es simple: ¿qué hace que una parcela de Puno rinda más o menos?"
- "¿Las heladas? ¿El riego? ¿La superficie? ¿El cultivo?"

### Slide 3 — Qué vas a ver (1:20 – 2:00)
**En pantalla:** índice (5 puntos).
**Dices:**
- "Voy en este orden: primero los conceptos, luego los métodos, después los datos, y al final los resultados."
- "Todo el código está en mi repositorio de GitHub, lo comparto al final."

---

## Bloque 2 — Conceptos (2:00 – 6:30)

### Slide 4 — ¿Qué es interpretabilidad? (2:00 – 3:00)
**En pantalla:** definición corta.
**Dices:**
- "Interpretar un modelo es poder *explicar* lo que hace, de forma que una persona lo entienda."
- "No es magia: es decir *qué* variables usa y *cómo*."

### Slide 5 — El marco PDR (3:00 – 4:00)
**En pantalla:** los tres criterios.
**Dices:**
- "Murdoch y su equipo propusieron tres cosas que debe cumplir una buena explicación."
- "*Predictiva*: tiene que ser útil para predecir."
- "*Descriptiva*: tiene que decir algo real, no solo números."
- "*Relevante*: tiene que apuntar a lo que nos interesa del problema."
- "El mío es predictivo pero también descriptivo: quiero entender el rendimiento."

### Slide 6 — Taxonomía (4:00 – 5:30)
**En pantalla:** el cuadro de categorías.
**Dices:**
- "Las explicaciones se clasifican así: intrínsecas o post hoc."
- "Intrínseca es cuando el modelo ya es claro solo, como una regresión."
- "Post hoc es cuando el modelo es una caja negra y lo explico *después*, por ejemplo un bosque aleatorio."
- "También: específicas del modelo o agnósticas; y globales o locales."
- "Global es 'en general', local es 'para esta parcela en concreto'."

### Slide 7 — El plan (5:30 – 6:30)
**En pantalla:** lista de métodos que usarás.
**Dices:**
- "Yo voy a mezclar los dos mundos."
- "Uso un bosque aleatorio, que es caja negra, y lo explico con métodos post hoc globales y locales."
- "Vamos."

---

## Bloque 3 — Métodos globales (6:30 – 11:30)

### Slide 8 — Importancia por impureza (6:30 – 7:15)
**En pantalla:** `fig_importancia_impureza_ruido.png`.
**Dices:**
- "Lo más clásico: qué variable el modelo usó más para separar los datos."
- "El detalle es que es *sesgada*: mete una columna de puro ruido."
- "Miren: el ruido aparece arriba de las heladas. Por eso no me fío solo de esto."

### Slide 9 — Importancia por permutación (7:15 – 8:00)
**En pantalla:** `fig_importancia_permutacion.png`.
**Dices:**
- "Mejor idea: desordeno una variable y veo cuánto empeora el modelo."
- "Y le pongo barras de error, porque repetimos varias veces."
- "Aquí sí queda claro: el cultivo manda, luego la superficie, y ahí aparecen heladas y plagas."

### Slide 10 — Efecto Rashomon (8:00 – 8:45)
**En pantalla:** `fig_rashomon.png`.
**Dices:**
- "Ojo con esto: dos modelos que predicen casi igual pueden explicar distinto."
- "A esto se le llama efecto Rashomon."
- "Por eso la explicación no es 'la verdad', es una foto de un modelo."

### Slide 11 — PDP e ICE (8:45 – 9:45)
**En pantalla:** `fig_ice_heladas_por_cultivo.png`.
**Dices:**
- "PDP es promediar el efecto de una variable en todos los casos."
- "ICE es el detalle caso por caso."
- "Miren las heladas: en promedio bajan el rendimiento, pero en la papa nativa el golpe es enorme y en la quinua casi nada."

### Slide 12 — ALE (9:45 – 10:30)
**En pantalla:** `fig_pdp_ale_superficie.png`.
**Dices:**
- "La PDP tiene un problema cuando las variables están correlacionadas."
- "ALE corrige eso yendo por tramos locales."
- "Aquí ven que la superficie tiene un efecto real, pero no es lineal."

### Slide 13 — Interacciones (10:30 – 11:30)
**En pantalla:** `fig_interacciones_H.png`.
**Dices:**
- "El estadístico H mide si dos variables se afectan entre sí."
- "Cerca de 1 es interacción fuerte."
- "Miren: riego y heladas van juntos, y heladas con sequía. O sea, el clima y el manejo se pelean entre ellos."

---

## Bloque 4 — Métodos locales (11:30 – 14:30)

### Slide 14 — SHAP (11:30 – 12:30)
**En pantalla:** `fig_shap_importancia.png` y luego `fig_shap_local.png`.
**Dices:**
- "SHAP viene de la teoría de juegos: reparte el crédito de cada variable."
- "Arriba lo global: el cultivo otra vez de lejos."
- "Abajo, una sola parcela: vean cuánto suma y resta cada dato para su predicción."

### Slide 15 — LIME (12:30 – 13:15)
**En pantalla:** `fig_lime_local.png`.
**Dices:**
- "LIME hace algo parecido pero distinto: ajusta un modelo simple alrededor de esa parcela."
- "Es más rápido y fácil de explicar, aunque menos estable que SHAP."

### Slide 16 — Contrafactuales (13:15 – 14:30)
**En pantalla:** `fig_contrafactual.png`.
**Dices:**
- "Esto es lo más aterrizado: ¿y si cambiara algo?"
- "A esta parcela, si le quitara las heladas, le subiría el rendimiento bastante."
- "Con riego también sube. La semilla certificada, en cambio, casi no mueve la aguja aquí."

---

## Bloque 5 — Nuestro caso (14:30 – 18:30)

### Slide 17 — Datos y método (14:30 – 15:30)
**En pantalla:** esquema del pipeline + fuente.
**Dices:**
- "Los datos son reales: la Encuesta Nacional Agropecuaria 2024 del INEI."
- "Filtro solo Puno y me quedo con los cultivos principales."
- "Todo está en Python, con pandas y scikit-learn, y se reproduce con un comando."

### Slide 18 — El modelo (15:30 – 16:30)
**En pantalla:** `fig_comparacion_modelos.png` + `fig_rendimiento_distribucion_por_cultivo.png`.
**Dices:**
- "Probé cuatro modelos. Ganó el bosque aleatorio, con un R² de alrededor de 0.72."
- "O sea, explica como el 70% de la variación del rendimiento. Para datos de encuesta, está bien."

### Slide 19 — Lo que encontramos (16:30 – 17:30)
**En pantalla:** `fig_eventos_climaticos.png` + `fig_rendimiento_riego_heladas.png`.
**Dices:**
- "Primero, el cultivo es lo que más pesa: no es lo mismo papa que cañihua."
- "Segundo, la superficie."
- "Y tercero, el clima: heladas y plagas aparecen una y otra vez."

### Slide 20 — La historia (17:30 – 18:30)
**En pantalla:** la figura de interacciones + la de ICE.
**Dices:**
- "Lo interesante: el daño no es parejo."
- "Una helada golpea fuerte a la papa, pero la quinua aguanta."
- "Y si combinas riego con heladas, el efecto cambia. Eso solo se ve con métodos de interpretabilidad."

---

## Bloque 6 — Cierre (18:30 – 20:00)

### Slide 21 — Conclusiones (18:30 – 19:20)
**En pantalla:** 3 o 4 conclusiones.
**Dices:**
- "Tres ideas para llevar."
- "Uno: predecir bien no es entender."
- "Dos: hay que usar varios métodos, porque ninguno es perfecto."
- "Tres: con datos reales de Puno, el manejo (riego, semilla) y el clima pesan tanto como el cultivo."

### Slide 22 — Gracias (19:20 – 20:00)
**En pantalla:** enlaces al repositorio y al video.
**Dices:**
- "Todo el código y los datos están en mi GitHub, se reproduce con un comando."
- "Gracias por ver, y cualquier pregunta me la dejan en los comentarios."

---

### Chuleta de tiempos
| Bloque | Slides | Tiempo |
|---|---|---|
| Presentación | 1–3 | 2:00 |
| Conceptos | 4–7 | 4:30 |
| Globales | 8–13 | 5:00 |
| Locales | 14–16 | 3:00 |
| Caso Puno | 17–20 | 4:00 |
| Cierre | 21–22 | 1:30 |
| **Total** | | **~20:00** |

> Si te pasas de tiempo: recorta las slides 10 (Rashomon) y 15 (LIME) a una sola frase.
