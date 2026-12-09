"""Modelo base de goles (informe, sección 'Modelo de goles y estimación de parámetros').

Goles de cada equipo como Poisson independientes:
    G_L ~ Poisson(lambda_L),  G_V ~ Poisson(lambda_V)
    lambda_L = mu_L * A_L[i] * D_V[j]     (local i, visitante j)
    lambda_V = mu_V * A_V[j] * D_L[i]

Índices (cada promedio se divide entre la media de liga de la misma condición):
    A_L[i] = goles a favor de i como local   / mu_L
    D_L[i] = goles en contra de i como local / mu_V
    A_V[j] = goles a favor de j como visitante / mu_V
    D_V[j] = goles en contra de j como visitante / mu_L

Sin ponderación temporal: la ponderación se elige en la validación temporal.
Equipos sin historial en Primera: referencia con los recién ascendidos observados
(regla de B-012: entradas de 2021-22 a 2025-26 sin estar en la temporada anterior;
índices calculados en la temporada de entrada con las medias de esa temporada).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "interim" / "partidos_SP1_2020-2027_normalizado.csv"

TEMPORADAS_HIST = ["2020-2021", "2021-2022", "2022-2023", "2023-2024", "2024-2025", "2025-2026"]
TEMPORADA_OBJETIVO = "2026-2027"

# Entradas de recién ascendidos (B-012): (temporada de entrada, equipo)
ENTRADAS_ASCENSO = [
    ("2021-2022", "Espanol"), ("2021-2022", "Mallorca"), ("2021-2022", "Vallecano"),
    ("2022-2023", "Almeria"), ("2022-2023", "Girona"), ("2022-2023", "Valladolid"),
    ("2023-2024", "Alaves"), ("2023-2024", "Granada"), ("2023-2024", "Las Palmas"),
    ("2024-2025", "Espanol"), ("2024-2025", "Leganes"), ("2024-2025", "Valladolid"),
    ("2025-2026", "Elche"), ("2025-2026", "Levante"), ("2025-2026", "Oviedo"),
]

# Clubes de 2026-27 sin historial en Primera dentro de los datos
SIN_HISTORIAL = ["Málaga CF", "Racing de Santander", "Deportivo de La Coruña"]
# En la base integrada normalizada (B-007) los nombres ya son los oficiales
NOMBRE_DATOS = {"Málaga CF": "Málaga CF", "Racing de Santander": "Racing de Santander",
                "Deportivo de La Coruña": "Deportivo de La Coruña"}


@dataclass
class ModeloBase:
    mu_L: float
    mu_V: float
    A_L: dict = field(default_factory=dict)
    D_L: dict = field(default_factory=dict)
    A_V: dict = field(default_factory=dict)
    D_V: dict = field(default_factory=dict)
    origen: dict = field(default_factory=dict)  # 'historia' | 'referencia'

    def lambdas(self, local: str, visitante: str) -> tuple[float, float]:
        lam_L = self.mu_L * self.A_L[local] * self.D_V[visitante]
        lam_V = self.mu_V * self.A_V[visitante] * self.D_L[local]
        return lam_L, lam_V


def indices(df: pd.DataFrame) -> tuple[float, float, dict, dict, dict, dict, dict]:
    """Índices de ataque y vulnerabilidad sobre un conjunto de partidos."""
    mu_L = df.FTHG.mean()
    mu_V = df.FTAG.mean()
    equipos = sorted(set(df.HomeTeam) | set(df.AwayTeam))
    A_L, D_L, A_V, D_V, n = {}, {}, {}, {}, {}
    for t in equipos:
        loc = df[df.HomeTeam == t]
        vis = df[df.AwayTeam == t]
        A_L[t] = loc.FTHG.mean() / mu_L
        D_L[t] = loc.FTAG.mean() / mu_V
        A_V[t] = vis.FTAG.mean() / mu_V
        D_V[t] = vis.FTHG.mean() / mu_L
        n[t] = len(loc) + len(vis)
    return mu_L, mu_V, A_L, D_L, A_V, D_V, n


def ajustar(historia: pd.DataFrame) -> tuple[ModeloBase, dict]:
    """Ajusta el modelo base con partidos históricos y calcula la referencia de ascendidos."""
    mu_L, mu_V, A_L, D_L, A_V, D_V, n = indices(historia)
    modelo = ModeloBase(mu_L=mu_L, mu_V=mu_V, A_L=A_L, D_L=D_L, A_V=A_V, D_V=D_V,
                        origen={t: "historia" for t in A_L})

    # Referencia de ascendidos: índices en cada temporada de entrada, promediados
    filas = []
    for temp, equipo in ENTRADAS_ASCENSO:
        g = historia[historia.Temporada == temp]
        m_L, m_V, aL, dL, aV, dV, _ = indices(g)
        filas.append({"temporada": temp, "equipo": equipo,
                      "A_L": aL[equipo], "D_L": dL[equipo], "A_V": aV[equipo], "D_V": dV[equipo]})
    ent = pd.DataFrame(filas)
    ref = ent[["A_L", "D_L", "A_V", "D_V"]].mean().to_dict()
    for club in SIN_HISTORIAL:
        nom = NOMBRE_DATOS[club]
        modelo.A_L[nom] = ref["A_L"]
        modelo.D_L[nom] = ref["D_L"]
        modelo.A_V[nom] = ref["A_V"]
        modelo.D_V[nom] = ref["D_V"]
        modelo.origen[nom] = "referencia"
    return modelo, {"entradas": ent, "referencia": ref, "partidos_por_equipo": n}


def cargar_historia() -> pd.DataFrame:
    df = pd.read_csv(ENTRADA, dtype=str, keep_default_na=False, encoding="utf-8")
    df["FTHG"] = df.FTHG.astype(int)
    df["FTAG"] = df.FTAG.astype(int)
    return df[df.Temporada.isin(TEMPORADAS_HIST)].copy()


def tabla_parametros(modelo: ModeloBase, partidos_por_equipo: dict) -> pd.DataFrame:
    equipos = sorted(modelo.A_L)
    return pd.DataFrame([{
        "equipo": t,
        "origen": modelo.origen[t],
        "partidos_historicos": partidos_por_equipo.get(t, 0),
        "A_L": round(modelo.A_L[t], 4),
        "D_L": round(modelo.D_L[t], 4),
        "A_V": round(modelo.A_V[t], 4),
        "D_V": round(modelo.D_V[t], 4),
    } for t in equipos])


def main():
    historia = cargar_historia()
    modelo, extra = ajustar(historia)
    tabla = tabla_parametros(modelo, extra["partidos_por_equipo"])
    salida = RAIZ / "outputs" / "tablas" / "parametros_modelo_base.csv"
    salida.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(salida, index=False, encoding="utf-8")
    print(f"mu_L={modelo.mu_L:.4f}  mu_V={modelo.mu_V:.4f}  partidos_entrenamiento={len(historia)}")
    print(tabla.to_string(index=False))
    print("\nEntradas de referencia:")
    print(extra["entradas"].round(3).to_string(index=False))
    print("\nReferencia promedio:", {k: round(v, 4) for k, v in extra["referencia"].items()})
    print("\nEscrito:", salida)


if __name__ == "__main__":
    main()
