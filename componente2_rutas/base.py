"""
Piezas que comparten los 7 algoritmos de búsqueda del Componente 2.

Contenido:
  1. GrafoRutas: el mapa de Monterrey convertido a listas de adyacencia
     {vértice: [(vecino, metros), ...]}, como el WeightedGraph de la clase.
  2. distancia_linea_recta: la heurística h(n) para Greedy y A*.
  3. reconstruir_camino: recorre el diccionario `parents` del destino al origen
     (presentación "Búsqueda de caminos en un grafo").
  4. Resultado y @algoritmo_de_busqueda: miden tiempo, cuentan nodos expandidos
     y aplican el tiempo límite igual para todos los algoritmos.

Regla del profesor: aquí NO se usa networkx ni osmnx para buscar caminos.
Solo se usa osmnx (vía comun/grafo.py) para LEER el mapa.
"""

import math
import time
from dataclasses import dataclass, field

from comun.grafo import cargar_grafo

# Tiempo máximo que puede tardar una búsqueda antes de detenerla (segundos).
# DFS e IDDFS pueden tardar demasiado en distancias largas.
LIMITE_POR_DEFECTO = 30.0

# Radio de la Tierra en metros (el mismo que usa OSMnx para calcular `length`).
RADIO_TIERRA = 6_371_009


# ---------------------------------------------------------------------------
#   1. El grafo
# ---------------------------------------------------------------------------
class GrafoRutas:
    """
    Grafo dirigido y ponderado con listas de adyacencia.

    - sucesores[u]   = [(v, metros), ...]  calles que SALEN de u   (u -> v)
    - predecesores[v] = [(u, metros), ...] calles que LLEGAN a v    (u -> v)
      (los predecesores solo los usa la búsqueda bidireccional, que busca
       "hacia atrás" desde el destino respetando los sentidos de las calles).
    - coords[v] = (lat, lon) para la heurística de línea recta.

    Si entre dos esquinas hay varias calles (multigrafo), se guarda la más corta.
    """

    def __init__(self, G):
        self.coords = {v: (datos["y"], datos["x"]) for v, datos in G.nodes(data=True)}

        # Peso de cada arista = length en metros (la más corta si hay varias).
        pesos = {}
        for u, v, datos in G.edges(data=True):
            if u == v:
                continue  # se ignoran ciclos sobre la misma esquina
            metros = float(datos["length"])
            if (u, v) not in pesos or metros < pesos[(u, v)]:
                pesos[(u, v)] = metros

        self.sucesores = {v: [] for v in self.coords}
        self.predecesores = {v: [] for v in self.coords}
        for (u, v), metros in pesos.items():
            self.sucesores[u].append((v, metros))
            self.predecesores[v].append((u, metros))
        self._pesos = pesos

    def __contains__(self, v):
        return v in self.coords

    def __len__(self):
        return len(self.coords)

    def peso(self, u, v):
        """Metros de la arista u -> v."""
        return self._pesos[(u, v)]

    def longitud_camino(self, camino):
        """Suma de metros de un camino [v0, v1, ..., vn]."""
        return sum(self.peso(camino[i], camino[i + 1]) for i in range(len(camino) - 1))


_grafo = None


def obtener_grafo():
    """Carga el mapa una sola vez y lo reutiliza (cargar el graphml tarda unos segundos)."""
    global _grafo
    if _grafo is None:
        _grafo = GrafoRutas(cargar_grafo())
    return _grafo


# ---------------------------------------------------------------------------
#   2. Heurística: distancia en línea recta (gran círculo / haversine)
# ---------------------------------------------------------------------------
def distancia_linea_recta(grafo, a, b):
    """
    Metros en línea recta entre las esquinas a y b sobre la superficie de la Tierra.

    Es ADMISIBLE: ninguna calle puede ser más corta que la línea recta,
    así que nunca sobreestima lo que falta (requisito para que A* sea óptimo).
    """
    lat1, lon1 = map(math.radians, grafo.coords[a])
    lat2, lon2 = map(math.radians, grafo.coords[b])
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * RADIO_TIERRA * math.asin(min(1.0, math.sqrt(h)))


# ---------------------------------------------------------------------------
#   3. Reconstrucción del camino
# ---------------------------------------------------------------------------
def reconstruir_camino(parents, destino):
    """
    parents[v] es el padre de v en el árbol de búsqueda (el origen tiene padre None).
    Se va del destino hacia el origen (padre, abuelo, bisabuelo...) y se invierte.
    """
    camino = []
    v = destino
    while v is not None:
        camino.append(v)
        v = parents[v]
    camino.reverse()
    return camino


# ---------------------------------------------------------------------------
#   4. Resultado, conteo de nodos y tiempo límite
# ---------------------------------------------------------------------------
class TiempoAgotado(Exception):
    """Se lanza cuando una búsqueda rebasa su tiempo límite."""


class Contador:
    """
    Lo recibe cada algoritmo. Llama a `expandir()` cada vez que saca un nodo de la
    frontera para generar sus sucesores; así se cuentan los nodos expandidos y se
    revisa el tiempo límite con la misma regla para todos los algoritmos.
    """

    def __init__(self, limite_s):
        self.expandidos = 0
        self._fin = time.perf_counter() + limite_s

    def expandir(self):
        self.expandidos += 1
        if time.perf_counter() > self._fin:
            raise TiempoAgotado()


@dataclass
class Resultado:
    algoritmo: str
    origen: int
    destino: int
    estado: str                      # "ok", "sin_ruta" o "tiempo_agotado"
    camino: list = field(default_factory=list)
    distancia_m: float = float("nan")
    nodos_expandidos: int = 0
    tiempo_s: float = 0.0

    @property
    def encontrado(self):
        return self.estado == "ok"


def algoritmo_de_busqueda(nombre):
    """
    Decorador que envuelve cada algoritmo.

    El algoritmo solo se preocupa por buscar: recibe (grafo, origen, destino, contador)
    y regresa la lista de vértices del camino, o None si no hay camino.
    El decorador se encarga de medir el tiempo con perf_counter, aplicar el límite
    y empaquetar todo en un Resultado.

    Uso:  resultado = bfs(grafo, origen, destino, limite_s=30)
    """

    def envolver(funcion):
        def ejecutar(grafo, origen, destino, limite_s=LIMITE_POR_DEFECTO):
            if origen not in grafo or destino not in grafo:
                raise ValueError(f"El vértice {origen if origen not in grafo else destino} no está en el grafo")

            contador = Contador(limite_s)
            inicio = time.perf_counter()
            try:
                camino = funcion(grafo, origen, destino, contador)
                estado = "ok" if camino else "sin_ruta"
            except TiempoAgotado:
                camino, estado = None, "tiempo_agotado"
            tiempo = time.perf_counter() - inicio

            return Resultado(
                algoritmo=nombre,
                origen=origen,
                destino=destino,
                estado=estado,
                camino=camino or [],
                distancia_m=grafo.longitud_camino(camino) if camino else float("nan"),
                nodos_expandidos=contador.expandidos,
                tiempo_s=tiempo,
            )

        ejecutar.__name__ = funcion.__name__
        ejecutar.__doc__ = funcion.__doc__
        ejecutar.nombre = nombre
        return ejecutar

    return envolver
