"""Sensibilidad (b) del análisis de Monte Carlo: valor de n0 para los ascendidos sin historia (B-017, B-020).

n0 es el peso, en partidos equivalentes por condición, de la referencia de ascendidos frente a los datos
de 2026-27 de Málaga CF, Racing de Santander y Deportivo de La Coruña. Solo cambia las tasas de esos tres clubes.
Se mantiene todo lo demás: Poisson independiente (modelo principal), semilla, número de simulaciones.

Salidas: outputs/tablas/sensibilidad_n0_resumen.csv (campeón, puntos y descenso por club para cada n0).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simulacion as sim  # noqa: E402

VALORES_N0 = [5, 10, sim.N0, 40, 80, 200]
ASCENDIDOS = ["Málaga CF", "Racing de Santander", "Deportivo de La Coruña"]
SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def correr(n0: float, datos, n_sim: int):
    modelo, info = sim.ajustar_pronostico(datos, n0=n0)
    cur, equipos, pendientes = sim.partidos_fijos_y_pendientes(datos)
    rng = np.random.default_rng(sim.SEMILLA)
    res = sim.simular(modelo, cur, equipos, pendientes, n_sim, rng)
    return modelo, equipos, res


def main(n_sim: int = sim.N_SIM):
    datos = sim.cargar_datos_corte()
    filas = []
    for n0 in VALORES_N0:
        modelo, equipos, res = correr(n0, datos, n_sim)
        for club in ASCENDIDOS:
            i = equipos.index(club)
            p_camp = res["campeon"][i] / n_sim
            p_desc = res["pos_counts"][i, 17:].sum() / n_sim  # posiciones 18 a 20
            filas.append({
                "n0": n0,
                "equipo": club,
                "tasa_ataque_local": round(modelo.A_L[club], 4),
                "tasa_defensa_local": round(modelo.D_L[club], 4),
                "tasa_ataque_visitante": round(modelo.A_V[club], 4),
                "tasa_defensa_visitante": round(modelo.D_V[club], 4),
                "puntos_esperados": round(float(res["puntos"][:, i].mean()), 2),
                "P_descenso": round(float(p_desc), 4),
                "P_campeon": round(float(p_camp), 5),
            })
        p_camp_global = res["campeon"] / n_sim
        print(f"n0={n0:>4}: P_campeon Barcelona={p_camp_global[equipos.index('Barcelona')]:.4f} "
              f"Real Madrid={p_camp_global[equipos.index('Real Madrid')]:.4f} "
              f"Atlético={p_camp_global[equipos.index('Ath Madrid')]:.4f}")

    tabla = pd.DataFrame(filas)
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA / "sensibilidad_n0_resumen.csv", index=False, encoding="utf-8")
    print(tabla.to_string(index=False))
    return tabla


if __name__ == "__main__":
    main()
