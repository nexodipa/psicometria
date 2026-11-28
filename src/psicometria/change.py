"""Cambio fiable (Jacobson y Truax, 1991)."""
from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import NormalDist

from . import _validate as v


@dataclass(frozen=True)
class RciResult:
    rci: float
    s_diff: float
    reliable: bool
    direction: str  # 'mejoría', 'empeoramiento' o 'sin cambio fiable'


def rci(
    x1: float,
    x2: float,
    sd_baseline: float,
    reliability: float,
    higher_is_worse: bool = True,
    level: float = 0.95,
) -> RciResult:
    """Índice de cambio fiable: (x2 − x1) / S_diff, con S_diff = √2 · SEM y SEM = SD·√(1 − r).

    `sd_baseline` y `reliability` deben venir de una muestra de referencia adecuada,
    no de la persona evaluada. El criterio es bilateral (|RCI| ≥ 1,96 con nivel 0,95).
    Que el cambio sea fiable no implica que sea clínicamente significativo.
    """
    r = v.reliability(reliability)
    s_diff = math.sqrt(2) * v.positive("sd_baseline", sd_baseline) * math.sqrt(1 - r)
    if s_diff == 0:
        raise ValueError("con fiabilidad 1 el error de medida es 0 y el RCI no está definido")
    z_crit = NormalDist().inv_cdf(0.5 + v.level(level) / 2)
    value = (x2 - x1) / s_diff
    if abs(value) < z_crit:
        return RciResult(value, s_diff, False, "sin cambio fiable")
    improved = (value < 0) if higher_is_worse else (value > 0)
    return RciResult(value, s_diff, True, "mejoría" if improved else "empeoramiento")
