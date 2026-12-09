# Bitácora de cambios a los datos

Formato por entrada: valor anterior, valor corregido, evidencia, estado.
Procedimiento según el informe (sección "Preparación y depuración", puntos 1 y 4): trabajar sobre copias, contrastar los registros dudosos con la fuente original y conservar el valor anterior.

---

## B-001 · SP1-season-22-23.csv · Almería–Betis (11/02/2023)
- **Campo:** HomeGoalMin / AwayGoalMin
- **Valor anterior:** local `5;41;69` · visitante `26;61`
- **Valor propuesto:** local `26;61` · visitante `5;41;69`
- **Evidencia:** marcador final 2-3 (FTHG=2, FTAG=3). La lista local tenía 3 minutos y la visitante 2, lo contrario del marcador. Verificado con fuentes externas: Almería marcó en los minutos 26/27 y 61-64; Betis en 6, 42 y 70 (LaLiga, Football Web Pages, Sports Mole, WorldSoccerTalk, vía búsqueda web). Los minutos de Almería son los que el archivo tenía en `AwayGoalMin`, así que las columnas están intercambiadas.
- **Evidencia adicional (Football-Data, `SP1.csv` descargado 08/12/2026):** marcador 2-3 y HT 1-2 coinciden. Las notas de columnas (`notes.txt`) no incluyen minutos de gol, así que los minutos solo se verifican con fuentes de prensa.
- **Estado:** VERIFICADO. Marcador confirmado con Football-Data; minutos confirmados con fuentes externas. Aplicado solo en la copia `data/interim/SP1-season-22-23.csv`. El original se mantiene intacto.

## B-002 · SP1-season-22-23.csv · Restauración del original
- **Acción:** se restauró el archivo original desde el respaldo `scratch_sp1/backup_SP1-season-22-23.csv`. Verificado con `cmp`: idéntico.
- **Motivo:** el informe prohíbe modificar los originales; la corrección de B-001 todavía no está verificada.

## B-003 · SP1-season-22-23.csv · Espanyol–Sociedad (13/02/2023)
- **Campo:** HomeGoalMin / AwayGoalMin
- **Valor anterior:** local `23;51;63` · visitante `74;87`
- **Valor propuesto:** local `74;87` · visitante `23;51;63`
- **Evidencia:** marcador final 2-3. Verificado con fuentes externas (ESPN, búsqueda web): Espanyol marcó en los minutos 74 (Darder) y 87 (Oliván); Sociedad en 23 (Kubo), 51 (Sørloth) y 63 (autogol de Cabrera, que cuenta para Sociedad). Las columnas estaban intercambiadas.
- **Evidencia adicional (Football-Data):** marcador 2-3 y HT 0-1 coinciden. Minutos confirmados solo con fuentes externas (Football-Data no publica minutos).
- **Estado:** VERIFICADO. Aplicado solo en `data/interim/SP1-season-22-23.csv`.

## B-006 · Contraste de la temporada 2022-23 con Football-Data
- **Acción:** comparación de las 380 filas del original con `SP1.csv` de Football-Data por fecha, local y visitante.
- **Resultado:** 380/380 partidos cruzan. Cero diferencias en FTHG, FTAG, FTR, HTHG, HTAG, HTR, HS, AS, HST, AST, HF, AF, HC, AC, HY, AY, HR y AR.
- **Conclusión:** los marcadores y las estadísticas del archivo coinciden con la fuente original. Las únicas incidencias de esa temporada son los dos minutos de gol de B-001 y B-003.
- **Estado:** REGISTRADO. No requiere cambios.

## B-004 · SP1-season-26-27.csv · Columna Jornada añadida
- **Campo nuevo:** `Jornada`, insertado entre `HTR` y `HxG`. Mismo orden relativo que en los históricos.
- **Fuente:** `data/external/laliga_2026_2027_jornadas_1_10.csv` (calendario oficial, jornadas 1-10).
- **Cruce:** 99/99 partidos cruzan por local, visitante, fecha y marcador final. 0 sin cruzar.
- **Distribución:** jornadas 1-7, 9 y 10 con 10 partidos; jornada 8 con 9 (Rayo Vallecano–Athletic Club pendiente, fecha 09/12/2026).
- **Estado:** CORREGIDO. El original se restauró desde `scratch_sp1/backup_SP1-season-26-27.csv` (verificado con `cmp`: idéntico). La columna Jornada ahora está solo en la copia de trabajo `data/interim/SP1-season-26-27.csv`, que cumple el procedimiento del informe.
- **Nota:** el original se modificó brevemente por petición explícita del usuario y luego se restauró. Queda registrado como desviación temporal.

## B-005 · Calendario oficial · Partido pendiente
- **Partido:** Rayo Vallecano – Athletic Club, jornada 8, fecha 09/12/2026, estado Pendiente.
- **Tratamiento:** no está entre los 99 jugados (corte 26/10/2026). Forma parte de los 281 pares pendientes a simular.

---

## B-007 · Unificación de nombres de clubes (copias normalizadas)
- **Regla:** informe, sección "Preparación y depuración", punto 1.
- **Cambios:** `Malaga`→`Málaga CF`, `Santander`→`Racing de Santander`, `La Coruna`→`Deportivo de La Coruña`.
- **Alcance:** 30 celdas de `HomeTeam`/`AwayTeam` en 2026-27. Ninguna en las seis temporadas históricas, que ya usaban nombres consistentes.
- **Control:** los 20 clubes de 2026-27 coinciden con los nombres de las temporadas anteriores. No se usó el nombre "Racing de Ferrol".
- **Estado:** APLICADO en `data/interim/normalizado/` y en el archivo integrado.

## B-008 · Fechas a formato único yyyy-mm-dd (copias normalizadas)
- **Regla:** informe, punto 2 (fechas con formato explícito).
- **Cambios:** 99 fechas de 2026-27 pasaron de `dd/mm/yyyy` a `yyyy-mm-dd`. Las 2.280 históricas ya estaban en `yyyy-mm-dd` y no cambiaron.
- **Control:** la conversión no genera fechas inválidas y la fecha de corte sigue siendo 2026-10-26.
- **Estado:** APLICADO en copias.

