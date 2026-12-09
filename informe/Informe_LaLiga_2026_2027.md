# Análisis estadístico del rendimiento de los equipos de La Liga española y estimación de las probabilidades de campeonato para la temporada 2026-2027 a partir de las primeras 10 jornadas

**Estadística Aplicada a la Ciencia de Datos · MAT305**

**Integrantes:** Edgar Vásquez (22211135), José Martin Rivera (22351071), Roy Umaña (22411312)
**Sección:** 1406 · **Docente:** Marcos Orellana
**Fecha de corte de los datos:** 26 de octubre de 2026
**Fecha de redacción:** 8 de diciembre de 2026

---

## Resumen

Este informe estima la probabilidad de que cada uno de los 20 equipos de Primera División gane la temporada 2026-2027, y la distribución de sus puntos finales, con datos hasta el 26 de octubre de 2026. El modelo es Poisson independiente para los goles de cada equipo, con tasas de ataque y defensa por condición (local o visitante), ponderación temporal con semivida de 730 días y simulación Monte Carlo de los 281 partidos pendientes con 100,000 repeticiones.

Con el modelo principal, **Barcelona tiene una probabilidad de título de 69.3 %**, **Real Madrid de 25.8 %** y **Atlético de Madrid de 4.9 %**. El resto de equipos tiene probabilidades no superiores a 0.03 %. El modelo principal no cumple el supuesto de Poisson al 5 % en la bondad de ajuste marginal, y hay una dependencia residual pequeña entre los goles de los dos equipos. Por eso se hicieron análisis de sensibilidad: cambiar la forma de la distribución de goles desplaza el título de Barcelona en +1.9 pp; el valor del peso de los ascendidos sin historia apenas cambia el título, pero sí el descenso de los tres recién ascendidos; y el intervalo del título por incertidumbre de parámetros es amplio (43 % a 88 % para Barcelona). Las probabilidades son condicionales a los supuestos del modelo.

**Palabras clave:** Poisson, Conway-Maxwell-Poisson, Monte Carlo, bootstrap, Dixon-Coles, La Liga, pronóstico de campeonato.

---

## 1. Introducción

### 1.1 Contexto del problema

El rendimiento de un equipo de fútbol puede estudiarse con los goles que anota y recibe, sus resultados y las diferencias entre jugar como local o como visitante. En una competición de liga, la probabilidad de ser campeón depende de los resultados propios y de los que obtienen los demás participantes.

La Primera División tiene 20 equipos, 38 jornadas y enfrentamientos de ida y vuelta: 380 partidos por temporada, con tres puntos por victoria, uno por empate y cero por derrota (RFEF, 2026). Dixon y Coles (1997) propusieron modelar los goles con distribuciones de Poisson estimadas por máxima verosimilitud. Ese enfoque exige comprobar el ajuste de la distribución y reconocer que la capacidad de los equipos cambia entre temporadas.

La composición de la liga cambia cada temporada por los descensos y ascensos entre Primera y Segunda. Para 2026-2027, LALIGA (2026) confirmó los ascensos del Racing de Santander, el Deportivo de La Coruña y el Málaga CF. Ninguno de los tres aparece en las seis temporadas históricas de Primera disponibles para este estudio (2020-2021 a 2025-2026), por lo que sus tasas de goles deben estimarse con una referencia construida a partir de otros equipos recién ascendidos.

### 1.2 Planteamiento y delimitación

El problema consiste en estimar la probabilidad de que cada uno de los 20 equipos participantes sea campeón de La Liga 2026-2027, usando su rendimiento histórico, su condición de local o visitante y los resultados conocidos de la temporada objetivo. El análisis abarca las seis temporadas completas de 2020-2021 a 2025-2026 y los 99 partidos disputados de 2026-2027 hasta el 26 de octubre de 2026. Se excluyen copas, competiciones europeas, amistosos y eliminatorias de ascenso.

El estudio es cuantitativo, observacional y predictivo. No busca demostrar causas del éxito deportivo ni incorpora información de jugadores, lesiones, fichajes, presupuestos o cuotas de apuestas.

### 1.3 Preguntas y objetivos

Preguntas de investigación:

