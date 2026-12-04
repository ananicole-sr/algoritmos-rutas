"""
Planeador de rutas - Monterrey, zona Tec.

Correr desde la raíz del repo:
    streamlit run interfaz/app.py

1. Se marca el origen y el destino haciendo clic en el mapa.
2. Se elige el algoritmo y se calcula la ruta.
3. Con el botón de hospital se traza la ruta al hospital de la zona (Voronoi) del origen.
"""

import sys
from pathlib import Path

# streamlit corre este archivo directo, así que agregamos la raíz del repo para los imports.
RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import folium
import streamlit as st
from streamlit_folium import st_folium

from interfaz.logica import ALGORITMOS, Planeador

CENTRO_MAPA = (25.6514, -100.2895)
# Mapa base de OpenStreetMap: es gratis y no pide API key.
MAPA_BASE = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
ATRIBUCION = "&copy; OpenStreetMap contributors"

AZUL = "#1a73e8"
VERDE = "#188038"
ROJO = "#d93025"
COLORES_ZONAS = ["#4285f4", "#34a853", "#fbbc04", "#ea4335", "#a142f4", "#24c1e0", "#f06292", "#7cb342"]

ESTILO = """
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding: 1.5rem 1.5rem 0 1.5rem; max-width: 100%;}
.titulo {font-size: 1.4rem; font-weight: 500; color: #202124; margin-bottom: 0;}
.subtitulo {color: #5f6368; font-size: 0.9rem; margin-bottom: 0.8rem;}
.lugar {font-size: 0.85rem; color: #5f6368; margin: -6px 0 6px 0;}
.resultado {border: 1px solid #dadce0; border-radius: 8px; padding: 12px 14px; margin: 8px 0;}
.tiempo {font-size: 1.5rem; color: #188038; font-weight: 500;}
.tiempo span {font-size: 1rem; color: #5f6368; font-weight: 400;}
.detalle {font-size: 0.85rem; color: #5f6368; margin-top: 2px;}
.aviso {background: #fef7e0; border-radius: 8px; padding: 10px 12px; font-size: 0.85rem; color: #3c4043;}
</style>
"""


@st.cache_resource(show_spinner="Cargando el mapa de Monterrey...")
def obtener_planeador():
    return Planeador()


def texto_lugar(p):
    if p is None:
        return "Sin marcar"
    cerca = f"cerca de {p['calle']}" if p["calle"] else "punto marcado"
    return f"{cerca} ({p['lat']:.5f}, {p['lon']:.5f})"


def formato_minutos(minutos):
    return "<1 min" if minutos < 1 else f"{round(minutos)} min"


def mostrar_resultado(r):
    if "hospital" in r:
        tipo = "Hospital" if r["tipo"] == "hospital" else "Clínica"
        titulo = f'{r["hospital"]}<div class="detalle">{tipo} de la zona del origen</div>'
    else:
        titulo = (f'<div class="detalle">{r["algoritmo"]} · {r["nodos"]:,} nodos expandidos · '
                  f'{r["ms"]:.1f} ms</div>')
    st.markdown(
        f'<div class="resultado"><div class="tiempo">{formato_minutos(r["minutos"])} '
        f'<span>({r["metros"] / 1000:.1f} km)</span></div>{titulo}</div>',
        unsafe_allow_html=True,
    )
    if r.get("alterno"):
        nombre, metros = r["alterno"]
        st.markdown(f'<div class="aviso"><b>{nombre}</b> queda {r["metros"] - metros:.0f} m más cerca '
                    f'manejando, aunque está en otra zona.</div>', unsafe_allow_html=True)


