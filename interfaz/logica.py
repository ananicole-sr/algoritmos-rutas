"""
Lógica de la aplicación, sin nada de interfaz.

Junta los tres componentes:
  - C1: vertice_mas_cercano  -> convierte un clic (lat, lon) en una esquina del grafo
  - C2: los 7 algoritmos     -> ruta entre origen y destino (A* por defecto)
  - C3: ServicioEmergencias  -> zona de Voronoi y hospital más cercano
"""

import csv
from pathlib import Path

from comun.grafo import cargar_grafo
from componente1_kdtree.buscador import vertice_mas_cercano
from componente2_rutas.base import obtener_grafo
from componente2_rutas.informados import a_estrella, primero_el_mejor
from componente2_rutas.no_informados import bfs, bidireccional, dfs, iddfs, ucs
from componente2_rutas.planeador import planear_ruta
from componente3_emergencias.emergencias import CentroSalud, ServicioEmergencias

# Tiempo máximo de espera en la app (DFS e IDDFS pueden tardar mucho en rutas largas).
LIMITE_S = 10

ARCHIVO_CENTROS = Path(__file__).resolve().parent.parent / "data" / "hospitales.csv"

# En el orden en que aparecen en el menú. A* va primero porque es el de por defecto.
ALGORITMOS = {
    "A*": a_estrella,
    "UCS": ucs,
    "BFS": bfs,
    "DFS": dfs,
    "IDDFS": iddfs,
    "Bidireccional": bidireccional,
    "Primero el mejor": primero_el_mejor,
}


class Planeador:
    def __init__(self):
        self.G = cargar_grafo()
        self.grafo = obtener_grafo()

        with open(ARCHIVO_CENTROS, newline="", encoding="utf-8") as archivo:
            centros = [CentroSalud(f["nombre"], float(f["lat"]), float(f["lon"]), f["tipo"])
                       for f in csv.DictReader(archivo)]
        self.emergencias = ServicioEmergencias(self.G, vertice_mas_cercano, planear_ruta, centros=centros)

        # Segundos para recorrer cada calle (la más rápida si hay varias entre dos esquinas).
        self.segundos = {}
        for u, v, datos in self.G.edges(data=True):
            t = float(datos.get("travel_time", 0))
            if (u, v) not in self.segundos or t < self.segundos[(u, v)]:
                self.segundos[(u, v)] = t

    def coords(self, vertice):
        return self.G.nodes[vertice]["y"], self.G.nodes[vertice]["x"]

    def calle(self, vertice):
        """Nombre de alguna calle que sale de esa esquina (para mostrar 'cerca de ...')."""
        for _, _, datos in self.G.out_edges(vertice, data=True):
            nombre = datos.get("name")
            if isinstance(nombre, list):
                nombre = nombre[0]
            if isinstance(nombre, str) and nombre.strip():
                return nombre
        return ""

    def punto(self, lat, lon):
        """Ubica un clic en su esquina más cercana. ValueError si está fuera del mapa."""
        oeste, sur, este, norte = self.limites()
        if not (sur <= lat <= norte and oeste <= lon <= este):
            raise ValueError("Ese punto está fuera del mapa. Elige un lugar dentro de la zona marcada.")
        vertice = vertice_mas_cercano(lat, lon)
        return {"lat": lat, "lon": lon, "vertice": vertice, "calle": self.calle(vertice)}

    def limites(self):
        xs = [d["x"] for _, d in self.G.nodes(data=True)]
        ys = [d["y"] for _, d in self.G.nodes(data=True)]
        return min(xs), min(ys), max(xs), max(ys)

    def _empaquetar(self, resultado):
        ruta = resultado.camino
        return {
            "ruta": [self.coords(v) for v in ruta],
            "metros": resultado.distancia_m,
            "minutos": sum(self.segundos.get((u, v), 0) for u, v in zip(ruta, ruta[1:])) / 60,
            "algoritmo": resultado.algoritmo,
            "nodos": resultado.nodos_expandidos,
            "ms": resultado.tiempo_s * 1000,
        }

    def ruta(self, origen, destino, nombre_algoritmo="A*"):
        """Ruta entre dos puntos (los que regresa `punto`) con el algoritmo elegido."""
        if origen["vertice"] == destino["vertice"]:
            raise ValueError("El origen y el destino caen en la misma esquina.")
        resultado = ALGORITMOS[nombre_algoritmo](self.grafo, origen["vertice"], destino["vertice"],
                                                limite_s=LIMITE_S)
        if resultado.estado == "tiempo_agotado":
            raise ValueError(f"{nombre_algoritmo} tardó demasiado y se detuvo. Prueba con otro algoritmo.")
        if not resultado.encontrado:
            raise ValueError("No hay forma de llegar en coche entre esos dos puntos.")
        return self._empaquetar(resultado)

    def hospital_mas_cercano(self, origen):
        """Ruta (con A*) al hospital de la zona de Voronoi donde está el origen."""
        region = self.emergencias.region_de(origen["lat"], origen["lon"])
        resultado = a_estrella(self.grafo, origen["vertice"], region.vertice)
        if not resultado.encontrado:
            raise ValueError("No hay forma de llegar en coche al hospital de esta zona.")
        datos = self._empaquetar(resultado)

        # ¿Otro centro queda más cerca manejando?
        alterno = None
        for otra in self.emergencias.regiones:
            if otra.vertice == region.vertice:
                continue
            r = a_estrella(self.grafo, origen["vertice"], otra.vertice)
            if r.encontrado and r.distancia_m < datos["metros"] and (alterno is None or r.distancia_m < alterno[1]):
                alterno = (otra.centro.nombre, r.distancia_m)

        datos.update({
            "hospital": region.centro.nombre,
            "tipo": region.centro.tipo,
            "hospital_lat": region.centro.lat,
            "hospital_lon": region.centro.lon,
            "vertice_hospital": region.vertice,
            "alterno": alterno,
        })
        return datos
