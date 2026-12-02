# psicometria: psychometrics in Python

[Documentación en español](README.md)

A small Python library for psychometric calculations, with no runtime dependencies. Requires Python 3.10 or later.

## Quick start

```sh
git clone https://github.com/nexodipa/psicometria.git
cd psicometria
python -m pip install .
```

For a standard error of measurement example, use a reference standard deviation of 15 and reliability of 0.90. The result is about 4.74 points:

```python
import psicometria as ps

print(round(ps.sem(sd=15, reliability=0.9), 2))  # 4.74
```

## What it covers

- Internal consistency: Cronbach's alpha, corrected item–total correlations, alpha if an item is deleted, and split-half reliability.
- Measurement error, score intervals, z and T scores, other standardized scales, and percentiles.
- Reliable Change Index (RCI), Cohen's d, and Hedges' g.

## What to keep in mind

Cronbach's alpha does not establish unidimensionality or validity. Scale and percentile conversions assume normality; use empirical norms when that assumption does not hold. The RCI needs an appropriate reference standard deviation and reliability estimate; reliable change does not by itself imply clinically meaningful change. The library does not include proprietary norms or test scoring rules.

For references and verification details, see the [Spanish documentation](README.md#verificación). MIT licensed.
