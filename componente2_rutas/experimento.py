"""
Experimento del Componente 2: comparación de los 7 algoritmos de búsqueda.

Lo que pide el profesor:
  - 5 parejas de vértices a menos de 1000 m
  - 5 parejas entre 1000 y 5000 m
  - 5 parejas a más de 5000 m
  - correr los 7 algoritmos en cada pareja y reportar tiempos.

Cómo se hace:
  1. Se eligen las parejas al azar (semilla fija, así siempre salen las mismas).
     La distancia que define el rango es la distancia en LÍNEA RECTA entre los dos
     vértices. Solo se aceptan parejas con ruta posible (respetando los sentidos).
  2. Cada algoritmo se corre REPETICIONES veces por pareja y se promedia el tiempo
     (perf_counter). Si se pasa del tiempo límite, no se repite.
  3. Para cada corrida se guarda: tiempo, metros de la ruta, número de calles,
     nodos expandidos, y qué tanto más larga es la ruta que la óptima (la de UCS).

Salidas en resultados/:
  c2_parejas.csv            las 15 parejas
  c2_resultados.csv         una fila por (pareja, algoritmo)
  c2_resumen.csv            promedios por (rango, algoritmo)
  c2_tiempos.png            tiempo promedio
  c2_nodos_expandidos.png   nodos expandidos promedio
  c2_longitud_ruta.png      longitud de la ruta comparada con la óptima

Correr desde la raíz del repo:
    python -m componente2_rutas.experimento
"""

import csv
import random
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from componente2_rutas.base import LIMITE_POR_DEFECTO, distancia_linea_recta, obtener_grafo
from componente2_rutas.informados import a_estrella, primero_el_mejor
from componente2_rutas.no_informados import bfs, bidireccional, dfs, iddfs, ucs

SEMILLA = 2026
REPETICIONES = 5
PAREJAS_POR_RANGO = 5
LIMITE_S = LIMITE_POR_DEFECTO

RANGOS = [
    ("< 1000 m", 0, 1000),
    ("1000 a 5000 m", 1000, 5000),
    ("> 5000 m", 5000, float("inf")),
]

ALGORITMOS = [bfs, dfs, ucs, iddfs, bidireccional, primero_el_mejor, a_estrella]

CARPETA = Path(__file__).resolve().parent.parent / "resultados"


# ---------------------------------------------------------------------------
#   1. Selección de parejas
# ---------------------------------------------------------------------------
def elegir_parejas(grafo):
    """Toma parejas al azar y las acomoda en su rango hasta tener 5 en cada uno."""
    rng = random.Random(SEMILLA)
    vertices = sorted(grafo.coords)
    parejas = {nombre: [] for nombre, _, _ in RANGOS}

    while any(len(p) < PAREJAS_POR_RANGO for p in parejas.values()):
        origen, destino = rng.sample(vertices, 2)
        d = distancia_linea_recta(grafo, origen, destino)
        nombre = next(n for n, minimo, maximo in RANGOS if minimo <= d < maximo)
        if len(parejas[nombre]) >= PAREJAS_POR_RANGO:
            continue
        # Debe existir ruta (algunas esquinas solo tienen calles de entrada o de salida).
        if not a_estrella(grafo, origen, destino).encontrado:
            continue
        parejas[nombre].append((origen, destino, d))

    return parejas


# ---------------------------------------------------------------------------
#   2. Corridas
# ---------------------------------------------------------------------------
def correr(grafo, algoritmo, origen, destino):
    """Corre el algoritmo REPETICIONES veces y regresa el último Resultado con el tiempo promedio."""
    tiempos = []
    for _ in range(REPETICIONES):
        r = algoritmo(grafo, origen, destino, limite_s=LIMITE_S)
        tiempos.append(r.tiempo_s)
        if not r.encontrado:
            break  # si se agotó el tiempo no tiene caso repetir
    r.tiempo_s = statistics.mean(tiempos)
    return r


