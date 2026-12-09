"""Sensibilidad (a) del análisis de Monte Carlo: goles ~ Conway-Maxwell-Poisson con la misma media (B-016, B-019).

Distribución CMP(lambda', nu):  P(Y=y) = lambda'^y / (y!)^nu / Z(lambda', nu),  y = 0, 1, 2, ...
- nu = 1 es la Poisson de referencia. nu > 1 da subdispersión; nu < 1 da sobredispersión.
- La media se fija en la del modelo principal: para cada partido se busca lambda' tal que E[Y] = mu_i.
  Así solo cambia la forma de la distribución, no las tasas de goles.
- nu se estima por máxima verosimilitud ponderada (mismos pesos de 730 días referidos al corte que el pronóstico),
  sobre los mismos partidos de entrenamiento y con las mismas medias del modelo principal.

Salidas: outputs/tablas/sensibilidad_cmp_resumen.csv, sensibilidad_cmp_meta.csv.
La corrida con Poisson (nu = 1) se usa como control: debe reproducir montecarlo_2026-27_resumen.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import gammaln

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_base as mb  # noqa: E402
import simulacion as sim  # noqa: E402
import validacion_temporal as vt  # noqa: E402

K = 60  # soporte 0..K; la masa fuera es despreciable para medias de hasta unos 5 goles
Y = np.arange(K + 1)
LOGFACT = gammaln(Y + 1.0)
GRID_LOG_LAMBDA = np.linspace(np.log(1e-3), np.log(1e4), 8000)  # nu = 3 necesita lambda' ≈ media^3
NU_LIMITES = (0.3, 3.0)
SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def pmf_cmp(lam_p: np.ndarray, nu: float) -> np.ndarray:
    """Matriz (n, K+1) con P(Y=y) para cada lambda' de lam_p."""
    logw = np.outer(np.log(lam_p), Y) - nu * LOGFACT[None, :]
    logw -= logw.max(axis=1, keepdims=True)
    w = np.exp(logw)
    return w / w.sum(axis=1, keepdims=True)


def lambda_prima_para_media(mu: np.ndarray, nu: float) -> np.ndarray:
    """lambda' tal que la media de CMP(lambda', nu) sea mu, por interpolación en una rejilla monótona."""
    lam_grid = np.exp(GRID_LOG_LAMBDA)
    medias = pmf_cmp(lam_grid, nu) @ Y
    if np.any(np.diff(medias) <= 0):
        raise RuntimeError("La media de la CMP no es creciente en lambda' con este nu")
    if mu.min() < medias[0] or mu.max() > medias[-1]:
        raise RuntimeError("Media fuera de la rejilla de lambda'")
    return np.exp(np.interp(mu, medias, GRID_LOG_LAMBDA))


def log_verosimilitud(y: np.ndarray, mu: np.ndarray, w: np.ndarray, nu: float) -> float:
    lp = lambda_prima_para_media(mu, nu)
    P = pmf_cmp(lp, nu)
    ll = np.log(P[np.arange(len(y)), y] + 1e-300)
    return float((w * ll).sum())


def estimar_nu(y: np.ndarray, mu: np.ndarray, w: np.ndarray) -> tuple[float, float]:
    """Máxima verosimilitud de nu con la media fija. Devuelve (nu_hat, logL(nu_hat) - logL(1))."""
    res = minimize_scalar(lambda nu: -log_verosimilitud(y, mu, w, nu), bounds=NU_LIMITES,
                          method="bounded", options={"xatol": 1e-5})
    nu_hat = float(res.x)
    delta = log_verosimilitud(y, mu, w, nu_hat) - log_verosimilitud(y, mu, w, 1.0)
    return nu_hat, float(delta)


def muestreador_cmp(mu_L: np.ndarray, mu_V: np.ndarray, nu: float):
    """Función (rng, c) -> (goles_L, goles_V) con CMP de media mu_L y mu_V, por inversión de la CDF."""
    PL = np.cumsum(pmf_cmp(lambda_prima_para_media(mu_L, nu), nu), axis=1)
    PV = np.cumsum(pmf_cmp(lambda_prima_para_media(mu_V, nu), nu), axis=1)
    n = len(mu_L)

    def f(rng: np.random.Generator, c: int):
        uL = rng.random((c, n))
        uV = rng.random((c, n))
        GL = np.empty((c, n), dtype=np.int32)
        GV = np.empty((c, n), dtype=np.int32)
        for j in range(n):
            GL[:, j] = np.minimum(np.searchsorted(PL[j], uL[:, j], side="right"), K)
            GV[:, j] = np.minimum(np.searchsorted(PV[j], uV[:, j], side="right"), K)
        return GL, GV

    return f


