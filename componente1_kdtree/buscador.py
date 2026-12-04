import time

from pyproj import Transformer

from comun.grafo import cargar_grafo
from componente1_kdtree import kdtree


class BuscadorVertices:
    def __init__(self, grafo_proyectado=None):
        if grafo_proyectado is None:
            grafo_proyectado = cargar_grafo(proyectado=True)
        self.grafo = grafo_proyectado

        self._a_metros = Transformer.from_crs("EPSG:4326", grafo_proyectado.graph["crs"], always_xy=True)

        self.puntos = [(datos["x"], datos["y"], nodo) for nodo, datos in grafo_proyectado.nodes(data=True)]

        inicio = time.perf_counter()
        self.raiz = kdtree.construir_arbol(self.puntos)
        self.tiempo_construccion = time.perf_counter() - inicio

    def a_metros(self, lat, lon):
        return self._a_metros.transform(lon, lat)

    def vertice_mas_cercano(self, lat, lon):
        x, y = self.a_metros(lat, lon)
        punto, _ = kdtree.vecino_mas_cercano(self.raiz, x, y)
        return punto[2]

    def vertice_mas_cercano_exhaustivo(self, lat, lon):
        x, y = self.a_metros(lat, lon)
        punto, _ = kdtree.busqueda_exhaustiva(self.puntos, x, y)
        return punto[2]


_buscador = None


def obtener_buscador():
    global _buscador
    if _buscador is None:
        _buscador = BuscadorVertices()
    return _buscador


def vertice_mas_cercano(lat, lon):
    return obtener_buscador().vertice_mas_cercano(lat, lon)