def correr_experimento(grafo, parejas):
    filas = []
    for rango, lista in parejas.items():
        for i, (origen, destino, d_recta) in enumerate(lista, start=1):
            print(f"\n[{rango}] pareja {i}: {origen} -> {destino}  ({d_recta:.0f} m en línea recta)")
            resultados = [correr(grafo, a, origen, destino) for a in ALGORITMOS]
            optima = next(r.distancia_m for r in resultados if r.algoritmo == "UCS")

            for r in resultados:
                fila = {
                    "rango": rango,
                    "pareja": i,
                    "origen": origen,
                    "destino": destino,
                    "distancia_linea_recta_m": round(d_recta, 1),
                    "algoritmo": r.algoritmo,
                    "estado": r.estado,
                    "tiempo_ms": round(r.tiempo_s * 1000, 3),
                    "nodos_expandidos": r.nodos_expandidos,
                    "calles_en_ruta": len(r.camino) - 1 if r.encontrado else "",
                    "distancia_ruta_m": round(r.distancia_m, 1) if r.encontrado else "",
                    "distancia_optima_m": round(optima, 1),
                    "veces_la_optima": round(r.distancia_m / optima, 3) if r.encontrado else "",
                }
                filas.append(fila)
                print(f"  {r.algoritmo:17} {r.estado:15} {fila['tiempo_ms']:>10} ms  "
                      f"exp={r.nodos_expandidos:>8}  ruta={fila['distancia_ruta_m']:>9} m")
    return filas


# ---------------------------------------------------------------------------
#   3. Resumen por rango
# ---------------------------------------------------------------------------
def resumir(filas):
    resumen = []
    for rango, _, _ in RANGOS:
        for a in ALGORITMOS:
            grupo = [f for f in filas if f["rango"] == rango and f["algoritmo"] == a.nombre]
            ok = [f for f in grupo if f["estado"] == "ok"]
            resumen.append({
                "rango": rango,
                "algoritmo": a.nombre,
                "rutas_encontradas": f"{len(ok)}/{len(grupo)}",
                "tiempo_promedio_ms": round(statistics.mean(f["tiempo_ms"] for f in grupo), 3),
                "nodos_expandidos_promedio": round(statistics.mean(f["nodos_expandidos"] for f in grupo)),
                "distancia_ruta_promedio_m": round(statistics.mean(f["distancia_ruta_m"] for f in ok)) if ok else "",
                "veces_la_optima_promedio": round(statistics.mean(f["veces_la_optima"] for f in ok), 3) if ok else "",
                "rutas_optimas": f"{sum(1 for f in ok if f['veces_la_optima'] <= 1.0005)}/{len(grupo)}",
            })
    return resumen


def guardar_csv(ruta, filas):
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


# ---------------------------------------------------------------------------
#   4. Gráficas
# ---------------------------------------------------------------------------
AZUL = "#257de0"
TEXTO = "#1f1f1f"
TEXTO_2 = "#6b6b6b"
REJILLA = "#e6e6e6"


