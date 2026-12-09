"""Simulación de pretemporada (informe, sección 'Simulación Monte Carlo del campeonato', comparación adicional; B-028).

Los 380 partidos ida y vuelta de los 20 participantes de 2026-27 se simulan, sin resultados fijos.
Ajuste solo con datos de 2020-21 a 2025-26; pesos de 730 días referidos al 1 de julio de 2026
(inicio de la temporada 2026-27). Los tres ascendidos no tienen partidos antes del corte: sus tasas
salen solo de la referencia de ascendidos (B-012). Presentada por separado del pronóstico actualizado.
Salida: outputs/tablas/pretemporada_resumen.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simulacion as sim  # noqa: E402

PRE_CORTE = pd.Timestamp("2026-07-01")
TEMPORADAS_PRE = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def main(n_sim: int = sim.N_SIM):
    datos = sim.cargar_datos_corte()
    hist = datos[datos.Temporada.isin(TEMPORADAS_PRE)].copy()
    equipos = sorted(set(datos[datos.Temporada == sim.TEMPORADA].HomeTeam) |
                     set(datos[datos.Temporada == sim.TEMPORADA].AwayTeam))
    assert len(equipos) == 20, len(equipos)
    pendientes = [(h, a) for h in equipos for a in equipos if h != a]
    assert len(pendientes) == 380

    corte_original = sim.CORTE
    sim.CORTE = PRE_CORTE
    try:
        modelo, info = sim.ajustar_pronostico(hist)
    finally:
        sim.CORTE = corte_original
    cur = hist.iloc[0:0]  # sin partidos fijos
    info_sin_datos = set(sim.mb.NOMBRE_DATOS[c] for c in sim.mb.SIN_HISTORIAL)  # ascendidos: solo referencia
    rng = np.random.default_rng(sim.SEMILLA)
    res = sim.simular(modelo, cur, equipos, pendientes, n_sim, rng)

    p = res["campeon"] / n_sim
    se = np.sqrt(p * (1 - p) / n_sim)
    pts = res["puntos"]
    p_desc = res["pos_counts"][:, 17:].sum(axis=1) / n_sim
    tabla = pd.DataFrame({
        "equipo": equipos,
        "origen": ["referencia (sin partidos antes del corte)" if e in info_sin_datos else modelo.origen[e]
                   for e in equipos],
        "P_campeon": p.round(5),
        "EE_monte_carlo": se.round(5),
        "P_descenso": p_desc.round(4),
        "puntos_esperados": pts.mean(axis=0).round(2),
        "puntos_p5": np.percentile(pts, 5, axis=0),
        "puntos_p50": np.percentile(pts, 50, axis=0),
        "puntos_p95": np.percentile(pts, 95, axis=0),
    }).sort_values("P_campeon", ascending=False)
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA / "pretemporada_resumen.csv", index=False, encoding="utf-8")
    meta = {"n_sim": n_sim, "semilla": sim.SEMILLA, "datos_hasta": "2025-2026",
            "referencia_fecha": str(PRE_CORTE.date()), "partidos_simulados": len(pendientes),
            "partidos_fijos": 0, "semivida": sim.SEMIVIDA, "n0_ascendidos": "sin datos de 2026-27 (referencia pura)"}
    pd.Series(meta).to_csv(SALIDA / "pretemporada_meta.csv", encoding="utf-8")
    print(tabla.head(10).to_string(index=False))
    print("\nMetadatos:", meta)
    return tabla


if __name__ == "__main__":
    main()