def icono_hospital(tipo):
    tam, fondo, letra = (18, ROJO, "H") if tipo == "hospital" else (14, "#e37400", "+")
    html = (f'<div style="width:{tam}px;height:{tam}px;background:{fondo};color:#fff;'
            f'border:2px solid #fff;border-radius:3px;box-shadow:0 1px 2px rgba(0,0,0,.4);'
            f'font:bold {tam - 6}px Arial;display:flex;align-items:center;justify-content:center;">'
            f'{letra}</div>')
    return folium.DivIcon(html=html, icon_size=(tam, tam), icon_anchor=(tam // 2, tam // 2))


def construir_mapa(planeador, estado, mostrar_zonas):
    mapa = folium.Map(location=CENTRO_MAPA, zoom_start=14, tiles=None, control_scale=True)
    folium.TileLayer(tiles=MAPA_BASE, attr=ATRIBUCION, max_zoom=19).add_to(mapa)

    resultado = estado["resultado"]

    if mostrar_zonas:
        activa = resultado.get("vertice_hospital") if resultado else None
        zonas = planeador.emergencias.regiones_geojson()
        for i, zona in enumerate(zonas["features"]):
            zona["properties"]["color"] = COLORES_ZONAS[i % len(COLORES_ZONAS)]
        folium.GeoJson(
            zonas,
            style_function=lambda z: {
                "fillColor": z["properties"]["color"],
                "fillOpacity": 0.25 if z["properties"]["vertice"] == activa else 0.08,
                "color": AZUL if z["properties"]["vertice"] == activa else "#80868b",
                "weight": 2.5 if z["properties"]["vertice"] == activa else 0.8,
            },
            tooltip=folium.GeoJsonTooltip(fields=["nombre"], aliases=["Zona de"]),
        ).add_to(mapa)
        for region in planeador.emergencias.regiones:
            c = region.centro
            folium.Marker((c.lat, c.lon), icon=icono_hospital(c.tipo), tooltip=c.nombre).add_to(mapa)

    if resultado:
        folium.PolyLine(resultado["ruta"], color="#ffffff", weight=9).add_to(mapa)
        folium.PolyLine(resultado["ruta"], color=AZUL, weight=6).add_to(mapa)
        lats = [p[0] for p in resultado["ruta"]]
        lons = [p[1] for p in resultado["ruta"]]
        mapa.fit_bounds([(min(lats), min(lons)), (max(lats), max(lons))], padding=(50, 50))

    if estado["origen"]:
        o = estado["origen"]
        folium.CircleMarker((o["lat"], o["lon"]), radius=8, color="#ffffff", weight=3, fill=True,
                            fill_color=VERDE, fill_opacity=1, tooltip="Origen").add_to(mapa)
    if estado["destino"]:
        d = estado["destino"]
        folium.Marker((d["lat"], d["lon"]), icon=folium.Icon(color="red"), tooltip="Destino").add_to(mapa)

    return mapa


def main():
    st.set_page_config(page_title="Planeador de rutas · Monterrey", layout="wide")
    st.markdown(ESTILO, unsafe_allow_html=True)
    planeador = obtener_planeador()

    estado = st.session_state
    for clave in ("origen", "destino", "resultado", "ultimo_clic"):
        if clave not in estado:
            estado[clave] = None
    # Después de marcar el origen, el siguiente clic marca el destino.
    if "siguiente_modo" in estado:
        estado["modo"] = estado.pop("siguiente_modo")

    panel, columna_mapa = st.columns([1, 2.6], gap="medium")

    with panel:
        st.markdown('<p class="titulo">Planeador de rutas</p>'
                    '<p class="subtitulo">Monterrey · zona Tec</p>', unsafe_allow_html=True)

        modo = st.radio("Al hacer clic en el mapa marcar:", ["Origen", "Destino"], key="modo", horizontal=True)

        st.markdown("**Origen**")
        st.markdown(f'<p class="lugar">{texto_lugar(estado["origen"])}</p>', unsafe_allow_html=True)
        st.markdown("**Destino**")
        st.markdown(f'<p class="lugar">{texto_lugar(estado["destino"])}</p>', unsafe_allow_html=True)

        algoritmo = st.selectbox("Algoritmo", list(ALGORITMOS))

        if st.button("Calcular ruta", type="primary", use_container_width=True,
                     disabled=not (estado["origen"] and estado["destino"])):
            try:
                estado["resultado"] = planeador.ruta(estado["origen"], estado["destino"], algoritmo)
            except ValueError as error:
                estado["resultado"] = None
                st.warning(str(error))

        if st.button("Ir al hospital más cercano", use_container_width=True, disabled=not estado["origen"]):
            try:
                estado["resultado"] = planeador.hospital_mas_cercano(estado["origen"])
            except ValueError as error:
                estado["resultado"] = None
                st.warning(str(error))

        if estado["resultado"]:
            mostrar_resultado(estado["resultado"])

        mostrar_zonas = st.checkbox("Mostrar zonas de hospitales (Voronoi)", value=False)

        if st.button("Limpiar", use_container_width=True):
            estado["origen"] = estado["destino"] = estado["resultado"] = None
            estado["siguiente_modo"] = "Origen"
            st.rerun()

    with columna_mapa:
        mapa = construir_mapa(planeador, estado, mostrar_zonas)
        salida = st_folium(mapa, key="mapa", height=700, use_container_width=True,
                           returned_objects=["last_clicked"])

    clic = (salida or {}).get("last_clicked")
    if clic:
        punto = (round(clic["lat"], 6), round(clic["lng"], 6))
        if punto != estado["ultimo_clic"]:
            estado["ultimo_clic"] = punto
            try:
                lugar = planeador.punto(*punto)
            except ValueError as error:
                with panel:
                    st.warning(str(error))
                return
            estado["resultado"] = None
            if modo == "Origen":
                estado["origen"] = lugar
                estado["siguiente_modo"] = "Destino"
            else:
                estado["destino"] = lugar
            st.rerun()


if __name__ == "__main__":
    main()
