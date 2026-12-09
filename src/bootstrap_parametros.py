"""Sensibilidad (c) del análisis de Monte Carlo: incertidumbre de parámetros por bootstrap (informe, sección
'Simulación Monte Carlo del campeonato'; B-021).

Método:
- Remuestreo por bloques de 4 jornadas, dentro de cada temporada, con reemplazo. Cada temporada conserva su
  número de bloques. Los bloques de la misma temporada no se mezclan con los de otra.
- Por cada remuestreo se reajusta el modelo de pronóstico completo (mismas pesos de 730 días referidos al corte,
  mismos ascendidos con n0 = 19). Los partidos jugados de 2026-27 (99) quedan fijos con su marcador en la simulación.
- Se hacen N_BOOT = 2000 reajustes. Los primeros N_REAJUSTE_SIM = 200 se usan para simular con N_SIM_REP = 20,000
  repeticiones cada uno, como pide el informe.
- El error de Monte Carlo (20,000 repeticiones) se separa de la variación entre remuestreos, para reportar solo la
  incertidumbre de parámetros.

Salidas en outputs/tablas/: bootstrap_tasas.csv, bootstrap_replicas.csv, bootstrap_resumen.csv, bootstrap_meta.csv.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_base as mb  # noqa: E402
import simulacion as sim  # noqa: E402

N_BOOT = 2000
N_REAJUSTE_SIM = 200
N_SIM_REP = 20_000
BLOQUE_JORNADAS = 4
SEMILLA_BOOT = 202628
SEMILLA_SIM = 202629  # la repetición b usa SEMILLA_SIM + b
SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def con_bloques(datos: pd.DataFrame, bloque_jornadas: int = BLOQUE_JORNADAS) -> pd.DataFrame:
    d = datos.copy()
    jornada = pd.to_numeric(d.Jornada, errors="coerce")
    if jornada.isna().any():
        raise ValueError("Hay partidos sin jornada; no se puede hacer el remuestreo por bloques")
    d["bloque"] = (jornada.astype(int) - 1) // bloque_jornadas
    return d


TEMPORADA_ACTUAL = "2026-2027"


def remuestreo(datos: pd.DataFrame, rng: np.random.Generator, fijas: tuple = ()) -> pd.DataFrame:
    """Remuestreo por bloques dentro de cada temporada. Las temporadas en 'fijas' se copian tal cual (diagnóstico B-022)."""
    partes = []
    for temp, g in datos.groupby("Temporada", sort=True):
        if temp in fijas:
            partes.append(g)
            continue
        bloques = np.sort(g.bloque.unique())
        for b in rng.choice(bloques, size=len(bloques), replace=True):
            partes.append(g[g.bloque == b])
    return pd.concat(partes, ignore_index=True)


def tasas_finitas(modelo: mb.ModeloBase) -> bool:
    vals = [modelo.mu_L, modelo.mu_V] + list(modelo.A_L.values()) + list(modelo.D_L.values()) \
        + list(modelo.A_V.values()) + list(modelo.D_V.values())
    return bool(np.all(np.isfinite(vals)))


def main(n_boot: int = N_BOOT, n_reajuste_sim: int = N_REAJUSTE_SIM, n_sim_rep: int = N_SIM_REP,
         fijar_2026: bool = False, bloque_jornadas: int = BLOQUE_JORNADAS):
    """fijar_2026=True: diagnóstico B-022, la temporada 2026-27 no se remuestrea. Salidas con sufijo '_diag_2026fija'."""
    t0 = time.time()
    datos = con_bloques(sim.cargar_datos_corte(), bloque_jornadas)
    cur, equipos, pendientes = sim.partidos_fijos_y_pendientes(datos)
    rng_boot = np.random.default_rng(SEMILLA_BOOT)
    fijas = (TEMPORADA_ACTUAL,) if fijar_2026 else ()
    sufijo = ("_diag_2026fija" if fijar_2026 else "") + (f"_bloque{bloque_jornadas}" if bloque_jornadas != BLOQUE_JORNADAS else "")

    modelos, reintentos = [], 0
    for _ in range(n_boot):
        while True:
            d_b = remuestreo(datos, rng_boot, fijas)
            m_b, _ = sim.ajustar_pronostico(d_b)
            if tasas_finitas(m_b):
                break
            reintentos += 1  # equipo sin partidos locales o visitantes en el remuestreo
        modelos.append(m_b)
    print(f"Reajustes: {len(modelos)} | reintentos por tasa no finita: {reintentos} | {time.time() - t0:.0f}s")

    # Tasas por remuestreo (los 2000) y su distribución
    filas = []
    for b, m in enumerate(modelos):
        fila = {"replica": b, "mu_L": m.mu_L, "mu_V": m.mu_V}
        for e in equipos:
            fila[f"A_L|{e}"] = m.A_L[e]
            fila[f"D_L|{e}"] = m.D_L[e]
            fila[f"A_V|{e}"] = m.A_V[e]
            fila[f"D_V|{e}"] = m.D_V[e]
        filas.append(fila)
    tasas = pd.DataFrame(filas)
    cols = [c for c in tasas.columns if c != "replica"]
    resumen_tasas = pd.DataFrame({
        "parametro": cols,
        "mediana": tasas[cols].median().values,
        "p2_5": tasas[cols].quantile(0.025).values,
        "p97_5": tasas[cols].quantile(0.975).values,
    })

    # Simulación con los primeros n_reajuste_sim reajustes
    reps = []
    for b in range(n_reajuste_sim):
        res = sim.simular(modelos[b], cur, equipos, pendientes, n_sim_rep, np.random.default_rng(SEMILLA_SIM + b))
        p_camp = res["campeon"] / n_sim_rep
        p_desc = res["pos_counts"][:, 17:].sum(axis=1) / n_sim_rep
        pts = res["puntos"].mean(axis=0)
        fila = {"replica": b}
        for i, e in enumerate(equipos):
            fila[f"P_campeon|{e}"] = p_camp[i]
            fila[f"P_descenso|{e}"] = p_desc[i]
            fila[f"puntos|{e}"] = pts[i]
        reps.append(fila)
        if (b + 1) % 20 == 0:
            print(f"Simulados {b + 1}/{n_reajuste_sim} | {time.time() - t0:.0f}s", flush=True)
    rep = pd.DataFrame(reps)

    # Descomposición: varianza total = varianza entre reajustes + error de Monte Carlo
    filas_res = []
    for e in equipos:
        p = rep[f"P_campeon|{e}"].to_numpy()
        pd_ = rep[f"P_descenso|{e}"].to_numpy()
        pt = rep[f"puntos|{e}"].to_numpy()
        mc_var = float(np.mean(p * (1 - p) / n_sim_rep))
        var_total = float(np.var(p, ddof=1))
        var_param = max(var_total - mc_var, 0.0)
        filas_res.append({
            "equipo": e,
            "P_campeon_media": round(p.mean(), 5),
            "P_campeon_p2_5": round(np.percentile(p, 2.5), 5),
            "P_campeon_p97_5": round(np.percentile(p, 97.5), 5),
            "sd_parametros_pp": round(100 * np.sqrt(var_param), 3),
            "sd_monte_carlo_pp": round(100 * np.sqrt(mc_var), 3),
            "P_descenso_media": round(pd_.mean(), 4),
            "P_descenso_p2_5": round(np.percentile(pd_, 2.5), 4),
            "P_descenso_p97_5": round(np.percentile(pd_, 97.5), 4),
            "puntos_media": round(pt.mean(), 2),
            "puntos_p2_5": round(np.percentile(pt, 2.5), 2),
            "puntos_p97_5": round(np.percentile(pt, 97.5), 2),
        })
    resumen = pd.DataFrame(filas_res).sort_values("P_campeon_media", ascending=False)

    SALIDA.mkdir(parents=True, exist_ok=True)
    resumen_tasas.to_csv(SALIDA / f"bootstrap_tasas{sufijo}.csv", index=False, encoding="utf-8")
    rep.to_csv(SALIDA / f"bootstrap_replicas{sufijo}.csv", index=False, encoding="utf-8")
    resumen.to_csv(SALIDA / f"bootstrap_resumen{sufijo}.csv", index=False, encoding="utf-8")
    meta = {"n_reajustes": n_boot, "n_reajustes_simulados": n_reajuste_sim, "n_sim_por_reajuste": n_sim_rep,
            "bloque_jornadas": bloque_jornadas, "semilla_bootstrap": SEMILLA_BOOT,
            "semilla_simulacion_base": SEMILLA_SIM, "reintentos_tasa_no_finita": reintentos,
            "temporada_2026_27_fija": fijar_2026, "segundos": round(time.time() - t0)}
    pd.Series(meta).to_csv(SALIDA / f"bootstrap_meta{sufijo}.csv", encoding="utf-8")
    print(resumen.head(8).to_string(index=False))
    print("\nMetadatos:", meta)
    return resumen, meta


if __name__ == "__main__":
    main()