1. ¿Cómo varía el rendimiento de los equipos en goles a favor, goles en contra, puntos y frecuencia de resultados entre temporadas y según la localía, y qué proporción de victorias consiguen tras recibir el primer gol en las cinco temporadas completas más recientes (2021-2022 a 2025-2026)?
2. ¿Qué relación presentan los tiros y los tiros a puerta con los goles, y qué tan bien representa un modelo de Poisson los marcadores observados?
3. ¿Qué probabilidades de campeonato y qué distribuciones de puntos finales se obtienen para los participantes de 2026-2027 mediante simulación Monte Carlo, y cuánto cambian las estimaciones al variar los supuestos?

Objetivo general: analizar estadísticamente el rendimiento de los equipos de La Liga y estimar sus probabilidades de campeonato para 2026-2027 con un modelo de goles y simulación Monte Carlo.

Objetivos específicos:

1. Integrar y depurar los archivos, identificar la temporada y la división de cada partido, y documentar las inconsistencias encontradas.
2. Describir y comparar goles, puntos, resultados y actividad ofensiva por equipo, temporada y condición.
3. Estimar las tasas de goles de los equipos y evaluar el ajuste y la capacidad predictiva de un modelo de Poisson con información anterior a cada pronóstico.
4. Construir y evaluar una referencia para estimar las tasas de los tres equipos ascendidos.
5. Simular el desarrollo restante del campeonato, estimar probabilidades de título y puntos finales, y cuantificar su incertidumbre y su sensibilidad a los supuestos.

---

## 2. Metodología

### 2.1 Datos

Se usaron siete archivos CSV de Primera División (prefijo SP1), con los códigos de variables de Football-Data (s. f.-a, s. f.-b).

| Archivo | Temporada | Partidos |
|---|---|---|
| SP1-season-20-21.csv | 2020-2021 | 380 |
| SP1-season-21-22.csv | 2021-2022 | 380 |
| SP1-season-22-23.csv | 2022-2023 | 380 |
| SP1-season-23-24.csv | 2023-2024 | 380 |
| SP1-season-24-25.csv | 2024-2025 | 380 |
| SP1-season-25-26.csv | 2025-2026 | 380 |
| SP1-season-26-27.csv | 2026-2027 | 99 |
| **Total** | 2020-2027 | **2,379** |

Los archivos originales se conservan sin cambios. El trabajo se hizo sobre copias normalizadas. Las variables incluyen goles, resultado, goles al descanso, tiros, tiros a puerta, córners, faltas, tarjetas, minutos de gol (HomeGoalMin y AwayGoalMin) y, en 2026-2027, HxG y AxG. La columna Jornada no existía en 2026-2027; se completó cruzando los 99 partidos con el calendario oficial de jornadas 1 a 10 (cruce 99/99). La jornada 8 tiene 9 partidos porque el Rayo Vallecano–Athletic Club está pendiente de jugarse el 9 de diciembre de 2026.

Los minutos de gol se convierten a número: "45+2" equivale a 47 y "90+4" equivale a 94. Football-Data no publica minutos de gol; los minutos se verificaron con fuentes de prensa en los casos dudosos.

### 2.2 Depuración

Se aplicaron los controles del informe (bitácora B-001 a B-010):

- **Minutos de gol:** en la temporada 2022-2023 había dos partidos con las listas de minutos intercambiadas entre local y visitante (Almería–Betis y Espanyol–Sociedad). Se corrigieron en la copia, con evidencia de Football-Data (marcadores y descansos coinciden) y de fuentes de prensa para los minutos. El original se restauró y se verificó con `cmp`.
- **Nombres y fechas:** se unificaron los nombres de los tres ascendidos (Málaga CF, Racing de Santander y Deportivo de La Coruña; 30 celdas en 2026-2027) y las 99 fechas de 2026-2027 pasaron a formato yyyy-mm-dd.
- **Controles:** no hay duplicados ni valores negativos. FTR y HTR coinciden con los marcadores en todas las filas. Los minutos de gol coinciden con los goles en las 2,379 filas. Los minutos vacíos significan cero goles y no se imputaron.
- **Corrección de un error propio:** en la primera versión del modelo, los nombres de los ascendidos no coincidían con los de la base normalizada, y esos clubes quedaban sin partidos de 2026-2027. Se corrigió y los parámetros se regeneraron.

Durante la depuración, el archivo original de 2026-2027 se modificó brevemente para añadir la columna Jornada, por petición del equipo, y luego se restauró (B-004). La versión de trabajo quedó separada de los originales.

### 2.3 Modelo de goles

