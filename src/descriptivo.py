"""Análisis descriptivo (informe, 'Análisis estadístico descriptivo propuesto'; objetivos 1 y 2; preguntas 1 y 2; B-024).

Tablas en outputs/tablas/desc_*.csv y figuras en outputs/figuras/fig_*.png.
Dependencia: los dos registros de un mismo partido están vinculados (informe). Las correlaciones
tiros-goles usan remuestreo por partido (no por registro) para el intervalo de confianza.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "interim" / "partidos_SP1_2020-2027_normalizado.csv"
TABLAS = RAIZ / "outputs" / "tablas"
FIGURAS = RAIZ / "outputs" / "figuras"

TEMPORADAS_COMPLETAS = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
TEMPORADA_ACTUAL = "2026-2027"
TEMPORADAS_MINUTOS = TEMPORADAS_COMPLETAS[1:]  # 2021-22 a 2025-26 (informe, primer gol)
VARIABLES = ["FTHG", "FTAG", "HS", "AS", "HST", "AST", "HC", "AC", "HF", "AF", "HY", "AY", "HR", "AR"]
TRAMOS_BORDES = [0, 15, 30, 45, 60, 75, 90, np.inf]
TRAMOS_ETIQUETAS = ["1-15", "16-30", "31-45", "46-60", "61-75", "76-90", "90+"]
SEMILLA = 202627
N_BOOT = 2000

# Paleta de referencia de dataviz (modo claro)
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
GRIS_LINEA = "#c2c2c2"
TINTA, TINTA2, REJILLA = "#191919", "#666666", "#e7e7e7"


def minuto(tok: str) -> int:
    """'45+2' -> 47 y '90+4' -> 94 (informe, variables del estudio)."""
    tok = tok.strip()
    if "+" in tok:
        base, extra = tok.split("+")
        return int(base) + int(extra)
    return int(tok)


def minutos(celda: str) -> list[int]:
    return [minuto(t) for t in celda.split(";")] if celda else []


def cargar() -> pd.DataFrame:
    d = pd.read_csv(ENTRADA, dtype=str, keep_default_na=False, encoding="utf-8")
    for c in VARIABLES:
        d[c] = d[c].astype(int)
    d["Jornada"] = d.Jornada.astype(int)
    d["Date"] = pd.to_datetime(d.Date)
    d["total"] = d.FTHG + d.FTAG
    d["resultado"] = np.select([d.FTHG > d.FTAG, d.FTHG == d.FTAG], ["H", "D"], "A")
    if not (d.resultado == d.FTR).all():
        raise ValueError("El resultado calculado no coincide con FTR")
    # Primer gol: minuto más temprano de cada equipo; sin goles = inf
    d["min_local"] = [min(minutos(c), default=np.inf) for c in d.HomeGoalMin]
    d["min_visit"] = [min(minutos(c), default=np.inf) for c in d.AwayGoalMin]
    primer = np.select([d.min_local < d.min_visit, d.min_visit < d.min_local,
                        (d.min_local == d.min_visit) & np.isfinite(d.min_local)],
                       ["L", "V", "empate_minuto"], "sin_goles")
    d["primer_gol"] = primer
    return d


def registros_equipo(d: pd.DataFrame) -> pd.DataFrame:
    """Una fila por equipo y partido (dos por partido, vinculadas por la clave del partido)."""
    loc = pd.DataFrame({"Temporada": d.Temporada, "Jornada": d.Jornada, "partido": d.Clave,
                        "equipo": d.HomeTeam, "rival": d.AwayTeam, "condicion": "local",
                        "GF": d.FTHG, "GC": d.FTAG, "tiros": d.HS, "tiros_puerta": d.HST,
                        "primer_gol": d.primer_gol, "minuto_primer": d.min_local,
                        "min_primer_rival": d.min_visit})
    vis = pd.DataFrame({"Temporada": d.Temporada, "Jornada": d.Jornada, "partido": d.Clave,
                        "equipo": d.AwayTeam, "rival": d.HomeTeam, "condicion": "visitante",
                        "GF": d.FTAG, "GC": d.FTHG, "tiros": d.AS, "tiros_puerta": d.AST,
                        "primer_gol": d.primer_gol, "minuto_primer": d.min_visit,
                        "min_primer_rival": d.min_local})
    r = pd.concat([loc, vis], ignore_index=True)
    r["pts"] = np.select([r.GF > r.GC, r.GF == r.GC], [3, 1], 0)
    r["V"] = (r.GF > r.GC).astype(int)
    r["E"] = (r.GF == r.GC).astype(int)
    r["D"] = (r.GF < r.GC).astype(int)
    # Para el primer gol, desde la perspectiva del equipo
    marco = ((r.primer_gol == "L") & (r.condicion == "local")) | ((r.primer_gol == "V") & (r.condicion == "visitante"))
    recibio = ((r.primer_gol == "V") & (r.condicion == "local")) | ((r.primer_gol == "L") & (r.condicion == "visitante"))
    r["evento_primer_gol"] = np.select([marco, recibio, r.primer_gol == "empate_minuto"],
                                       ["marco", "recibio", "caso_aparte"], "sin_goles")
    return r


def tabla_temporadas(d: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for temp, g in list(d.groupby("Temporada")) + [("2020-2026", d[d.Temporada.isin(TEMPORADAS_COMPLETAS)])]:
        n = len(g)
        filas.append({
            "temporada": temp, "partidos": n,
            "goles_totales": int(g.total.sum()), "goles_por_partido": round(g.total.mean(), 3),
            "goles_local_media": round(g.FTHG.mean(), 3), "goles_visitante_media": round(g.FTAG.mean(), 3),
            "pct_victoria_local": round((g.resultado == "H").mean() * 100, 1),
            "pct_empate": round((g.resultado == "D").mean() * 100, 1),
            "pct_victoria_visitante": round((g.resultado == "A").mean() * 100, 1),
            "tiros_local_media": round(g.HS.mean(), 2), "tiros_visitante_media": round(g.AS.mean(), 2),
            "tiros_puerta_local_media": round(g.HST.mean(), 2), "tiros_puerta_visitante_media": round(g.AST.mean(), 2),
            "corners_total_media": round((g.HC + g.AC).mean(), 2),
            "faltas_total_media": round((g.HF + g.AF).mean(), 2),
            "amarillas_total_media": round((g.HY + g.AY).mean(), 2),
            "rojas_total_media": round((g.HR + g.AR).mean(), 3),
        })
    return pd.DataFrame(filas)


def tabla_estadisticos(d: pd.DataFrame) -> pd.DataFrame:
    filas = []
    grupos = list(d.groupby("Temporada")) + [("2020-2026", d[d.Temporada.isin(TEMPORADAS_COMPLETAS)])]
    for temp, g in grupos:
        for v in VARIABLES + ["total"]:
            x = g[v]
            filas.append({"temporada": temp, "variable": v, "n": len(x),
                          "media": round(x.mean(), 3), "mediana": x.median(), "varianza": round(x.var(), 3),
                          "desv_estandar": round(x.std(), 3), "minimo": x.min(),
                          "q1": x.quantile(0.25), "q3": x.quantile(0.75), "maximo": x.max()})
    return pd.DataFrame(filas)


def tabla_clasificacion(r: pd.DataFrame) -> pd.DataFrame:
    g = r.groupby(["Temporada", "equipo"])
    t = g.agg(PJ=("GF", "size"), V=("V", "sum"), E=("E", "sum"), D=("D", "sum"),
              GF=("GF", "sum"), GC=("GC", "sum"), Pts=("pts", "sum")).reset_index()
    t["DG"] = t.GF - t.GC
    t["pts_por_partido"] = (t.Pts / t.PJ).round(3)
    t["GF_por_partido"] = (t.GF / t.PJ).round(3)
    t["GC_por_partido"] = (t.GC / t.PJ).round(3)
    return t.sort_values(["Temporada", "Pts", "DG", "GF"], ascending=[True, False, False, False])


def tabla_localia(r: pd.DataFrame) -> pd.DataFrame:
    g = r.groupby(["Temporada", "equipo", "condicion"]).agg(
        PJ=("GF", "size"), V=("V", "sum"), E=("E", "sum"), D=("D", "sum"),
        GF=("GF", "sum"), GC=("GC", "sum"), Pts=("pts", "sum")).reset_index()
    g["pct_victoria"] = (g.V / g.PJ * 100).round(1)
    g["pts_por_partido"] = (g.Pts / g.PJ).round(3)
    g["GF_por_partido"] = (g.GF / g.PJ).round(3)
    g["GC_por_partido"] = (g.GC / g.PJ).round(3)
    return g


def tabla_tramos(d: pd.DataFrame) -> pd.DataFrame:
    g = d[d.Temporada.isin(TEMPORADAS_MINUTOS)]
    filas = []
    for lado, celdas in [("local", g.HomeGoalMin), ("visitante", g.AwayGoalMin)]:
        mins = [m for c in celdas for m in minutos(c)]
        cortes = pd.cut(pd.Series(mins), bins=TRAMOS_BORDES, labels=TRAMOS_ETIQUETAS, right=True)
        cuenta = cortes.value_counts().reindex(TRAMOS_ETIQUETAS, fill_value=0)
        for tramo in TRAMOS_ETIQUETAS:
            filas.append({"lado": lado, "tramo": tramo, "goles": int(cuenta[tramo]),
                          "goles_por_partido": round(cuenta[tramo] / len(g), 4)})
    t = pd.DataFrame(filas)
    t["pct_del_total_de_goles"] = (100 * t.goles / t.goles.sum()).round(2)
    return t


def tabla_primer_gol(r: pd.DataFrame) -> pd.DataFrame:
    """Resultado del equipo según quién marcó primero, para 2021-22 a 2025-26 (informe)."""
    x = r[r.Temporada.isin(TEMPORADAS_MINUTOS) & r.evento_primer_gol.isin(["marco", "recibio"])]
    filas = []
    def resumen(sub, equipo, condicion):
        for evento in ["marco", "recibio"]:
            s = sub[sub.evento_primer_gol == evento]
            n = len(s)
            filas.append({"equipo": equipo, "condicion": condicion, "evento": evento, "n": n,
                          "pct_victoria": round(100 * s.V.mean(), 1) if n else np.nan,
                          "pct_empate": round(100 * s.E.mean(), 1) if n else np.nan,
                          "pct_derrota": round(100 * s.D.mean(), 1) if n else np.nan})
    for cond in ["local", "visitante", "total"]:
        sub = x if cond == "total" else x[x.condicion == cond]
        resumen(sub, "TOTAL_LIGA", cond)
    for equipo in sorted(x.equipo.unique()):
        for cond in ["local", "visitante", "total"]:
            sub = x[x.equipo == equipo]
            sub = sub if cond == "total" else sub[sub.condicion == cond]
            resumen(sub, equipo, cond)
    return pd.DataFrame(filas)


def correlacion_tiros(r: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    """Asociación entre tiros (o tiros a puerta) y goles del mismo equipo. Intervalo por remuestreo de partidos."""
    rng = np.random.default_rng(SEMILLA)
    filas = []
    grupos = [(t, r[r.Temporada == t]) for t in sorted(r.Temporada.unique())]
    grupos.append(("2020-2026", r[r.Temporada.isin(TEMPORADAS_COMPLETAS)]))
    for temp, g in grupos:
        for variable in ["tiros", "tiros_puerta"]:
            x = g[variable].to_numpy(float)
            y = g.GF.to_numpy(float)
            r_pearson = stats.pearsonr(x, y)[0]
            rho = stats.spearmanr(x, y)[0]
            # Remuestreo por partido: cada partido aporta sus dos registros juntos
            partidos = g.partido.unique()
            idx_por_partido = g.groupby("partido").indices
            boot = []
            for _ in range(N_BOOT):
                elegidos = rng.choice(partidos, size=len(partidos), replace=True)
                idx = np.concatenate([idx_por_partido[p] for p in elegidos])
                if np.std(x[idx]) > 0 and np.std(y[idx]) > 0:
                    boot.append(stats.pearsonr(x[idx], y[idx])[0])
            lo, hi = np.percentile(boot, [2.5, 97.5])
            filas.append({"temporada": temp, "variable": variable, "registros": len(g),
                          "partidos": len(partidos), "pearson_r": round(r_pearson, 4),
                          "IC95_inf": round(lo, 4), "IC95_sup": round(hi, 4),
                          "spearman_rho": round(rho, 4)})
    return pd.DataFrame(filas)


def goles_por_tiros_a_puerta(r: pd.DataFrame) -> pd.DataFrame:
    g = r[r.Temporada.isin(TEMPORADAS_COMPLETAS)].copy()
    g["tramo_tiros_puerta"] = pd.cut(g.tiros_puerta, bins=[-1, 2, 4, 6, np.inf],
                                     labels=["0-2", "3-4", "5-6", "7+"])
    t = g.groupby("tramo_tiros_puerta", observed=True).agg(registros=("GF", "size"),
                                                          goles_media=("GF", "mean"))
    t["goles_media"] = t.goles_media.round(3)
    return t.reset_index()


def tabla_puntos_jornada(d: pd.DataFrame) -> pd.DataFrame:
    """Puntos acumulados por jornada en 2026-27 (los equipos sin partido en una jornada no suman)."""
    r = registros_equipo(d)
    r = r[r.Temporada == TEMPORADA_ACTUAL].sort_values("Jornada")
    filas = []
    for equipo, g in r.groupby("equipo"):
        acumulado = 0
        por_jornada = dict(zip(g.Jornada, g.pts))
        for j in range(1, 11):
            acumulado += por_jornada.get(j, 0)
            filas.append({"equipo": equipo, "jornada": j, "puntos_acumulados": acumulado})
    return pd.DataFrame(filas)


def _estilo(ax):
    ax.set_facecolor("white")
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(GRIS_LINEA)
    ax.tick_params(colors=TINTA2, labelsize=9)
    ax.yaxis.grid(True, color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)


def figuras(d: pd.DataFrame, r: pd.DataFrame, tramos: pd.DataFrame, puntos: pd.DataFrame):
    FIGURAS.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"],
                         "text.color": TINTA, "axes.labelcolor": TINTA2})
    fuente = "Fuente: Football-Data (SP1), archivos 2020-21 a 2025-26."

    # 1. Histograma de goles totales por partido
    g = d[d.Temporada.isin(TEMPORADAS_COMPLETAS)]
    conteo = g.total.clip(upper=8).value_counts().sort_index().reindex(range(9), fill_value=0)
    etiquetas = [str(k) if k < 8 else "8+" for k in range(9)]
    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    barras = ax.bar(etiquetas, conteo.values, color=AZUL, width=0.7)
    for b, v in zip(barras, conteo.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 6, f"{v}", ha="center", color=TINTA, fontsize=8)
    ax.set_title("Goles totales por partido, 2020-21 a 2025-26", loc="left", color=TINTA, fontsize=11)
    ax.set_xlabel("Goles totales del partido", color=TINTA2)
    ax.set_ylabel("Número de partidos", color=TINTA2)
    _estilo(ax)
    fig.text(0.01, 0.01, fuente, fontsize=7, color=TINTA2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIGURAS / "fig_goles_por_partido.png")
    plt.close(fig)

    # 2. Goles por tramo de minuto, local frente a visitante (por partido)
    t_loc = tramos[tramos.lado == "local"].set_index("tramo").loc[TRAMOS_ETIQUETAS]
    t_vis = tramos[tramos.lado == "visitante"].set_index("tramo").loc[TRAMOS_ETIQUETAS]
    x = np.arange(len(TRAMOS_ETIQUETAS))
    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    ax.bar(x - 0.2, t_loc.goles_por_partido, width=0.4, color=AZUL, label="Local")
    ax.bar(x + 0.2, t_vis.goles_por_partido, width=0.4, color=NARANJA, label="Visitante")
    ax.set_xticks(x, TRAMOS_ETIQUETAS)
    ax.set_title("Goles por partido según el minuto, 2021-22 a 2025-26", loc="left", color=TINTA, fontsize=11)
    ax.set_xlabel("Minuto del gol", color=TINTA2)
    ax.set_ylabel("Goles por partido", color=TINTA2)
    ax.legend(frameon=False, labelcolor=TINTA2, fontsize=9)
    _estilo(ax)
    fig.text(0.01, 0.01, fuente + " Minutos de HomeGoalMin y AwayGoalMin; 45+2 = 47.", fontsize=7, color=TINTA2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIGURAS / "fig_goles_por_tramo_minuto.png")
    plt.close(fig)

    # 3. Puntos acumulados por jornada, 2026-27
    destacados = {"Barcelona": AZUL, "Real Madrid": NARANJA, "Ath Madrid": AQUA}
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=150)
    for equipo, g2 in puntos.groupby("equipo"):
        if equipo in destacados:
            continue
        ax.plot(g2.jornada, g2.puntos_acumulados, color=GRIS_LINEA, linewidth=1, zorder=1)
    # Desplazamiento vertical de etiquetas para que no se pisen (Atlético y Real Madrid van a 25 y 24)
    desplazamiento = {"Barcelona": 0, "Ath Madrid": 7, "Real Madrid": -7}
    for equipo, color in destacados.items():
        g2 = puntos[puntos.equipo == equipo]
        ax.plot(g2.jornada, g2.puntos_acumulados, color=color, linewidth=2.2, marker="o", markersize=4, zorder=3)
        fin = g2.puntos_acumulados.iloc[-1]
        ax.annotate(f"{equipo} ({fin})", (g2.jornada.iloc[-1], fin), xytext=(6, desplazamiento[equipo]),
                    textcoords="offset points", va="center", color=color, fontsize=9, fontweight="bold")
    ax.set_xticks(range(1, 11))
    ax.set_xlim(0.8, 11.8)
    ax.set_title("Puntos acumulados por jornada, 2026-27 (jornadas 1 a 10)", loc="left", color=TINTA, fontsize=11)
    ax.set_xlabel("Jornada", color=TINTA2)
    ax.set_ylabel("Puntos acumulados", color=TINTA2)
    _estilo(ax)
    fig.text(0.01, 0.01, "Fuente: Football-Data (SP1), 2026-27 hasta el 26/10/2026. Gris: resto de equipos. "
                         "Jornada 8 sin Rayo-Athletic.", fontsize=7, color=TINTA2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIGURAS / "fig_puntos_por_jornada_2026_27.png")
    plt.close(fig)

    # 4. Tiros a puerta frente a goles (registro equipo-partido)
    rng = np.random.default_rng(SEMILLA)
    g3 = r[r.Temporada.isin(TEMPORADAS_COMPLETAS)]
    xj = g3.tiros_puerta + rng.uniform(-0.25, 0.25, len(g3))
    yj = g3.GF + rng.uniform(-0.2, 0.2, len(g3))
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=150)
    ax.scatter(xj, yj, s=10, color=AZUL, alpha=0.25, linewidths=0)
    # Media de goles solo donde hay al menos 30 registros (con más tiros hay muy pocos partidos)
    agregado = g3.groupby("tiros_puerta").GF.agg(["mean", "size"])
    agregado = agregado[agregado["size"] >= 30]
    ax.plot(agregado.index, agregado["mean"], color=TINTA, linewidth=1.8, marker="o", markersize=4)
    ax.annotate("media de goles (n ≥ 30)", (agregado.index[-1], agregado["mean"].iloc[-1]), xytext=(6, 4),
                textcoords="offset points", color=TINTA, fontsize=9)
    ax.set_title("Tiros a puerta y goles del equipo, 2020-21 a 2025-26", loc="left", color=TINTA, fontsize=11)
    ax.set_xlabel("Tiros a puerta del equipo en el partido", color=TINTA2)
    ax.set_ylabel("Goles del equipo en el partido", color=TINTA2)
    ax.yaxis.grid(True, color=REJILLA, linewidth=0.8)
    _estilo(ax)
    fig.text(0.01, 0.01, fuente + "\nCada punto es un equipo en un partido, con desplazamiento aleatorio "
                         "para verlos. Los dos equipos de un partido no son independientes.",
             fontsize=7, color=TINTA2)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIGURAS / "fig_tiros_puerta_vs_goles.png")
    plt.close(fig)


def main():
    d = cargar()
    r = registros_equipo(d)
    TABLAS.mkdir(parents=True, exist_ok=True)

    temporadas = tabla_temporadas(d)
    estadisticos = tabla_estadisticos(d)
    clasif = tabla_clasificacion(r)
    localia = tabla_localia(r)
    tramos = tabla_tramos(d)
    primer = tabla_primer_gol(r)
    corr = correlacion_tiros(r, d)
    tiros_bin = goles_por_tiros_a_puerta(r)
    puntos = tabla_puntos_jornada(d)

    temporadas.to_csv(TABLAS / "desc_temporadas.csv", index=False, encoding="utf-8")
    estadisticos.to_csv(TABLAS / "desc_estadisticos.csv", index=False, encoding="utf-8")
    clasif.to_csv(TABLAS / "desc_clasificacion.csv", index=False, encoding="utf-8")
    localia.to_csv(TABLAS / "desc_equipo_localia.csv", index=False, encoding="utf-8")
    tramos.to_csv(TABLAS / "desc_tramos_minuto.csv", index=False, encoding="utf-8")
    primer.to_csv(TABLAS / "desc_primer_gol.csv", index=False, encoding="utf-8")
    corr.to_csv(TABLAS / "desc_correlacion_tiros.csv", index=False, encoding="utf-8")
    tiros_bin.to_csv(TABLAS / "desc_goles_por_tiros_puerta.csv", index=False, encoding="utf-8")

    figuras(d, r, tramos, puntos)

    # Controles de consistencia
    controles = {
        "partidos": len(d),
        "registros_equipo": len(r),
        "primer_gol_sin_goles": int((d.primer_gol == "sin_goles").sum()),
        "primer_gol_caso_aparte": int((d.primer_gol == "empate_minuto").sum()),
        "goles_en_minutos_coinciden": bool(((d.FTHG == d.HomeGoalMin.map(lambda c: len(minutos(c)))) &
                                             (d.FTAG == d.AwayGoalMin.map(lambda c: len(minutos(c))))).all()),
    }
    print("Controles:", controles)
    print("\nTemporadas:\n", temporadas.to_string(index=False))
    print("\nCorrelación tiros-goles:\n", corr.to_string(index=False))
    print("\nGoles según tiros a puerta:\n", tiros_bin.to_string(index=False))
    print("\nTramos:\n", tramos.to_string(index=False))
    print("\nPrimer gol (liga, total):\n", primer[(primer.equipo == "TOTAL_LIGA") & (primer.condicion == "total")].to_string(index=False))
    return controles


if __name__ == "__main__":
    main()
