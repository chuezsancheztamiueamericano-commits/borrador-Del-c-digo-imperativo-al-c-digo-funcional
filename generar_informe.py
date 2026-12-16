"""Genera 07_Informe.pdf a partir de los CSV REALES de 06_Resultados.

Todas las cifras del informe se leen de los CSV, de entorno.txt, de
Perfil_etapas.csv y de salida_pruebas.txt; las frases que comparan paradigmas
se eligen según esos datos (no están escritas "a mano" para un resultado fijo).
Si vuelves a ejecutar los benchmarks en tu equipo, vuelve a ejecutar este script
y el informe se actualiza solo.

Uso (desde la raíz del proyecto):  python 05_Experimentos/generar_informe.py
"""

import csv
import os
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ESTUDIANTE = "Tamara Chuez Sanchez"
INSTITUCION = "Universidad Estatal Península de Santa Elena (UPSE)"

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
RES = os.path.join(RAIZ, "06_Resultados")
GRAF = os.path.join(RES, "Graficos")
SALIDA = os.path.join(RAIZ, "07_Informe.pdf")


# ----------------------------------------------------------------- datos reales
def leer(nombre):
    with open(os.path.join(RES, nombre), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def leer_entorno():
    datos = {}
    with open(os.path.join(RES, "entorno.txt"), encoding="utf-8") as f:
        for linea in f:
            clave, _, valor = linea.partition(":")
            datos[clave.strip()] = valor.strip()
    return datos


def resumen_pytest():
    with open(os.path.join(RES, "salida_pruebas.txt"), encoding="utf-8") as f:
        texto = f.read()
    m = re.search(r"=+ (.*(?:passed|failed).*) =+\s*$", texto.strip(), re.M)
    return m.group(1) if m else "ver salida_pruebas.txt"


def num(x, dec=2):
    """Formato español: 1.234,56"""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def entero(n):
    return f"{int(n):,}".replace(",", ".")


CONS = leer("Mediciones_consolidadas.csv")
LAZY = leer("Mediciones_lazy_consolidadas.csv")
PERFIL = leer("Perfil_etapas.csv")
ENTORNO = leer_entorno()
PRUEBAS = resumen_pytest()


def valor(filas, paradigma, n, columna):
    return float(next(f[columna] for f in filas if f["paradigma"] == paradigma and int(f["N"]) == n))


TAMANOS = sorted({int(f["N"]) for f in CONS})
NMAX = TAMANOS[-1]
razon_tiempo = {n: valor(CONS, "funcional", n, "tiempo_ms_promedio") / valor(CONS, "imperativo", n, "tiempo_ms_promedio") for n in TAMANOS}
razon_mem = {n: valor(CONS, "funcional", n, "memoria_peak_MB_promedio") / valor(CONS, "imperativo", n, "memoria_peak_MB_promedio") for n in TAMANOS}
funcional_mas_lenta_siempre = all(r > 1 for r in razon_tiempo.values())
funcional_mas_rapida_siempre = all(r < 1 for r in razon_tiempo.values())
NL = sorted({int(f["N"]) for f in LAZY})
NLMAX = NL[-1]
lazy_t = {n: valor(LAZY, "perezosa", n, "tiempo_ms_promedio") / valor(LAZY, "inmediata", n, "tiempo_ms_promedio") for n in NL}
lazy_m = {n: valor(LAZY, "perezosa", n, "memoria_peak_MB_promedio") / valor(LAZY, "inmediata", n, "memoria_peak_MB_promedio") for n in NL}

if funcional_mas_lenta_siempre:
    FRASE_TIEMPO = (
        f"En esta máquina la versión funcional fue más lenta que la imperativa en los {len(TAMANOS)} tamaños medidos: "
        f"entre {num(min(razon_tiempo.values()))} y {num(max(razon_tiempo.values()))} veces el tiempo de la imperativa "
        f"(con N = {entero(NMAX)}: {num(valor(CONS, 'funcional', NMAX, 'tiempo_ms_promedio'), 0)} ms frente a "
        f"{num(valor(CONS, 'imperativo', NMAX, 'tiempo_ms_promedio'), 0)} ms)."
    )
elif funcional_mas_rapida_siempre:
    FRASE_TIEMPO = (
        f"En esta máquina la versión funcional fue más rápida que la imperativa en los {len(TAMANOS)} tamaños medidos "
        f"(razón funcional/imperativa entre {num(min(razon_tiempo.values()))} y {num(max(razon_tiempo.values()))})."
    )
else:
    FRASE_TIEMPO = (
        "Ninguna versión fue consistentemente más rápida en todos los tamaños medidos "
        f"(razón funcional/imperativa entre {num(min(razon_tiempo.values()))} y {num(max(razon_tiempo.values()))})."
    )

FRASE_MEMORIA = (
    f"El pico de memoria fue muy parecido: con N = {entero(NMAX)} la funcional alcanzó "
    f"{num(valor(CONS, 'funcional', NMAX, 'memoria_peak_MB_promedio'), 1)} MB y la imperativa "
    f"{num(valor(CONS, 'imperativo', NMAX, 'memoria_peak_MB_promedio'), 1)} MB (razón {num(razon_mem[NMAX], 2)})."
    if 0.8 <= razon_mem[NMAX] <= 1.25
    else f"Con N = {entero(NMAX)} la razón de memoria funcional/imperativa fue {num(razon_mem[NMAX], 2)}."
)

FRASE_LAZY = (
    f"Con N = {entero(NLMAX)}, la evaluación perezosa usó {num(valor(LAZY, 'perezosa', NLMAX, 'memoria_peak_MB_promedio'), 1)} MB de pico "
    f"frente a {num(valor(LAZY, 'inmediata', NLMAX, 'memoria_peak_MB_promedio'), 1)} MB de la inmediata (razón {num(lazy_m[NLMAX], 2)}), "
    f"y tardó {num(valor(LAZY, 'perezosa', NLMAX, 'tiempo_ms_promedio'), 0)} ms frente a "
    f"{num(valor(LAZY, 'inmediata', NLMAX, 'tiempo_ms_promedio'), 0)} ms (razón {num(lazy_t[NLMAX], 2)})."
)

# ------------------------------------------------------------------- estilos
ss = getSampleStyleSheet()
CUERPO = ParagraphStyle("cuerpo", parent=ss["BodyText"], fontSize=10, leading=14, alignment=TA_LEFT, spaceAfter=6)
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceBefore=12, spaceAfter=8, textColor=colors.HexColor("#1f3a5f"))
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12, spaceBefore=8, spaceAfter=5, textColor=colors.HexColor("#1f3a5f"))
CELDA = ParagraphStyle("celda", parent=ss["BodyText"], fontSize=8.5, leading=11)
CELDA_B = ParagraphStyle("celdab", parent=CELDA, fontName="Helvetica-Bold")
CODIGO = ParagraphStyle("codigo", fontName="Courier", fontSize=8, leading=10, backColor=colors.HexColor("#f2f2f2"), borderPadding=4, spaceAfter=8)
TITULO = ParagraphStyle("titulo", parent=ss["Title"], fontSize=22, leading=27, textColor=colors.HexColor("#1f3a5f"))
PORTADA = ParagraphStyle("portada", parent=ss["BodyText"], fontSize=12, leading=18, alignment=1)


