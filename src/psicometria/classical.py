"""Teoría clásica de los tests: fiabilidad de consistencia interna y error de medida."""
from __future__ import annotations

import math
import statistics
from typing import Sequence

from . import _validate as v


def cronbach_alpha(data: Sequence[Sequence[float]]) -> float:
    """Alfa de Cronbach sobre una matriz personas × ítems (varianzas muestrales, n-1).

    Lanza ValueError si la varianza del total es 0 (alfa indefinido).
    Un alfa alto no prueba unidimensionalidad ni validez; ver Sijtsma (2009).
    """
    rows = v.matrix(data)
    k = len(rows[0])
    item_vars = [statistics.variance([r[j] for r in rows]) for j in range(k)]
    total_var = statistics.variance([sum(r) for r in rows])
    if total_var == 0:
        raise ValueError("la varianza de la puntuación total es 0: el alfa no está definido")
    return (k / (k - 1)) * (1 - sum(item_vars) / total_var)


def corrected_item_total(data: Sequence[Sequence[float]]) -> list[float]:
    """Correlación de cada ítem con la suma de los demás. NaN si el ítem o el resto no varían."""
    rows = v.matrix(data, min_items=3)
    k = len(rows[0])
    out: list[float] = []
    for j in range(k):
        item = [r[j] for r in rows]
        rest = [sum(r) - r[j] for r in rows]
        try:
            out.append(statistics.correlation(item, rest))
        except statistics.StatisticsError:
            out.append(math.nan)
    return out


def alpha_if_deleted(data: Sequence[Sequence[float]]) -> list[float]:
    """Alfa de la escala al quitar cada ítem por separado (requiere al menos 3 ítems)."""
    rows = v.matrix(data, min_items=3)
    k = len(rows[0])
    return [cronbach_alpha([[x for jj, x in enumerate(r) if jj != j] for r in rows]) for j in range(k)]


def sem(sd: float, reliability: float) -> float:
    """Error estándar de medida: SD · √(1 − r)."""
    return v.positive("sd", sd) * math.sqrt(1 - v.reliability(reliability))


def spearman_brown(reliability: float, factor: float) -> float:
    """Fiabilidad predicha al multiplicar la longitud del test por `factor` (>0)."""
    r = v.reliability(reliability)
    f = v.positive("factor", factor)
    return f * r / (1 + (f - 1) * r)


def split_half(data: Sequence[Sequence[float]]) -> dict[str, float]:
    """Dos mitades (ítems impares vs pares) y corrección de Spearman-Brown.

    Devuelve {'r_half': ..., 'corrected': ...}. Depende de cómo se parta la escala;
    por eso se prefiere el alfa salvo que haya una razón para esta partición.
    """
    rows = v.matrix(data, min_items=2)
    a = [sum(r[0::2]) for r in rows]
    b = [sum(r[1::2]) for r in rows]
    try:
        r = statistics.correlation(a, b)
    except statistics.StatisticsError as e:
        raise ValueError("una de las mitades no varía: no se puede correlacionar") from e
    if r <= 0:
        return {"r_half": r, "corrected": r}
    return {"r_half": r, "corrected": spearman_brown(min(r, 1.0), 2)}
