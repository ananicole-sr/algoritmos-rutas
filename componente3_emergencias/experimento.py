"""
Experimento del Componente 3: servicio de emergencias con el mapa real de Monterrey.

Conecta los tres componentes:
  - Componente 1: vertice_mas_cercano(lat, lon)  -> vértice de cada hospital y de cada ubicación
  - Componente 2: planear_ruta(origen, destino)  -> ruta con A* (algoritmo por defecto)
  - Componente 3: ServicioEmergencias            -> regiones de Voronoi y hospital de cada ubicación

Pasos:
  1. Obtiene los hospitales y clínicas de la zona (la primera vez los descarga de
     OpenStreetMap y los guarda en data/hospitales.csv; después los lee de ahí).
  2. Genera la partición de Voronoi (una región por hospital).
  3. Para 15 ubicaciones de prueba: identifica su región, traza la ruta al hospital
     de esa región y mide tiempos.
  4. Evaluación extra: calcula la ruta a TODOS los hospitales para ver si el hospital
     de la región de Voronoi (el más cercano en línea recta) también es el más
     cercano por calle.
  5. Guarda tabla y mapa en resultados/.

Correr desde la raíz del repo:
    python -m componente3_emergencias.experimento

Resultados:
    data/hospitales.csv
    resultados/c3_emergencias.csv
    resultados/c3_resumen.txt
    resultados/c3_voronoi_rutas.png
"""

import csv
import math
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # solo guarda la imagen, no abre ventana
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon as PoligonoMPL

from comun.grafo import cargar_grafo
from componente1_kdtree.buscador import obtener_buscador, vertice_mas_cercano
from componente2_rutas.base import obtener_grafo
from componente2_rutas.planeador import planear_ruta, planear_ruta_detallada
from componente3_emergencias.emergencias import CentroSalud, ServicioEmergencias

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_CENTROS = RAIZ / "data" / "hospitales.csv"
CARPETA_RESULTADOS = RAIZ / "resultados"

# Plan B acordado: si salen demasiados centros (más de ~20), usar solo hospitales.
SOLO_HOSPITALES = False

# Ubicaciones de prueba (mismas zonas que el Componente 1, coordenadas aproximadas).
UBICACIONES = [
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
    ("Punto 12", 25.6660, -100.2705),
    ("Punto 14", 25.6351, -100.2814),
    ("Punto 15", 25.6270, -100.2670),
    ("Punto 18", 25.6332, -100.3071),
    ("Punto 20", 25.6707, -100.2540),
]


# ---------------------------------------------------------------------------
#   1. Hospitales
# ---------------------------------------------------------------------------
def guardar_centros(centros):
    with open(ARCHIVO_CENTROS, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["nombre", "lat", "lon", "tipo"])
        for c in centros:
            escritor.writerow([c.nombre, c.lat, c.lon, c.tipo])


def leer_centros():
    with open(ARCHIVO_CENTROS, newline="", encoding="utf-8") as archivo:
        return [CentroSalud(f["nombre"], float(f["lat"]), float(f["lon"]), f["tipo"])
                for f in csv.DictReader(archivo)]


# Servidores de Overpass (la API de OpenStreetMap que usa OSMnx). Si el principal
# rechaza la conexión o está saturado, se intenta con los siguientes.
SERVIDORES_OVERPASS = [
    "https://overpass-api.de/api",
    "https://overpass.kumi.systems/api",
    "https://overpass.private.coffee/api",
    "https://maps.mail.ru/osm/tools/overpass/api",
]


def descargar_con_servidores_alternos(G):
    import osmnx as ox

    ultimo_error = None
    for servidor in SERVIDORES_OVERPASS:
        ox.settings.overpass_url = servidor
        # El límite de velocidad consulta /status, que no todos los servidores tienen.
        ox.settings.overpass_rate_limit = servidor == SERVIDORES_OVERPASS[0]
        try:
            print(f"  Probando {servidor} ...")
            return ServicioEmergencias(G, vertice_mas_cercano, planear_ruta)
        except Exception as error:  # conexión rechazada, servidor saturado, etc.
            print(f"  No se pudo ({type(error).__name__}). Intentando con otro servidor.")
            ultimo_error = error
    raise RuntimeError(
        "Ningún servidor de Overpass respondió. Revisa tu conexión a internet "
        "(algunas redes, como la del Tec, bloquean estos servidores) e intenta de nuevo."
    ) from ultimo_error