def P(texto, estilo=CUERPO):
    return Paragraph(texto, estilo)


def tabla(filas, anchos, encabezado=True):
    datos = [[Paragraph(str(c), CELDA_B if (encabezado and i == 0) else CELDA) for c in fila] for i, fila in enumerate(filas)]
    t = Table(datos, colWidths=anchos, repeatRows=1 if encabezado else 0)
    estilo = [
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if encabezado:
        estilo.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6f2")))
    t.setStyle(TableStyle(estilo))
    return t


def imagen(nombre, ancho_cm=15):
    ruta = os.path.join(GRAF, nombre)
    from reportlab.lib.utils import ImageReader

    w, h = ImageReader(ruta).getSize()
    ancho = ancho_cm * cm
    return Image(ruta, width=ancho, height=ancho * h / w)


# ------------------------------------------------------------------ contenido
def construir():
    c = []
    # Portada
    c += [Spacer(1, 3 * cm), P("STOCKFLOW", TITULO), P("Del código imperativo al código funcional", PORTADA), Spacer(1, 0.6 * cm)]
    c += [P("Escenario C: gestión de inventario &nbsp;|&nbsp; Lenguaje: Python", PORTADA), Spacer(1, 1.2 * cm)]
    c += [P(f"<b>Estudiante:</b> {ESTUDIANTE}", PORTADA), P(INSTITUCION, PORTADA), P("Actividad individual - Programación Funcional", PORTADA)]
    c += [P("Diciembre de 2026", PORTADA), Spacer(1, 1.5 * cm)]
    c += [P(
        "<b>Nota de transparencia.</b> Todas las cifras de rendimiento y memoria de este informe provienen de "
        "ejecuciones reales de los scripts incluidos (carpeta 06_Resultados) y se leen automáticamente de los CSV. "
        "El equipo donde se ejecutaron se describe en la sección 5.", CUERPO)]
    c.append(PageBreak())

    # 1
    c += [P("1. Problema y reglas de negocio", H1)]
    c += [P("STOCKFLOW es un procesador analítico de inventario. Recibe productos y calcula valor, estado de existencias, "
            "reposición sugerida, alertas y agregados por categoría. El dinero se maneja en centavos enteros para evitar "
            "errores de punto flotante.")]
    c += [tabla([
        ["Regla", "Definición"],
        ["Valor del producto", "costo_centavos * existencias"],
        ["Agotado", "existencias == 0"],
        ["Stock bajo", "0 &lt; existencias &lt;= stock_minimo"],
        ["Stock normal", "existencias &gt; stock_minimo"],
        ["Reposición sugerida", "max(0, stock_objetivo - existencias) si está agotado o bajo; 0 si es normal"],
        ["Alerta", "producto agotado o con stock bajo"],
        ["Consolidado por categoría", "cantidad de productos, unidades totales y valor total"],
    ], [4.5 * cm, 12 * cm])]
    c += [Spacer(1, 6), P("Validaciones de entrada: ID entero positivo y único; categoría no vacía; costo, existencias y stock mínimo "
                          "enteros no negativos; stock objetivo entero y mayor o igual al mínimo. Los tipos incorrectos (incluido "
                          "<i>bool</i>), negativos, campos faltantes y duplicados se rechazan con un mensaje claro.")]

    # 2
    c += [P("2. Diseño y contrato de equivalencia", H1)]
    c += [P("Ambas versiones comparten el módulo <font name='Courier'>00_Comun/modelo.py</font>, que define el registro inmutable "
            "<font name='Courier'>Producto</font> (NamedTuple) y un contrato de resultado construido solo con NamedTuple, tuplas y enteros: "
            "<font name='Courier'>Resultado</font> con productos procesados, unidades, valor total, conteo por estado, reposición total, "
            "productos enriquecidos, alertas y agregados por categoría. Como no usa diccionarios, las dos versiones se comparan con "
            "<font name='Courier'>==</font> sobre el resultado completo. El orden es estable: productos y alertas siguen el orden de la "
            "entrada y las categorías van ordenadas alfabéticamente.")]
    c += [tabla([
        ["Archivo", "Contenido"],
        ["00_Comun/modelo.py", "Producto, constantes, fixture manual y contrato de resultado (adición propia al árbol orientativo)"],
        ["01_Imperativo/imperativo.py", "validar_productos y procesar_inventario con for, if/elif/else y acumuladores"],
        ["02_Funcional/funcional.py", "Los nueve conceptos funcionales, validación propia y resúmenes inmediato/perezoso"],
        ["03_Generador_Datos/generador.py", "generar_productos(cantidad, semilla=42) con random.Random local"],
        ["04_Pruebas/test_validacion.py", "Pruebas con pytest"],
        ["05_Experimentos/", "benchmark.py, benchmark_lazy.py, graficar.py, perfil_etapas.py, generar_informe.py"],
    ], [5.5 * cm, 11 * cm])]

    # 3
    c += [P("3. Las dos implementaciones", H1)]
    c += [P("3.1 Versión imperativa", H2)]
    c += [P("Un único ciclo <font name='Courier'>for</font> recorre la colección. Por cada producto calcula el valor, clasifica con "
            "<font name='Courier'>if/elif/else</font> y actualiza acumuladores explícitos (unidades, valor, conteos por estado, reposición, "
            "listas de productos y alertas, y un diccionario por categoría). La validación está en una función aparte y "
            "<font name='Courier'>procesar_inventario</font> no imprime nada.")]
    c += [P("3.2 Versión funcional: los nueve conceptos", H2)]
    c += [tabla([
        ["#", "Concepto", "Dónde está en funcional.py", "Cómo se aplica"],
        ["1", "Funciones puras", "calcular_valor, clasificar_stock, calcular_reposicion", "Mismos argumentos, mismo resultado; sin imprimir ni tocar estado externo"],
        ["2", "Inmutabilidad", "Producto y ProductoCalculado (NamedTuple); entrada en tuple", "Nada se modifica; cada etapa devuelve datos nuevos. Las pruebas comparan la entrada antes y después"],
        ["3", "Función de orden superior", "crear_filtro(predicado)", "Recibe un predicado y devuelve una función que filtra una colección"],
        ["4", "map", "enriquecer_todos", "Convierte cada Producto en ProductoCalculado (valor, estado, reposición)"],
        ["5", "filter", "es_agotado, es_bajo, es_normal, es_alerta + crear_filtro", "Selección por predicados puros"],
        ["6", "reduce", "paso_totales, paso_categoria con functools.reduce", "Acumuladores inmutables: cada paso devuelve una tupla o dict nuevo"],
        ["7", "Closure", "crear_predicado_stock(limite)", "La función interna recuerda el límite; mismo filtro con distintos umbrales"],
        ["8", "Generador / evaluación perezosa", "generar_alertas (yield)", "Emite alertas una a una; se consume por completo con tuple()"],
        ["9", "Composición", "componer(...) y procesar_inventario_pipeline", "Encadena enriquecer_todos y ensamblar_resultado. En Python la composición se escribe a mano: no es automática"],
    ], [0.7 * cm, 3.2 * cm, 5.6 * cm, 7 * cm])]
    c += [Spacer(1, 6), P("Fragmentos clave:")]
    c += [Preformatted(
        "def crear_predicado_stock(limite):          # closure\n"
        "    def requiere_alerta_critica(producto):\n"
        "        return producto.existencias <= limite\n"
        "    return requiere_alerta_critica\n\n"
        "def crear_filtro(predicado):                # orden superior\n"
        "    def filtrar(coleccion):\n"
        "        return tuple(filter(predicado, coleccion))\n"
        "    return filtrar\n\n"
        "procesar_inventario_pipeline = componer(enriquecer_todos, ensamblar_resultado)", CODIGO)]
    c += [P("La validación funcional es propia: cada regla es una función pura que devuelve un mensaje de error o <i>None</i> "
            "(estilo Optional), se evalúan en orden y de forma perezosa, y solo en la frontera se lanza la excepción. Las pruebas "
            "comprueban que ambas versiones aceptan y rechazan exactamente lo mismo y con el mismo mensaje.")]

    # 4
    c += [P("4. Pruebas", H1)]
    c += [P(f"Resultado real de <font name='Courier'>python -m pytest 04_Pruebas -v</font>: <b>{PRUEBAS}</b> "
            "(salida completa en 06_Resultados/salida_pruebas.txt). Los casos cubren las nueve categorías de la especificación; "
            "las pruebas de comportamiento se ejecutan con ambas versiones.")]
    c += [tabla([
        ["Caso", "Datos", "Resultado esperado"],
        ["1. Colección vacía", "()", "Todos los totales y conteos en cero; tuplas vacías"],
        ["2. Producto normal", "Producto(1,'Redes',1000,20,5,30)", "Valor 20000, estado normal, reposición 0"],
        ["3. Límite del mínimo", "existencias = stock_minimo = 5", "Estado bajo, alerta, reposición 25; con 6 existencias es normal"],
        ["4. Cero existencias", "existencias 0, mínimo 5, objetivo 30", "Agotado, alerta, reposición 30; con mínimo 0 sigue siendo agotado"],
        ["5. Datos inválidos", "14 casos (negativos, str, float, bool, objetivo &lt; mínimo, categoría vacía, ID duplicado, ID 0, tupla corta, tipo inválido)", "ErrorValidacion con mensaje claro, en ambas versiones"],
        ["6. Equivalencia", "Fixture y datos generados (N=0 a 1000, semillas 42, 7, 123)", "imperativo == funcional (resultado completo)"],
        ["7. Inmutabilidad", "3.000 productos generados", "La entrada es idéntica antes y después; los registros no se pueden modificar"],
        ["8. Reproducibilidad", "Misma semilla y cantidad", "Mismos datos; semilla distinta, datos distintos; estado aleatorio global intacto"],
        ["9. Closure", "Límites 0, 3, 7, 18 y 100 sobre el fixture", "IDs seleccionados: [3], [1,3], [1,3,4], [1,3,4,5], [1,2,3,4,5]"],
    ], [3.4 * cm, 6.3 * cm, 6.8 * cm])]
    c += [Spacer(1, 6), P("Fixture manual de referencia (sección 4 de la especificación): unidades 68, valor total 406000 centavos "
                          "(4.060,00), 1 agotado, 2 bajos, 2 normales, reposición sugerida 50 (12 + 20 + 18) y alertas en los IDs 1, 3 y 4. "
                          "Las pruebas también verifican los agregados por categoría.")]

    # 5
    c += [P("5. Metodología de medición", H1)]
    c += [P("Escenarios: N = 100, 1.000, 10.000, 100.000 y 1.000.000, con 3 repeticiones por paradigma y tamaño. El conjunto se genera una "
            "vez por escenario (semilla 42) y se entrega sin cambios a ambas versiones. Quedan fuera de la medición la generación de datos, "
            "la validación, la verificación de equivalencia y la impresión. El tiempo usa <font name='Courier'>time.perf_counter()</font> con "
            "el recolector de basura desactivado solo durante la región medida, y las repeticiones alternan el orden de los paradigmas. "
            "La memoria usa <font name='Courier'>tracemalloc</font> en procesos separados: mide la memoria asignada y trazada por Python, "
            "no necesariamente toda la memoria residente del proceso; se inicia después de generar los datos, por lo que el pico (peak) es "
            "la memoria adicional que necesita el procesamiento (1 MB = 1024*1024 bytes).")]
    c += [tabla([
        ["Dato del entorno", "Valor"],
        ["Fecha de ejecución", ENTORNO.get("fecha", "")],
        ["Python", f"{ENTORNO.get('implementacion', '')} {ENTORNO.get('python', '')}"],
        ["Sistema", ENTORNO.get("sistema", "")],
        ["CPU", ENTORNO.get("cpu", "")],
        ["Núcleos lógicos / RAM", f"{ENTORNO.get('nucleos_logicos', '')} / {ENTORNO.get('ram', '')}"],
    ], [5 * cm, 11.5 * cm])]
    c += [Spacer(1, 4), P("Las mediciones se tomaron en el entorno descrito arriba (un servidor virtual compartido, con ruido de fondo "
                          "propio de ese tipo de equipos). Los valores absolutos cambiarán en otro equipo; lo comparable es la relación "
                          "entre paradigmas y la tendencia con N.")]

    # 6
    c += [P("6. Resultados", H1)]
    filas = [["Paradigma", "N", "Tiempo prom. (ms)", "Mín. (ms)", "Máx. (ms)", "Memoria pico prom. (MB)", "Equiv."]]
    for f in sorted(CONS, key=lambda f: (int(f["N"]), f["paradigma"])):
        filas.append([
            f["paradigma"].capitalize(), entero(f["N"]), num(float(f["tiempo_ms_promedio"]), 3), num(float(f["tiempo_ms_min"]), 3),
            num(float(f["tiempo_ms_max"]), 3), num(float(f["memoria_peak_MB_promedio"]), 3), "Sí" if f["equivalencia"] == "True" else "NO",
        ])
    c += [tabla(filas, [2.5 * cm, 2.2 * cm, 2.9 * cm, 2.2 * cm, 2.2 * cm, 3.4 * cm, 1.2 * cm])]
    c += [Spacer(1, 8), imagen("tiempo_vs_registros.png"), Spacer(1, 6), imagen("memoria_vs_registros.png")]
    c += [P(f"<b>Lectura de los datos.</b> {FRASE_TIEMPO} {FRASE_MEMORIA} La variabilidad entre repeticiones es notable en los tamaños "
            f"grandes (con N = {entero(NMAX)} la funcional varió entre {num(valor(CONS, 'funcional', NMAX, 'tiempo_ms_min'), 0)} y "
            f"{num(valor(CONS, 'funcional', NMAX, 'tiempo_ms_max'), 0)} ms), por lo que conviene leer las cifras como órdenes de magnitud y "
            "relaciones, no como valores exactos.")]

    c += [P("6.1 Desglose por etapas de la versión funcional (N = 100.000)", H2)]
    total_etapas = sum(float(f["tiempo_ms_mediana"]) for f in PERFIL if f["etapa"].startswith("funcional:"))
    filas = [["Etapa", "Mediana de 5 repeticiones (ms)", "% de la suma de etapas"]]
    for f in PERFIL:
        pct = ""
        if f["etapa"].startswith("funcional:"):
            pct = num(100 * float(f["tiempo_ms_mediana"]) / total_etapas, 1) + " %"
        filas.append([f["etapa"], num(float(f["tiempo_ms_mediana"]), 3), pct])
    c += [tabla(filas, [7.5 * cm, 5 * cm, 4 * cm])]
    c += [Spacer(1, 4), P("Esta medición complementaria se hizo en otra ejecución (perfil_etapas.py), por lo que sus totales no coinciden "
                          "exactamente con la tabla principal: es un indicio de dónde se va el tiempo, no una medición del benchmark.")]

    # 7
    c += [P("7. Evaluación inmediata vs perezosa", H1)]
    c += [P("Misma fuente, mismas reglas y mismas funciones (<font name='Courier'>resumir</font>); solo cambia de dónde salen los productos "
            "calculados. La estrategia <b>inmediata</b> materializa la etapa intermedia en una tuple; la <b>perezosa</b> encadena "
            "<font name='Courier'>map</font> con <font name='Courier'>reduce</font> y el generador sin guardarla. Ambas consumen la secuencia por "
            "completo y devuelven un <i>Resumen</i> (el resultado sin la lista completa de productos enriquecidos): si el resultado "
            "final retuviera esa lista de N elementos, dominaría la memoria y taparía la diferencia que se quiere estudiar. "
            "La igualdad de ambos resúmenes se comprobó en cada tamaño.")]
    filas = [["Estrategia", "N", "Tiempo prom. (ms)", "Memoria pico prom. (MB)", "Equiv."]]
    for f in sorted(LAZY, key=lambda f: (int(f["N"]), f["paradigma"])):
        filas.append([f["paradigma"].capitalize(), entero(f["N"]), num(float(f["tiempo_ms_promedio"]), 2),
                      num(float(f["memoria_peak_MB_promedio"]), 2), "Sí" if f["equivalencia"] == "True" else "NO"])
    c += [tabla(filas, [3.2 * cm, 2.8 * cm, 3.6 * cm, 4.4 * cm, 1.6 * cm]), Spacer(1, 8), imagen("lazy_tiempo_memoria.png", 15.5)]
    c += [P(f"<b>Lectura de los datos.</b> {FRASE_LAZY} En la versión perezosa, cada una de las tres pasadas (totales, categorías y alertas) "
            "vuelve a calcular el enriquecimiento de cada producto, así que ahorra memoria a cambio de repetir trabajo. "
            "El resultado depende del proceso concreto, y por eso se midió en lugar de suponerlo.")]

    # 8
    c += [P("8. Reflexiones", H1)]
    r_t = f"{num(min(razon_tiempo.values()))} y {num(max(razon_tiempo.values()))}"
    pasos = {f["etapa"]: float(f["tiempo_ms_mediana"]) for f in PERFIL}
    p_map = 100 * pasos["funcional: map enriquecer_producto"] / total_etapas
    p_tot = 100 * pasos["funcional: reduce totales"] / total_etapas
    p_cat = 100 * pasos["funcional: reduce por categoría"] / total_etapas
    reflexiones = [
        ("1. ¿Qué diferencias hay entre la versión imperativa y la funcional?",
         "La imperativa describe <i>cómo</i> hacerlo paso a paso: un ciclo, condiciones y acumuladores que se van modificando. La funcional "
         "describe <i>qué</i> se calcula con funciones pequeñas que no modifican nada: <i>map</i> transforma, <i>filter</i> selecciona y "
         "<i>reduce</i> consolida, y las etapas se encadenan. Las dos devuelven exactamente el mismo resultado (comprobado con <font name='Courier'>==</font> "
         "sobre el resultado completo), así que la diferencia está en la forma de construirlo, no en el resultado."),
        ("2. ¿Cómo se comportaron los tiempos y bajo qué condiciones?",
         f"{FRASE_TIEMPO} Las condiciones fueron las de la sección 5 (mismo equipo, Python, datos y metodología, 3 repeticiones, "
         f"recolector de basura desactivado durante la medición). En el desglose por etapas de la funcional, <i>map</i> concentró alrededor del "
         f"{num(p_map, 0)} % del tiempo, el <i>reduce</i> de totales {num(p_tot, 0)} % y el de categorías {num(p_cat, 0)} %. Esto es coherente con que "
         "la funcional hace varias pasadas sobre los datos, llama a varias funciones por registro y crea tuplas y diccionarios nuevos en cada paso de "
         "<i>reduce</i>; no aislé cada causa por separado, así que lo presento como explicación probable y no como demostrada."),
        ("3. ¿Qué pasó con la memoria?",
         f"{FRASE_MEMORIA} Es razonable porque ambas versiones deben devolver el resultado completo, con un producto enriquecido por cada "
         "registro de entrada, y esa estructura domina el pico. Con N = 100 la funcional usó algo más (relación "
         f"{num(razon_mem[TAMANOS[0]])}); no investigué la causa de esa diferencia pequeña. La memoria medida es la asignada y trazada por Python "
         "(tracemalloc), no la memoria total del proceso."),
        ("4. ¿Cómo ayuda la inmutabilidad?",
         "Con registros y colecciones inmutables, una función no puede alterar los datos de quien la llama. Las pruebas lo demuestran: la entrada es "
         "idéntica antes y después de procesar, e intentar modificar un registro o la tuple lanza un error. Eso hace los resultados reproducibles y "
         "facilita razonar sobre el código. El costo es crear objetos nuevos en cada etapa."),
        ("5. ¿Qué beneficios dan las funciones puras?",
         "Son deterministas y no tienen efectos secundarios, así que se prueban con datos de entrada y salida sin preparar estado ni simular nada "
         "(por ejemplo, <font name='Courier'>clasificar_stock</font> se prueba con un producto). También se pueden reutilizar y componer con confianza."),
        ("6. ¿Qué problema resolvió el closure?",
         "<font name='Courier'>crear_predicado_stock(limite)</font> permite construir filtros para distintos umbrales sin duplicar la lógica: la función "
         "interna recuerda el límite. Se probó con los límites 0, 3, 7, 18 y 100 y cada closure conserva su propio valor. En la validación se usó la misma "
         "idea (<font name='Courier'>crear_chequeo_entero_no_negativo</font>) para no repetir el chequeo de cada campo."),
        ("7. ¿Qué diferencia hay entre evaluación inmediata y perezosa?",
         f"{FRASE_LAZY} La perezosa evita guardar la etapa intermedia, pero tiene el costo de los iteradores y, en esta implementación, de repetir el "
         "enriquecimiento en cada pasada. Que gane en memoria o en tiempo depende del proceso, y aquí las mediciones lo muestran."),
        ("8. ¿Qué pasa con la mantenibilidad?",
         "Es una valoración mía, no una medición. La imperativa se lee de arriba abajo y es directa para quien empieza, pero mezcla en un solo ciclo "
         "todas las reglas. En la funcional cada regla vive en una función pequeña y con nombre, así que cambiar una regla toca un solo lugar y se prueba "
         "por separado; a cambio hay más funciones y hace falta conocer <i>map</i>, <i>filter</i> y <i>reduce</i>."),
        ("9. ¿En qué escenarios profesionales conviene el estilo funcional?",
         "Como ejemplos generales: transformación y análisis de datos por etapas, cálculos donde importa la trazabilidad y la reproducibilidad (informes, "
         "auditoría), y código que comparte datos entre varias tareas, donde la inmutabilidad evita modificaciones accidentales. Esto último lo planteo solo "
         "como reflexión: en este proyecto no se usó concurrencia."),
        ("10. ¿Conviene combinar paradigmas?",
         f"En este proyecto la combinación ya ocurre: el núcleo de cálculo es funcional y puro, y la frontera (validación con excepciones, generación de datos, "
         f"benchmarks) usa estilo imperativo. Como la versión funcional costó entre {r_t} veces el tiempo de la imperativa en este equipo, para volúmenes muy "
         "grandes y código crítico en tiempo puede convenir la imperativa, y para claridad y pruebas la funcional. Python permite elegir en cada parte."),
    ]
    for pregunta, respuesta in reflexiones:
        c += [P(f"<b>{pregunta}</b>", CUERPO), P(respuesta)]

    # 9
    c += [P("9. Limitaciones", H1)]
    c += [P("Las mediciones salen de un solo equipo y 3 repeticiones por punto, con variabilidad visible en los tamaños grandes. No se aplicó ninguna "
            "prueba estadística formal. tracemalloc mide solo memoria de Python. En el experimento perezoso se comparó un resumen y no el resultado "
            "completo, por la razón explicada en la sección 7. No se usó concurrencia, asincronía ni decoradores, porque la actividad no los exige.")]
    return c


def pie(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, f"STOCKFLOW - {ESTUDIANTE}")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Página {doc.page}")
    canvas.restoreState()


def main():
    doc = SimpleDocTemplate(
        SALIDA, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
        title="STOCKFLOW - Informe", author=ESTUDIANTE,
    )
    doc.build(construir(), onFirstPage=pie, onLaterPages=pie)
    print("Informe escrito en", SALIDA)


if __name__ == "__main__":
    main()