Los goles de cada equipo en un partido se modelan como Poisson independientes dadas las tasas (Dixon y Coles, 1997):

$$G_L \sim \text{Poisson}(\lambda_L), \qquad G_V \sim \text{Poisson}(\lambda_V)$$

Para un local $i$ y un visitante $j$:

$$\lambda_L = \mu_L \cdot A_L[i] \cdot D_V[j], \qquad \lambda_V = \mu_V \cdot A_V[j] \cdot D_L[i]$$

donde $\mu_L$ y $\mu_V$ son las medias de goles de liga como local y visitante. Los índices se calculan como promedios de goles por partido en cada condición, divididos entre la media de liga correspondiente:

- $A_L[i]$: goles a favor de $i$ como local, entre $\mu_L$.
- $D_L[i]$: goles en contra de $i$ como local, entre $\mu_V$.
- $A_V[j]$: goles a favor de $j$ como visitante, entre $\mu_V$.
- $D_V[j]$: goles en contra de $j$ como visitante, entre $\mu_L$.

Este es un modelo constructivo, no una estimación conjunta por máxima verosimilitud como en Dixon y Coles (1997). Se eligió por su interpretación directa y su costo computacional. La ponderación temporal da a cada partido un peso $w = 0.5^{d/h}$, donde $d$ son los días desde el partido hasta la fecha de referencia y $h$ es la semivida. Las medias y los índices son promedios ponderados.

### 2.4 Ponderación temporal y validación

La semivida se eligió con la validación del informe. Se compararon 365, 730, 1,095 días y sin ponderación. Con entrenamiento hasta 2023-2024 se predijo 2024-2025 (selección), y con entrenamiento hasta 2024-2025 se predijo 2025-2026 (evaluación final, una sola vez). Las métricas son el Brier por partido (local, empate, visitante) y el error de puntos por equipo (MAE y RMSE). La referencia es un Poisson con medias de liga, sin índices de equipo.

### 2.5 Recién ascendidos

Los tres ascendidos no tienen historia en Primera dentro de los datos. Su referencia se construye con las 15 entradas de equipos que aparecen en una temporada de Primera sin haber estado en la anterior (2021-2022 a 2025-2026): Espanyol, Mallorca y Vallecano (2021-22); Almería, Girona y Valladolid (2022-23); Alavés, Granada y Las Palmas (2023-24); Espanyol, Leganés y Valladolid (2024-25); Elche, Levante y Oviedo (2025-26). Para cada entrada se calculan sus índices en su temporada de entrada, y la referencia es el promedio de esas 15 entradas.

Para los tres ascendidos, la tasa a posteriori combina la referencia con sus partidos de 2026-2027:

$$r = \frac{n_0 \cdot \text{referencia} + \text{datos ponderados}}{n_0 + W}$$

donde $W$ es el peso total de sus partidos y $n_0 = 19$ es el peso de la referencia en partidos equivalentes por condición. El valor de $n_0$ es una elección del equipo y se sometió a sensibilidad (sección 3.5).

### 2.6 Diagnóstico

Se revisó el supuesto de Poisson condicional a las tasas de cada partido:

1. Bondad de ajuste de Poisson para goles por equipo y partido (chi-cuadrado, grupos 0 a 5 y 6 o más).
2. Frecuencias de marcadores (0-0 a 3-3 y otros).
3. Dispersión de Pearson condicional.
4. Correlación residual entre los goles de los dos equipos.
5. Prueba de dependencia tipo Dixon-Coles (parámetro $\rho$), con verosimilitud completa normalizada.

El diagnóstico es dentro de muestra: sirve para detectar incumplimientos, no para medir capacidad predictiva.

### 2.7 Simulación Monte Carlo

Los 380 pares ordenados de equipos son el conjunto de partidos del campeonato. Los 99 partidos jugados quedan fijos con su resultado real. Los 281 pendientes se simulan con goles Poisson independientes dadas sus tasas. Se usaron 100,000 repeticiones con semilla 202627 y `numpy.random.default_rng`.

Para cada repetición se calculan los puntos de cada equipo y se ordenan con el criterio de desempate. La probabilidad de campeonato es $\hat p_i = C_i / B$, donde $C_i$ es el número de repeticiones en que el equipo $i$ es campeón y $B = 100{,}000$. Su error estándar es $\sqrt{\hat p_i (1 - \hat p_i) / B}$.

