from __future__ import annotations

import math
from typing import Sequence


def matrix(data: Sequence[Sequence[float]], min_items: int = 2, min_rows: int = 2) -> list[list[float]]:
    """Valida una matriz personas × ítems y la devuelve como lista de listas de float."""
    rows = [list(r) for r in data]
    if len(rows) < min_rows:
        raise ValueError(f"se necesitan al menos {min_rows} personas (filas); llegaron {len(rows)}")
    k = len(rows[0])
    if k < min_items:
        raise ValueError(f"se necesitan al menos {min_items} ítems (columnas); llegaron {k}")
    for i, r in enumerate(rows):
        if len(r) != k:
            raise ValueError(f"la fila {i} tiene {len(r)} ítems y se esperaban {k}: la matriz debe ser rectangular")
        for j, v in enumerate(r):
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise ValueError(f"valor no numérico o no finito en fila {i}, columna {j}: {v!r}")
    return [[float(v) for v in r] for r in rows]


def positive(name: str, value: float) -> float:
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} debe ser un número finito mayor que 0; llegó {value!r}")
    return float(value)


def reliability(value: float, allow_one: bool = True) -> float:
    ok = isinstance(value, (int, float)) and math.isfinite(value) and 0 < value <= 1
    if not ok or (value == 1 and not allow_one):
        raise ValueError(f"la fiabilidad debe estar en (0, 1]; llegó {value!r}")
    return float(value)


def level(value: float) -> float:
    if not isinstance(value, (int, float)) or not (0 < value < 1):
        raise ValueError(f"el nivel de confianza debe estar en (0, 1); llegó {value!r}")
    return float(value)
