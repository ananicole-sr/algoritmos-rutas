"""
Buscador del vértice del grafo más cercano a una ubicación GPS (latitud, longitud).

Pasos:
  1. Se carga el grafo PROYECTADO (coordenadas en metros, UTM zona 14N para Monterrey).
  2. Se construye el árbol KD con las coordenadas (x, y) de todos los vértices.
  3. Para buscar, la ubicación GPS se transforma de latitud/longitud (EPSG:4326)
     al mismo sistema plano del grafo con pyproj, y se busca en el árbol.

Uso desde cualquier componente (correr desde la raíz del repo):

    from componente1_kdtree.buscador import vertice_mas_cercano
    nodo = vertice_mas_cercano(25.6514, -100.2895)   # -> ID del vértice (int)
"""

import time

from pyproj import Transformer

from comun.grafo import cargar_grafo
from componente1_kdtree import kdtree


class BuscadorVertices:
    def __init__(self, grafo_proyectado=None):
        if grafo_proyectado is None:
            grafo_proyectado = cargar_grafo(proyectado=True)
        self.grafo = grafo_proyectado

        # Transformación latitud/longitud -> coordenadas planas del grafo (metros).
        # always_xy=True: el orden es (longitud, latitud) -> (x, y).
        self._a_metros = Transformer.from_crs("EPSG:4326", grafo_proyectado.graph["crs"], always_xy=True)

        self.puntos = [(datos["x"], datos["y"], nodo) for nodo, datos in grafo_proyectado.nodes(data=True)]

        inicio = time.perf_counter()
        self.raiz = kdtree.construir_arbol(self.puntos)
        self.tiempo_construccion = time.perf_counter() - inicio

    def a_metros(self, lat, lon):
        """Convierte (lat, lon) a (x, y) en metros en el sistema del grafo."""
        return self._a_metros.transform(lon, lat)

    def vertice_mas_cercano(self, lat, lon):
        """ID del vértice más cercano usando el árbol KD."""
        x, y = self.a_metros(lat, lon)
        punto, _ = kdtree.vecino_mas_cercano(self.raiz, x, y)
        return punto[2]

    def vertice_mas_cercano_exhaustivo(self, lat, lon):
        """ID del vértice más cercano revisando todos los vértices (para comparar)."""
        x, y = self.a_metros(lat, lon)
        punto, _ = kdtree.busqueda_exhaustiva(self.puntos, x, y)
        return punto[2]


_buscador = None


def obtener_buscador():
    """Crea el buscador una sola vez y lo reutiliza (no reconstruye el árbol cada llamada)."""
    global _buscador
    if _buscador is None:
        _buscador = BuscadorVertices()
    return _buscador


def vertice_mas_cercano(lat, lon):
    """Función que usan los demás componentes: (lat, lon) -> ID del vértice más cercano."""
    return obtener_buscador().vertice_mas_cercano(lat, lon)