## B-009 · Columnas de identificación y clave (copias normalizadas)
- **Regla:** informe, punto 1 (añadir Temporada, División y Archivo de origen antes de integrar) y punto 3 (clave División, Temporada, HomeTeam, AwayTeam).
- **Columnas nuevas:** `Temporada`, `Division` (valor "Primera", a partir del prefijo SP1), `Archivo_origen` y `Clave` = `SP1|Temporada|HomeTeam|AwayTeam`.
- **Control:** 0 claves duplicadas en las 2.379 filas, global y por temporada.
- **Integración:** `data/interim/partidos_SP1_2020-2027_normalizado.csv`, 2.379 filas y 30 columnas, ordenado por fecha real.
- **Fuentes usadas:** originales para 2020-21, 2021-22, 2023-24, 2024-25 y 2025-26. Para 2022-23 se usó la copia con la corrección de minutos (B-001, B-003). Para 2026-27 se usó la copia con la columna Jornada (B-004).
- **Estado:** APLICADO en copias.

## B-010 · Controles de depuración (sin cambios a los datos)
- **Código:** `src/controles_depuracion.py`. Resumen en `outputs/tablas/controles_depuracion.csv`.
- **Entrada:** `data/interim/partidos_SP1_2020-2027_normalizado.csv` (2.379 filas).
- **Resultado:**
  - Sin duplicados (claves ni filas completas).
  - Sin valores negativos ni no numéricos en las 16 columnas de conteo.
  - FTR y HTR coherentes con los marcadores en todas las filas.
  - Ningún descanso supera el marcador final.
  - Ningún tiro a puerta supera los tiros totales.
  - Minutos de gol cuadran con los goles en todas las filas, incluidas las dos corregidas (B-001 y B-003).
  - Sin faltantes en campos clave ni fechas inválidas.
  - Ningún partido posterior al corte 26/10/2026.
  - Todas las jornadas históricas tienen 10 partidos y 20 equipos.
  - 20 equipos por temporada.
- **Excepción esperada:** la jornada 8 de 2026-27 tiene 9 partidos por el Rayo Vallecano–Athletic Club pendiente (09/12/2026).
- **Vacíos en goles de minuto:** 545 locales y 769 visitantes. No son faltantes: significan 0 goles. No se imputó nada.
- **Estado:** REGISTRADO. No requiere cambios.

## B-012 · Decisión metodológica: referencia de equipos ascendidos
- **Regla principal:** todas las entradas de equipos que aparecen en una temporada de 2021-22 a 2025-26 sin haber estado en la temporada anterior del archivo. Son 15 entradas: 2021-22 (Espanyol, Mallorca, Vallecano), 2022-23 (Almería, Girona, Valladolid), 2023-24 (Alavés, Granada, Las Palmas), 2024-25 (Espanyol, Leganés, Valladolid), 2025-26 (Elche, Levante, Oviedo). Espanyol y Valladolid aparecen dos veces.
- **Fundamento:** definición literal del informe (sección "Tratamiento de los equipos ascendidos").
- **Sensibilidad:** solo recién ascendidos sin temporada previa en el archivo, y exclusión por turno de cada temporada de ascensos, como pide el informe.
- **Reingresos:** para estimar su tasa se usa la temporada de regreso, no la primera del archivo.
- **Equipos que reciben la referencia:** Málaga CF, Racing de Santander y Deportivo de La Coruña, sin historial en Primera dentro de los datos.
- **Estado:** DECIDIDO por el usuario. Se aplica en el modelado, no en la depuración.

## B-013 · Modelo base de goles (sin cambios a los datos)
- **Código:** `src/modelo_base.py`. Cuaderno: `notebooks/modelo_base.ipynb`, ejecutado sin errores. Parámetros: `outputs/tablas/parametros_modelo_base.csv`.
- **Entrenamiento:** temporadas 2020-21 a 2025-26, 2.280 partidos. Sin ponderación temporal (se elige en la validación). Los partidos de 2026-27 no entran en el ajuste.
- **Parámetros de liga:** μL = 1.4592 y μV = 1.1211.
- **Índices:** A_L y D_V normalizados con μL; D_L y A_V con μV, tal como indica el informe. Control: promedio ponderado por partidos de cada índice = 1.0.
- **Referencia de ascendidos:** índices de cada entrada de B-012 en su temporada de entrada, promediados con igual peso. Promedio: A_L 0.8213, D_L 1.1121, A_V 0.7690, D_V 1.2879. Se asigna a Málaga CF, Racing de Santander y Deportivo de La Coruña.
- **Diagnóstico de consistencia:** goles locales observados 1.459 y predichos 1.462; visitantes 1.121 y 1.123. No es validación.
- **Estado:** REGISTRADO. Pendiente la validación temporal.

## B-014 · Validación temporal del modelo base (sin cambios a los datos)
- **Código:** `src/validacion_temporal.py`. Cuaderno: `notebooks/validacion_temporal.ipynb`, ejecutado sin errores.
- **Protocolo:** selección de la semivida con entrenamiento hasta 2023-24 y predicción de 2024-25. Evaluación final con entrenamiento hasta 2024-25 y predicción de 2025-26, una sola vez.
- **Métricas:** Brier por partido (suma sobre local, empate y visitante); error de puntos por equipo (MAE y RMSE). Referencia: Poisson con medias de liga.
- **Selección 2024-25 (Brier del modelo, sin redondear):** 365 días 0.590239; 730 días 0.588951; 1.095 días 0.588952; sin ponderar 0.589698. Elegida: 730 días, por ser la menor.
- **Interpretación de la elección:** la diferencia entre 730 y 1.095 días es de 0.0000017. Las opciones ponderadas son prácticamente equivalentes. Es una incertidumbre de la elección, no un resultado sobre la ponderación.
- **Evaluación final 2025-26 (730 días):** Brier modelo 0.5815 frente a referencia 0.6331. MAE de puntos 6.48 frente a 11.97. RMSE 7.82 frente a 15.82.
- **Informativo, no usado para elegir:** en 2025-26, 365 días habría dado un Brier ligeramente menor (0.5810). Se reporta para transparencia.
- **Equipos sin historia:** Leganés en 2024-25 y Oviedo en 2025-26, con la referencia de ascendidos disponible en cada corte. En cada caso se usaron solo entradas anteriores a la temporada evaluada.
- **Salidas:** `outputs/tablas/validacion_seleccion_2024-25.csv`, `validacion_final_2025-26_todas.csv` y `validacion_final_2025-26_puntos_equipo.csv`.
- **Estado:** REGISTRADO.

