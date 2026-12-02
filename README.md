# psicometria

[English quick start](README.en.md)

Utilidades psicométricas en Python sin dependencias (solo biblioteca estándar, Python ≥ 3.10). Pensado para quien necesita las cuentas correctas y legibles, no un entorno estadístico completo.

```python
import psicometria as ps

ps.cronbach_alpha(matriz)            # personas × ítems
ps.corrected_item_total(matriz)      # correlación ítem-resto
ps.alpha_if_deleted(matriz)
ps.sem(sd=15, reliability=0.9)       # error estándar de medida
ps.spearman_brown(0.6, 2)            # 0.75
ps.true_score_ci(130, 100, 15, 0.9)  # {'estimate': 127.0, 'se': 4.5, 'lower': ..., 'upper': ...}
ps.t_score(130, 100, 15)             # 70.0
ps.percentile(2.0)                   # 97.72...
ps.rci(20, 10, sd_baseline=5, reliability=0.8)   # cambio fiable (Jacobson y Truax)
ps.hedges_g(grupo_a, grupo_b)
```

## Qué incluye
Fiabilidad de consistencia interna (alfa, ítem-resto, alfa sin el ítem, dos mitades), error de medida, intervalos para la puntuación observada y para la verdadera estimada, conversión z / T / escalar / estándar / percentil, índice de cambio fiable y d de Cohen / g de Hedges.

## Decisiones y límites
- Varianzas muestrales (n − 1) en todo.
- Entradas inválidas (matrices no rectangulares, NaN, fiabilidad fuera de (0, 1], desviaciones ≤ 0) lanzan `ValueError`; no se imputa ni se corrige en silencio.
- Un ítem constante da correlación ítem-resto `nan` en lugar de fallar.
- Las conversiones de escala y los percentiles **suponen normalidad**. Con puntuaciones asimétricas, usa tablas normativas empíricas.
- El alfa no prueba unidimensionalidad ni validez (Sijtsma, 2009). No hay omega: exige un modelo factorial que esta biblioteca no ajusta.
- El RCI necesita SD y fiabilidad de una muestra de referencia adecuada, no de la persona evaluada; un cambio fiable no equivale a clínicamente significativo.
- No incluye tablas normativas de pruebas comerciales ni lógica de ninguna prueba con derechos.

## Verificación
38 pruebas: valores calculados a mano, contraste con NumPy y SciPy como oráculo (alfa, correlaciones, percentiles, d) y casos límite. `pip install -e .[dev] && pytest`.

## Referencias
Cronbach (1951), *Psychometrika* 16:297-334. Jacobson y Truax (1991), *J Consult Clin Psychol* 59:12-19. Sijtsma (2009), *Psychometrika* 74:107-120. Hedges (1981), *J Educ Stat* 6:107-128.

## Licencia
MIT.
