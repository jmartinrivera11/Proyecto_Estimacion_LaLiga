# Probabilidades de campeonato de La Liga 2026-2027

Proyecto del curso Estadística Aplicada a la Ciencia de Datos (MAT305, UNITEC, sección 1406).

Estima la probabilidad de que cada equipo de Primera División gane la temporada 2026-2027, con datos hasta el 26 de octubre de 2026. El modelo es Poisson independiente para los goles, con ponderación temporal y simulación Monte Carlo de los 281 partidos pendientes.

**Resultado principal (modelo principal):** Barcelona 69.3 %, Real Madrid 25.8 %, Atlético de Madrid 4.9 %. Las sensibilidades y los límites están en el informe.

## Contenido

| Carpeta | Qué contiene |
|---|---|
| `Season Files (csv)/` | Archivos originales de Football-Data. **No se incluyen en el repositorio**; ver abajo |
| `data/` | Copias normalizadas e integradas (`data/interim/`) y calendario oficial (`data/external/`) |
| `src/` | Código: depuración, modelo, validación, diagnóstico, simulación, sensibilidades y análisis descriptivo |
| `notebooks/` | Cuadernos de Jupyter que reproducen cada etapa a partir de las salidas |
| `outputs/tablas/` | Tablas de resultados (CSV) |
| `outputs/figuras/` | Figuras del análisis descriptivo |
| `informe/` | Informe final en Markdown y Word |
| `docs/` | Bitácora de cambios a los datos y decisiones (`bitacora.md`) y estructura del proyecto |

## Archivos originales

Los CSV originales (`Season Files (csv)/`) no están en el repositorio. Para reproducir el cuaderno `notebooks/depuracion_datos.ipynb`, que calcula sus sumas SHA-256, descargue los archivos de Football-Data (https://www.football-data.co.uk/spainm.php) y colóquelos en una carpeta `Season Files (csv)/` en la raíz, con los nombres `SP1-season-20-21.csv` a `SP1-season-26-27.csv`. El resto del análisis usa las copias de `data/interim/` y no necesita los originales.

El PDF de la consigna del curso tampoco se incluye.

## Requisitos

- Python 3.14 (probado con 3.14.2)
- Paquetes: `pandas`, `numpy`, `scipy`, `matplotlib`
- Para los cuadernos: `nbformat`, `nbclient`, `ipykernel`
- Para el Word del informe (opcional): `pandoc`

```bash
pip install pandas numpy scipy matplotlib nbformat nbclient ipykernel
```

## Cómo reproducir

Los scripts usan rutas relativas a su propia ubicación, así que pueden ejecutarse desde cualquier carpeta. Orden sugerido, desde la raíz del proyecto:

```bash
python src/controles_depuracion.py
python src/modelo_base.py
python src/validacion_temporal.py
python src/diagnostico_modelo.py
python src/simulacion.py              # Monte Carlo principal, 100,000 repeticiones
python src/sensibilidad_cmp.py        # (a) forma de la distribución (Conway-Maxwell-Poisson)
python src/sensibilidad_n0.py         # (b) peso n0 de los ascendidos
python src/bootstrap_parametros.py    # (c) bootstrap, bloques de 4 jornadas (tarda casi 1 hora)
python src/descriptivo.py
python src/localia.py
python src/sensibilidad_referencia.py # referencia de ascendidos
python src/pretemporada.py
python src/desempate_oficial.py
```

Variantes del bootstrap usadas en el informe (desde Python, con `src/` en la ruta):

```python
import bootstrap_parametros as bp
bp.main(bloque_jornadas=2)     # sensibilidad a bloques de 2 jornadas
bp.main(bloque_jornadas=6)     # sensibilidad a bloques de 6 jornadas
bp.main(fijar_2026=True)       # diagnóstico con la temporada 2026-2027 fija
```

Los cuadernos leen las salidas ya generadas y no vuelven a simular. Ejecútelos desde la carpeta `notebooks/`.

## Reproducibilidad

- Semillas: Monte Carlo `202627`; bootstrap `202628`; simulaciones del bootstrap `202629 + b`; bootstrap de localía `202630`.
- Cada cambio a los datos se registra en `docs/bitacora.md` con el valor anterior, el corregido y la evidencia.
- Los archivos originales no se modificaron. Un cambio temporal en el original de 2026-2027 para añadir la columna Jornada se revirtió (ver B-004).

## Advertencias

- Las probabilidades son condicionales al supuesto de Poisson independiente, que se rechaza al 5 % en el ajuste marginal (ver el informe).
- El análisis de la localía, los tiros y el primer gol describe asociaciones, no causas.
- Los datos del 26 de octubre de 2026 en adelante no se usaron.

## Autores

Edgar Vásquez, José Martin Rivera y Roy Umaña.