**Desempate.** El artículo 10 de las Normas Reguladoras y Bases de Competición 2026-2027 (RFEF, 2026) fija el orden para dos equipos empatados (diferencia de goles entre ellos, diferencia total, goles a favor totales, juego limpio y partido en campo neutral) y para tres o más (clasificación entre ellos, recursiva, y después los mismos criterios). El modelo usa una aproximación: una sola ronda de clasificación entre empatados y sorteo uniforme al final. La medición de la sección 3.5 indica que la diferencia es despreciable: como máximo 0.002 pp en el título y 0.03 pp en cualquier posición. Juego limpio y partido en campo neutral no están modelados.

### 2.8 Incertidumbre de parámetros

Para separar la incertidumbre de parámetros del error de Monte Carlo se usó un bootstrap por bloques (Künsch, 1989; Efron, 1979):

- Se remuestrean bloques de cuatro jornadas consecutivas dentro de cada temporada, con reemplazo, manteniendo juntos los dos resultados de cada partido. Cada temporada conserva su número de bloques.
- Se hacen 2,000 reajustes del modelo completo, y los primeros 200 se simulan con 20,000 repeticiones cada uno.
- La varianza entre reajustes menos la varianza esperada por Monte Carlo da la componente de parámetros.

### 2.9 Localía

La comparación de localía es la diferencia media de goles local menos visitante sobre los 2,280 partidos de 2020-2021 a 2025-2026. Se usa un bootstrap por bloques de jornadas dentro de cada temporada, con 2,000 remuestreos e intervalo percentil del 95 %, y se repite con bloques de 2 y de 6 jornadas.

### 2.10 Herramientas

Python 3.14, pandas, numpy, scipy y matplotlib. Cada resultado tiene su script en `src/`, su salida en `outputs/tablas/` o `outputs/figuras/`, y su registro en `docs/bitacora.md`. Los cuadernos de Jupyter reproducen las etapas y están en `notebooks/`.

---

## 3. Resultados

### 3.1 Análisis descriptivo

**Temporadas.** Entre 2020-2021 y 2025-2026, los partidos de Primera tienen entre 2.50 y 2.70 goles por partido (media de 2.58 en el conjunto). El local marca 1.46 goles de media y el visitante 1.12. La victoria local es 45.0 %, el empate 26.6 % y la victoria visitante 28.4 %. En 2026-2027, con 99 partidos, la media es 3.01, pero la muestra es pequeña.

**Localía.** La diferencia media de goles local menos visitante es de **0.34 goles**, con intervalo al 95 % de **[0.28, 0.39]**. Ese intervalo no incluye cero, con bloques de 4, 2 y 6 jornadas. Por temporada, la diferencia va de 0.23 (2020-2021) a 0.45 (2025-2026), y en todas es positiva. Es una asociación observada, no causal.

**Tramos de minuto (2021-2022 a 2025-2026).** El tramo con más goles es el de 46 a 60 minutos (10.5 % de los goles locales y 8.0 % de los visitantes). Los goles en el minuto 90 o después son los menos frecuentes: 4.4 % de los locales y 3.6 % de los visitantes.

**Primer gol (2021-2022 a 2025-2026).** En los 1,764 partidos con algún gol, el equipo que marca primero gana el 68.2 %, empata el 20.5 % y pierde el 11.3 %. El equipo que recibe el primer gol gana el 11.3 %, empata el 20.5 % y pierde el 68.2 %. En ningún partido ambos equipos marcaron su primer gol en el mismo minuto. Los 136 partidos 0-0 de ese periodo quedan fuera de la tabla. El desglose por equipo y localía está en `outputs/tablas/desc_primer_gol.csv`.

**Tiros y goles.** La correlación entre tiros a puerta y goles del mismo equipo es de **0.57** (intervalo 95 %: 0.55 a 0.59; 2020-2021 a 2025-2026). Para tiros totales es 0.28 (0.25 a 0.31). La relación es creciente: los equipos con 0-2 tiros a puerta marcan 0.55 goles de media, con 3-4 marcan 1.13, con 5-6 marcan 1.65 y con 7 o más marcan 2.45. El intervalo se calcula remuestreando partidos completos, porque los dos equipos de un partido no son independientes.

**Puntos de 2026-2027.** Tras 10 jornadas: Barcelona 27, Atlético de Madrid 25 y Real Madrid 24 puntos.

