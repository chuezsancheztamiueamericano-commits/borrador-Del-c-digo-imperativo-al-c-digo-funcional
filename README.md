# STOCKFLOW — Del código imperativo al código funcional

Actividad UPSE, escenario **C: gestión de inventario**, en Python.
Dos programas equivalentes que procesan el mismo inventario: uno **imperativo** (ciclos, condiciones, acumuladores) y uno **funcional** (funciones puras, inmutabilidad, `map`/`filter`/`reduce`, closure, generador y composición), más pruebas, benchmarks, gráficos e informe.

## Versión de Python y dependencias

- Desarrollado y medido con **CPython 3.13.18**. No lo probé con otras versiones; el código no usa nada exótico, pero verifícalo en la tuya.
- La lógica, el generador y los benchmarks usan solo la biblioteca estándar.
- Auxiliares (ver `requirements.txt`): `pytest` (pruebas), `matplotlib` (gráficos) y `reportlab` (solo para regenerar el PDF del informe).

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate        Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
```

## Estructura

```text
00_Comun/modelo.py          Producto (NamedTuple), fixture, contrato de resultado (adición propia)
01_Imperativo/imperativo.py validar_productos, procesar_inventario
02_Funcional/funcional.py   nueve conceptos funcionales, validación propia, resúmenes inmediato/perezoso
03_Generador_Datos/generador.py   generar_productos(cantidad, semilla=42)
04_Pruebas/test_validacion.py     pruebas pytest
05_Experimentos/            benchmark.py, benchmark_lazy.py, graficar.py, perfil_etapas.py, generar_informe.py, medicion.py
06_Resultados/              CSV de mediciones, gráficos, salida de pruebas, entorno.txt
07_Informe.pdf
```

## Cómo ejecutar (desde esta carpeta raíz)

```bash
# 1. Pruebas (75 casos)
python -m pytest 04_Pruebas -v

# 2. Benchmark principal: 5 tamaños x 3 repeticiones, tiempo y memoria en procesos separados
python 05_Experimentos/benchmark.py
#    (prueba rápida, NO para el informe:  python 05_Experimentos/benchmark.py --tamanos 100 1000)

# 3. Experimento inmediata vs perezosa
python 05_Experimentos/benchmark_lazy.py

# 4. Desglose por etapas de la funcional (complementario)
python 05_Experimentos/perfil_etapas.py

# 5. Gráficos (leen los CSV reales)
python 05_Experimentos/graficar.py

# 6. Informe PDF (lee los CSV; las cifras y las frases comparativas se actualizan solas)
python 05_Experimentos/generar_informe.py
```

El benchmark completo con N = 1.000.000 tardó unos minutos en el entorno donde se midió (la parte de memoria es la más lenta porque `tracemalloc` ralentiza el código). Evita usar el equipo para otras tareas pesadas mientras corre.

## Uso de las funciones

```python
from imperativo import validar_productos, procesar_inventario      # 01_Imperativo
import funcional                                                   # 02_Funcional
from generador import generar_productos                            # 03_Generador_Datos

datos = generar_productos(1000, semilla=42)
validar_productos(datos)                      # lanza ErrorValidacion si hay un dato inválido
r1 = procesar_inventario(datos)               # imperativa
r2 = funcional.procesar_inventario(datos)     # funcional
assert r1 == r2                               # mismo contrato, mismo resultado
```

## Decisiones de diseño

- **Dinero en centavos enteros**; solo se convierte a moneda para mostrar (`centavos_a_moneda`).
- **Contrato de resultado común sin diccionarios**, para comparar con `==` sin depender del orden. Productos y alertas siguen el orden de entrada; categorías, orden alfabético.
- **Validación fuera del núcleo** y fuera de la región medida. Cada versión tiene su propia validación; las pruebas comprueban que aceptan y rechazan lo mismo, con el mismo mensaje.
- **`reduce` con acumuladores inmutables** (tupla para los totales; `dict` nuevo con `{**acc, ...}` para categorías). Con pocas categorías copiar el dict es barato; con muchísimas categorías sería más costoso.
- **Experimento perezoso con `Resumen`**: se compara el resultado sin la lista completa de productos enriquecidos, porque esa lista de N elementos dominaría la memoria en ambas estrategias. La estrategia perezosa vuelve a enriquecer cada producto en cada una de sus tres pasadas.
- **No se usan** concurrencia, asyncio, decoradores ni framework: la actividad no los exige.

## Metodología de medición (resumen)

- `time.perf_counter()`, con `gc.collect()` antes y recolector de basura desactivado solo durante la región medida.
- Generación de datos, validación, verificación de equivalencia e impresión quedan fuera de lo medido.
- Memoria con `tracemalloc`: mide memoria asignada y trazada por Python, **no** toda la memoria residente del proceso. Se inicia después de generar los datos, así que el pico es la memoria adicional del procesamiento (1 MB = 1024·1024 bytes).
- Las repeticiones alternan el orden de los paradigmas.

## Límites conocidos

- **Las mediciones incluidas se tomaron en un servidor virtual en la nube** (datos reales en `06_Resultados/entorno.txt`: Intel Xeon 2,1 GHz, 2 núcleos lógicos, 7,8 GiB de RAM, Python 3.13.18), no en el equipo personal de la estudiante. Si la actividad exige medir en tu equipo, ejecuta los pasos 2 a 6 allí: los CSV, gráficos e informe se regeneran con tus datos reales.
- 3 repeticiones por punto, con variabilidad visible en N = 1.000.000; no se hizo análisis estadístico formal.
- `tracemalloc` no mide la memoria total del proceso.
- El desglose por etapas es una ejecución aparte y complementaria; sus totales no coinciden exactamente con el benchmark principal.