## B-015 · Diagnóstico del modelo de goles (sin cambios a los datos)
- **Código:** `src/diagnostico_modelo.py`. Cuaderno: `notebooks/diagnostico_modelo.ipynb`, ejecutado sin errores. Salidas en `outputs/tablas/diagnostico_*.csv`.
- **Modelo diagnosticado:** ponderación de 730 días (B-014), entrenado con 2020-21 a 2025-26, fecha de referencia 1/7/2026. Dentro de muestra.
- **Bondad de ajuste marginal (condicional a λ por partido):** rechazada al 5 % en ambos lados. Local χ² = 28.55, gl = 6, p = 0.0001. Visitante χ² = 16.26, gl = 6, p = 0.012. Desviación: 0 goles subestimados, 1 gol sobreestimado, colas de 5 o más goles sobreestimadas (local: 12 observados frente a 25.8 esperados en 6+).
- **Dispersión de Pearson condicional:** φ = 0.88 (local) y 0.90 (visitante). Subdispersión, en parte por estimar las tasas con los mismos partidos.
- **Dispersión por equipo:** varía mucho entre clubes. Granada 1.17 y Girona 1.14, por encima de 1; Eibar 0.62, Betis 0.71 y Real Madrid 0.72, por debajo.
- **Marcadores:** 1-0 y 1-1 por encima de lo esperado; 0-0, 0-1 y 2-0 por debajo.
- **Dependencia residual entre equipos:** r = 0.088, p < 0.0001. Dependencia dentro del partido no capturada por las tasas de equipo.
- **Dixon-Coles (verosimilitud completa normalizada):** ρ = −0.021, LR = 0.58, p = 0.45. No hay evidencia de dependencia en marcadores bajos.
- **Corrección de un error previo:** una primera versión sin normalización dio ρ = 0.25 con LR = 78. Era un artefacto de esa aproximación y se descartó. El resultado de referencia es el de verosimilitud completa.
- **Estado:** DIAGNOSTICADO. El ajuste Poisson no se cumple al 5 %. Decisión pendiente sobre la revisión del modelo antes de probabilidades definitivas (ver conversación).

## B-016 · Decisión: mantener Poisson como modelo principal (sin cambios a los datos)
- **Decisión del usuario:** mantener el modelo de Poisson independiente como modelo principal para el pronóstico, documentando el incumplimiento del supuesto como límite del análisis (B-015).
- **Consecuencia:** el análisis de sensibilidad es obligatorio. Hay que medir cuánto cambian las probabilidades de título y las distribuciones de puntos si la distribución marginal de goles cambia su forma. Opción de referencia para esa sensibilidad: Conway-Maxwell-Poisson, con la misma media.
- **Límite que debe aparecer en el informe:** las probabilidades son condicionales al supuesto Poisson independiente. El incumplimiento de bondad de ajuste y la dependencia residual de r = 0.09 se reportan junto a los resultados, no se ocultan.
- **Estado:** DECIDIDO. Pendiente la simulación Monte Carlo y el análisis de sensibilidad.

## B-017 · Simulación Monte Carlo: decisiones de implementación (sin cambios a los datos)
- **Código:** `src/simulacion.py`. Cuaderno: `notebooks/simulacion_montecarlo.ipynb`, ejecutado sin errores.
- **Corte y datos:** tasas ajustadas con todos los partidos hasta el 26/10/2026, incluidos los 99 de 2026-27, con ponderación de 730 días referida al corte (el informe pide "la misma ponderación temporal" para el pronóstico actualizado).
- **Ascendidos sin historia (Málaga CF, Racing, Deportivo):** tasa a posteriori = (n0 · referencia + datos ponderados) / (n0 + peso de datos), con n0 = 19 partidos equivalentes por condición. Con los 10 partidos de cada uno, el peso de datos es ≈ 9.6. n0 = 19 es una elección mía, no del informe, y debe probarse en sensibilidad.
- **Partidos:** 99 jugados fijos y 281 pendientes simulados, a partir de los 380 pares ordenados. No se usa el calendario de las jornadas 11 a 38.
- **Desempates:** puntos; dentro de cada grupo empatado, mini-liga (puntos, diferencia y goles a favor entre ellos); después diferencia y goles a favor totales; por último, sorteo uniforme. La mini-liga se aplica una sola vez. El reglamento la repite entre los que sigan empatados. Es una aproximación y debe reportarse como tal.
- **Verificación de desempates:** dos casos hechos a mano (tres equipos empatados con mini-liga, y dos equipos empatados con enfrentamiento directo) dan el orden esperado.
- **Corrección de nombres:** en `src/modelo_base.py`, las claves de los ascendidos usaban nombres del archivo original (`Malaga`, `Racing Santander`). Ahora usan los nombres oficiales de la base normalizada (B-007). Sin esta corrección los tres clubes tenían 0 partidos de 2026-27. Los parámetros de B-013 se regeneraron con los nombres corregidos. La validación de B-014 y el diagnóstico de B-015 no cambian, porque ningún ascendido de 2026-27 entra en esas pruebas.
- **Semilla:** 202627, con `numpy.random.default_rng`.
- **Estado:** REGISTRADO.

