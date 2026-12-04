import heapq
from collections import deque
from itertools import count

from componente2_rutas.base import algoritmo_de_busqueda, reconstruir_camino


@algoritmo_de_busqueda("BFS")
def bfs(grafo, origen, destino, contador):
    frontier = deque([origen])
    explored_set = {origen}
    parents = {origen: None}

    while frontier:
        v_current = frontier.popleft()
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino)

        for v, _ in grafo.sucesores[v_current]:
            if v not in explored_set:
                frontier.append(v)
                explored_set.add(v)
                parents[v] = v_current

    return None


@algoritmo_de_busqueda("DFS")
def dfs(grafo, origen, destino, contador):
    frontier = [origen]
    explored_set = {origen}
    parents = {origen: None}

    while frontier:
        v_current = frontier.pop()
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino)

        for v, _ in grafo.sucesores[v_current]:
            if v not in explored_set:
                frontier.append(v)
                explored_set.add(v)
                parents[v] = v_current

    return None


@algoritmo_de_busqueda("UCS")
def ucs(grafo, origen, destino, contador):
    desempate = count()
    frontier = [(0.0, next(desempate), origen)]
    explored_set = set()
    parents = {origen: None}
    costos = {origen: 0.0}

    while frontier:
        c_current, _, v_current = heapq.heappop(frontier)

        if v_current in explored_set:
            continue
        explored_set.add(v_current)
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino)

        for v, metros in grafo.sucesores[v_current]:
            c_new = c_current + metros
            if v not in costos or c_new < costos[v]:
                costos[v] = c_new
                parents[v] = v_current
                heapq.heappush(frontier, (c_new, next(desempate), v))

    return None


def _dfs_limitada(grafo, origen, destino, limite, contador):
    frontier = [(origen, 0)]
    profundidad = {origen: 0}
    parents = {origen: None}

    while frontier:
        v_current, d = frontier.pop()
        if d > profundidad[v_current]:
            continue
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino), len(profundidad)

        if d == limite:
            continue

        for v, _ in grafo.sucesores[v_current]:
            if v not in profundidad or d + 1 < profundidad[v]:
                profundidad[v] = d + 1
                parents[v] = v_current
                frontier.append((v, d + 1))

    return None, len(profundidad)


@algoritmo_de_busqueda("IDDFS")
def iddfs(grafo, origen, destino, contador):
    limite = 0
    alcanzados_antes = 0
    while True:
        camino, alcanzados = _dfs_limitada(grafo, origen, destino, limite, contador)
        if camino:
            return camino
        if alcanzados == alcanzados_antes:
            return None
        alcanzados_antes = alcanzados
        limite += 1


@algoritmo_de_busqueda("Bidireccional")
def bidireccional(grafo, origen, destino, contador):
    if origen == destino:
        contador.expandir()
        return [origen]

    frontier_adelante = deque([origen])
    frontier_atras = deque([destino])
    parents_adelante = {origen: None}
    parents_atras = {destino: None}

    while frontier_adelante and frontier_atras:
        if len(frontier_adelante) <= len(frontier_atras):
            frontier, vecinos = frontier_adelante, grafo.sucesores
            parents, parents_otro = parents_adelante, parents_atras
        else:
            frontier, vecinos = frontier_atras, grafo.predecesores
            parents, parents_otro = parents_atras, parents_adelante

        for _ in range(len(frontier)):
            v_current = frontier.popleft()
            contador.expandir()
            for v, _ in vecinos[v_current]:
                if v not in parents:
                    parents[v] = v_current
                    if v in parents_otro:
                        return _unir(parents_adelante, parents_atras, v)
                    frontier.append(v)

    return None


def _unir(parents_adelante, parents_atras, encuentro):
    camino = reconstruir_camino(parents_adelante, encuentro)
    v = parents_atras[encuentro]
    while v is not None:
        camino.append(v)
        v = parents_atras[v]
    return camino