![Goles totales por partido](../outputs/figuras/fig_goles_por_partido.png)

![Goles por tramo de minuto](../outputs/figuras/fig_goles_por_tramo_minuto.png)

![Tiros a puerta frente a goles](../outputs/figuras/fig_tiros_puerta_vs_goles.png)

![Puntos acumulados por jornada, 2026-2027](../outputs/figuras/fig_puntos_por_jornada_2026_27.png)

### 3.2 Modelo base y validación temporal

Con las temporadas 2020-2021 a 2025-2026 (2,280 partidos), las medias de liga son $\mu_L = 1.4592$ y $\mu_V = 1.1211$. La referencia de ascendidos tiene índices de ataque local 0.8213, defensa local 1.1121, ataque visitante 0.7690 y defensa visitante 1.2879. Los goles predichos coinciden con los observados en media (local 1.462 frente a 1.459; visitante 1.123 frente a 1.121), lo que es un control de consistencia y no una validación.

**Selección de la semivida (2024-2025).** El Brier fue de 0.590239 con 365 días, 0.588951 con 730, 0.588952 con 1,095 y 0.589698 sin ponderación. Se eligió 730 días. La diferencia entre 730 y 1,095 días es de 0.0000017, así que las opciones ponderadas son prácticamente equivalentes.

**Evaluación final (2025-2026, semivida 730).** Brier del modelo 0.5815 frente a 0.6331 de la referencia. Error absoluto medio de puntos por equipo: 6.48 frente a 11.97. Raíz del error cuadrático medio: 7.82 frente a 15.82. Con 365 días el Brier habría sido ligeramente menor (0.5810), pero no se usó para elegir; se reporta por transparencia.

### 3.3 Diagnóstico del supuesto de Poisson

El diagnóstico se hizo dentro de muestra, con las tasas de cada partido:

- **Bondad de ajuste marginal:** rechazada al 5 %. Local χ² = 28.55 (6 g.l.; p = 0.0001). Visitante χ² = 16.26 (6 g.l.; p = 0.012). El modelo sobrestima las colas de 5 o más goles: los locales marcaron 12 veces 6 o más goles, frente a 25.8 esperados.
- **Dispersión de Pearson condicional:** φ = 0.88 (local) y 0.90 (visitante). Hay subdispersión, en parte porque las tasas se estimaron con los mismos partidos.
- **Dispersión por equipo:** varía mucho. Granada (1.17) y Girona (1.14) están por encima de 1; Eibar (0.62), Betis (0.71) y Real Madrid (0.72), por debajo.
- **Marcadores:** 1-0 y 1-1 aparecen más de lo esperado; 0-0, 0-1 y 2-0 aparecen menos.
- **Dependencia residual entre equipos:** r = 0.088 (p < 0.0001).
- **Dixon-Coles:** ρ = −0.021, razón de verosimilitudes 0.58, p = 0.45. No hay evidencia de dependencia en marcadores bajos con la verosimilitud completa. Una primera versión sin normalización dio ρ = 0.25; era un artefacto de esa aproximación y se descartó.

**Decisión (B-016).** Se mantiene el modelo de Poisson independiente como modelo principal, porque su incumplimiento se documenta y se somete a sensibilidad. Las probabilidades son condicionales a este supuesto.

### 3.4 Pronóstico de campeonato (modelo principal)

Con 100,000 repeticiones, semilla 202627, Poisson independiente, semivida 730 días y n0 = 19.

| Equipo | P campeón | EE (pp) | Puntos esperados (P5–P95) |
|---|---|---|---|
| Barcelona | 69.3 % | 0.15 | 90.6 (81–100) |
| Real Madrid | 25.8 % | 0.14 | 85.2 (75–95) |
| Atlético de Madrid | 4.9 % | 0.07 | 78.1 (67–88) |
| Betis | 0.02 % | — | 64.2 (53–75) |
| Villarreal | 0.004 % | — | — |
| Sociedad | 0.003 % | — | — |

La suma de probabilidades es 100 %. El 98.3 % de las repeticiones tiene algún empate en puntos. En 74 repeticiones el sorteo decidió alguna posición, y en ninguna la del campeón.

**Descenso de los ascendidos (n0 = 19).** Málaga CF 80.3 %, Deportivo de La Coruña 21.9 % y Racing de Santander 37.6 %, como probabilidad de quedar entre los tres últimos. Este resultado no estaba en la primera versión del pronóstico; se obtuvo en la sensibilidad a n0 (sección 3.5).

