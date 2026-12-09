"""Simulación Monte Carlo del campeonato 2026-2027 (informe, sección 'Simulación Monte Carlo del campeonato').

Pasos:
1. Modelo para el pronóstico actualizado: datos de todas las temporadas hasta el corte (26/10/2026),
   con ponderación temporal de 730 días referida al corte (B-014). Los ascendidos sin historia combinan
   la referencia de ascendidos (B-012) con sus partidos de 2026-27, con peso de referencia n0 (B-017).
2. Partidos fijos: los 99 jugados, con su marcador real.
3. Partidos simulados: los pares ordenados (local, visitante) pendientes. Con 20 equipos son 380 pares en total.
   Los 281 pendientes salen de quitar los 99 jugados (no depende del calendario de las jornadas 11 a 38).
4. Goles ~ Poisson independiente con tasas fijas dentro de cada simulación.
5. Clasificación con desempates: puntos; luego mini-liga entre los empatados (puntos, diferencia y goles a favor
   entre ellos); luego diferencia y goles a favor totales; por último sorteo uniforme, que se cuenta explícitamente.
   La mini-liga se aplica una sola ronda (aproximación al reglamento, que la repite entre los que sigan empatados).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_base as mb  # noqa: E402
import validacion_temporal as vt  # noqa: E402

CORTE = pd.Timestamp("2026-10-26")
SEMIVIDA = 730
N0 = 19  # peso de la referencia para ascendidos, en partidos equivalentes por condición (B-017)
N_SIM = 100_000
SEMILLA = 202627
CHUNK = 10_000
TEMPORADA = "2026-2027"
SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def cargar_datos_corte() -> pd.DataFrame:
    df = pd.read_csv(mb.ENTRADA, dtype=str, keep_default_na=False, encoding="utf-8")
    df["Date"] = pd.to_datetime(df.Date, format="%Y-%m-%d")
    df["FTHG"] = df.FTHG.astype(int)
    df["FTAG"] = df.FTAG.astype(int)
    return df


def ajustar_pronostico(datos: pd.DataFrame, n0: float = N0, entradas=None) -> tuple[mb.ModeloBase, dict]:
    """Modelo para el pronóstico. Datos hasta el corte; pesos referidos al corte.
    entradas: lista de (temporada, equipo) para la referencia de ascendidos; None = la regla de B-012 (por defecto)."""
    historia = datos[datos.Date <= CORTE].copy()
    entradas = list(mb.ENTRADAS_ASCENSO) if entradas is None else list(entradas)
    modelo, ref_idx = vt.ajustar_ponderado(historia, SEMIVIDA, CORTE, entradas)

    # Ascendidos sin historia: combinar la referencia con sus partidos de la temporada
    cur = historia[historia.Temporada == TEMPORADA]
    info = {}
    for club in mb.SIN_HISTORIAL:
        e = mb.NOMBRE_DATOS[club]
        loc = cur[cur.HomeTeam == e]
        vis = cur[cur.AwayTeam == e]
        w_loc = vt.pesos(loc.Date, CORTE, SEMIVIDA)
        w_vis = vt.pesos(vis.Date, CORTE, SEMIVIDA)
        W_L, W_V = w_loc.sum(), w_vis.sum()
        S_L, C_L = (w_loc * loc.FTHG).sum(), (w_loc * loc.FTAG).sum()
        S_V, C_V = (w_vis * vis.FTAG).sum(), (w_vis * vis.FTHG).sum()
        mu_L, mu_V = modelo.mu_L, modelo.mu_V
        # tasas a posteriori: (n0 * referencia + datos) / (n0 + W), en goles por partido
        r_AL = (n0 * mu_L * ref_idx["A_L"] + S_L) / (n0 + W_L)
        r_DL = (n0 * mu_V * ref_idx["D_L"] + C_L) / (n0 + W_L)
        r_AV = (n0 * mu_V * ref_idx["A_V"] + S_V) / (n0 + W_V)
        r_DV = (n0 * mu_L * ref_idx["D_V"] + C_V) / (n0 + W_V)
        modelo.A_L[e] = r_AL / mu_L
        modelo.D_L[e] = r_DL / mu_V
        modelo.A_V[e] = r_AV / mu_V
        modelo.D_V[e] = r_DV / mu_L
        modelo.origen[e] = "referencia+datos"
        info[e] = {"partidos_2026-27": len(loc) + len(vis), "peso_datos": round(W_L + W_V, 3),
                   "n0": n0}
    return modelo, info


def partidos_fijos_y_pendientes(datos: pd.DataFrame):
    cur = datos[datos.Temporada == TEMPORADA].copy()
    jugados = set(zip(cur.HomeTeam, cur.AwayTeam))
    equipos = sorted(set(cur.HomeTeam) | set(cur.AwayTeam))
    assert len(equipos) == 20, len(equipos)
    pendientes = [(h, a) for h in equipos for a in equipos if h != a and (h, a) not in jugados]
    return cur, equipos, pendientes


def simular(modelo: mb.ModeloBase, cur: pd.DataFrame, equipos: list[str], pendientes: list[tuple[str, str]],
            n_sim: int, rng: np.random.Generator, muestreo=None):
    """muestreo: None (Poisson independiente, por defecto) o función f(rng, c) -> (goles_local, goles_visitante),
    cada una de forma (c, n_pendientes). Lo usa la sensibilidad con otra distribución de goles (B-019)."""
    idx = {e: i for i, e in enumerate(equipos)}
    fh_idx = np.array([idx[h] for h in cur.HomeTeam] + [idx[h] for h, _ in pendientes])
    fa_idx = np.array([idx[a] for a in cur.AwayTeam] + [idx[a] for _, a in pendientes])
    n_fij = len(cur)
    n_pend = len(pendientes)
    lam_L = np.array([modelo.lambdas(h, a)[0] for h, a in pendientes])
    lam_V = np.array([modelo.lambdas(h, a)[1] for h, a in pendientes])
    g_fijo_h = cur.FTHG.to_numpy()
    g_fijo_a = cur.FTAG.to_numpy()
    n_partidos = n_fij + n_pend
    Hm = np.zeros((n_partidos, 20))
    Hm[np.arange(n_partidos), fh_idx] = 1
    Am = np.zeros((n_partidos, 20))
    Am[np.arange(n_partidos), fa_idx] = 1

    campeon = np.zeros(20, dtype=np.int64)
    pos_counts = np.zeros((20, 20), dtype=np.int64)
    puntos_todas = np.zeros((n_sim, 20), dtype=np.int32)
    sorteo_campeon = 0
    sorteo_alguna = 0
    sims_empate_pts = 0

    hecho = 0
    while hecho < n_sim:
        c = min(CHUNK, n_sim - hecho)
        gh = np.empty((c, n_partidos), dtype=np.int32)
        ga = np.empty((c, n_partidos), dtype=np.int32)
        gh[:, :n_fij] = g_fijo_h
        ga[:, :n_fij] = g_fijo_a
        if muestreo is None:
            gh[:, n_fij:] = rng.poisson(lam_L, size=(c, n_pend))
            ga[:, n_fij:] = rng.poisson(lam_V, size=(c, n_pend))
        else:
            gh[:, n_fij:], ga[:, n_fij:] = muestreo(rng, c)

        ph = 3 * (gh > ga) + (gh == ga)
        pa = 3 * (ga > gh) + (gh == ga)
        pts = ph @ Hm + pa @ Am
        GF = gh @ Hm + ga @ Am
        GA = ga @ Hm + gh @ Am
        GD = GF - GA
        u = rng.random((c, 20))

        # Orden base por puntos, diferencia, goles a favor y sorteo (válido si no hay empate en puntos)
        key = (pts * 1000 + (GD + 200)) * 1000 + GF + u
        orden = np.argsort(-key, axis=1)

        # Sorteo: una comparación de empate en puntos
        tiene_empate = (np.sort(pts, axis=1)[:, 1:] == np.sort(pts, axis=1)[:, :-1]).any(axis=1)
        filas_tie = np.where(tiene_empate)[0]
        sims_empate_pts += len(filas_tie)
        for s in filas_tie:
            ord_s, flag_champ, flag_any = _ordenar_con_minililga(
                pts[s], GD[s], GF[s], GF[s], u[s], fh_idx, fa_idx, gh[s], ga[s])
            orden[s] = ord_s
            sorteo_alguna += int(flag_any)
            sorteo_campeon += int(flag_champ)

        np.add.at(campeon, orden[:, 0], 1)
        for p in range(20):
            np.add.at(pos_counts, (orden[:, p], np.full(c, p)), 1)
        puntos_todas[hecho:hecho + c] = pts
        hecho += c

    return {
        "campeon": campeon,
        "pos_counts": pos_counts,
        "puntos": puntos_todas,
        "sorteo_campeon": sorteo_campeon,
        "sorteo_alguna": sorteo_alguna,
        "sims_con_empate_puntos": sims_empate_pts,
    }


def _ordenar_con_minililga(pts_s, GD_s, GF_s, _unused, u_s, fh, fa, gh_s, ga_s):
    """Ordena los 20 equipos de una simulación con mini-liga en cada grupo empatado en puntos.

    Criterios dentro del grupo: puntos entre ellos, diferencia entre ellos, goles a favor entre ellos;
    después diferencia total, goles a favor totales y sorteo uniforme.
    Devuelve (orden, bandera_sorteo_campeón, bandera_sorteo_en_alguna_posición).
    flag_campeón = True si la posición 1 se decidió solo por el sorteo.
    """
    orden_final = []
    flag_any = False
    flag_champ = False
    for v in sorted(set(pts_s.tolist()), reverse=True):
        grupo = [i for i in range(20) if pts_s[i] == v]
        if len(grupo) == 1:
            orden_final.append(grupo[0])
            continue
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
        ordenado = sorted(grupo, key=lambda i: (-mp[i], -mgd[i], -mgf[i], -GD_s[i], -GF_s[i], -u_s[i]))
        criterios = {i: (mp[i], mgd[i], mgf[i], GD_s[i], GF_s[i]) for i in grupo}
        for k in range(len(ordenado) - 1):
            i, j = ordenado[k], ordenado[k + 1]
            if criterios[i] == criterios[j]:
                flag_any = True
                if not orden_final and k == 0:
                    flag_champ = True
        orden_final.extend(ordenado)
    return np.array(orden_final), flag_champ, flag_any


def main(n_sim: int = N_SIM):
    datos = cargar_datos_corte()
    modelo, info = ajustar_pronostico(datos)
    cur, equipos, pendientes = partidos_fijos_y_pendientes(datos)
    print(f"Jugados: {len(cur)} | Pendientes: {len(pendientes)} | Total pares: {len(cur) + len(pendientes)}")
    rng = np.random.default_rng(SEMILLA)
    res = simular(modelo, cur, equipos, pendientes, n_sim, rng)

    p = res["campeon"] / n_sim
    se = np.sqrt(p * (1 - p) / n_sim)
    pts = res["puntos"]
    resumen = pd.DataFrame({
        "equipo": equipos,
        "origen": [modelo.origen[e] for e in equipos],
        "partidos_jugados": [int(((cur.HomeTeam == e) | (cur.AwayTeam == e)).sum()) for e in equipos],
        "P_campeon": p.round(5),
        "EE_monte_carlo": se.round(5),
        "puntos_esperados": pts.mean(axis=0).round(2),
        "puntos_p5": np.percentile(pts, 5, axis=0),
        "puntos_p50": np.percentile(pts, 50, axis=0),
        "puntos_p95": np.percentile(pts, 95, axis=0),
    }).sort_values("P_campeon", ascending=False)
    SALIDA.mkdir(parents=True, exist_ok=True)
    resumen.to_csv(SALIDA / "montecarlo_2026-27_resumen.csv", index=False, encoding="utf-8")
    pd.DataFrame(res["pos_counts"] / n_sim, index=equipos,
                 columns=[f"pos_{k+1}" for k in range(20)]).round(5).to_csv(
        SALIDA / "montecarlo_2026-27_posiciones.csv", encoding="utf-8")
    meta = {"n_sim": n_sim, "semilla": SEMILLA, "semivida": SEMIVIDA, "n0": N0, "corte": str(CORTE.date()),
            "pendientes": len(pendientes), "sorteo_campeon": res["sorteo_campeon"],
            "sorteo_alguna_posicion": res["sorteo_alguna"],
            "sims_con_empate_en_puntos": res["sims_con_empate_puntos"]}
    pd.Series(meta).to_csv(SALIDA / "montecarlo_2026-27_meta.csv", encoding="utf-8")
    print(resumen.to_string(index=False))
    print("\nMetadatos:", meta)
    print("Clubes con ajuste de referencia + datos:", info)
    return resumen, meta


if __name__ == "__main__":
    main()
