# Estructura del proyecto

```
Proyecto_EstadisticaCD/
├── annotated-Primer_avance_proyecto_LaLiga_2026_2027.pdf   # informe (metodología de referencia)
├── Season Files (csv)/                                     # ORIGINALES. Solo lectura, no se editan.
│   ├── SP1-season-20-21.csv ... SP1-season-25-26.csv
│   └── SP1-season-26-27.csv
├── data/
│   ├── external/                                           # fuentes externas de referencia
│   │   └── laliga_2026_2027_jornadas_1_10.csv              # calendario oficial, jornadas 1-10
│   └── interim/                                            # COPIAS DE TRABAJO
│       ├── SP1-season-22-23.csv                            # copia con minutos corregidos (B-001, B-003)
│       ├── SP1-season-26-27.csv                            # copia con columna Jornada (B-004)
│       ├── jornadas_26_27_asignadas.csv                    # cruce calendario-temporada (99 partidos)
│       ├── normalizado/                                    # copias por temporada, nombres y fechas normalizados
│       └── partidos_SP1_2020-2027_normalizado.csv          # integración de las 7 temporadas (2.379 filas)
├── notebooks/                                              # cuadernos Jupyter
├── src/
│   └── controles_depuracion.py                             # controles de calidad sobre la integración
├── outputs/
│   ├── tablas/                                             # resúmenes exportados (p. ej. controles_depuracion.csv)
│   └── figuras/                                            # gráficos del informe
└── docs/
    ├── bitacora.md                                         # registro de todos los cambios a los datos
    └── estructura.md                                       # este documento
```

## Reglas
1. **Originales intactos.** Toda limpieza se hace sobre copias en `data/interim/`. Excepción registrada en B-004 (revertida).
2. **Cada cambio, a la bitácora.** Valor anterior, valor corregido y evidencia. Sin entrada, sin cambio.
3. **Cuadernos reproducibles.** Cada cuaderno indica fecha de corte (26/10/2026), versiones de archivos y bibliotecas, parámetros y semilla (202627).
4. **Código en `src/`.** Los cuadernos llaman funciones, no duplican lógica.

## Estado de la depuración
- [x] Verificación de B-001 y B-003 (Football-Data para marcador; prensa para minutos): B-001, B-003, B-006
- [x] Unificación de nombres de clubes en copias: B-007
- [x] Fechas en formato único en copias: B-008
- [x] Columnas Temporada, División, Archivo de origen y Clave: B-009
- [x] Controles de calidad sobre la integración: B-010
- [x] Cuaderno de depuración con fecha de corte, versiones y semilla (B-011)