### 3.5 Análisis de sensibilidad

**(a) Forma de la distribución de goles (Conway-Maxwell-Poisson con la misma media).** La CMP tiene un parámetro de forma ν: ν = 1 es la Poisson, ν > 1 da subdispersión. Se fijó la media de cada partido en la del modelo principal y se estimó ν por máxima verosimilitud ponderada: ν̂ = 1.32 (ΔlogL = +13.5 frente a Poisson). Sin ponderar, ν̂ = 1.24. La media ajustada coincide con la del modelo (error máximo 1.2 × 10⁻⁶). Con la misma semilla, la corrida Poisson reproduce el pronóstico principal sin diferencias.

| Equipo | Poisson | CMP (ν = 1.32) | Diferencia |
|---|---|---|---|
| Barcelona | 69.3 % | 71.2 % | +1.9 pp |
| Real Madrid | 25.8 % | 25.1 % | −0.7 pp |
| Atlético de Madrid | 4.9 % | 3.7 % | −1.1 pp |

La forma de la distribución cambia el título más que el error de Monte Carlo. Esto debe reportarse como límite. Como la prueba de razón de verosimilitudes no es exacta con pesos, ΔlogL es una comparación descriptiva.

**(b) Peso n0 de los ascendidos sin historia.** Se probaron n0 = 5, 10, 19, 40, 80 y 200.

- El título casi no cambia: Barcelona entre 69.2 % y 69.7 %, Real Madrid entre 25.6 % y 25.9 %, Atlético entre 4.7 % y 4.9 %.
- El descenso de los ascendidos sí cambia. Málaga CF pasa de 92.0 % (n0 = 5) a 69.6 % (n0 = 200). Deportivo pasa de 11.4 % a 30.9 %. Racing pasa de 40.6 % a 34.3 %.

Como n0 = 19 no tiene una justificación externa, el descenso de estos tres clubes debe presentarse como rango, no como cifra única.

**(c) Referencia de ascendidos (exclusión por turno).** Se excluyó cada temporada de ascenso, una por una, y se recalculó la referencia con las otras 12 entradas. El título cambia como máximo 0.2 pp (Barcelona entre 69.28 % y 69.46 %). El descenso de Málaga CF va de 77.2 % a 82.5 %; el de Racing, de 33.9 % a 39.8 %; el de Deportivo, de 18.9 % a 24.2 %. El cambio es de 2 a 4 pp, menor que el efecto de n0. Esto responde a que la referencia usa pocos clubes.

**(d) Incertidumbre de parámetros (bootstrap por bloques).** Con 2,000 reajustes y 200 simulaciones de 20,000 repeticiones:

| Equipo | P campeón, media (intervalo 95 %) | Desviación por parámetros |
|---|---|---|
| Barcelona | 67.7 % (43.4 – 87.7) | 12.0 pp |
| Real Madrid | 26.9 % (10.5 – 48.3) | 10.1 pp |
| Atlético de Madrid | 5.4 % (1.2 – 12.9) | 3.4 pp |

El error de Monte Carlo es de unos 0.3 pp en estos resultados. El intervalo es amplio, y cabe preguntarse si es un artefacto del método de bloques. Se comprobaron dos cosas:

- **Temporada 2026-2027 fija.** Si no se remuestrea la temporada actual, Barcelona tiene un intervalo de 46.3 % a 86.8 %, casi igual. La dispersión no viene de remuestrear los tres bloques de 2026-2027.
- **Tamaño de bloque.** Con bloques de 2 jornadas, Barcelona tiene 47.7 % a 86.1 %; con bloques de 6 jornadas, 45.7 % a 86.6 %. Los tres tamaños dan conclusiones iguales.

La amplitud, por tanto, no depende del tamaño de bloque. Es una estimación con el método de bloques. No se ha comparado con un método paramétrico.

**(e) Desempate oficial.** Con las mismas simulaciones de goles, cambiar el orden de desempate al del reglamento 2026-2027 cambia el título como máximo 0.002 pp, y cualquier posición como máximo 0.03 pp. La aproximación no afecta a los resultados.

### 3.6 Simulación de pretemporada

