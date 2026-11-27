# LCS: recursiva, Hirschberg y programación dinámica

Actividad 1 de *Diseño Avanzado de Algoritmos* (Bàtxelor en Informàtica, UNIPRO). Tres algoritmos para la subsecuencia común más larga (LCS) de dos cadenas, junto con las pruebas y los experimentos que los comparan.

| Versión | Técnica | Tiempo | Espacio |
|---|---|---|---|
| A | Recursiva directa, sin memorización | O(2^(m+n)) en el peor caso | O(m+n) (pila) |
| B | Divide y vencerás de Hirschberg | O(m·n) | O(m+n) |
| C | Programación dinámica tabular | O(m·n) | O(m·n) |

## Ejecución (un único comando)

Requisitos: Python ≥ 3.10 y `make`. Los algoritmos, las pruebas y las mediciones usan solo la biblioteca estándar. Las gráficas necesitan matplotlib, que `make` instala en un entorno virtual local (`.venv`).

```bash
make            # pruebas + experimentos + gráficas
make test       # solo pruebas unitarias
make bench      # solo mediciones -> results/principal.csv, results/recursiva.csv
make plots      # solo gráficas  -> results/fig_principal.png, results/fig_recursiva.png
```

## Estructura

```
src/lcs.py        versiones A, B y C y contador de operaciones
src/datasets.py   parejas de cadenas reproducibles (semilla 2026)
src/bench.py      tiempo de CPU (process_time, mediana) y pico de memoria (tracemalloc)
src/plots.py      gráficas y ajuste log-log de la complejidad empírica
tests/test_lcs.py casos conocidos, oráculo de fuerza bruta y coherencia entre versiones
data/             parejas usadas en los experimentos (P1–P6)
results/          CSV, registro de ejecución y figuras
```

## Resultados principales

Medido con Python 3.12 en x86_64 (`results/principal.csv`, `results/recursiva.csv`):

- C evalúa exactamente m·n celdas y B, unas 2·m·n. Las dos son Θ(m·n) en tiempo.
- Con 4.000 símbolos, C tarda ≈1,1 s y usa ≈231 MiB; B tarda ≈1,5 s y usa ≈0,4 MiB.
- En el peor caso, el número de llamadas de A coincide exactamente con 2·(2n)!/(n!)² − 1 (n = 14: 80,2 millones de llamadas, ≈20 s).

Autor: Andrés Sánchez Martín · UNIPRO · Diseño Avanzado de Algoritmos, Actividad 1.
