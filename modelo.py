"""Modelo compartido de STOCKFLOW.

Contiene el registro inmutable Producto, las categorías válidas, el fixture
manual de referencia y los valores esperados del fixture. Lo usan las dos
implementaciones, el generador, las pruebas y los benchmarks, para que ambas
versiones trabajen exactamente con el mismo tipo de dato.
"""

from typing import NamedTuple


class Producto(NamedTuple):
    """Registro inmutable de un producto de inventario.

    El dinero se guarda en centavos enteros para evitar errores de punto flotante.
    """

    producto_id: int
    categoria: str
    costo_centavos: int
    existencias: int
    stock_minimo: int
    stock_objetivo: int


CATEGORIAS = (
    "Computación",
    "Periféricos",
    "Almacenamiento",
    "Redes",
    "Accesorios",
)

# Estados de stock (nombres usados en el resultado de ambas versiones).
AGOTADO = "agotado"
BAJO = "bajo"
NORMAL = "normal"
ESTADOS = (AGOTADO, BAJO, NORMAL)


FIXTURE = (
    Producto(1, "Computación", 65000, 3, 5, 15),
    Producto(2, "Periféricos", 2500, 40, 10, 50),
    Producto(3, "Almacenamiento", 8500, 0, 8, 20),
    Producto(4, "Redes", 12000, 7, 7, 25),
    Producto(5, "Accesorios", 1500, 18, 5, 30),
)

# Valores esperados del fixture según la especificación (sección 4).
FIXTURE_ESPERADO = {
    "unidades_totales": 68,
    "valor_total_centavos": 406000,
    "agotados": 1,
    "bajos": 2,
    "normales": 2,
    "reposicion_total": 50,
    "ids_alerta": (1, 3, 4),
}


def centavos_a_moneda(centavos):
    """Convierte centavos enteros a texto de moneda, solo para presentación."""
    unidades, resto = divmod(centavos, 100)
    return f"{unidades:,}".replace(",", ".") + f",{resto:02d}"


# ---------------------------------------------------------------------------
# Contrato de resultado común (sección 6 de la especificación)
# ---------------------------------------------------------------------------
# Ambas implementaciones devuelven un `Resultado` construido solo con tuplas,
# NamedTuples y enteros. Así se comparan con `==` sin depender del orden de
# diccionarios:
#   - `productos` y `alertas` conservan el orden de la entrada.
#   - `por_categoria` va ordenado alfabéticamente por nombre de categoría.
#   - `conteo_estados` es (agotados, bajos, normales).


class ErrorValidacion(ValueError):
    """Dato de entrada inválido (se lanza en la frontera de entrada)."""


class ProductoCalculado(NamedTuple):
    """Producto enriquecido con valor, clasificación y reposición sugerida."""

    producto_id: int
    categoria: str
    existencias: int
    valor_centavos: int
    estado: str
    reposicion: int


class AgregadoCategoria(NamedTuple):
    """Consolidado por categoría."""

    categoria: str
    cantidad_productos: int
    unidades: int
    valor_centavos: int


class ConteoEstados(NamedTuple):
    agotados: int
    bajos: int
    normales: int


class Resultado(NamedTuple):
    """Resultado global del procesamiento de inventario."""

    productos_procesados: int
    unidades_totales: int
    valor_total_centavos: int
    conteo_estados: ConteoEstados
    reposicion_total: int
    productos: tuple  # tuple[ProductoCalculado, ...]
    alertas: tuple  # tuple[ProductoCalculado, ...] (agotados o bajos)
    por_categoria: tuple  # tuple[AgregadoCategoria, ...] ordenado por categoría


class Resumen(NamedTuple):
    """Resultado sin la lista completa de productos enriquecidos.

    Se usa en el experimento de evaluación inmediata vs perezosa: si el
    resultado final retuviera los N productos enriquecidos, esa lista dominaría
    la memoria y ocultaría la diferencia entre las dos estrategias.
    Tiene los mismos campos y valores que `Resultado`, salvo `productos`.
    """

    productos_procesados: int
    unidades_totales: int
    valor_total_centavos: int
    conteo_estados: ConteoEstados
    reposicion_total: int
    alertas: tuple
    por_categoria: tuple
