from componente2_rutas.base import obtener_grafo
from componente2_rutas.informados import a_estrella

ALGORITMO_POR_DEFECTO = a_estrella


def planear_ruta_detallada(origen, destino, algoritmo=None):
    algoritmo = algoritmo or ALGORITMO_POR_DEFECTO
    return algoritmo(obtener_grafo(), origen, destino)


def planear_ruta(origen, destino):
    resultado = planear_ruta_detallada(origen, destino)
    return resultado.camino if resultado.encontrado else None


if __name__ == "__main__":
    from componente1_kdtree.buscador import vertice_mas_cercano

    o = vertice_mas_cercano(25.6514, -100.2895)
    d = vertice_mas_cercano(25.6696, -100.3097)
    r = planear_ruta_detallada(o, d)
    print(f"{r.algoritmo}: {o} -> {d}  {r.estado}  {r.distancia_m:.0f} m, "
          f"{len(r.camino)} vértices, {r.nodos_expandidos} expandidos, {r.tiempo_s * 1000:.2f} ms")