## B-018 · Resultados de la simulación (100,000 repeticiones)
- **Salidas:** `outputs/tablas/montecarlo_2026-27_resumen.csv`, `montecarlo_2026-27_posiciones.csv` y `montecarlo_2026-27_meta.csv`.
- **Probabilidad de campeón:** Barcelona 69.3 % (EE 0.15 pp), Real Madrid 25.8 % (EE 0.14 pp), Atlético de Madrid 4.9 % (EE 0.07 pp), Betis 0.02 %, Villarreal 0.004 %, Sociedad 0.003 %. Suma: 100 %.
- **Puntos finales esperados:** Barcelona 90.6 (P5–P95: 81–100), Real Madrid 85.2 (75–95), Atlético 78.1 (67–88), Betis 64.2 (53–75).
- **Descenso y resto:** sin cuantificar en este paso. La distribución de posiciones está en el archivo de posiciones.
- **Desempates:** 98.3 % de las simulaciones tienen algún empate en puntos. 74 simulaciones dependieron del sorteo en alguna posición, y ninguna en la del campeón.
- **Límite:** resultados condicionales al supuesto Poisson independiente (B-016) y a n0 = 19 para los ascendidos. Falta el análisis de sensibilidad (distribución alternativa de goles y n0) y la incertidumbre de parámetros por bootstrap.
- **Estado:** REGISTRADO. Pendiente la sensibilidad.

## B-011 · Cuaderno de depuración (sin cambios a los datos)
- **Archivo:** `notebooks/depuracion_datos.ipynb`, ejecutado de principio a fin sin errores.
- **Contenido:** fecha de corte (26/10/2026), versiones de Python 3.14.2, pandas 2.3.3, numpy 2.3.4 y scipy 1.18.1, sumas SHA-256 de los archivos de entrada, fuente de cada temporada y resultado de los controles de `src/controles_depuracion.py`.
- **Semilla declarada:** 202627, sin uso en esta etapa porque no hay azar.
- **Estado:** REGISTRADO.

