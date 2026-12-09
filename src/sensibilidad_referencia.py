"""Sensibilidad (punto 4 del informe): referencia de ascendidos excluyendo por turno cada temporada de ascenso (B-027).

Escenarios: base (las 15 entradas de B-012) y, por cada temporada de entrada, la referencia recalculada sin
sus tres entradas. Modelo principal (Poisson independiente), n0 = 19, misma semilla y 100,000 simulaciones.
Salida: outputs/tablas/sensibilidad_referencia_resumen.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_base as mb  # noqa: E402
import simulacion as sim  # noqa: E402

SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"
ASCENDIDOS = ["Málaga CF", "Racing de Santander", "Deportivo de La Coruña"]
EQUIPOS_REF = ["Barcelona", "Real Madrid", "Ath Madrid"]


def escenarios():
    yield "base", list(mb.ENTRADAS_ASCENSO)
    for temp in sorted({t for t, _ in mb.ENTRADAS_ASCENSO}):
        yield f"sin {temp}", [e for e in mb.ENTRADAS_ASCENSO if e[0] != temp]


def main(n_sim: int = sim.N_SIM):
    datos = sim.cargar_datos_corte()
    cur, equipos, pendientes = sim.partidos_fijos_y_pendientes(datos)
    filas = []
    for nombre, entradas in escenarios():
        modelo, _ = sim.ajustar_pronostico(datos, entradas=entradas)
        rng = np.random.default_rng(sim.SEMILLA)
        res = sim.simular(modelo, cur, equipos, pendientes, n_sim, rng)
        p_camp = res["campeon"] / n_sim
        p_desc = res["pos_counts"][:, 17:].sum(axis=1) / n_sim
        pts = res["puntos"].mean(axis=0)
        fila = {"escenario": nombre, "entradas_usadas": len(entradas),
                "ref_A_L": round(float(np.mean([modelo.A_L[e] for e in ASCENDIDOS])), 4)}
        for club in EQUIPOS_REF + ASCENDIDOS:
            i = equipos.index(club)
            fila[f"P_campeon|{club}"] = round(float(p_camp[i]), 5)
            fila[f"puntos|{club}"] = round(float(pts[i]), 2)
            fila[f"P_descenso|{club}"] = round(float(p_desc[i]), 4)
        filas.append(fila)
        print(nombre, {k: v for k, v in fila.items() if k.startswith("P_campeon")}, flush=True)
    tabla = pd.DataFrame(filas)
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA / "sensibilidad_referencia_resumen.csv", index=False, encoding="utf-8")
    print(tabla.T.to_string())
    return tabla


if __name__ == "__main__":
    main()