def grafica(resumen, campo, titulo, etiqueta_x, archivo, formato, base=None):
    """
    Una gráfica con 3 paneles (uno por rango). Barras horizontales, un solo color:
    el nombre del algoritmo está en el eje, así que el color no tiene que identificarlo.
    Escala logarítmica porque entre algoritmos hay diferencias de cientos de veces.
    """
    nombres = [a.nombre for a in ALGORITMOS]
    fig, ejes = plt.subplots(1, len(RANGOS), figsize=(13, 4.2), sharex=True, sharey=True)

    for eje, (rango, _, _) in zip(ejes, RANGOS):
        valores = []
        for n in nombres:
            fila = next(f for f in resumen if f["rango"] == rango and f["algoritmo"] == n)
            valores.append(fila[campo] if fila[campo] != "" else float("nan"))

        y = range(len(nombres))
        izquierda = base if base is not None else 0
        eje.barh(y, [v - izquierda for v in valores], left=izquierda, height=0.55, color=AZUL)
        for yi, v in zip(y, valores):
            if v == v:  # no es NaN
                eje.text(v * 1.12, yi, formato(v), va="center", ha="left", fontsize=8.5, color=TEXTO)

        eje.set_xscale("log")
        eje.set_title(rango, fontsize=11, color=TEXTO, loc="left")
        eje.set_yticks(list(y), nombres)
        eje.invert_yaxis()
        eje.grid(axis="x", color=REJILLA, linewidth=0.8)
        eje.set_axisbelow(True)
        for lado in ("top", "right", "left"):
            eje.spines[lado].set_visible(False)
        eje.spines["bottom"].set_color(REJILLA)
        eje.tick_params(colors=TEXTO_2, length=0, labelsize=9)
        eje.set_xlabel(etiqueta_x, color=TEXTO_2, fontsize=9)

    # Margen a la derecha para que quepan las etiquetas.
    x0, x1 = ejes[0].get_xlim()
    ejes[0].set_xlim(base if base is not None else x0, x1 * 6)

    fig.suptitle(titulo, x=0.01, ha="left", fontsize=13, color=TEXTO)
    fig.tight_layout()
    fig.savefig(CARPETA / archivo, dpi=160)
    plt.close(fig)


def graficar(resumen):
    def ms(v):
        return f"{v:,.2f} ms" if v < 100 else f"{v:,.0f} ms"

    grafica(resumen, "tiempo_promedio_ms",
            f"Tiempo promedio por búsqueda (promedio de {PAREJAS_POR_RANGO} parejas)",
            "milisegundos (escala logarítmica)", "c2_tiempos.png", ms)
    grafica(resumen, "nodos_expandidos_promedio",
            "Nodos expandidos promedio por búsqueda",
            "nodos expandidos (escala logarítmica)", "c2_nodos_expandidos.png", lambda v: f"{v:,.0f}")
    grafica(resumen, "veces_la_optima_promedio",
            "Longitud de la ruta comparada con la más corta posible (1 = óptima)",
            "veces la distancia óptima (escala logarítmica)", "c2_longitud_ruta.png",
            lambda v: "óptima" if v <= 1.0005 else f"{v:.2f}×", base=1)


# ---------------------------------------------------------------------------
def main():
    CARPETA.mkdir(exist_ok=True)
    grafo = obtener_grafo()
    print(f"Grafo: {len(grafo)} vértices. Repeticiones por corrida: {REPETICIONES}. "
          f"Tiempo límite: {LIMITE_S:.0f} s")

    parejas = elegir_parejas(grafo)
    guardar_csv(CARPETA / "c2_parejas.csv", [
        {"rango": rango, "pareja": i, "origen": o, "destino": d, "distancia_linea_recta_m": round(dr, 1)}
        for rango, lista in parejas.items() for i, (o, d, dr) in enumerate(lista, start=1)
    ])

    filas = correr_experimento(grafo, parejas)
    guardar_csv(CARPETA / "c2_resultados.csv", filas)

    resumen = resumir(filas)
    guardar_csv(CARPETA / "c2_resumen.csv", resumen)
    graficar(resumen)

    print("\nRESUMEN")
    print(f"{'Rango':15} {'Algoritmo':17} {'Encontró':>8} {'Óptimas':>8} {'Tiempo ms':>11} "
          f"{'Expandidos':>11} {'× óptima':>9}")
    for f in resumen:
        print(f"{f['rango']:15} {f['algoritmo']:17} {f['rutas_encontradas']:>8} {f['rutas_optimas']:>8} "
              f"{f['tiempo_promedio_ms']:>11} {f['nodos_expandidos_promedio']:>11} "
              f"{str(f['veces_la_optima_promedio']):>9}")
    print(f"\nArchivos guardados en {CARPETA}")


if __name__ == "__main__":
    main()