## B-019 · Sensibilidad (a): Conway-Maxwell-Poisson con la misma media (sin cambios a los datos)
- **Código:** `src/sensibilidad_cmp.py`. `src/simulacion.py` gana un parámetro opcional `muestreo` (por defecto `None`, Poisson). Sin ese parámetro, el resultado es idéntico al de B-018.
- **Distribución:** CMP(λ', ν), P(Y=y) ∝ λ'^y / (y!)^ν. ν = 1 es Poisson. Para cada partido se busca λ' tal que la media sea la del modelo principal. Solo cambia la forma de la distribución; las tasas no cambian.
- **Estimación de ν:** máxima verosimilitud ponderada, con los mismos 4 758 goles observados (todos los partidos hasta el corte), los mismos pesos de 730 días y las mismas medias del modelo principal.
- **Resultado:** ν = 1.323 (ponderado), ΔlogL = +13.5 frente a Poisson. Sin ponderar: ν = 1.238, ΔlogL = +18.7. ν > 1 indica subdispersión, en línea con φ ≈ 0.88–0.90 de B-015. El modelo CMP ajusta mejor que la Poisson, pero no se hizo prueba formal porque los pesos no permiten una razón de verosimilitudes exacta.
- **Controles:** (i) la media de la CMP ajustada coincide con la del modelo, con error máximo de 1.2 × 10⁻⁶; (ii) la corrida Poisson con la misma semilla reproduce B-018 sin diferencias (P_campeón y puntos esperados); (iii) la media simulada de goles en 20 000 muestras coincide con la del modelo, con máximo de 0.027 goles por partido. Ese valor es consistente con el error estándar de la media por partido y con el máximo sobre 281 partidos.

| Equipo | P campeón Poisson | P campeón CMP (ν = 1.32) | Diferencia | Puntos esperados Poisson → CMP |
|---|---|---|---|---|
| Barcelona | 69.3 % (EE 0.15 pp) | 71.2 % (EE 0.14 pp) | +1.9 pp | 90.6 → 92.2 |
| Real Madrid | 25.8 % | 25.1 % | −0.7 pp | 85.2 → 86.7 |
| Atlético de Madrid | 4.9 % | 3.7 % | −1.1 pp | 78.1 → 79.1 |
| Resto | ≤ 0.02 % | ≤ 0.02 % | ≈ 0 | — |

- **Lectura:** la distribución de goles cambia el resultado en 1–2 puntos porcentuales, más que el error de Monte Carlo (≈ 0.15 pp). El orden de los tres primeros no cambia. El cambio es mayor que la incertidumbre de simulación, así que el supuesto Poisson importa para las probabilidades de título. El informe debe presentar esta diferencia como límite.
- **Salidas:** `outputs/tablas/sensibilidad_cmp_resumen.csv` y `outputs/tablas/sensibilidad_cmp_meta.csv`.
- **Estado:** REGISTRADO. Pendiente (b), n0, y (c), bootstrap.

## B-020 · Sensibilidad (b): valor de n0 para los ascendidos sin historia (sin cambios a los datos)
- **Código:** `src/sensibilidad_n0.py`. Valores probados: n0 = 5, 10, 19 (base), 40, 80 y 200. Modelo principal (Poisson independiente), semilla 202627 y 100,000 simulaciones en todas las corridas.
- **Control:** la corrida con n0 = 19 reproduce B-018 (Barcelona 69.3 %).
- **Efecto sobre el título:** casi nulo. Barcelona entre 69.2 % y 69.7 %; Real Madrid entre 25.6 % y 25.9 %; Atlético entre 4.7 % y 4.9 %. El campeón no depende de n0 a la precisión del análisis.
- **Efecto sobre el descenso de los ascendidos:** grande. B-018 no lo había cuantificado; aquí queda por primera vez. Probabilidad de quedar entre los tres últimos:

| n0 | Málaga CF | Racing de Santander | Deportivo de La Coruña |
|---|---|---|---|
| 5 | 92.0 % | 40.6 % | 11.4 % |
| 10 | 86.0 % | 39.3 % | 16.9 % |
| 19 (base) | 80.3 % | 37.6 % | 21.9 % |
| 40 | 74.6 % | 35.7 % | 26.6 % |
| 80 | 71.8 % | 34.8 % | 29.2 % |
| 200 | 69.6 % | 34.3 % | 30.9 % |

- **Puntos esperados:** Málaga 28.2 (n0 = 5) a 33.7 (n0 = 200); Deportivo 44.5 (n0 = 5) a 39.9 (n0 = 200). Racing cambia poco (38.3 a 39.5).
- **Lectura:** n0 = 19 es una elección mía y no es neutral para el descenso. Con n0 bajo, los ascendidos siguen más sus propios resultados de 2026-27 (diez partidos cada uno); con n0 alto, se acercan a la referencia de ascendidos. El descenso de Málaga y Deportivo cambia en unos 20 puntos porcentuales dentro de este rango. Eso debe reportarse como límite. Sin una razón externa para elegir n0, el informe debe presentar el rango, no un solo valor.
- **Salidas:** `outputs/tablas/sensibilidad_n0_resumen.csv`.
- **Estado:** REGISTRADO. Pendiente (c), bootstrap.

## B-021 · Sensibilidad (c): incertidumbre de parámetros por bootstrap (sin cambios a los datos)
- **Código:** `src/bootstrap_parametros.py`. Remuestreo por bloques de 4 jornadas, dentro de cada temporada, con reemplazo. Cada temporada conserva su número de bloques. Se hacen 2000 reajustes del modelo completo (semilla 202628). Los primeros 200 se simulan con 20,000 repeticiones cada uno (semilla 202629 + b). Los 99 partidos jugados quedan fijos. Sin reintentos por tasa no finita.
- **Salidas:** `outputs/tablas/bootstrap_resumen.csv`, `bootstrap_replicas.csv`, `bootstrap_tasas.csv`, `bootstrap_meta.csv`. Log de avance: `outputs/bootstrap_log.txt`.
- **Resultado (media de los 200 reajustes y percentiles 2.5–97.5):**

| Equipo | P campeón media | Intervalo 95 % | sd parámetros | sd Monte Carlo | Puntos esperados (intervalo) |
|---|---|---|---|---|---|
| Barcelona | 67.7 % | 43.4 – 87.7 % | 12.0 pp | 0.32 pp | 90.2 (86.4 – 94.0) |
| Real Madrid | 26.9 % | 10.5 – 48.3 % | 10.1 pp | 0.31 pp | 85.0 (81.5 – 88.0) |
| Atlético de Madrid | 5.4 % | 1.2 – 12.9 % | 3.4 pp | 0.16 pp | 77.8 (73.6 – 81.5) |

- **Descenso (media, intervalo 95 %):** Málaga CF 78.5 % (67.8 – 86.9); Racing 35.4 % (23.4 – 46.5); Deportivo 21.6 % (9.8 – 34.4). Los demás equipos, por debajo del 30 %, con alta incertidumbre.
- **Lectura preliminar:** el error de Monte Carlo es ≈ 0.3 pp, como se esperaba. La variación entre reajustes es ≈ 12 pp para Barcelona, muy por encima de la de B-018 (EE 0.15 pp) y de la sensibilidad a la forma de la distribución (B-019, 1.9 pp). La media de los reajustes (67.7 %) queda cerca del resultado base (69.3 %).
- **Duda sobre el método, pendiente de diagnóstico:** la temporada 2026-27 solo tiene 3 bloques (jornadas 1–4, 5–8 y 9–10), y su peso es casi 1 con semivida de 730 días. Al remuestrear con reemplazo esos 3 bloques, algunos reajustes repiten un bloque y otros lo omiten, así que la información reciente cambia mucho entre reajustes. La dispersión grande podría venir de ese remuestreo y no de la incertidumbre real de los parámetros. No se ha probado. La prueba propuesta: repetir el bootstrap manteniendo fija la temporada 2026-27 y remuestreando solo las seis temporadas históricas.
- **Estado:** REGISTRADO CON ALERTA. No usar el intervalo de B-021 como resultado final hasta resolver la duda anterior.

## B-022 · Diagnóstico del bootstrap (B-021): temporada 2026-27 fija (sin cambios a los datos)
- **Hipótesis probada:** la dispersión de B-021 se debía al remuestreo de los 3 bloques de 2026-27.
- **Cambio en el método:** igual que B-021, pero 2026-27 se copia completa en cada remuestreo. Solo se remuestrean las seis temporadas históricas. Misma semilla de bootstrap, mismos 2000 reajustes y 200 simulaciones de 20,000. Código: `src/bootstrap_parametros.py` con `fijar_2026=True`. Salidas con sufijo `_diag_2026fija`. Log: `outputs/bootstrap_diag_log.txt`.
- **Resultado:**

| Equipo | P campeón B-021 (remuestreo 2026-27) | P campeón B-022 (2026-27 fija) | sd parámetros B-021 → B-022 |
|---|---|---|---|
| Barcelona | 67.7 % (43.4 – 87.7) | 67.5 % (46.3 – 86.8) | 12.0 → 11.0 pp |
| Real Madrid | 26.9 % (10.5 – 48.3) | 27.2 % (10.4 – 46.1) | 10.1 → 9.9 pp |
| Atlético de Madrid | 5.4 % (1.2 – 12.9) | 5.3 % (1.7 – 11.7) | 3.4 → 2.7 pp |

- **Conclusión:** la hipótesis no se sostiene. La variación sigue casi igual sin remuestrear 2026-27. El remuestreo de bloques de 2026-27 no es la causa principal.
- **Lectura:** la dispersión viene de la incertidumbre de las seis temporadas históricas. Con unos 114 partidos por equipo y condición (19 por temporada, 6 temporadas), cada tasa tiene error relativo del orden de 8 a 10 %, y eso se propaga a la probabilidad de título. Esta cifra es una estimación de orden de magnitud, no un cálculo hecho en el análisis. Es coherente con la estimación de Poisson, pero el remuestreo por bloques dentro de temporada puede sobrestimarla al repetir y omitir bloques. No se ha comprobado con un método alternativo.
- **Estado:** REGISTRADO. Se mantiene B-021 como incertidumbre de parámetros, con la advertencia de que el bloque de remuestreo puede inflarla. Pendiente el cuaderno y el cierre del análisis de sensibilidad.

## B-023 · Cuaderno de sensibilidad (sin cambios a los datos)
- **Archivo:** `notebooks/sensibilidad_montecarlo.ipynb`, ejecutado de principio a fin sin errores (13 celdas).
- **Contenido:** lee las salidas de (a), (b) y (c) y de su diagnóstico. No vuelve a simular. Incluye un resumen de límites para el informe.
- **Estado:** REGISTRADO. Cierra la etapa de sensibilidad, con (c) pendiente de un método alternativo de bootstrap para confirmar la amplitud del intervalo.

## B-024 · Análisis descriptivo (informe, objetivos 1-2 y preguntas 1-2; sin cambios a los datos)
- **Código:** `src/descriptivo.py`. Tablas `outputs/tablas/desc_*.csv` (temporadas, estadísticos, clasificación, localía por equipo, tramos de minuto, primer gol, correlación tiros-goles, goles por tiros a puerta) y figuras `outputs/figuras/fig_*.png` (goles por partido, tramos de minuto, puntos por jornada 2026-27, tiros a puerta frente a goles). Log: `outputs/descriptivo_log.txt`.
- **Controles:** resultado calculado igual a FTR en los 2379 partidos. Minutos de gol coinciden con el marcador en todos. Primer gol sin empate de minuto (0 casos). Puntos por temporada cuadran con 3 por victoria más 1 por empate.
- **Minutos:** convertidos así: 45+2 = 47 y 90+4 = 94. Primer gol y tramos: 2021-22 a 2025-26, como pide el informe.
- **Temporadas (goles por partido):** 2.51 a 2.70 entre 2020-21 y 2025-26; 3.01 en 2026-27 con 99 partidos. Victoria local entre 41.6 % y 48.9 %; empate entre 23.4 % y 28.7 %.
- **Tramos (2021-22 a 2025-26):** el tramo con más goles es 46-60 (local 10.5 % del total, visitante 8.0 %). Los goles en 90+ son los menos frecuentes (4.4 % local, 3.6 % visitante).
- **Primer gol (2021-22 a 2025-26, 1764 partidos con gol):** el equipo que marca primero gana el 68.2 %, empata el 20.5 % y pierde el 11.3 %. El que recibe el primer gol gana el 11.3 %, empata el 20.5 % y pierde el 68.2 %. Desglose por equipo y localía en `desc_primer_gol.csv`.
- **Tiros frente a goles (2020-21 a 2025-26, por equipo y partido):** r de Pearson entre tiros a puerta y goles = 0.57 (IC 95 % por remuestreo de partidos: 0.55 a 0.59). Para tiros totales, r = 0.28 (0.25 a 0.31). Goles medios por tramo de tiros a puerta: 0-2 → 0.55; 3-4 → 1.13; 5-6 → 1.65; 7+ → 2.45.
- **Puntos 2026-27 tras 10 jornadas:** Barcelona 27, Atlético 25, Real Madrid 24.
- **Límites:** asociaciones, no causas (informe). Los dos registros de un partido no son independientes; el IC de la correlación lo tiene en cuenta por remuestreo de partidos. El análisis de tiros no entra al modelo, como indica el informe.
- **Estado:** REGISTRADO. Pendiente de confirmación del usuario para el punto 2 del informe (localía).

## B-025 · Comparación de localía (informe, intervalos de incertidumbre; sin cambios a los datos)
- **Código:** `src/localia.py`. Estadístico: diferencia media de goles local menos visitante, sobre los 2280 partidos de 2020-21 a 2025-26 (2026-27 queda fuera por ser parcial). Bootstrap de 2000 remuestreos por bloques de jornadas dentro de cada temporada, con cada partido remuestreado completo. Semilla 202630.
- **Resultado principal (bloques de 4 jornadas):** media local 1.459, media visitante 1.121, diferencia **0.338 goles**, IC 95 % [0.284, 0.393]. No es compatible con cero.
- **Sensibilidad al tamaño del bloque (informe):** bloques de 2 jornadas, IC [0.283, 0.391]; bloques de 6 jornadas, IC [0.291, 0.385]. Los tres son prácticamente iguales.
- **Control:** intervalo normal simple con el error estándar de la diferencia por partido: [0.271, 0.405]. Es algo más ancho que el bootstrap, que tiene en cuenta la dependencia por temporada y bloque. Las conclusiones no cambian.
- **Por temporada (diferencia y IC de bloques de 4):** 2020-21 0.23 [0.14, 0.33]; 2021-22 0.34 [0.21, 0.48]; 2022-23 0.40 [0.24, 0.54]; 2023-24 0.32 [0.17, 0.48]; 2024-25 0.29 [0.10, 0.44]; 2025-26 0.45 [0.37, 0.56]. Las seis son positivas y ninguna incluye cero. El intervalo de cada temporada es más ancho por tener solo 380 partidos.
- **Lectura:** asociación observada, no causal (informe). Los goles de los locales superan a los visitantes en todas las temporadas.
- **Salidas:** `outputs/tablas/localia_diferencia.csv`.
- **Estado:** REGISTRADO. Pendiente de confirmación para el punto 3: sensibilidad del bootstrap del modelo (la de localía ya se hizo aquí con bloques de 2 y 6).

## B-026 · Sensibilidad del bootstrap del modelo al tamaño de bloque (informe; sin cambios a los datos)
- **Código:** `src/bootstrap_parametros.py` con `bloque_jornadas` (2 y 6). Mismo diseño que B-021: 2000 reajustes, 200 simulaciones de 20,000, semilla 202628 y 202629. Ningún reintento. Salidas: `outputs/tablas/bootstrap_*_bloque2.csv` y `*_bloque6.csv`. Logs: `outputs/bootstrap_bloque2_log.txt` y `outputs/bootstrap_bloque6_log.txt`.
- **Resultado (P campeón, media e intervalo 95 %):**

| Equipo | Bloque 2 | Bloque 4 (B-021) | Bloque 6 |
|---|---|---|---|
| Barcelona | 68.1 % (47.7 – 86.1) | 67.7 % (43.4 – 87.7) | 68.3 % (45.7 – 86.6) |
| Real Madrid | 26.7 % (12.3 – 44.8) | 26.9 % (10.5 – 48.3) | 26.5 % (10.5 – 46.1) |
| Atlético de Madrid | 5.1 % (1.1 – 12.6) | 5.4 % (1.2 – 12.9) | 5.1 % (0.9 – 14.5) |

- **Descenso de Málaga CF:** 79.6 % (69.9 – 88.2) con bloque 2; 78.5 % (67.8 – 86.9) con bloque 4; 79.5 % (69.2 – 86.5) con bloque 6.
- **Puntos de Barcelona:** 90.4 (87.0 – 93.7) con bloque 2; 90.2 (86.4 – 94.0) con bloque 4; 90.6 (86.8 – 94.5) con bloque 6.
- **Desviación entre reajustes de Barcelona:** 10.3 pp (bloque 2), 12.0 pp (bloque 4) y 11.7 pp (bloque 6). El error de Monte Carlo es 0.32 pp en los tres casos.
- **Lectura:** el tamaño de bloque no cambia las conclusiones. La amplitud grande del intervalo del título no es un artefacto del tamaño de bloque. Sigue siendo una estimación con el método de bloques, que no se ha comparado con un método paramétrico.
- **Estado:** REGISTRADO. Cierra el punto 3 del informe.

## B-027 · Sensibilidad de la referencia de ascendidos: exclusión por turno de cada temporada de ascenso (informe; sin cambios a los datos)
- **Código:** `src/sensibilidad_referencia.py`. `src/simulacion.py` gana un parámetro opcional `entradas` en `ajustar_pronostico` (por defecto, la regla de B-012; el escenario base reproduce B-018). Escenarios: base (15 entradas) y, por cada temporada de entrada, la referencia sin sus tres entradas (12 entradas). Modelo principal (Poisson), n0 = 19, semilla 202627 y 100,000 simulaciones.
- **Salida:** `outputs/tablas/sensibilidad_referencia_resumen.csv`.
- **Resultado sobre el título:** Barcelona entre 69.28 % y 69.46 %; Real Madrid entre 25.70 % y 25.91 %; Atlético entre 4.72 % y 4.86 %. Cambio máximo de 0.2 pp, dentro del error de Monte Carlo (≈ 0.15 pp).
- **Resultado sobre el descenso de los ascendidos:** Málaga CF entre 77.2 % (sin 2024-25) y 82.5 % (sin 2022-23), base 80.3 %. Racing entre 33.9 % y 39.8 %, base 37.6 %. Deportivo entre 18.9 % y 24.2 %, base 21.9 %. El cambio es de 2 a 4 pp, menor que el que produce n0 (B-020).
- **Lectura:** la referencia de ascendidos afecta poco al título y algo más al descenso de los tres recién ascendidos. Esto se reporta como sensibilidad, como pide el informe, porque la referencia usa pocos clubes (entre 12 y 15 entradas).
- **Nota:** la columna `ref_A_L` del archivo es el promedio del ataque local de los tres ascendidos, no la referencia completa.
- **Estado:** REGISTRADO. Cierra el punto 4 (la parte de pesos para 2026-27 ya se hizo en B-020).

## B-028 · Simulación de pretemporada (informe, comparación adicional; presentada aparte del pronóstico)
- **Código:** `src/pretemporada.py`. Los 380 partidos ida y vuelta de los 20 participantes de 2026-27, sin partidos fijos. Ajuste solo con datos de 2020-21 a 2025-26, pesos de 730 días referidos al 1 de julio de 2026. Modelo Poisson independiente, semilla 202627, 100,000 simulaciones.
- **Ascendidos:** Málaga, Racing y Deportivo no tienen partidos antes del corte, así que sus tasas salen solo de la referencia de ascendidos (B-012). Como las tres son iguales, sus resultados también son iguales.
- **Salidas:** `outputs/tablas/pretemporada_resumen.csv` y `pretemporada_meta.csv`. Log: `outputs/pretemporada_log.txt`.
- **Resultado:**

| Equipo | P campeón pretemporada | P campeón pronóstico (B-018) | Puntos esperados pretemporada (P5–P95) |
|---|---|---|---|
| Barcelona | 57.6 % (EE 0.16 pp) | 69.3 % | 84.0 (72–95) |
| Real Madrid | 36.5 % (EE 0.15 pp) | 25.8 % | 81.2 (69–93) |
| Atlético de Madrid | 4.7 % (EE 0.07 pp) | 4.9 % | 70.9 (59–83) |

- **Descenso (pretemporada):** Málaga 44.3 %, Deportivo 44.6 %, Racing 44.4 %. Suma de probabilidades de campeón: 1.0.
- **Lectura:** la pretemporada da más peso a Real Madrid que el pronóstico actualizado. La diferencia coincide con la inclusión de los 99 partidos de 2026-27 en el pronóstico, pero no la he descompuesto: no sé cuánto aporta cada parte. Esta simulación no sustituye al pronóstico; se reporta por separado, como pide el informe.
- **Estado:** REGISTRADO. Cierra el punto 5.

## B-029 · Verificación de la normativa de desempates 2026-27 (informe, sección de simulación; sin cambios a los datos)
- **Fuente oficial:** RFEF, *Normas Reguladoras y Bases de Competición de los Campeonatos Nacionales de Liga de Primera y Segunda División, temporada 2026-2027*, artículo 10 (págs. 6-7 del documento). URL: https://rfef.es/sites/default/files/2026-06/1._CNL_Primera_y_Segunda_Division.pdf. Leído visualmente, porque el PDF no tiene capa de texto.
- **Dos clubes empatados (texto oficial, orden excluyente):** a) mayor diferencia de goles entre anotados y recibidos en los partidos entre ellos; b) mayor diferencia de goles en el cómputo general; c) mayor número de goles a favor; d) mejor clasificación en juego limpio; e) partido en campo neutral designado por la RFEF.
- **Tres o más clubes empatados:** a) clasificación entre los empatados solo con sus partidos entre ellos (puntos); si tras esa clasificación quedan empates, se pasa al criterio b; b) diferencia de goles en los partidos entre ellos; c) diferencia de goles en el cómputo general; d) goles a favor en el cómputo general; e) juego limpio; f) campo neutral.
- **Comparación con `src/simulacion.py` (aproximación de B-017):**
  1. Dos clubes: nuestro orden es puntos entre ellos, diferencia entre ellos, goles a favor entre ellos, diferencia total, goles totales, sorteo. El reglamento pone la diferencia entre ellos primero, y no usa puntos entre ellos. **Discrepancia.**
  2. Tres o más clubes: nuestra mini-liga se aplica una sola vez. El reglamento la aplica de forma recursiva (con la regla de pasar al criterio b solo si quedan dos empatados en esa nueva clasificación). Además, nuestro código usa goles a favor entre ellos antes de la diferencia total, cosa que el reglamento no hace. **Discrepancia.**
  3. Juego limpio y campo neutral: no modelados. Sustituidos por sorteo uniforme, como ya indica B-017. **Aproximación declarada.**
