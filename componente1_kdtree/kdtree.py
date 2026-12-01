"""
Árbol KD en 2 dimensiones, implementado como en la presentación "Árboles KD"
del curso (Dr. Omar Mendoza Montoya).

Construcción (algoritmo build_kd_tree de la presentación):
  - Si hay un solo punto, se regresa un nodo hoja con ese punto.
  - En profundidad par se divide con una línea VERTICAL por la mediana de x.
  - En profundidad impar se divide con una línea HORIZONTAL por la mediana de y.
  - Si la cantidad de puntos es impar, la mediana es el punto de en medio;
    si es par, es el promedio de los dos puntos de en medio.
  - Los puntos que quedan a la izquierda/abajo de la línea (incluyendo los que
    están sobre la línea) van a la rama izquierda; los demás a la derecha.

Búsquedas:
  - buscar_en_region: algoritmo search_kd_tree de la presentación (reporta
    todos los puntos dentro de un rectángulo).
  - vecino_mas_cercano: usa la misma idea de descartar subregiones. Baja por
    el lado del árbol donde cae el punto buscado y solo revisa la otra rama si
    la línea de división está más cerca que el mejor punto encontrado.

Cada punto es una tupla (x, y, id). Las coordenadas deben estar en un sistema
plano (metros, UTM), no en latitud/longitud.
"""

X, Y = 0, 1


class NodoKD:
    """Nodo del árbol.

    - Nodo hoja: guarda `puntos` (normalmente uno solo; puede tener varios si
      hay puntos con exactamente las mismas coordenadas).
    - Nodo de división: guarda el `eje` (0 = línea vertical, 1 = horizontal),
      el `valor` de la línea y sus hijos `izquierda` y `derecha`.
    """

    __slots__ = ("puntos", "eje", "valor", "izquierda", "derecha")

    def __init__(self, puntos=None, eje=None, valor=None, izquierda=None, derecha=None):
        self.puntos = puntos
        self.eje = eje
        self.valor = valor
        self.izquierda = izquierda
        self.derecha = derecha

    def es_hoja(self):
        return self.puntos is not None


def _mediana(valores_ordenados):
    """Mediana como en la presentación: punto de en medio o promedio de los dos de en medio."""
    n = len(valores_ordenados)
    mitad = n // 2
    if n % 2 == 1:
        return valores_ordenados[mitad]
    return (valores_ordenados[mitad - 1] + valores_ordenados[mitad]) / 2


def construir_arbol(puntos, profundidad=0):
    """build_kd_tree(points, depth). Regresa el nodo raíz del árbol KD."""
    if not puntos:
        raise ValueError("No se puede construir un árbol KD sin puntos.")

    if len(puntos) == 1:
        return NodoKD(puntos=list(puntos))

    # Profundidad par -> línea vertical (eje x). Impar -> línea horizontal (eje y).
    eje = X if profundidad % 2 == 0 else Y
    ordenados = sorted(puntos, key=lambda p: p[eje])
    m = _mediana([p[eje] for p in ordenados])

    izquierda = [p for p in ordenados if p[eje] <= m]   # incluye los que están sobre la línea
    derecha = [p for p in ordenados if p[eje] > m]

    if not derecha:
        # Caso especial (no viene en la presentación): todos los puntos tienen la
        # misma coordenada en este eje, así que la mediana no los separa.
        otro_eje = Y if eje == X else X
        if all(p[otro_eje] == ordenados[0][otro_eje] for p in ordenados):
            # Puntos idénticos: no se pueden separar, se quedan juntos en una hoja.
            return NodoKD(puntos=list(ordenados))
        # Se intenta dividir con el otro eje en el siguiente nivel.
        return construir_arbol(puntos, profundidad + 1)

    return NodoKD(
        eje=eje,
        valor=m,
        izquierda=construir_arbol(izquierda, profundidad + 1),
        derecha=construir_arbol(derecha, profundidad + 1),
    )


def buscar_en_region(nodo, region):
    """search_kd_tree(node, region).

    region = (x_min, y_min, x_max, y_max). Regresa la lista de puntos dentro.
    """
    x_min, y_min, x_max, y_max = region
    minimos = (x_min, y_min)
    maximos = (x_max, y_max)
    encontrados = []

    def _buscar(n):
        if n.es_hoja():
            for p in n.puntos:
                if x_min <= p[X] <= x_max and y_min <= p[Y] <= y_max:
                    encontrados.append(p)
            return
        # La rama izquierda cubre valores <= n.valor y la derecha valores > n.valor.
        if minimos[n.eje] <= n.valor:
            _buscar(n.izquierda)
        if maximos[n.eje] > n.valor:
            _buscar(n.derecha)

    _buscar(nodo)
    return encontrados


def vecino_mas_cercano(raiz, x, y):
    """Regresa (punto, distancia) del punto del árbol más cercano a (x, y)."""
    mejor = [None, float("inf")]  # [punto, distancia al cuadrado]

    def _buscar(n):
        if n.es_hoja():
            for p in n.puntos:
                d2 = (p[X] - x) ** 2 + (p[Y] - y) ** 2
                if d2 < mejor[1]:
                    mejor[0], mejor[1] = p, d2
            return

        consulta = x if n.eje == X else y
        diferencia = consulta - n.valor
        # Primero se baja por la región donde cae el punto buscado.
        if diferencia <= 0:
            cercana, lejana = n.izquierda, n.derecha
        else:
            cercana, lejana = n.derecha, n.izquierda
        _buscar(cercana)
        # La otra región solo se revisa si la línea de división está más cerca
        # que el mejor punto encontrado (si no, ahí no puede haber uno mejor).
        if diferencia ** 2 < mejor[1]:
            _buscar(lejana)

    _buscar(raiz)
    return mejor[0], mejor[1] ** 0.5


def busqueda_exhaustiva(puntos, x, y):
    """Revisa todos los puntos uno por uno. Regresa (punto, distancia)."""
    mejor, mejor_d2 = None, float("inf")
    for p in puntos:
        d2 = (p[X] - x) ** 2 + (p[Y] - y) ** 2
        if d2 < mejor_d2:
            mejor, mejor_d2 = p, d2
    return mejor, mejor_d2 ** 0.5


def altura(nodo):
    """Altura del árbol (útil para el reporte)."""
    if nodo.es_hoja():
        return 0
    return 1 + max(altura(nodo.izquierda), altura(nodo.derecha))
