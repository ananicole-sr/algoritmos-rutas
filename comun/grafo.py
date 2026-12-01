import time
from pathlib import Path

import osmnx as ox

CENTRO = (25.6514, -100.2895) 
DIST = 4000
NETWORK_TYPE = "drive"

ARCHIVO = Path(__file__).resolve().parent.parent / "data" / "monterrey.graphml"


def descargar_grafo():
    inicio = time.perf_counter()
    G = ox.graph_from_point(CENTRO, dist=DIST, network_type=NETWORK_TYPE)
    G = ox.add_edge_speeds(G)        
    G = ox.add_edge_travel_times(G) 
    ox.save_graphml(G, ARCHIVO)
    tiempo = time.perf_counter() - inicio
    return G


def cargar_grafo(proyectado=False):
    if not ARCHIVO.exists():
        raise FileNotFoundError(
            f"No existe {ARCHIVO}. Haz git pull o corre: python comun/grafo.py"
        )
    G = ox.load_graphml(ARCHIVO)
    if proyectado:
        G = ox.project_graph(G)
    return G


if __name__ == "__main__":
    G = descargar_grafo()
    ox.plot_graph(G, node_size=2, edge_linewidth=0.5)