Como comparación adicional, se simularon los 380 partidos ida y vuelta, sin resultados fijos, con datos hasta 2025-2026. Los pesos se refieren al 1 de julio de 2026. Málaga CF, Racing y Deportivo no tienen partidos antes del corte: sus tasas salen solo de la referencia, por lo que sus resultados son iguales.

| Equipo | P campeón (pretemporada) | P campeón (pronóstico actual) | Puntos esperados (P5–P95) |
|---|---|---|---|
| Barcelona | 57.6 % | 69.3 % | 84.0 (72–95) |
| Real Madrid | 36.5 % | 25.8 % | 81.2 (69–93) |
| Atlético de Madrid | 4.7 % | 4.9 % | 70.9 (59–83) |

La pretemporada da más probabilidad a Real Madrid y menos a Barcelona que el pronóstico actual. La diferencia coincide con la inclusión de los 99 partidos de 2026-2027, pero no está descompuesta. Esta simulación se presenta por separado y no sustituye al pronóstico.

---

## 4. Límites del análisis

1. **Supuesto de Poisson.** El ajuste marginal se rechaza al 5 % y hay una dependencia residual pequeña. Las probabilidades son condicionales a este supuesto. La sensibilidad (a) muestra que el título de Barcelona puede moverse 2 pp por la forma de la distribución.
2. **Tasas constantes.** Dentro de cada simulación las tasas son fijas. No se modelan cambios de plantilla, lesiones, decisiones técnicas ni sanciones futuras.
3. **Ascendidos.** La referencia se construye con 15 entradas de cinco temporadas. El valor n0 = 19 es una elección y el descenso de tres clubes depende de ella.
4. **Incertidumbre de parámetros.** El bootstrap por bloques da un intervalo amplio para el título. Su amplitud no depende del tamaño de bloque, pero no se ha comparado con un método paramétrico.
5. **Desempate.** Juego limpio y partido en campo neutral no están modelados. El efecto medido de la aproximación es despreciable.
6. **Datos parciales de 2026-2027.** Solo 99 de 380 partidos. El pronóstico usa esos partidos con la misma ponderación temporal que el resto de datos.
7. **Datos fuera del alcance.** Los resultados posteriores al 26 de octubre de 2026 no se usaron, como indica el informe.
8. **Minutos de gol.** Football-Data no los publica. Los dos partidos corregidos se verificaron con fuentes de prensa, no con una fuente oficial.
9. **Asociaciones, no causas.** Los resultados de localía, tiros y primer gol son asociaciones observadas. Los dos registros de un partido no son independientes; los intervalos lo tienen en cuenta cuando se indica.

---

## 5. Conclusiones

1. **Probabilidades de título.** Con el modelo principal, Barcelona tiene 69.3 % de probabilidad de ser campeón, Real Madrid 25.8 % y Atlético de Madrid 4.9 %. El resto tiene probabilidades despreciables. Con otros supuestos razonables (forma de la distribución de goles, peso de ascendidos, desempate) el orden de los tres primeros no cambia, pero la probabilidad de Barcelona varía entre 69 % y 71 % en la mayoría de los escenarios puntuales. La incertidumbre por estimación de parámetros es mayor: el intervalo de Barcelona va de 43 % a 88 %.
2. **Descenso.** Los tres recién ascendidos son los candidatos más probables a descender: Málaga CF 80 %, Deportivo 22 % y Racing 38 % con n0 = 19. Su probabilidad depende del peso asignado a la referencia y debe reportarse como rango.
3. **Modelo de goles.** Los datos muestran subdispersión moderada respecto de la Poisson. En la sensibilidad (a), la distribución más concentrada (ν̂ = 1.32) aumenta la probabilidad de Barcelona en 1.9 pp. Esto no cambia la conclusión principal, pero sí su magnitud.
4. **Rendimiento histórico.** Los locales marcan más que los visitantes en todas las temporadas (0.34 goles de diferencia, intervalo [0.28, 0.39]). Tras recibir el primer gol, la victoria es muy poco probable (11 %); quien marca primero gana en 68 % de los casos.
5. **Tiros.** Los tiros a puerta están relacionados con los goles (r = 0.57), mucho más que los tiros totales (r = 0.28).

---

## Referencias

Athletic Club. (2026, 23 de junio). *Definidos los 20 equipos de LaLiga 2026/27*. https://www.athletic-club.eus/noticias/2026/06/23/definidos-los-20-equipos-de-laliga-2026-27