- **Efecto:** no cuantificado. Los empates en puntos son frecuentes (98.3 % de las simulaciones tienen algún empate, B-018), pero las discrepancias 1 y 2 solo afectan a posiciones con empate, así que el efecto sobre el título debería ser pequeño. Falta medirlo.
- **Decisión pendiente:** o se mantiene la aproximación y se documenta como límite con las discrepancias de arriba, o se implementa el reglamento y se reejecutan el Monte Carlo y las sensibilidades (a, b, c, referencia, pretemporada). Esto último es costoso sobre todo en el bootstrap.
- **Estado:** VERIFICADO, con discrepancias. Pendiente la decisión sobre la implementación.

## B-030 · Efecto del desempate oficial 2026-27 sobre el Monte Carlo (sin cambios a los datos)
- **Código:** `src/desempate_oficial.py`. Mismas simulaciones de goles (misma semilla 202627, 100,000 repeticiones) que B-018. Solo cambia la regla de ordenación de empatados en puntos, según el artículo 10 de la RFEF (B-029).
- **Interpretación usada para tres o más equipos:** clasificación entre empatados por puntos entre ellos, repetida de forma recursiva sobre los subgrupos que sigan empatados. Si no separa a un grupo, se usa diferencia entre ellos, diferencia total, goles a favor totales y sorteo. Otras lecturas del texto no se han probado.
- **Resultado:** diferencia máxima en P campeón de 0.002 pp. Diferencia máxima en la probabilidad de cualquier posición: 0.03 pp. El error de Monte Carlo es ≈ 0.15 pp. Barcelona 69.295 % en ambas reglas; Real Madrid 25.819 % frente a 25.817 %; Atlético 4.858 % frente a 4.860 %.
- **Conclusión:** la aproximación de B-017 no afecta a los resultados. Se mantiene el modelo como está y se documenta la discrepancia en el informe, con esta medición. Las discrepancias de B-029 no se corrigen en el código principal.
- **Estado:** REGISTRADO. Cierra el punto 6 del informe, con la aproximación documentada.

