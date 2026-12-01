"""
Experimento del Componente 1: árbol KD vs. búsqueda exhaustiva.

  1. Construye el árbol KD con los vértices del grafo y mide el tiempo.
  2. Busca el vértice más cercano a 20 coordenadas (lat, lon) con el árbol KD.
  3. Repite con búsqueda exhaustiva y compara tiempos.

Correr desde la raíz del repo:
    python -m componente1_kdtree.experimento

Resultados:
    resultados/c1_kdtree.csv
    resultados/c1_kdtree_tiempos.png
"""

import csv
import time
from pathlib import Path

import matplotlib.pyplot as plt

from componente1_kdtree import kdtree
from componente1_kdtree.buscador import BuscadorVertices

# 20 ubicaciones dentro del mapa (radio de 4 km alrededor del Tec campus Monterrey).
# Las primeras 6 son lugares conocidos (coordenadas aproximadas, se pueden afinar
# con Google Maps); el resto son puntos fijos repartidos en el área del mapa.
COORDENADAS = [
    ("Tec campus Monterrey", 25.6514, -100.2895),
    ("Parque Fundidora", 25.6785, -100.2840),
    ("Macroplaza", 25.6695, -100.3095),
    ("Barrio Antiguo", 25.6665, -100.3040),
    ("Paseo Santa Lucía", 25.6710, -100.2985),
    ("Arena Monterrey", 25.6805, -100.2875),
    ("Punto 7", 25.6275, -100.2893),
    ("Punto 8", 25.6522, -100.2639),
    ("Punto 9", 25.6265, -100.3091),
    ("Punto 10", 25.6579, -100.2855),
    ("Punto 11", 25.6694, -100.2861),
    ("Punto 12", 25.6660, -100.2705),
    ("Punto 13", 25.6673, -100.2834),
    ("Punto 14", 25.6351, -100.2814),
    ("Punto 15", 25.6270, -100.2670),
    ("Punto 16", 25.6483, -100.2672),
    ("Punto 17", 25.6632, -100.2768),
    ("Punto 18", 25.6332, -100.3071),
    ("Punto 19", 25.6817, -100.2590),
    ("Punto 20", 25.6707, -100.2540),
]

# Cada búsqueda se repite varias veces y se promedia, porque una sola búsqueda en
# el árbol tarda microsegundos y una sola medición sería muy ruidosa.
REPETICIONES = 100
REPETICIONES_CONSTRUCCION = 5

CARPETA_RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"


def medir(funcion, repeticiones):
    """Tiempo promedio (segundos) de llamar funcion() `repeticiones` veces."""
    inicio = time.perf_counter()
    for _ in range(repeticiones):
        resultado = funcion()
    return (time.perf_counter() - inicio) / repeticiones, resultado


def main():
    buscador = BuscadorVertices()
    puntos = buscador.puntos

    # 1. Tiempo de construcción (promedio de varias construcciones).
    t_construccion, _ = medir(lambda: kdtree.construir_arbol(puntos), REPETICIONES_CONSTRUCCION)
    print(f"Vértices en el grafo: {len(puntos)}")
    print(f"Altura del árbol KD: {kdtree.altura(buscador.raiz)}")
    print(f"Tiempo de construcción del árbol KD: {t_construccion * 1000:.2f} ms\n")

    # 2 y 3. Búsquedas con árbol KD y exhaustiva.
    filas = []
    for nombre, lat, lon in COORDENADAS:
        x, y = buscador.a_metros(lat, lon)
        t_kd, (p_kd, d_kd) = medir(lambda: kdtree.vecino_mas_cercano(buscador.raiz, x, y), REPETICIONES)
        t_ex, (p_ex, d_ex) = medir(lambda: kdtree.busqueda_exhaustiva(puntos, x, y), REPETICIONES)
        filas.append({
            "lugar": nombre,
            "lat": lat,
            "lon": lon,
            "vertice": p_kd[2],
            "distancia_m": round(d_kd, 2),
            "tiempo_kd_us": round(t_kd * 1e6, 2),
            "tiempo_exhaustiva_us": round(t_ex * 1e6, 2),
            "aceleracion": round(t_ex / t_kd, 1),
            "mismo_resultado": abs(d_kd - d_ex) < 1e-9,
        })

    print(f"{'Lugar':<22}{'Vértice':>13}{'Dist (m)':>10}{'KD (µs)':>10}{'Exh. (µs)':>12}{'Veces':>8}")
    print("-" * 75)
    for f in filas:
        print(f"{f['lugar']:<22}{f['vertice']:>13}{f['distancia_m']:>10}"
              f"{f['tiempo_kd_us']:>10}{f['tiempo_exhaustiva_us']:>12}{f['aceleracion']:>8}")

    prom_kd = sum(f["tiempo_kd_us"] for f in filas) / len(filas)
    prom_ex = sum(f["tiempo_exhaustiva_us"] for f in filas) / len(filas)
    print(f"\nPromedio KD: {prom_kd:.2f} µs | Promedio exhaustiva: {prom_ex:.2f} µs "
          f"| El árbol KD es {prom_ex / prom_kd:.0f} veces más rápido")
    print(f"Los dos métodos dieron el mismo vértice en todos los casos: "
          f"{all(f['mismo_resultado'] for f in filas)}")

    # Guardar resultados para el reporte.
    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    with open(CARPETA_RESULTADOS / "c1_kdtree.csv", "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)
        archivo.write(f"# construccion_ms,{t_construccion * 1000:.2f}\n")
        archivo.write(f"# vertices,{len(puntos)}\n")

    etiquetas = [f["lugar"] for f in filas]
    posiciones = range(len(filas))
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar([p - 0.2 for p in posiciones], [f["tiempo_kd_us"] for f in filas], width=0.4, label="Árbol KD")
    ax.bar([p + 0.2 for p in posiciones], [f["tiempo_exhaustiva_us"] for f in filas], width=0.4, label="Búsqueda exhaustiva")
    ax.set_yscale("log")
    ax.set_ylabel("Tiempo por búsqueda (µs, escala log)")
    ax.set_title(f"Búsqueda del vértice más cercano ({len(puntos)} vértices)")
    ax.set_xticks(list(posiciones))
    ax.set_xticklabels(etiquetas, rotation=60, ha="right")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CARPETA_RESULTADOS / "c1_kdtree_tiempos.png", dpi=150)
    print(f"\nResultados guardados en {CARPETA_RESULTADOS}")


if __name__ == "__main__":
    main()