def main(n_sim: int = sim.N_SIM):
    datos = sim.cargar_datos_corte()
    modelo, _ = sim.ajustar_pronostico(datos)
    historia = datos[datos.Date <= sim.CORTE].copy()

    # Datos de estimación de nu: mismos partidos y pesos que el pronóstico
    lL = np.array([modelo.lambdas(h, a)[0] for h, a in zip(historia.HomeTeam, historia.AwayTeam)])
    lV = np.array([modelo.lambdas(h, a)[1] for h, a in zip(historia.HomeTeam, historia.AwayTeam)])
    w_partido = vt.pesos(historia.Date, sim.CORTE, sim.SEMIVIDA)
    y = np.concatenate([historia.FTHG.to_numpy(), historia.FTAG.to_numpy()]).astype(int)
    mu = np.concatenate([lL, lV])
    w = np.concatenate([w_partido, w_partido])

    nu_hat, delta_ll = estimar_nu(y, mu, w)
    nu_sin_pesos, delta_sin_pesos = estimar_nu(y, mu, np.ones_like(w))
    print(f"nu ponderado = {nu_hat:.4f} (logL CMP - logL Poisson = {delta_ll:.2f})")
    print(f"nu sin ponderar = {nu_sin_pesos:.4f} (delta = {delta_sin_pesos:.2f})")

    # Control de media: la CMP ajustada debe tener media igual a mu
    medias_ajustadas = pmf_cmp(lambda_prima_para_media(mu, nu_hat), nu_hat) @ Y
    err_media = float(np.max(np.abs(medias_ajustadas - mu)))
    print(f"Máximo error absoluto en la media por partido: {err_media:.2e}")

    cur, equipos, pendientes = sim.partidos_fijos_y_pendientes(datos)
    lam_L_pend = np.array([modelo.lambdas(h, a)[0] for h, a in pendientes])
    lam_V_pend = np.array([modelo.lambdas(h, a)[1] for h, a in pendientes])

    rng_p = np.random.default_rng(sim.SEMILLA)
    res_p = sim.simular(modelo, cur, equipos, pendientes, n_sim, rng_p)

    rng_c = np.random.default_rng(sim.SEMILLA)
    res_c = sim.simular(modelo, cur, equipos, pendientes, n_sim, rng_c,
                        muestreo=muestreador_cmp(lam_L_pend, lam_V_pend, nu_hat))

    # Control de la muestra: media simulada de goles de partidos pendientes frente a la media del modelo
    rng_chk = np.random.default_rng(1)
    gL, gV = muestreador_cmp(lam_L_pend, lam_V_pend, nu_hat)(rng_chk, 20_000)
    print(f"Media simulada vs modelo (local, máx. abs.): {np.max(np.abs(gL.mean(axis=0) - lam_L_pend)):.4f}")

    def resumen(res):
        p = res["campeon"] / n_sim
        return p, np.sqrt(p * (1 - p) / n_sim), res["puntos"].mean(axis=0)

    p_p, se_p, pts_p = resumen(res_p)
    p_c, se_c, pts_c = resumen(res_c)
    tabla = pd.DataFrame({
        "equipo": equipos,
        "P_campeon_poisson": p_p.round(5),
        "EE_poisson": se_p.round(5),
        "P_campeon_cmp": p_c.round(5),
        "EE_cmp": se_c.round(5),
        "diferencia_pp": ((p_c - p_p) * 100).round(3),
        "puntos_esperados_poisson": pts_p.round(2),
        "puntos_esperados_cmp": pts_c.round(2),
    }).sort_values("P_campeon_poisson", ascending=False)

    SALIDA.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA / "sensibilidad_cmp_resumen.csv", index=False, encoding="utf-8")
    meta = {"n_sim": n_sim, "semilla": sim.SEMILLA, "nu_ponderado": round(nu_hat, 4),
            "delta_logL_vs_poisson": round(delta_ll, 2), "nu_sin_ponderar": round(nu_sin_pesos, 4),
            "delta_logL_sin_ponderar": round(delta_sin_pesos, 2), "n_observaciones": len(y),
            "error_max_media": f"{err_media:.2e}", "K_soporte": K}
    pd.Series(meta).to_csv(SALIDA / "sensibilidad_cmp_meta.csv", encoding="utf-8")
    print(tabla.head(8).to_string(index=False))
    print("\nMetadatos:", meta)
    return tabla, meta


if __name__ == "__main__":
    main()
