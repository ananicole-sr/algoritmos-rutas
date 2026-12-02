"""
Planeador de rutas: la función que usan los demás componentes.

    from componente2_rutas.planeador import planear_ruta
    camino = planear_ruta(origen, destino)   # [origen, ..., destino]  o  None

Algoritmo por defecto: A*  (heurística = distancia en línea recta)

Por qué A* (ver resultados/c2_resumen.csv y las gráficas c2_*.png):
  - Fue de los únicos dos algoritmos que dieron la ruta MÁS CORTA en las 15 parejas
    (el otro es UCS). BFS, IDDFS, Bidireccional y Primero el mejor dan rutas entre
    2 % y 31 % más largas en promedio, y DFS entre 15 y 84 veces más largas.
  - Entre los dos óptimos, A* expande de 3.5 a 4.6 veces menos nodos que UCS y es
    de 1.7 a 2.9 veces más rápido, porque la heurística lo dirige hacia el destino.
  - Nunca se acercó al tiempo límite (máximo ~15 ms en las parejas de más de 5 km).

Para cambiar de algoritmo basta con cambiar ALGORITMO_POR_DEFECTO.
"""

from componente2_rutas.base import obtener_grafo
from componente2_rutas.informados import a_estrella

ALGORITMO_POR_DEFECTO = a_estrella


def planear_ruta_detallada(origen, destino, algoritmo=None):
    """
    Igual que planear_ruta pero regresa el Resultado completo
    (camino, distancia_m, nodos_expandidos, tiempo_s, estado). Útil para la interfaz
    si se quiere mostrar la distancia o comparar algoritmos.
    """
    algoritmo = algoritmo or ALGORITMO_POR_DEFECTO
    return algoritmo(obtener_grafo(), origen, destino)


def planear_ruta(origen, destino):
    """
    Camino más corto (en metros) de `origen` a `destino`, respetando el sentido de las calles.

    origen, destino: IDs de vértices del grafo (los que regresa vertice_mas_cercano).
    Regresa: lista de IDs [origen, ..., destino], o None si no hay ruta.
    """
    resultado = planear_ruta_detallada(origen, destino)
    return resultado.camino if resultado.encontrado else None


if __name__ == "__main__":
    # Prueba rápida conectando con el Componente 1: del Tec a la Macroplaza.
    from componente1_kdtree.buscador import vertice_mas_cercano

    o = vertice_mas_cercano(25.6514, -100.2895)
    d = vertice_mas_cercano(25.6696, -100.3097)
    r = planear_ruta_detallada(o, d)
    print(f"{r.algoritmo}: {o} -> {d}  {r.estado}  {r.distancia_m:.0f} m, "
          f"{len(r.camino)} vértices, {r.nodos_expandidos} expandidos, {r.tiempo_s * 1000:.2f} ms")