def crear_servicio(G):
    """Crea el servicio de emergencias. Descarga los hospitales solo la primera vez."""
    if ARCHIVO_CENTROS.exists():
        centros = leer_centros()
        print(f"Hospitales leídos de {ARCHIVO_CENTROS.name}")
    else:
        print("Descargando hospitales y clínicas de OpenStreetMap (solo la primera vez)...")
        servicio = descargar_con_servidores_alternos(G)
        centros = [r.centro for r in servicio.regiones]
        guardar_centros(centros)
        print(f"Guardados en {ARCHIVO_CENTROS}")

    if SOLO_HOSPITALES:
        centros = [c for c in centros if c.tipo == "hospital"]

    obtener_buscador()  # construye el árbol KD antes, para no contarlo en el tiempo de Voronoi
    inicio = time.perf_counter()
    servicio = ServicioEmergencias(G, vertice_mas_cercano, planear_ruta, centros=centros)
    tiempo = time.perf_counter() - inicio
    return servicio, tiempo


# ---------------------------------------------------------------------------
#   2. Evaluación
# ---------------------------------------------------------------------------
def distancia_recta_m(lat1, lon1, lat2, lon2):
    """Distancia en línea recta (haversine), solo para reportar."""
    r = 6_371_009
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(h)))


def evaluar(servicio):
    grafo_rutas = obtener_grafo()
    filas = []
    rutas = []

    for nombre, lat, lon in UBICACIONES:
        # Lo que hace la aplicación: región de Voronoi -> hospital -> ruta.
        inicio = time.perf_counter()
        resultado = servicio.ruta_al_hospital(lat, lon)
        tiempo_ms = (time.perf_counter() - inicio) * 1000

        hospital = resultado.centro
        hay_ruta = len(resultado.ruta) > 0
        dist_ruta = grafo_rutas.longitud_camino(list(resultado.ruta)) if hay_ruta else float("nan")

        # Evaluación: ¿cuál hospital está realmente más cerca por calle?
        mejor_nombre, mejor_dist = None, float("inf")
        for region in servicio.regiones:
            r = planear_ruta_detallada(resultado.origen, region.vertice)
            if r.encontrado and r.distancia_m < mejor_dist:
                mejor_nombre, mejor_dist = region.centro.nombre, r.distancia_m

        coincide = hay_ruta and hospital.nombre == mejor_nombre
        filas.append({
            "ubicacion": nombre,
            "lat": lat,
            "lon": lon,
            "hospital_voronoi": hospital.nombre,
            "tipo": hospital.tipo,
            "distancia_recta_m": round(distancia_recta_m(lat, lon, hospital.lat, hospital.lon), 1),
            "distancia_ruta_m": round(dist_ruta, 1) if hay_ruta else "",
            "vertices_ruta": len(resultado.ruta),
            "tiempo_ms": round(tiempo_ms, 2),
            "hospital_mas_cercano_por_calle": mejor_nombre or "",
            "distancia_mas_cercano_por_calle_m": round(mejor_dist, 1) if mejor_nombre else "",
            "coincide": coincide,
            "metros_de_mas": round(dist_ruta - mejor_dist, 1) if hay_ruta and mejor_nombre else "",
        })
        rutas.append((nombre, lat, lon, resultado))
    return filas, rutas


