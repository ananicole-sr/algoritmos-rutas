X, Y = 0, 1


class NodoKD:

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
    n = len(valores_ordenados)
    mitad = n // 2
    if n % 2 == 1:
        return valores_ordenados[mitad]
    return (valores_ordenados[mitad - 1] + valores_ordenados[mitad]) / 2


def construir_arbol(puntos, profundidad=0):
    if not puntos:
        raise ValueError("No se puede construir un árbol KD sin puntos.")

    if len(puntos) == 1:
        return NodoKD(puntos=list(puntos))

    eje = X if profundidad % 2 == 0 else Y
    ordenados = sorted(puntos, key=lambda p: p[eje])
    m = _mediana([p[eje] for p in ordenados])

    izquierda = [p for p in ordenados if p[eje] <= m]
    derecha = [p for p in ordenados if p[eje] > m]

    if not derecha:
        otro_eje = Y if eje == X else X
        if all(p[otro_eje] == ordenados[0][otro_eje] for p in ordenados):
            return NodoKD(puntos=list(ordenados))
        return construir_arbol(puntos, profundidad + 1)

    return NodoKD(
        eje=eje,
        valor=m,
        izquierda=construir_arbol(izquierda, profundidad + 1),
        derecha=construir_arbol(derecha, profundidad + 1),
    )


def buscar_en_region(nodo, region):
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
        if minimos[n.eje] <= n.valor:
            _buscar(n.izquierda)
        if maximos[n.eje] > n.valor:
            _buscar(n.derecha)

    _buscar(nodo)
    return encontrados


def vecino_mas_cercano(raiz, x, y):
    mejor = [None, float("inf")]

    def _buscar(n):
        if n.es_hoja():
            for p in n.puntos:
                d2 = (p[X] - x) ** 2 + (p[Y] - y) ** 2
                if d2 < mejor[1]:
                    mejor[0], mejor[1] = p, d2
            return

        consulta = x if n.eje == X else y
        diferencia = consulta - n.valor
        if diferencia <= 0:
            cercana, lejana = n.izquierda, n.derecha
        else:
            cercana, lejana = n.derecha, n.izquierda
        _buscar(cercana)
        if diferencia ** 2 < mejor[1]:
            _buscar(lejana)

    _buscar(raiz)
    return mejor[0], mejor[1] ** 0.5


def busqueda_exhaustiva(puntos, x, y):
    mejor, mejor_d2 = None, float("inf")
    for p in puntos:
        d2 = (p[X] - x) ** 2 + (p[Y] - y) ** 2
        if d2 < mejor_d2:
            mejor, mejor_d2 = p, d2
    return mejor, mejor_d2 ** 0.5


def altura(nodo):
    if nodo.es_hoja():
        return 0
    return 1 + max(altura(nodo.izquierda), altura(nodo.derecha))