Dixon, M. J., & Coles, S. G. (1997). Modelling association football scores and inefficiencies in the football betting market. *Journal of the Royal Statistical Society: Series C (Applied Statistics)*, 46(2), 265–280. https://doi.org/10.1111/1467-9876.00065

Efron, B. (1979). Bootstrap methods: Another look at the jackknife. *The Annals of Statistics*, 7(1), 1–26. https://doi.org/10.1214/aos/1176344552

Conway, R. W., & Maxwell, W. L. (1962). A queuing model with state dependent service rates. *Journal of Industrial Engineering*, 12, 132–136.

Football-Data. (s. f.-a). *Notes for Football Data*. https://www.football-data.co.uk/notes.txt

Football-Data. (s. f.-b). *Spain football results and betting odds*. https://www.football-data.co.uk/spainm.php

Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics*, 17(3), 1217–1241.

LALIGA. (2026, 28 de julio). *LALIGA da la bienvenida a los siete clubes ascendidos para la temporada 2026/27*. https://www.laliga.com/noticias/laliga-da-la-bienvenida-a-los-siete-clubes-ascendidos-para-la-temporada-2026-27

National Institute of Standards and Technology. (s. f.). *Poisson distribution*. En *NIST/SEMATECH e-Handbook of Statistical Methods*. https://www.itl.nist.gov/div898/handbook/eda/section3/eda366j.htm

Owen, A. B. (2013). *Monte Carlo theory, methods and examples*. https://artowen.su.domains/mc/

Real Federación Española de Fútbol. (2026). *Normas reguladoras y bases de competición de los campeonatos nacionales de Liga de Primera y Segunda División, temporada 2026-2027*. https://rfef.es/sites/default/files/2026-06/1._CNL_Primera_y_Segunda_Division.pdf

---

## Anexo: reproducibilidad

| Parte | Script | Salidas | Cuaderno | Registro |
|---|---|---|---|---|
| Depuración | `src/controles_depuracion.py` | `outputs/tablas/controles_depuracion.csv` | `notebooks/depuracion_datos.ipynb` | B-001 a B-011 |
| Modelo base | `src/modelo_base.py` | `outputs/tablas/parametros_modelo_base.csv` | `notebooks/modelo_base.ipynb` | B-012, B-013 |
| Validación | `src/validacion_temporal.py` | `outputs/tablas/validacion_*.csv` | `notebooks/validacion_temporal.ipynb` | B-014 |
| Diagnóstico | `src/diagnostico_modelo.py` | `outputs/tablas/diagnostico_*.csv` | `notebooks/diagnostico_modelo.ipynb` | B-015, B-016 |
| Monte Carlo | `src/simulacion.py` | `outputs/tablas/montecarlo_2026-27_*.csv` | `notebooks/simulacion_montecarlo.ipynb` | B-017, B-018 |
| Sensibilidad (a, b, c) | `src/sensibilidad_cmp.py`, `src/sensibilidad_n0.py`, `src/bootstrap_parametros.py` | `outputs/tablas/sensibilidad_*.csv`, `bootstrap_*.csv` | `notebooks/sensibilidad_montecarlo.ipynb` | B-019 a B-023 |
| Descriptivo | `src/descriptivo.py` | `outputs/tablas/desc_*.csv`, `outputs/figuras/` | `notebooks/descriptivo.ipynb` | B-024 |
| Localía | `src/localia.py` | `outputs/tablas/localia_diferencia.csv` | `notebooks/localia.ipynb` | B-025 |
| Sensibilidad de bloque | `src/bootstrap_parametros.py` (bloque 2 y 6) | `outputs/tablas/bootstrap_*_bloque*.csv` | — | B-026 |
| Referencia de ascendidos | `src/sensibilidad_referencia.py` | `outputs/tablas/sensibilidad_referencia_resumen.csv` | `notebooks/sensibilidad_referencia.ipynb` | B-027 |
| Pretemporada | `src/pretemporada.py` | `outputs/tablas/pretemporada_*.csv` | `notebooks/pretemporada.ipynb` | B-028 |
| Desempate | `src/desempate_oficial.py` | `outputs/tablas/desempate_oficial_comparacion.csv` | `notebooks/desempate_oficial.ipynb` | B-029, B-030 |

Semillas: Monte Carlo 202627; bootstrap 202628; simulación del bootstrap 202629; bootstrap de localía 202630.
