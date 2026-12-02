"""
Algoritmos de búsqueda NO informados: solo conocen el grafo, no saben hacia
dónde queda el destino.

  - BFS            frontera FIFO          (pres. "Búsqueda de caminos en un grafo")
  - DFS            frontera LIFO          (pres. "Búsqueda de caminos en un grafo")
  - UCS            cola de prioridad por costo acumulado (pres. "El camino más corto en un grafo")
  - IDDFS          DFS con límite de profundidad creciente (pres. "Búsqueda no informada e informada")
  - Bidireccional  dos BFS, una desde cada extremo, hasta que se cruzan (misma presentación)

Todos reciben (grafo, origen, destino, contador) y regresan la lista de vértices
del camino o None. El decorador @algoritmo_de_busqueda (base.py) mide el tiempo y
arma el Resultado. Se llaman así:

    from componente2_rutas.base import obtener_grafo
    from componente2_rutas.no_informados import bfs
    resultado = bfs(obtener_grafo(), origen, destino)

Nota sobre las estructuras: en la clase se usó queue.Queue / LifoQueue / PriorityQueue.
Aquí se usan collections.deque (FIFO), una lista (LIFO) y heapq (prioridad), que son
las mismas estructuras pero sin el costo extra de sincronización entre hilos que
traen las clases de `queue`; así los tiempos medidos reflejan solo el algoritmo.
"""

import heapq
from collections import deque
from itertools import count

from componente2_rutas.base import algoritmo_de_busqueda, reconstruir_camino


# ---------------------------------------------------------------------------
#   BFS: búsqueda de primero en anchura
# ---------------------------------------------------------------------------
@algoritmo_de_busqueda("BFS")
def bfs(grafo, origen, destino, contador):
    """
    Explora por niveles: primero los vecinos del origen, luego los vecinos de
    esos vecinos, etc. Encuentra el camino con MENOS calles (aristas), que no
    necesariamente es el más corto en metros.
    """
    frontier = deque([origen])          # cola FIFO
    explored_set = {origen}             # se marca al ENTRAR a la frontera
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

    return None  # failure


# ---------------------------------------------------------------------------
#   DFS: búsqueda de primero en profundidad
# ---------------------------------------------------------------------------
@algoritmo_de_busqueda("DFS")
def dfs(grafo, origen, destino, contador):
    """
    Igual que BFS pero con una pila (LIFO): siempre sigue por el último vértice
    descubierto, así que se aleja mucho antes de regresar. Encuentra un camino,
    pero suele ser larguísimo y absurdo.
    """
    frontier = [origen]                 # pila LIFO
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


# ---------------------------------------------------------------------------
#   UCS: búsqueda de costo uniforme
# ---------------------------------------------------------------------------
@algoritmo_de_busqueda("UCS")
def ucs(grafo, origen, destino, contador):
    """
    Saca siempre de la frontera el vértice con MENOR distancia acumulada desde
    el origen. Es óptimo: encuentra el camino más corto en metros (como Dijkstra,
    pero se detiene al llegar al destino).

    Diferencias con BFS (según la presentación):
      - El vértice se marca como explorado al SALIR de la frontera, no al entrar.
      - En `parents` solo se guarda el MEJOR padre encontrado.
    """
    desempate = count()                 # evita comparar vértices cuando hay empate de costo
    frontier = [(0.0, next(desempate), origen)]
    explored_set = set()
    parents = {origen: None}
    costos = {origen: 0.0}              # mejor costo acumulado conocido para cada vértice

    while frontier:
        c_current, _, v_current = heapq.heappop(frontier)

        if v_current in explored_set:
            continue                    # ya salió antes con un costo menor
        explored_set.add(v_current)
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino)

        for v, metros in grafo.sucesores[v_current]:
            c_new = c_current + metros
            # Solo se agrega a la frontera si mejora lo que ya se conocía de v.
            # (La presentación agrega siempre y luego filtra; el resultado es el mismo,
            #  pero así la cola de prioridad crece menos.)
            if v not in costos or c_new < costos[v]:
                costos[v] = c_new
                parents[v] = v_current
                heapq.heappush(frontier, (c_new, next(desempate), v))

    return None


