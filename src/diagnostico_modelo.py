"""Diagnóstico del modelo de goles (informe, sección 'Modelo de goles y estimación de parámetros'
y 'Validación temporal y límites del análisis').

Qué se revisa, condicionado a las tasas de cada partido (lambda_L, lambda_V):
1. Bondad de ajuste de Poisson para goles por equipo-partido (local y visitante), con chi-cuadrado.
2. Frecuencias de marcadores (pocos goles y empates) observadas frente a las del modelo.
3. Dispersión de Pearson: si la varianza condicional sigue a la media.
4. Dependencia residual entre los goles de ambos equipos dentro del partido.
5. Prueba de dependencia tipo Dixon-Coles (parámetro rho) sobre los marcadores bajos.

Modelo diagnosticado: el que se usará para el pronóstico, con ponderación de 730 días (B-014),
entrenado con 2020-21 a 2025-26 y fecha de referencia 1 de julio de 2026.
Es un diagnóstico dentro de muestra: sirve para detectar incumplimientos del supuesto Poisson, no para medir capacidad predictiva.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_base as mb  # noqa: E402
import validacion_temporal as vt  # noqa: E402

SEMIVIDA = 730
TEMPORADAS_AJUSTE = vt.ORDEN  # 2020-21 a 2025-26
REF = pd.Timestamp("2026-07-01")
SALIDA = Path(__file__).resolve().parents[1] / "outputs" / "tablas"


def ajustar_modelo_final() -> tuple[mb.ModeloBase, pd.DataFrame]:
    datos = vt.cargar_datos()
    train = datos[datos.Temporada.isin(TEMPORADAS_AJUSTE)].copy()
    entradas = list(mb.ENTRADAS_ASCENSO)
    modelo, _ = vt.ajustar_ponderado(train, SEMIVIDA, REF, entradas)
    return modelo, train


def lambdas_partidos(modelo: mb.ModeloBase, df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    lL = np.array([modelo.lambdas(h, a)[0] for h, a in zip(df.HomeTeam, df.AwayTeam)])
    lV = np.array([modelo.lambdas(h, a)[1] for h, a in zip(df.HomeTeam, df.AwayTeam)])
    return lL, lV


def chi2_frecuencias(obs: np.ndarray, esp: np.ndarray, minimo: float = 5.0):
    """Chi-cuadrado agrupando celdas con esperado < minimo en una sola cola."""
    o = obs.astype(float).copy()
    e = esp.astype(float).copy()
    cola_o, cola_e = 0.0, 0.0
    o_list, e_list = [], []
    for oi, ei in zip(o, e):
        if ei < minimo:
            cola_o += oi
            cola_e += ei
        else:
            o_list.append(oi)
            e_list.append(ei)
    if cola_e > 0:
        o_list.append(cola_o)
        e_list.append(cola_e)
    o_arr = np.array(o_list)
    e_arr = np.array(e_list)
    chi2 = float(((o_arr - e_arr) ** 2 / e_arr).sum())
    gl = len(o_arr) - 1
    return chi2, gl, float(stats.chi2.sf(chi2, gl))


def bondad_goles(y: np.ndarray, lam: np.ndarray, etiqueta: str) -> dict:
    """Frecuencias 0..6+ observadas frente a la suma de probabilidades Poisson por partido."""
    cats = np.arange(7)
    obs = np.array([(y == k).sum() for k in range(6)] + [(y >= 6).sum()])
    esp = np.zeros(7)
    for k in range(6):
        esp[k] = stats.poisson.pmf(k, lam).sum()
    esp[6] = stats.poisson.sf(5, lam).sum()
    chi2, gl, p = chi2_frecuencias(obs, esp)
    return {"grupo": etiqueta, "chi2": round(chi2, 2), "gl": gl, "p_valor": round(p, 4),
            "tabla": pd.DataFrame({"goles": ["0", "1", "2", "3", "4", "5", "6+"],
                                   "observado": obs, "esperado": esp.round(1)})}


def dispersion_pearson(y: np.ndarray, lam: np.ndarray, p: int) -> dict:
    """Cociente de Pearson condicional: sum((y-lam)^2/lam) / (n - p). Cerca de 1 si el supuesto Poisson es razonable."""
    r2 = (y - lam) ** 2 / lam
    phi = r2.sum() / (len(y) - p)
    return {"phi": round(float(phi), 4), "n": len(y)}


def marcadores(df: pd.DataFrame, lL: np.ndarray, lV: np.ndarray, tope: int = 3) -> pd.DataFrame:
    """Frecuencias observadas y esperadas de marcadores exactos (0-3 por equipo) y 'otros'."""
    k = np.arange(tope + 1)
    filas = []
    fh = df.FTHG.to_numpy()
    fa = df.FTAG.to_numpy()
    for i in k:
        for j in k:
            obs = int(((fh == i) & (fa == j)).sum())
            esp = float((stats.poisson.pmf(i, lL) * stats.poisson.pmf(j, lV)).sum())
            filas.append({"marcador": f"{i}-{j}", "observado": obs, "esperado": round(esp, 1)})
    n_otros_obs = len(df) - sum(f["observado"] for f in filas)
    esp_total = sum((stats.poisson.pmf(i, lL) * stats.poisson.pmf(j, lV)).sum()
                    for i in k for j in k)
    n_otros_esp = len(df) - float(esp_total)
    filas.append({"marcador": "otros", "observado": n_otros_obs, "esperado": round(n_otros_esp, 1)})
    return pd.DataFrame(filas)


def tau_dc(x: int, y: int, lam: np.ndarray, mu: np.ndarray, rho: float) -> np.ndarray:
    t = np.ones_like(lam, dtype=float)
    if x == 0 and y == 0:
        t = 1 - lam * mu * rho
    elif x == 0 and y == 1:
        t = 1 + lam * rho
    elif x == 1 and y == 0:
        t = 1 + mu * rho
    elif x == 1 and y == 1:
        t = 1 - rho
    return t


GRID = np.arange(0, 12)


def _matriz_independiente(lL: np.ndarray, lV: np.ndarray) -> np.ndarray:
    """P(X=x)P(Y=y) para cada partido, forma (n, 12, 12)."""
    pL = stats.poisson.pmf(GRID[None, :], lL[:, None])  # (n, 12)
    pV = stats.poisson.pmf(GRID[None, :], lV[:, None])
    return pL[:, :, None] * pV[:, None, :]


def _matriz_tau(lL: np.ndarray, lV: np.ndarray, rho: float) -> np.ndarray:
    """Factor tau de Dixon-Coles para (x,y) en {0,1}^2 y 1 en el resto, forma (n, 12, 12)."""
    n = len(lL)
    T = np.ones((n, 12, 12))
    T[:, 0, 0] = 1 - lL * lV * rho
    T[:, 0, 1] = 1 + lL * rho
    T[:, 1, 0] = 1 + lV * rho
    T[:, 1, 1] = 1 - rho
    return T


def dixon_coles(fh: np.ndarray, fa: np.ndarray, lL: np.ndarray, lV: np.ndarray) -> dict:
    """Estimación de rho por máxima verosimilitud completa de Dixon-Coles.

    Para cada partido: p(x,y) = tau(x,y) * P_ind(x,y) / Z, con Z = sum_{x,y} tau(x,y) * P_ind(x,y)
    sobre una rejilla de 0 a 11 goles por equipo (la masa fuera de la rejilla es despreciable).
    Se compara con la verosimilitud de independencia (rho = 0) mediante razón de verosimilitudes.
    """
    P = _matriz_independiente(lL, lV)
    xi = np.clip(fh, 0, 11)
    yi = np.clip(fa, 0, 11)
    idx = np.arange(len(fh))

    def ll(rho: float) -> float:
        T = _matriz_tau(lL, lV, rho)
        if np.any(T <= 0):
            return -np.inf
        num = T * P
        Z = num.sum(axis=(1, 2))
        val = np.log(num[idx, xi, yi]) - np.log(Z)
        return float(val.sum())

    def neg(rho):
        v = ll(rho)
        return 1e12 if not np.isfinite(v) else -v

    res = minimize_scalar(neg, bounds=(-0.5, 0.5), method="bounded", options={"xatol": 1e-6})
    rho_hat = float(res.x)
    ll_hat = ll(rho_hat)
    ll_0 = ll(0.0)
    lr = 2 * (ll_hat - ll_0)
    p = float(stats.chi2.sf(lr, 1)) if lr > 0 else 1.0
    bajos = int(((fh <= 1) & (fa <= 1)).sum())
    return {"rho": round(rho_hat, 4), "lr": round(float(lr), 3), "p_valor": round(p, 4),
            "n_marcadores_bajos": bajos}


def correlacion_residuos(fh: np.ndarray, fa: np.ndarray, lL: np.ndarray, lV: np.ndarray) -> dict:
    rL = (fh - lL) / np.sqrt(lL)
    rV = (fa - lV) / np.sqrt(lV)
    r, p = stats.pearsonr(rL, rV)
    return {"r": round(float(r), 4), "p_valor": round(float(p), 4), "n": len(fh)}


def dispersion_por_equipo(df: pd.DataFrame, lL: np.ndarray, lV: np.ndarray) -> pd.DataFrame:
    filas = []
    for e in sorted(set(df.HomeTeam) | set(df.AwayTeam)):
        m_loc = (df.HomeTeam == e).to_numpy()
        m_vis = (df.AwayTeam == e).to_numpy()
        y = np.concatenate([df.FTHG.to_numpy()[m_loc], df.FTAG.to_numpy()[m_vis]])
        lam = np.concatenate([lL[m_loc], lV[m_vis]])
        r2 = (y - lam) ** 2 / lam
        filas.append({"equipo": e, "n": len(y), "phi_equipo": round(float(r2.sum() / (len(y) - 1)), 3)})
    return pd.DataFrame(filas).sort_values("phi_equipo", ascending=False)


def main():
    modelo, train = ajustar_modelo_final()
    fh = train.FTHG.to_numpy()
    fa = train.FTAG.to_numpy()
    lL, lV = lambdas_partidos(modelo, train)

    # 1. Bondad de ajuste por venue
    bl = bondad_goles(fh, lL, "goles del local")
    bv = bondad_goles(fa, lV, "goles del visitante")
    bondad = pd.DataFrame([{k: v for k, v in b.items() if k != "tabla"} for b in (bl, bv)])

    # 2. Dispersión de Pearson condicional
    p_equipos = 2 * len(modelo.A_L) + 2  # aproximación de parámetros estimados
    disp = pd.DataFrame([
        {"grupo": "goles del local", **dispersion_pearson(fh, lL, p_equipos)},
        {"grupo": "goles del visitante", **dispersion_pearson(fa, lV, p_equipos)},
    ])

    # 3. Marcadores
    marc = marcadores(train, lL, lV)

    # 4. Correlación de residuos entre equipos
    corr = correlacion_residuos(fh, fa, lL, lV)

    # 5. Dixon-Coles
    dc = dixon_coles(fh, fa, lL, lV)

    # 6. Dispersión por equipo
    por_equipo = dispersion_por_equipo(train, lL, lV)

    SALIDA.mkdir(parents=True, exist_ok=True)
    bondad.to_csv(SALIDA / "diagnostico_bondad_goles.csv", index=False, encoding="utf-8")
    disp.to_csv(SALIDA / "diagnostico_dispersion.csv", index=False, encoding="utf-8")
    marc.to_csv(SALIDA / "diagnostico_marcadores.csv", index=False, encoding="utf-8")
    por_equipo.to_csv(SALIDA / "diagnostico_dispersion_equipo.csv", index=False, encoding="utf-8")
    pd.DataFrame([{"prueba": "correlacion_residuos", **corr},
                  {"prueba": "dixon_coles", **dc}]).to_csv(
        SALIDA / "diagnostico_dependencia.csv", index=False, encoding="utf-8")

    print("Bondad de ajuste de Poisson (chi-cuadrado, grupos 0..5 y 6+):")
    print(bondad.to_string(index=False))
    print("\nDispersión de Pearson condicional (1 = Poisson razonable):")
    print(disp.to_string(index=False))
    print("\nMarcadores (0-3 y otros):")
    print(marc.to_string(index=False))
    print("\nCorrelación de residuos local-visitante:", corr)
    print("Dixon-Coles:", dc)
    print("\nDispersión por equipo (los más alejados de 1):")
    print(por_equipo.to_string(index=False))
    return bl, bv, disp, marc, corr, dc, por_equipo


if __name__ == "__main__":
    main()
