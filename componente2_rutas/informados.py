from simpleai.search import astar, greedy

from componente2_rutas.base import ProblemaRuta, algoritmo_de_busqueda, camino_de


@algoritmo_de_busqueda("Primero el mejor")
def primero_el_mejor(grafo, origen, destino, contador):
    problema = ProblemaRuta(grafo, origen, destino, contador)
    return camino_de(greedy(problema, graph_search=True))


@algoritmo_de_busqueda("A*")
def a_estrella(grafo, origen, destino, contador):
    problema = ProblemaRuta(grafo, origen, destino, contador)
    return camino_de(astar(problema, graph_search=True))
