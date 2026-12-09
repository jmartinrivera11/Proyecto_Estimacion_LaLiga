"""Validación temporal del modelo base (informe, sección 'Validación temporal y límites del análisis').

Protocolo:
- Selección de la ponderación temporal: entrenar con información hasta 2023-2024 y predecir 2024-2025.
- Evaluación final (una sola vez): con la ponderación elegida, entrenar con datos hasta 2024-2025 y
  predecir 2025-2026.

Durante cada validación solo se usa información anterior a la temporada evaluada.
Ponderación: w = 0.5 ** (días_hasta_inicio_de_temporada / semivida), o w = 1 si no hay ponderación.

Métricas:
- Brier por partido para victoria local, empate y victoria visitante (suma sobre los tres resultados,
  promediada por partido; menor es mejor).
- Error de puntos por equipo: |puntos esperados - puntos observados| al cierre de la temporada, promediado
  sobre los 20 equipos (MAE) y su raíz cuadrática media (RMSE).

Referencia: Poisson con las medias de liga de entrenamiento, sin índices de equipo.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import poisson

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_base as mb  # noqa: E402

MAXG = 12
SEMIVIDAS = [365, 730, 1095, None]  # None = sin ponderación
TEMPORADA_SELECCION = "2024-2025"
TEMPORADA_FINAL = "2025-2026"
ORDEN = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]


def inicio_temporada(temp: str) -> pd.Timestamp:
    anio = int(temp.split("-")[0])
    return pd.Timestamp(f"{anio}-07-01")


def pesos(fechas: pd.Series, ref: pd.Timestamp, semivida):
    if semivida is None:
        return np.ones(len(fechas))
    dias = (ref - fechas).dt.days.clip(lower=0).to_numpy()
    return 0.5 ** (dias / semivida)


def probs_resultado(lam_L: float, lam_V: float) -> tuple[float, float, float]:
    """P(local gana), P(empate), P(visitante gana) con Poisson independiente truncada y normalizada."""
    k = np.arange(MAXG + 1)
    pl = poisson.pmf(k, lam_L)
    pv = poisson.pmf(k, lam_V)
    M = np.outer(pl, pv)
    M = M / M.sum()
    pH = np.tril(M, -1).sum()  # filas > columnas: goles locales > visitantes
    pD = np.trace(M)
    pA = np.triu(M, 1).sum()
    return float(pH), float(pD), float(pA)


def ajustar_ponderado(train: pd.DataFrame, semivida, ref: pd.Timestamp,
                      entradas_disponibles: list[tuple[str, str]]) -> mb.ModeloBase:
    """Índices ponderados por tiempo. Medias de liga ponderadas en la misma escala."""
    w = pesos(train.Date, ref, semivida)
    t = train.assign(w=w, wHG=w * train.FTHG, wAG=w * train.FTAG)
    mu_L = t.wHG.sum() / t.w.sum()
    mu_V = t.wAG.sum() / t.w.sum()
    equipos = sorted(set(t.HomeTeam) | set(t.AwayTeam))
    A_L, D_L, A_V, D_V, origen = {}, {}, {}, {}, {}
    for e in equipos:
        loc = t[t.HomeTeam == e]
        vis = t[t.AwayTeam == e]
        sw_loc = loc.w.sum()
        sw_vis = vis.w.sum()
        A_L[e] = (loc.wHG.sum() / sw_loc) / mu_L
        D_L[e] = (loc.wAG.sum() / sw_loc) / mu_V
        A_V[e] = (vis.wAG.sum() / sw_vis) / mu_V
        D_V[e] = (vis.wHG.sum() / sw_vis) / mu_L
        origen[e] = "historia"
    modelo = mb.ModeloBase(mu_L=mu_L, mu_V=mu_V, A_L=A_L, D_L=D_L, A_V=A_V, D_V=D_V, origen=origen)

    # Referencia de ascendidos con entradas anteriores a la temporada evaluada (B-012)
    if entradas_disponibles:
        filas = []
        for temp, eq in entradas_disponibles:
            g = train[train.Temporada == temp]
            m_L, m_V, aL, dL, aV, dV, _ = mb.indices(g)
            filas.append({"A_L": aL[eq], "D_L": dL[eq], "A_V": aV[eq], "D_V": dV[eq]})
        ref_idx = pd.DataFrame(filas).mean().to_dict()
    else:
        ref_idx = None
    return modelo, ref_idx


def predecir(modelo: mb.ModeloBase, ref_idx, partidos: pd.DataFrame, equipos_sin_historia: set[str]):
    """Probabilidades por partido. Equipos sin historia usan la referencia de ascendidos."""
    if equipos_sin_historia:
        if ref_idx is None:
            raise ValueError("Equipos sin historia y sin referencia disponible")
        for e in equipos_sin_historia:
            modelo.A_L[e] = ref_idx["A_L"]
            modelo.D_L[e] = ref_idx["D_L"]
            modelo.A_V[e] = ref_idx["A_V"]
            modelo.D_V[e] = ref_idx["D_V"]
    out = []
    for loc, vis in zip(partidos.HomeTeam, partidos.AwayTeam):
        lL, lV = modelo.lambdas(loc, vis)
        out.append(probs_resultado(lL, lV))
    return np.array(out)


def predecir_referencia(mu_L: float, mu_V: float, n: int) -> np.ndarray:
    p = probs_resultado(mu_L, mu_V)
    return np.tile(np.array(p), (n, 1))


def brier(probs: np.ndarray, resultados: pd.Series) -> float:
    o = np.column_stack([(resultados == "H"), (resultados == "D"), (resultados == "A")]).astype(float)
    return float(((probs - o) ** 2).sum(axis=1).mean())


def puntos_esperados_vs_observados(partidos: pd.DataFrame, probs: np.ndarray) -> pd.DataFrame:
    pts_esp = {}
    pts_obs = {}
    for (loc, vis, res), (pH, pD, pA) in zip(
            zip(partidos.HomeTeam, partidos.AwayTeam, partidos.FTR), probs):
        pts_esp[loc] = pts_esp.get(loc, 0) + 3 * pH + pD
        pts_esp[vis] = pts_esp.get(vis, 0) + 3 * pA + pD
        pts_obs.setdefault(loc, 0)
        pts_obs.setdefault(vis, 0)
        if res == "H":
            pts_obs[loc] += 3
        elif res == "A":
            pts_obs[vis] += 3
        else:
            pts_obs[loc] += 1
            pts_obs[vis] += 1
    eq = sorted(pts_obs)
    return pd.DataFrame({"equipo": eq,
                         "esperados": [round(pts_esp[e], 2) for e in eq],
                         "observados": [pts_obs[e] for e in eq]})


def evaluar(temp_eval: str, semivida, datos: pd.DataFrame) -> dict:
    """Entrena con temporadas anteriores a temp_eval y evalúa temp_eval."""
    idx = ORDEN.index(temp_eval)
    anteriores = ORDEN[:idx]
    train = datos[datos.Temporada.isin(anteriores)].copy()
    test = datos[datos.Temporada == temp_eval].copy()
    ref = inicio_temporada(temp_eval)

    entradas = [(t, e) for (t, e) in mb.ENTRADAS_ASCENSO if ORDEN.index(t) < idx]
    modelo, ref_idx = ajustar_ponderado(train, semivida, ref, entradas)

    vistos = set(train.HomeTeam) | set(train.AwayTeam)
    eq_test = set(test.HomeTeam) | set(test.AwayTeam)
    sin_historia = {e for e in eq_test if e not in vistos}

    probs_m = predecir(modelo, ref_idx, test, sin_historia)
    probs_r = predecir_referencia(modelo.mu_L, modelo.mu_V, len(test))

    tabla_m = puntos_esperados_vs_observados(test, probs_m)
    tabla_r = puntos_esperados_vs_observados(test, probs_r)
    err_m = (tabla_m.esperados - tabla_m.observados).abs()
    err_r = (tabla_r.esperados - tabla_r.observados).abs()

    return {
        "temporada": temp_eval,
        "semivida": semivida if semivida is not None else "sin_ponderar",
        "n_partidos": len(test),
        "sin_historia": ",".join(sorted(sin_historia)),
        "brier_modelo": round(brier(probs_m, test.FTR), 5),
        "brier_referencia": round(brier(probs_r, test.FTR), 5),
        "mae_puntos_modelo": round(err_m.mean(), 3),
        "mae_puntos_referencia": round(err_r.mean(), 3),
        "rmse_puntos_modelo": round(np.sqrt(((tabla_m.esperados - tabla_m.observados) ** 2).mean()), 3),
        "rmse_puntos_referencia": round(np.sqrt(((tabla_r.esperados - tabla_r.observados) ** 2).mean()), 3),
    }, tabla_m


def cargar_datos() -> pd.DataFrame:
    df = pd.read_csv(mb.ENTRADA, dtype=str, keep_default_na=False, encoding="utf-8")
    df = df[df.Temporada.isin(ORDEN)].copy()
    df["FTHG"] = df.FTHG.astype(int)
    df["FTAG"] = df.FTAG.astype(int)
    df["Date"] = pd.to_datetime(df.Date, format="%Y-%m-%d")
    return df


def main():
    datos = cargar_datos()
    filas = []
    for sv in SEMIVIDAS:
        r, _ = evaluar(TEMPORADA_SELECCION, sv, datos)
        filas.append(r)
    seleccion = pd.DataFrame(filas)
    # Elección: menor Brier del modelo en 2024-2025
    mejor = seleccion.loc[seleccion.brier_modelo.idxmin()]
    semivida_elegida = None if mejor.semivida == "sin_ponderar" else int(mejor.semivida)

    final, tabla_final = evaluar(TEMPORADA_FINAL, semivida_elegida, datos)
    # Para transparencia se reportan todas las opciones en la evaluación final, sin elegir por ellas
    todas_final = pd.DataFrame([evaluar(TEMPORADA_FINAL, sv, datos)[0] for sv in SEMIVIDAS])

    out = Path(__file__).resolve().parents[1] / "outputs" / "tablas"
    out.mkdir(parents=True, exist_ok=True)
    seleccion.to_csv(out / "validacion_seleccion_2024-25.csv", index=False, encoding="utf-8")
    todas_final.to_csv(out / "validacion_final_2025-26_todas.csv", index=False, encoding="utf-8")
    tabla_final.to_csv(out / "validacion_final_2025-26_puntos_equipo.csv", index=False, encoding="utf-8")

    print("Selección (entrenado hasta 2023-24, predicho 2024-25):")
    print(seleccion.to_string(index=False))
    print(f"\nSemivida elegida por menor Brier: {mejor.semivida}")
    print("\nEvaluación final (entrenado hasta 2024-25, predicho 2025-26) con la opción elegida:")
    print(pd.Series(final).to_string())
    print("\nTodas las opciones en 2025-26 (solo informativo, no se usó para elegir):")
    print(todas_final.to_string(index=False))
    return seleccion, final, todas_final


if __name__ == "__main__":
    main()
