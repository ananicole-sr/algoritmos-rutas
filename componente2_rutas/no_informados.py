from collections import deque

from simpleai.search import breadth_first, depth_first, limited_depth_first, uniform_cost

from componente2_rutas.base import ProblemaRuta, algoritmo_de_busqueda, camino_de, reconstruir_camino


@algoritmo_de_busqueda("BFS")
def bfs(grafo, origen, destino, contador):
    problema = ProblemaRuta(grafo, origen, destino, contador)
    return camino_de(breadth_first(problema, graph_search=True))


@algoritmo_de_busqueda("DFS")
def dfs(grafo, origen, destino, contador):
    problema = ProblemaRuta(grafo, origen, destino, contador)
    return camino_de(depth_first(problema, graph_search=True))


@algoritmo_de_busqueda("UCS")
def ucs(grafo, origen, destino, contador):
    problema = ProblemaRuta(grafo, origen, destino, contador)
    return camino_de(uniform_cost(problema, graph_search=True))


@algoritmo_de_busqueda("IDDFS")
def iddfs(grafo, origen, destino, contador):
    # Igual que iterative_limited_depth_first de SimpleAI, pero se detiene cuando ningún nodo
    # quedó cortado por el límite: ya se recorrió todo lo alcanzable y no hay ruta
    # (SimpleAI solo llama actions() en los nodos que están por debajo del límite).
    problema = ProblemaRuta(grafo, origen, destino, contador)
    limite = 0
    while True:
        sacados_antes = contador.expandidos
        expandidos_antes = problema.con_sucesores
        nodo = limited_depth_first(problema, depth_limit=limite, graph_search=True)
        if nodo:
            return camino_de(nodo)
        sacados = contador.expandidos - sacados_antes
        if problema.con_sucesores - expandidos_antes == sacados:
            return None
        limite += 1


# SimpleAI no incluye búsqueda bidireccional, así que esta es implementación propia.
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
