"""Medición del efecto del desempate oficial 2026-27 (artículo 10 RFEF; B-030).

Mismas simulaciones de goles (misma semilla y mismo orden de sorteos) que el modelo principal.
Solo cambia la regla de ordenación de equipos empatados en puntos. Así, la diferencia entre ambas corridas
se debe únicamente al desempate.
Interpretación usada para tres o más equipos: clasificación entre empatados (puntos entre ellos); si quedan
empates, se repite recursivamente sobre cada subgrupo empatado. Si un subgrupo no se separa con puntos entre ellos,
se usa diferencia entre ellos, luego diferencia total, goles a favor totales y sorteo.
Salida: outputs/tablas/desempate_oficial_comparacion.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simulacion as sim  # noqa: E402

SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def _h2h(grupo, fh, fa, gh_s, ga_s):
    """Puntos, diferencia y goles a favor entre los equipos del grupo, solo con sus partidos entre ellos."""
    g = set(grupo)
    mp = {i: 0 for i in grupo}
    mgd = {i: 0 for i in grupo}
    mgf = {i: 0 for i in grupo}
    for h, a, x, y in zip(fh, fa, gh_s, ga_s):
        if h in g and a in g:
            mgf[h] += int(x)
            mgf[a] += int(y)
            mgd[h] += int(x - y)
            mgd[a] += int(y - x)
            if x > y:
                mp[h] += 3
            elif y > x:
                mp[a] += 3
            else:
                mp[h] += 1
                mp[a] += 1
    return mp, mgd, mgf


def _ordenar_grupo(grupo, pts, GD, GF, u, fh, fa, gh_s, ga_s):
    if len(grupo) == 1:
        return list(grupo)
    mp, mgd, _ = _h2h(grupo, fh, fa, gh_s, ga_s)
    if len(grupo) == 2:
        return sorted(grupo, key=lambda i: (-mgd[i], -GD[i], -GF[i], -u[i]))
    # Tres o más: clasificación entre empatados por puntos entre ellos
    por_puntos = sorted(grupo, key=lambda i: -mp[i])
    salida = []
    k = 0
    while k < len(por_puntos):
        j = k
        while j + 1 < len(por_puntos) and mp[por_puntos[j + 1]] == mp[por_puntos[k]]:
            j += 1
        sub = por_puntos[k:j + 1]
        if len(sub) == 1:
            salida.extend(sub)
        elif len(sub) == len(grupo):
            # Sin avance: criterio de diferencia entre ellos, total, goles a favor totales y sorteo
            salida.extend(sorted(sub, key=lambda i: (-_h2h(sub, fh, fa, gh_s, ga_s)[1][i], -GD[i], -GF[i], -u[i])))
        else:
            salida.extend(_ordenar_grupo(sub, pts, GD, GF, u, fh, fa, gh_s, ga_s))
        k = j + 1
    return salida


def ordenar_oficial(pts_s, GD_s, GF_s, _unused, u_s, fh, fa, gh_s, ga_s):
    orden_final = []
    for v in sorted(set(pts_s.tolist()), reverse=True):
        grupo = [i for i in range(20) if pts_s[i] == v]
        orden_final.extend(_ordenar_grupo(grupo, pts_s, GD_s, GF_s, u_s, fh, fa, gh_s, ga_s))
    return np.array(orden_final), False, False


def main(n_sim: int = sim.N_SIM):
    datos = sim.cargar_datos_corte()
    modelo, _ = sim.ajustar_pronostico(datos)
    cur, equipos, pendientes = sim.partidos_fijos_y_pendientes(datos)

    res_actual = sim.simular(modelo, cur, equipos, pendientes, n_sim, np.random.default_rng(sim.SEMILLA))
    original = sim._ordenar_con_minililga
    sim._ordenar_con_minililga = ordenar_oficial
    try:
        res_oficial = sim.simular(modelo, cur, equipos, pendientes, n_sim, np.random.default_rng(sim.SEMILLA))
    finally:
        sim._ordenar_con_minililga = original

    p_a = res_actual["campeon"] / n_sim
    p_o = res_oficial["campeon"] / n_sim
    pos_a = res_actual["pos_counts"] / n_sim
    pos_o = res_oficial["pos_counts"] / n_sim
    tabla = pd.DataFrame({
        "equipo": equipos,
        "P_campeon_aproximacion": p_a.round(5),
        "P_campeon_oficial": p_o.round(5),
        "diferencia_pp": ((p_o - p_a) * 100).round(3),
        "max_diferencia_prob_posicion_pp": (np.abs(pos_o - pos_a).max(axis=1) * 100).round(3),
    }).sort_values("P_campeon_aproximacion", ascending=False)
    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA / "desempate_oficial_comparacion.csv", index=False, encoding="utf-8")
    print(tabla.head(8).to_string(index=False))
    print("\nMáxima diferencia en probabilidad de cualquier posición (pp):",
          round(float(np.abs(pos_o - pos_a).max() * 100), 3))
    print("Máxima diferencia en P campeón (pp):", round(float(np.abs(p_o - p_a).max() * 100), 3))
    return tabla


if __name__ == "__main__":
    main()
