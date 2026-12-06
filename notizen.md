# CSV einlesen

```python
import csv
with open("adressen.csv") as csvdatei:
    csv_reader_object = csv.reader(csvdatei)
    for row in csv_reader_object:
        print(row)
```
Gibt jede Zeile als Liste zurück
Header Zeile ist oft im csv dabei

# Funktions Return Value cachen

```python
from functools import lru_cache

@lru_cache(maxzise=128) # 128 ist Default, None einsetzen für unendlich
def square(n):
    print("Calculating...")
    return n * n
```

# z3 Solver
`pip install z3-solve`

Schaue Advent of Code 2025 Tag 10 Lösung

# Recursion Limit verändern

```python
import sys

sys.setrecursionlimit(10000)
```

