# Apoyo para el video (3–5 minutos) y el foro

Las cifras de abajo salen de las mediciones reales incluidas (06_Resultados). Si vuelves a medir en tu equipo, **cambia los números** por los de tus CSV.

## Guion del video (≈ 4 min 30 s)

Antes de grabar, abre una terminal en la carpeta raíz y ten listos los comandos.

| Tiempo | Qué mostrar | Qué decir (resumen) |
|---|---|---|
| 0:00–0:25 | Portada del informe o README | Tu nombre, UPSE y el escenario: STOCKFLOW, gestión de inventario en Python; dos versiones que deben dar el mismo resultado. |
| 0:25–1:05 | `01_Imperativo/imperativo.py` | Un ciclo `for`, `if/elif/else` y acumuladores que se actualizan paso a paso; la validación está en una función aparte. |
| 1:05–2:00 | `02_Funcional/funcional.py` (usa el mapa de nueve conceptos del inicio del archivo) | Funciones puras, inmutabilidad, orden superior (`crear_filtro`), `map`, `filter`, `reduce`, closure (`crear_predicado_stock`), generador (`generar_alertas`) y composición (`componer`). Aclara que en Python la composición se escribe a mano. |
| 2:00–2:40 | Ejecuta `python -m pytest 04_Pruebas -v` y el fixture | Muestra que pasan las pruebas y que imperativa == funcional. Fixture: 68 unidades, 4.060,00, 1 agotado, 2 bajos, 2 normales, reposición 50, alertas 1, 3 y 4. |
| 2:40–3:40 | `tiempo_vs_registros.png`, `memoria_vs_registros.png` y la tabla consolidada | Funcional entre 1,24 y 1,56 veces más lenta en este equipo; memoria muy parecida (129,4 MB vs 140,1 MB con N = 1.000.000). Aclara el equipo, las 3 repeticiones y que `tracemalloc` mide solo memoria de Python. |
| 3:40–4:10 | `lazy_tiempo_memoria.png` | Perezosa: 41,8 MB frente a 129,4 MB, pero 2.684 ms frente a 1.691 ms con N = 1.000.000; ahorra memoria a cambio de repetir trabajo. |
| 4:10–4:30 | Tu cara o el informe | Conclusión personal (con tus palabras): qué aprendiste y cuándo usarías cada estilo. |

Consejos: muestra código ejecutándose (no solo diapositivas), no leas el guion textualmente y, si algún número cambia al medir en tu equipo, usa el tuyo.

## Borrador de conclusión para el foro (100–150 palabras)

> **Importante:** aún no tengo la plantilla exacta del foro del enunciado. Pásamela y la adapto; aquí va solo el texto de la conclusión. Falta añadir tus enlaces (video, repositorio o carpeta), que deben abrir sin pedir permisos: pruébalos en una ventana de incógnito.

Implementé STOCKFLOW de dos formas y comprobé que ambas dan exactamente el mismo resultado. En mis mediciones, la versión funcional fue entre 1,24 y 1,56 veces más lenta que la imperativa, mientras que el pico de memoria fue muy parecido. En el experimento de evaluación perezosa, la memoria bajó a cerca de un tercio con un millón de registros, pero el tiempo subió, porque cada pasada repite el cálculo. Aprendí que la inmutabilidad y las funciones puras facilitan las pruebas y el razonamiento, aunque tienen un costo. Mi conclusión es que conviene combinar ambos estilos: núcleo funcional claro y pruebas sencillas, y ciclos imperativos donde el rendimiento sea crítico.