# ---------------------------------------------------------------------------
#   IDDFS: búsqueda en profundidad iterativa
# ---------------------------------------------------------------------------
def _dfs_limitada(grafo, origen, destino, limite, contador):
    """
    DFS con límite de profundidad (DLS). No baja más de `limite` calles desde el origen.

    Regresa (camino o None, alcanzados). `alcanzados` es cuántos vértices distintos
    se tocaron en esta iteración: si al subir el límite ese número ya no crece, no
    hay vértices nuevos que descubrir y el destino es inalcanzable.

    Para no repetir trabajo dentro de la misma iteración se guarda la menor
    profundidad con la que se llegó a cada vértice; un vértice solo se vuelve a
    meter a la pila si se llega a él por un camino MÁS CORTO (en número de calles).
    Sin esto, en un mapa con tantos ciclos el número de caminos crece exponencialmente.
    """
    frontier = [(origen, 0)]            # pila LIFO con (vértice, profundidad)
    profundidad = {origen: 0}
    parents = {origen: None}

    while frontier:
        v_current, d = frontier.pop()
        if d > profundidad[v_current]:
            continue                    # entrada vieja: ya se llegó a este vértice por un camino más corto
        contador.expandir()

        if v_current == destino:
            return reconstruir_camino(parents, destino), len(profundidad)

        if d == limite:
            continue                    # el límite no deja bajar más por esta rama

        for v, _ in grafo.sucesores[v_current]:
            if v not in profundidad or d + 1 < profundidad[v]:
                profundidad[v] = d + 1
                parents[v] = v_current
                frontier.append((v, d + 1))

    return None, len(profundidad)


@algoritmo_de_busqueda("IDDFS")
def iddfs(grafo, origen, destino, contador):
    """
    Repite la DFS limitada con límite 0, 1, 2, 3, ... hasta encontrar el destino.
    Como BFS, encuentra el camino con menos calles, pero usando la memoria de una DFS.
    Los nodos expandidos se suman en todas las iteraciones (por eso suele ser lento).
    """
    limite = 0
    alcanzados_antes = 0
    while True:
        camino, alcanzados = _dfs_limitada(grafo, origen, destino, limite, contador)
        if camino:
            return camino
        if alcanzados == alcanzados_antes:
            return None                 # ya no aparecen vértices nuevos: el destino es inalcanzable
        alcanzados_antes = alcanzados
        limite += 1


# ---------------------------------------------------------------------------
#   Búsqueda bidireccional
# ---------------------------------------------------------------------------
@algoritmo_de_busqueda("Bidireccional")
def bidireccional(grafo, origen, destino, contador):
    """
    Corre dos BFS al mismo tiempo:
      - hacia ADELANTE desde el origen (usando las calles que salen de cada vértice), y
      - hacia ATRÁS desde el destino (usando las calles que llegan a cada vértice,
        para respetar los sentidos de circulación).
    En cada turno se expande un nivel completo de la búsqueda con la frontera más
    pequeña. En cuanto una búsqueda descubre un vértice que la otra ya visitó, las
    fronteras se cruzaron y se unen los dos medios caminos.
    """
    if origen == destino:
        contador.expandir()
        return [origen]

    frontier_adelante = deque([origen])
    frontier_atras = deque([destino])
    parents_adelante = {origen: None}   # padre en el camino desde el origen
    parents_atras = {destino: None}     # "siguiente" en el camino hacia el destino

    while frontier_adelante and frontier_atras:
        # Se expande el lado con menos vértices pendientes.
        if len(frontier_adelante) <= len(frontier_atras):
            frontier, vecinos = frontier_adelante, grafo.sucesores
            parents, parents_otro = parents_adelante, parents_atras
        else:
            frontier, vecinos = frontier_atras, grafo.predecesores
            parents, parents_otro = parents_atras, parents_adelante

        for _ in range(len(frontier)):  # un nivel completo
            v_current = frontier.popleft()
            contador.expandir()
            for v, _ in vecinos[v_current]:
                if v not in parents:
                    parents[v] = v_current
                    if v in parents_otro:            # ¡se cruzaron!
                        return _unir(parents_adelante, parents_atras, v)
                    frontier.append(v)

    return None


def _unir(parents_adelante, parents_atras, encuentro):
    """origen ... encuentro (de la búsqueda hacia adelante) + ... destino (de la de atrás)."""
    camino = reconstruir_camino(parents_adelante, encuentro)
    v = parents_atras[encuentro]
    while v is not None:
        camino.append(v)
        v = parents_atras[v]
    return camino
