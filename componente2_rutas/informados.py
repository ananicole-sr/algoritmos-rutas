import heapq
from itertools import count

from componente2_rutas.base import algoritmo_de_busqueda, distancia_linea_recta, reconstruir_camino


@algoritmo_de_busqueda("Primero el mejor")
def primero_el_mejor(grafo, origen, destino, contador):
    desempate = count()
    frontier = [(distancia_linea_recta(grafo, origen, destino), next(desempate), origen)]
    explored_set = set()
    parents = {origen: None}

    while frontier:
        _, _, v_current = heapq.heappop(frontier)

        if v_current in explored_set:
            continue
        explored_set.add(v_current)
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino)

        for v, _ in grafo.sucesores[v_current]:
            if v not in parents:
                parents[v] = v_current
                h = distancia_linea_recta(grafo, v, destino)
                heapq.heappush(frontier, (h, next(desempate), v))

    return None


@algoritmo_de_busqueda("A*")
def a_estrella(grafo, origen, destino, contador):
    desempate = count()
    h0 = distancia_linea_recta(grafo, origen, destino)
    frontier = [(h0, next(desempate), 0.0, origen)]
    explored_set = set()
    parents = {origen: None}
    costos = {origen: 0.0}

    while frontier:
        _, _, g_current, v_current = heapq.heappop(frontier)

        if v_current in explored_set:
            continue
        explored_set.add(v_current)
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino)

        for v, metros in grafo.sucesores[v_current]:
            g_new = g_current + metros
            if v not in costos or g_new < costos[v]:
                costos[v] = g_new
                parents[v] = v_current
                f = g_new + distancia_linea_recta(grafo, v, destino)
                heapq.heappush(frontier, (f, next(desempate), g_new, v))

    return None
