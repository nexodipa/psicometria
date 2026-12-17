# psicometria

[English quick start](README.en.md)

Biblioteca Python para calcular fiabilidad, error de medida, cambio fiable y tamaños del efecto en ejercicios o análisis reproducibles. Requiere Python ≥ 3.10 y no tiene dependencias de ejecución. No contiene baremos comerciales ni evalúa o diagnostica por sí sola.

## Primer cálculo reproducible

```sh
git clone https://github.com/nexodipa/psicometria.git
cd psicometria
python -m pip install .
```

Con una desviación estándar de referencia de 15 y fiabilidad de 0.90, el error estándar de medida es aproximadamente 4.74 puntos. Estas cifras son ilustrativas, no corresponden a una persona ni a un test concreto:

```python
import psicometria as ps

print(round(ps.sem(sd=15, reliability=0.9), 2))  # 4.74
```

## Ejercicio: un alfa perfecto no valida una interpretación

**Predice primero:** si tres ítems contienen exactamente el mismo dato, ¿su alfa será alto? ¿Qué nos permite afirmar sobre un criterio externo?

```python
import psicometria as ps
from statistics import correlation

# Filas ficticias. Las columnas repiten exactamente el mismo indicador.
proxy = [1, 1, 2, 2, 3, 3, 4, 4]
criterio = [1, 4, 1, 4, 1, 4, 1, 4]
items = [[valor] * 3 for valor in proxy]

print(f"Alfa de los ítems: {ps.cronbach_alpha(items):.2f}")
print(f"Correlación con el criterio ficticio: {correlation(proxy, criterio):.2f}")
```

El alfa es **1.00** porque las columnas son copias exactas: coinciden por construcción, no porque cubran bien un constructo. La correlación con el criterio ficticio es **0.00** en estas ocho filas. Por sí solo, este resultado tampoco establece que una interpretación sea inválida: el ejemplo está construido para que ambas cifras puedan coexistir. No son datos de personas ni normas de un test.

**Para discutir:** si quisieras interpretar el instrumento como una medida de comprensión lectora, ¿qué evidencia sobre el contenido, las respuestas y su relación con otras medidas necesitarías para ese uso?

Fuentes: [Cronbach (1951), artículo original sobre alfa](https://doi.org/10.1007/BF02310555); [AERA, APA y NCME, *Estándares para Pruebas Educativas y Psicológicas*, capítulo 1](https://www.testingstandards.net/open-access-files.html).

## Más ejemplos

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
