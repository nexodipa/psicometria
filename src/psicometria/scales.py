"""Conversión entre escalas normalizadas. Supone una distribución normal de las puntuaciones."""
from __future__ import annotations

import math
from statistics import NormalDist

from . import _validate as v

_N = NormalDist()


def z_score(x: float, mean: float, sd: float) -> float:
    return (x - mean) / v.positive("sd", sd)


def from_z(z: float, mean: float, sd: float) -> float:
    return mean + z * v.positive("sd", sd)


def t_score(x: float, mean: float, sd: float) -> float:
    """Puntuación T (media 50, DT 10)."""
    return from_z(z_score(x, mean, sd), 50, 10)


def scaled_score(x: float, mean: float, sd: float) -> float:
    """Puntuación escalar (media 10, DT 3), como en las subpruebas tipo Wechsler."""
    return from_z(z_score(x, mean, sd), 10, 3)


def standard_score(x: float, mean: float, sd: float) -> float:
    """Puntuación estándar (media 100, DT 15), como en los índices tipo Wechsler."""
    return from_z(z_score(x, mean, sd), 100, 15)


def percentile(z: float) -> float:
    """Percentil (0-100) de una puntuación z bajo normalidad."""
    if not math.isfinite(z):
        raise ValueError(f"z debe ser finito; llegó {z!r}")
    return 100 * _N.cdf(z)


def z_from_percentile(p: float) -> float:
    if not isinstance(p, (int, float)) or not (0 < p < 100):
        raise ValueError(f"el percentil debe estar en (0, 100); llegó {p!r}")
    return _N.inv_cdf(p / 100)


def observed_ci(x: float, sem_value: float, level: float = 0.95) -> tuple[float, float]:
    """Intervalo alrededor de la puntuación observada: x ± z · SEM."""
    z = _N.inv_cdf(0.5 + v.level(level) / 2)
    s = v.positive("sem", sem_value)
    return (x - z * s, x + z * s)


def true_score_ci(
    x: float, mean: float, sd: float, reliability: float, level: float = 0.95
) -> dict[str, float]:
    """Intervalo para la puntuación verdadera por el método de la puntuación verdadera estimada.

    Centro: mean + r·(x − mean). Error: SD·√(r(1−r)). Con r < 1 el centro se regresa hacia la media,
    por eso este intervalo no es simétrico alrededor de la puntuación observada.
    """
    r = v.reliability(reliability)
    sd = v.positive("sd", sd)
    z = _N.inv_cdf(0.5 + v.level(level) / 2)
    center = mean + r * (x - mean)
    se = sd * math.sqrt(r * (1 - r))
    return {"estimate": center, "se": se, "lower": center - z * se, "upper": center + z * se}
