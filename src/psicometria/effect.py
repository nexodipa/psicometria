"""Tamaño del efecto entre dos grupos independientes."""
from __future__ import annotations

import math
import statistics
from typing import Sequence


def _check(a: Sequence[float], b: Sequence[float]) -> None:
    for name, g in (("a", a), ("b", b)):
        if len(g) < 2:
            raise ValueError(f"el grupo {name} necesita al menos 2 observaciones")
        if any(not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) for x in g):
            raise ValueError(f"el grupo {name} tiene valores no numéricos o no finitos")


def cohens_d(a: Sequence[float], b: Sequence[float]) -> float:
    """d de Cohen con desviación típica combinada: (media_a − media_b) / SD_combinada."""
    _check(a, b)
    na, nb = len(a), len(b)
    pooled = math.sqrt(((na - 1) * statistics.variance(a) + (nb - 1) * statistics.variance(b)) / (na + nb - 2))
    if pooled == 0:
        raise ValueError("la desviación combinada es 0: d no está definida")
    return (statistics.fmean(a) - statistics.fmean(b)) / pooled


def hedges_g(a: Sequence[float], b: Sequence[float]) -> float:
    """g de Hedges: d con corrección de sesgo para muestras pequeñas, J = 1 − 3/(4·(n_a+n_b) − 9)."""
    d = cohens_d(a, b)
    return d * (1 - 3 / (4 * (len(a) + len(b)) - 9))
