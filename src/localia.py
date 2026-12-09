"""Comparación de localía (informe, 'Intervalos de incertidumbre y comparación de localía'; B-025).

Estadístico: diferencia media de goles local menos visitante, sobre los partidos de 2020-21 a 2025-26.
Intervalo al 95 % por bootstrap con 2000 remuestreos, dentro de cada temporada y por bloques de jornadas
consecutivas. Cada partido se remuestrea completo (sus dos marcadores van juntos).
Bloque principal: 4 jornadas. Sensibilidad: bloques de 2 y de 6 jornadas (informe).
Asociación observada: no implica causalidad.
Salida: outputs/tablas/localia_diferencia.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "interim" / "partidos_SP1_2020-2027_normalizado.csv"
TABLAS = RAIZ / "outputs" / "tablas"
TEMPORADAS = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
BLOQUES_JORNADAS = [4, 2, 6]
N_BOOT = 2000
SEMILLA = 202630


def cargar() -> pd.DataFrame:
    d = pd.read_csv(ENTRADA, dtype=str, keep_default_na=False, encoding="utf-8")
    d = d[d.Temporada.isin(TEMPORADAS)].copy()
    d["FTHG"] = d.FTHG.astype(int)
    d["FTAG"] = d.FTAG.astype(int)
    d["Jornada"] = d.Jornada.astype(int)
    return d


def sumas_por_bloque(d: pd.DataFrame, k: int) -> dict[str, np.ndarray]:
    """Por temporada: matriz (bloques, [goles locales, goles visitantes, partidos]) con bloques de k jornadas."""
    d = d.assign(bloque=(d.Jornada - 1) // k)
    salida = {}
    for temp, g in d.groupby("Temporada"):
        agg = g.groupby("bloque").agg(sh=("FTHG", "sum"), sa=("FTAG", "sum"), n=("FTHG", "size"))
        salida[temp] = agg[["sh", "sa", "n"]].to_numpy(float)
    return salida


def estimar(bloques: dict[str, np.ndarray], rng: np.random.Generator, n_boot: int) -> dict:
    """Diferencia media (local - visitante) total y por temporada, con remuestreo de bloques dentro de cada temporada."""
    tot_h = np.zeros(n_boot)
    tot_a = np.zeros(n_boot)
    tot_n = np.zeros(n_boot)
    dif_temp = {}
    for temp, arr in bloques.items():
        m = arr.shape[0]
        idx = rng.integers(0, m, size=(n_boot, m))  # m bloques con reemplazo, como en bootstrap_parametros.py
        sh = arr[idx, 0].sum(axis=1)
        sa = arr[idx, 1].sum(axis=1)
        sn = arr[idx, 2].sum(axis=1)
        dif_temp[temp] = (sh - sa) / sn
        tot_h += sh
        tot_a += sa
        tot_n += sn
    dif_total = (tot_h - tot_a) / tot_n
    return {"total": dif_total, "temporadas": dif_temp}


def main(n_boot: int = N_BOOT):
    d = cargar()
    filas = []
    for k in BLOQUES_JORNADAS:
        bloques = sumas_por_bloque(d, k)
        # Estimador puntual sobre todos los partidos
        n_total = sum(arr[:, 2].sum() for arr in bloques.values())
        h_total = sum(arr[:, 0].sum() for arr in bloques.values())
        a_total = sum(arr[:, 1].sum() for arr in bloques.values())
        punto = (h_total - a_total) / n_total
        rng = np.random.default_rng(SEMILLA)
        res = estimar(bloques, rng, n_boot)
        lo, hi = np.percentile(res["total"], [2.5, 97.5])
        filas.append({"bloque_jornadas": k, "alcance": "2020-21 a 2025-26 (total)", "partidos": int(n_total),
                      "media_local": round(h_total / n_total, 4), "media_visitante": round(a_total / n_total, 4),
                      "diferencia": round(punto, 4), "IC95_inf": round(lo, 4), "IC95_sup": round(hi, 4),
                      "compatible_con_cero": bool(lo <= 0 <= hi)})
        for temp in TEMPORADAS:
            g = d[d.Temporada == temp]
            punto_t = (g.FTHG.sum() - g.FTAG.sum()) / len(g)
            lo_t, hi_t = np.percentile(res["temporadas"][temp], [2.5, 97.5])
            filas.append({"bloque_jornadas": k, "alcance": temp, "partidos": len(g),
                          "media_local": round(g.FTHG.mean(), 4), "media_visitante": round(g.FTAG.mean(), 4),
                          "diferencia": round(punto_t, 4), "IC95_inf": round(lo_t, 4), "IC95_sup": round(hi_t, 4),
                          "compatible_con_cero": bool(lo_t <= 0 <= hi_t)})
    tabla = pd.DataFrame(filas)
    TABLAS.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(TABLAS / "localia_diferencia.csv", index=False, encoding="utf-8")
    print(tabla.to_string(index=False))
    return tabla


if __name__ == "__main__":
    main()