# ---------------------------------------------------------------------------
#   3. Mapa
# ---------------------------------------------------------------------------
def dibujar_mapa(G, servicio, rutas, archivo):
    fig, ax = plt.subplots(figsize=(11, 11))
    colores = plt.get_cmap("tab20")

    # Regiones de Voronoi
    for i, region in enumerate(servicio.regiones_geojson()["features"]):
        anillo = region["geometry"]["coordinates"][0]
        ax.add_patch(PoligonoMPL(anillo, closed=True, facecolor=colores(i % 20),
                                 alpha=0.25, edgecolor="black", linewidth=0.8))

    # Calles
    segmentos = [((G.nodes[u]["x"], G.nodes[u]["y"]), (G.nodes[v]["x"], G.nodes[v]["y"]))
                 for u, v in G.edges()]
    ax.add_collection(LineCollection(segmentos, colors="#888888", linewidths=0.3, zorder=1))

    # Rutas de prueba
    for nombre, lat, lon, resultado in rutas:
        if resultado.ruta:
            xs = [G.nodes[v]["x"] for v in resultado.ruta]
            ys = [G.nodes[v]["y"] for v in resultado.ruta]
            ax.plot(xs, ys, color="#d62728", linewidth=2, zorder=3)
            # Tramos punteados: de la ubicación a su esquina y de la última esquina al hospital.
            c = resultado.centro
            ax.plot([lon, xs[0]], [lat, ys[0]], ":", color="#d62728", linewidth=1.2, zorder=3)
            ax.plot([xs[-1], c.lon], [ys[-1], c.lat], ":", color="#d62728", linewidth=1.2, zorder=3)
        ax.plot(lon, lat, "o", color="#1f77b4", markersize=6, zorder=4)

    # Hospitales
    for region in servicio.regiones:
        c = region.centro
        marcador = "P" if c.tipo == "hospital" else "s"
        ax.plot(c.lon, c.lat, marcador, color="white", markeredgecolor="black",
                markersize=10 if c.tipo == "hospital" else 7, zorder=5)

    ax.set_title("Servicio de emergencias: regiones de Voronoi y rutas al hospital (A*)")
    ax.plot([], [], "P", color="white", markeredgecolor="black", label="Hospital")
    ax.plot([], [], "s", color="white", markeredgecolor="black", label="Clínica")
    ax.plot([], [], "o", color="#1f77b4", label="Ubicación de prueba")
    ax.plot([], [], color="#d62728", linewidth=2, label="Ruta al hospital")
    ax.legend(loc="lower left")
    xs = [d["x"] for _, d in G.nodes(data=True)]
    ys = [d["y"] for _, d in G.nodes(data=True)]
    ax.set_xlim(min(xs), max(xs))
    ax.set_ylim(min(ys), max(ys))
    ax.set_aspect(1 / math.cos(math.radians(sum(ys) / len(ys))))
    ax.set_xlabel("Longitud")
    ax.set_ylabel("Latitud")
    fig.tight_layout()
    fig.savefig(archivo, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
def main():
    G = cargar_grafo()  # lat/lon, para dibujar y para el servicio
    servicio, tiempo_voronoi = crear_servicio(G)

    hospitales = sum(1 for r in servicio.regiones if r.centro.tipo == "hospital")
    clinicas = len(servicio.regiones) - hospitales
    print(f"\nCentros de salud en la zona: {len(servicio.regiones)} "
          f"({hospitales} hospitales, {clinicas} clínicas)")
    print(f"Tiempo para generar Voronoi y ubicar los vértices de los hospitales: {tiempo_voronoi * 1000:.1f} ms")
    if len(servicio.regiones) > 20 and not SOLO_HOSPITALES:
        print("Aviso: son muchos centros. Si el mapa se ve saturado, pon SOLO_HOSPITALES = True "
              "y vuelve a correr.")

    filas, rutas = evaluar(servicio)

    print(f"\n{'Ubicación':<22}{'Hospital (Voronoi)':<38}{'Ruta (m)':>10}{'ms':>8}{'¿Más cercano por calle?':>26}")
    print("-" * 104)
    for f in filas:
        print(f"{f['ubicacion']:<22}{f['hospital_voronoi'][:36]:<38}{str(f['distancia_ruta_m']):>10}"
              f"{f['tiempo_ms']:>8}{'Sí' if f['coincide'] else 'No':>26}")

    con_ruta = [f for f in filas if f["distancia_ruta_m"] != ""]
    coinciden = sum(1 for f in filas if f["coincide"])
    no_coinciden = [f for f in con_ruta if not f["coincide"]]
    resumen = [
        f"Centros de salud: {len(servicio.regiones)} ({hospitales} hospitales, {clinicas} clínicas)",
        f"Tiempo para generar Voronoi: {tiempo_voronoi * 1000:.1f} ms",
        f"Ubicaciones probadas: {len(filas)}",
        f"Ubicaciones con ruta encontrada: {len(con_ruta)}",
        f"Tiempo promedio por consulta (región + ruta): "
        f"{sum(f['tiempo_ms'] for f in filas) / len(filas):.2f} ms",
        f"Distancia promedio de la ruta: "
        f"{sum(f['distancia_ruta_m'] for f in con_ruta) / max(1, len(con_ruta)):.0f} m",
        f"El hospital de Voronoi también fue el más cercano por calle en {coinciden} de {len(filas)} ubicaciones",
    ]
    if no_coinciden:
        resumen.append(
            "Cuando no coincidió, la ruta fue en promedio "
            f"{sum(f['metros_de_mas'] for f in no_coinciden) / len(no_coinciden):.0f} m más larga "
            "que la del hospital más cercano por calle")
    print("\n" + "\n".join(resumen))

    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    with open(CARPETA_RESULTADOS / "c3_emergencias.csv", "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)
    (CARPETA_RESULTADOS / "c3_resumen.txt").write_text("\n".join(resumen) + "\n", encoding="utf-8")
    dibujar_mapa(G, servicio, rutas, CARPETA_RESULTADOS / "c3_voronoi_rutas.png")
    print(f"\nResultados guardados en {CARPETA_RESULTADOS}")


if __name__ == "__main__":
    main()
