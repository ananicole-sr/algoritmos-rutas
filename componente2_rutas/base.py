import math
import time
from dataclasses import dataclass, field

from simpleai.search import SearchProblem

from comun.grafo import cargar_grafo

LIMITE_POR_DEFECTO = 30.0

RADIO_TIERRA = 6_371_009


class GrafoRutas:

    def __init__(self, G):
        self.coords = {v: (datos["y"], datos["x"]) for v, datos in G.nodes(data=True)}

        pesos = {}
        for u, v, datos in G.edges(data=True):
            if u == v:
                continue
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
        return self._pesos[(u, v)]

    def longitud_camino(self, camino):
        return sum(self.peso(camino[i], camino[i + 1]) for i in range(len(camino) - 1))


_grafo = None


def obtener_grafo():
    global _grafo
    if _grafo is None:
        _grafo = GrafoRutas(cargar_grafo())
    return _grafo


def distancia_linea_recta(grafo, a, b):
    lat1, lon1 = map(math.radians, grafo.coords[a])
    lat2, lon2 = map(math.radians, grafo.coords[b])
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * RADIO_TIERRA * math.asin(min(1.0, math.sqrt(h)))


def reconstruir_camino(parents, destino):
    camino = []
    v = destino
    while v is not None:
        camino.append(v)
        v = parents[v]
    camino.reverse()
    return camino


class ProblemaRuta(SearchProblem):
    # Estado = una esquina (ID del vértice). Acción = la esquina vecina a la que se va.

    def __init__(self, grafo, origen, destino, contador):
        super().__init__(initial_state=origen)
        self.grafo = grafo
        self.destino = destino
        self.contador = contador
        self.con_sucesores = 0

    def actions(self, state):
        self.con_sucesores += 1
        return [v for v, _ in self.grafo.sucesores[state]]

    def result(self, state, action):
        return action

    def is_goal(self, state):
        # SimpleAI llama is_goal cada vez que saca un nodo de la frontera: ahí se cuenta como expandido.
        self.contador.expandir()
        return state == self.destino

    def cost(self, state, action, state2):
        return self.grafo.peso(state, state2)

    def heuristic(self, state):
        return distancia_linea_recta(self.grafo, state, self.destino)


def camino_de(nodo):
    if nodo is None:
        return None
    return [estado for _, estado in nodo.path()]


class TiempoAgotado(Exception):
    pass


class Contador:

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
    estado: str
    camino: list = field(default_factory=list)
    distancia_m: float = float("nan")
    nodos_expandidos: int = 0
    tiempo_s: float = 0.0

    @property
    def encontrado(self):
        return self.estado == "ok"


def algoritmo_de_busqueda(nombre):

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
