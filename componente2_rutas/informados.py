"""
Algoritmos de búsqueda INFORMADOS (heurísticos): además del grafo usan una
estimación h(n) de cuánto falta para llegar al destino.
(Presentación "Búsqueda no informada e informada")

  h(n) = distancia en línea recta de n al destino (ver base.distancia_linea_recta)

  - Primero el mejor (greedy):  f(n) = h(n)          solo mira lo que falta
  - A*:                         f(n) = g(n) + h(n)   lo recorrido + lo que falta

donde g(n) = metros recorridos desde el origen hasta n.
"""

import heapq
from itertools import count

from componente2_rutas.base import algoritmo_de_busqueda, distancia_linea_recta, reconstruir_camino


# ---------------------------------------------------------------------------
#   Búsqueda codiciosa de primero el mejor (Greedy best-first search)
# ---------------------------------------------------------------------------
@algoritmo_de_busqueda("Primero el mejor")
def primero_el_mejor(grafo, origen, destino, contador):
    """
    Saca de la frontera el vértice que parece estar MÁS CERCA del destino en línea
    recta, sin importar cuánto se haya recorrido para llegar a él.
    Suele ser muy rápido, pero no es óptimo: se puede meter a calles que
    "apuntan" al destino y luego tener que rodear.
    """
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
            if v not in parents:        # primera vez que se descubre v
                parents[v] = v_current
                h = distancia_linea_recta(grafo, v, destino)
                heapq.heappush(frontier, (h, next(desempate), v))

    return None


# ---------------------------------------------------------------------------
#   A* (A estrella)
# ---------------------------------------------------------------------------
@algoritmo_de_busqueda("A*")
def a_estrella(grafo, origen, destino, contador):
    """
    Es UCS con una "brújula": ordena la frontera por f(n) = g(n) + h(n).
    Como h(n) (línea recta) nunca sobreestima la distancia real por calles
    (heurística admisible), A* encuentra el camino más corto en metros, igual
    que UCS, pero expande muchos menos vértices porque se dirige hacia el destino.
    """
    desempate = count()
    h0 = distancia_linea_recta(grafo, origen, destino)
    frontier = [(h0, next(desempate), 0.0, origen)]   # (f, desempate, g, vértice)
    explored_set = set()
    parents = {origen: None}
    costos = {origen: 0.0}              # mejor g(n) conocido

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