## B-031 · Cuadernos de los puntos 1 a 6 (sin cambios a los datos)
- **Archivos:** `notebooks/descriptivo.ipynb` (B-024), `notebooks/localia.ipynb` (B-025), `notebooks/sensibilidad_referencia.ipynb` (B-027), `notebooks/pretemporada.ipynb` (B-028) y `notebooks/desempate_oficial.ipynb` (B-029 y B-030).
- **Forma:** leen las salidas de `outputs/tablas` y `outputs/figuras`. No vuelven a simular. Cada uno tiene versiones de Python, numpy y pandas, las tablas o figuras clave y los límites.
- **Ejecución:** los cinco se ejecutaron de principio a fin sin errores.
- **Observación:** en `sensibilidad_referencia.ipynb`, el filtro de columnas incluye también puntos y descenso de Real Madrid, Atlético y Barcelona. No es un error, solo más columnas de las necesarias.
- **Estado:** REGISTRADO. Cierra los cuadernos pendientes del informe.

## B-032 · Redacción del informe (sin cambios a los datos)
- **Archivos:** `informe/Informe_LaLiga_2026_2027.md` (fuente, unas 4,800 palabras) y `informe/Informe_LaLiga_2026_2027.docx` (generado con pandoc, con figuras incluidas).
- **Estructura:** resumen, introducción (contexto, planteamiento, preguntas y objetivos del avance), metodología (datos, depuración, modelo, validación, ascendidos, diagnóstico, Monte Carlo, incertidumbre, localía), resultados (descriptivo, validación, diagnóstico, pronóstico, sensibilidades a, b, c, referencia y desempate, pretemporada), límites, conclusiones, referencias y anexo de reproducibilidad.
- **Cifras:** tomadas de la bitácora (B-001 a B-031). No se recalcularon.
- **Revisión:** se corrigieron cinco frases imprecisas antes de generar el Word.
- **Cambios frente al avance original:** el informe ya no es "primer avance": incluye probabilidades, sensibilidades y límites, porque es el análisis completo que el avance anunciaba. La fecha de redacción es 8 de diciembre de 2026, como pidió el usuario ignorar la fecha de entrega.
- **Estado:** REDACTADO. Pendiente revisión humana del equipo antes de entregar.

## B-033 · Limpieza de archivos (sin cambios a los datos)
- **Eliminados:** los logs de avance de las corridas (`outputs/*_log.txt`: bootstrap, bootstrap bloque 2 y 6, diagnóstico de bootstrap, descriptivo y pretemporada). Su contenido está en las tablas y en las entradas B-021 a B-028.
- **Eliminado:** `data/interim/jornadas_26_27_asignadas.csv`. Ningún script ni cuaderno lo leía. La columna Jornada ya está en la copia de trabajo de 2026-27 (B-004).
- **Eliminado:** `docs/estructura.md`. Estaba desactualizado (no listaba los scripts nuevos ni los cuadernos de sensibilidad). La tabla de contenido del README cubre su función, y sus reglas ya están en el encabezado de esta bitácora.
- **Referencias antiguas:** las entradas anteriores mencionan los logs eliminados. Se dejan tal cual, por ser registro histórico.
- **Estado:** REGISTRADO. Pendiente de commit y push, si se pide.
