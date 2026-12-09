"""Controles de depuración (informe, sección 'Preparación y depuración de los datos', puntos 3 y 4).

Trabaja solo sobre la copia integrada normalizada. No modifica datos: solo verifica
y escribe un resumen en outputs/tablas/controles_depuracion.csv.
"""
import sys
from pathlib import Path

import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "interim" / "partidos_SP1_2020-2027_normalizado.csv"
SALIDA = RAIZ / "outputs" / "tablas" / "controles_depuracion.csv"
FECHA_CORTE = pd.Timestamp("2026-10-26")

NUM = ["FTHG", "FTAG", "HTHG", "HTAG", "HS", "AS", "HST", "AST",
       "HF", "AF", "HC", "AC", "HY", "AY", "HR", "AR"]


def cuenta_minutos(s: str) -> int:
    s = s.strip()
    return 0 if s == "" else len([x for x in s.split(";") if x.strip()])


def main():
    df = pd.read_csv(ENTRADA, dtype=str, keep_default_na=False, encoding="utf-8")
    filas = []

    def reg(control, resultado, detalle=""):
        filas.append({"control": control, "resultado": resultado, "detalle": detalle})

    reg("filas_totales", len(df), "esperado 2379")
    reg("claves_duplicadas", int(df.Clave.duplicated().sum()), "clave = SP1|Temporada|Local|Visitante")
    reg("filas_duplicadas_completas", int(df.duplicated().sum()))

    # Tipos y negativos
    for c in NUM:
        v = pd.to_numeric(df[c], errors="coerce")
        neg = int((v < 0).sum())
        nan = int(v.isna().sum())
        if neg or nan:
            reg(f"{c}_negativos_o_no_numericos", neg + nan, f"negativos={neg}, no numéricos={nan}")
    reg("columnas_numericas_con_problema", sum(
        1 for c in NUM if (pd.to_numeric(df[c], errors="coerce") < 0).any()
        or pd.to_numeric(df[c], errors="coerce").isna().any()), "0 = todo correcto")

    fthg = df.FTHG.astype(int); ftag = df.FTAG.astype(int)
    hthg = df.HTHG.astype(int); htag = df.HTAG.astype(int)

    # FTR y HTR coherentes con marcadores
    ftr = pd.Series(["H" if h > a else ("A" if h < a else "D") for h, a in zip(fthg, ftag)], index=df.index)
    htr = pd.Series(["H" if h > a else ("A" if h < a else "D") for h, a in zip(hthg, htag)], index=df.index)
    reg("FTR_incoherente", int((ftr != df.FTR).sum()))
    reg("HTR_incoherente", int((htr != df.HTR).sum()))

    # Descanso no supera final
    reg("HT_supera_FT", int(((hthg > fthg) | (htag > ftag)).sum()))

    # Tiros a puerta no superan tiros totales
    hs = df.HS.astype(int); as_ = df.AS.astype(int)
    hst = df.HST.astype(int); ast = df.AST.astype(int)
    reg("HST_mayor_que_HS", int((hst > hs).sum()))
    reg("AST_mayor_que_AS", int((ast > as_).sum()))

    # Minutos de gol vs goles
    mh = df.HomeGoalMin.map(cuenta_minutos)
    ma = df.AwayGoalMin.map(cuenta_minutos)
    reg("minutos_local_no_cuadran_FTHG", int((mh != fthg).sum()), "tras corrección B-001 y B-003")
    reg("minutos_visitante_no_cuadran_FTAG", int((ma != ftag).sum()), "tras corrección B-001 y B-003")
    if (mh != fthg).any() or (ma != ftag).any():
        malos = df.loc[(mh != fthg) | (ma != ftag), ["Temporada", "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "HomeGoalMin", "AwayGoalMin"]]
        print("\nMinutos que no cuadran:\n", malos.to_string(index=False))

    # Faltantes (no se imputan)
    vacios = {c: int((df[c].str.strip() == "").sum()) for c in df.columns}
    faltantes_clave = {c: n for c, n in vacios.items() if n and c in ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", "HTHG", "HTAG", "HTR", "Jornada"]}
    reg("faltantes_en_campos_clave", sum(faltantes_clave.values()), str(faltantes_clave) if faltantes_clave else "ninguno")
    reg("faltantes_HomeGoalMin_vacio_legitimo", vacios["HomeGoalMin"], "celda vacía = 0 goles del local (no es faltante)")
    reg("faltantes_AwayGoalMin_vacio_legitimo", vacios["AwayGoalMin"], "celda vacía = 0 goles del visitante (no es faltante)")

    # Fechas
    fechas = pd.to_datetime(df.Date, format="%Y-%m-%d", errors="coerce")
    reg("fechas_invalidas", int(fechas.isna().sum()))
    reg("partidos_despues_de_corte_26-10-2026", int((fechas > FECHA_CORTE).sum()), "esperado 0 en el archivo de análisis")

    # Cobertura: cada jornada de históricos con 10 partidos y 20 equipos distintos
    jor_err = []
    for (t, j), g in df[df.Temporada != "2026-2027"].groupby(["Temporada", "Jornada"]):
        equipos = set(g.HomeTeam) | set(g.AwayTeam)
        if len(g) != 10 or len(equipos) != 20:
            jor_err.append((t, j, len(g), len(equipos)))
    reg("jornadas_historicas_con_problema", len(jor_err), "esperado 0")

    # 2026-27: jornada 8 con 9 partidos es legítima (pendiente Rayo-Athletic)
    p = df[df.Temporada == "2026-2027"].groupby("Jornada").size()
    reg("jornadas_2026-27_con_menos_de_10", int((p < 10).sum()),
        "jornada 8 con 9 por partido pendiente Rayo-Athletic (09/12/2026)")
    reg("partidos_2026-27", int((df.Temporada == "2026-2027").sum()), "esperado 99")

    # Equipos por temporada
    eq = df.groupby("Temporada").apply(lambda g: len(set(g.HomeTeam) | set(g.AwayTeam)), include_groups=False)
    reg("equipos_por_temporada_no_20", int((eq != 20).sum()), eq.to_dict().__repr__())

    res = pd.DataFrame(filas)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    res.to_csv(SALIDA, index=False, encoding="utf-8")
    print(res.to_string(index=False))
    print("\nEscrito:", SALIDA)


if __name__ == "__main__":
    main()
