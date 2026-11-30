    for indice, punto in puntos.items():
        if poligono.covers(punto):
            tipo = lugares.at[indice, "amenity"]
            nombre = lugares.loc[indice].get("name")
            if not isinstance(nombre, str) or not nombre.strip():
                nombre = f"{tipo.capitalize()} OSM {indice[1]}"
            centros.append(CentroSalud(nombre, punto.y, punto.x, tipo))
    return centros


class ServicioEmergencias:
    def __init__(self, grafo, vertice_mas_cercano, planear_ruta, centros=None):
        from pyproj import CRS, Transformer
        from shapely.geometry import box

        if not len(grafo):
            raise ValueError("El grafo compartido no tiene vértices.")

        self._vertice_mas_cercano = vertice_mas_cercano
        self._planear_ruta = planear_ruta

        xs = []
        ys = []
        for _, datos in grafo.nodes(data=True):
            xs.append(datos["x"])
            ys.append(datos["y"])
        crs_grafo = CRS.from_user_input(grafo.graph["crs"])
        # Voronoi usa distancias en el plano, así que trabajo en metros.
        usa_metros = crs_grafo.is_projected and all(
            eje.unit_conversion_factor == 1 for eje in crs_grafo.axis_info[:2]
        )
        crs_metrico = crs_grafo
        if not usa_metros:
            import osmnx as ox

            a_gps = Transformer.from_crs(crs_grafo, "EPSG:4326", always_xy=True)
            limites_gps = a_gps.transform_bounds(min(xs), min(ys), max(xs), max(ys))
            _, crs_metrico = ox.projection.project_geometry(
                box(*limites_gps), crs="EPSG:4326",
            )

        self._a_metros = Transformer.from_crs("EPSG:4326", crs_metrico, always_xy=True)
        self._a_gps = Transformer.from_crs(crs_metrico, "EPSG:4326", always_xy=True)
        grafo_a_metros = Transformer.from_crs(crs_grafo, crs_metrico, always_xy=True)
        xs, ys = grafo_a_metros.transform(xs, ys)
        self._limites = (min(xs), min(ys), max(xs), max(ys))
        oeste, sur, este, norte = self._limites
        if oeste >= este or sur >= norte:
            raise ValueError("El grafo no cubre un área con dos dimensiones.")

        if centros is None:
            area_gps = box(*self._a_gps.transform_bounds(*self._limites))
            centros = _descargar_centros(area_gps, crs_metrico)

        sitios = {}
        for centro in centros:
            x, y = self._a_metros.transform(centro.lon, centro.lat)
            if oeste <= x <= este and sur <= y <= norte:
                sitios.setdefault((x, y), centro)
        if not sitios:
            raise ValueError("No hay hospitales ni clínicas dentro del área del mapa.")

        celdas = construir_celdas(tuple(sitios), self._limites)
        regiones = []
        for (sitio, centro), celda in zip(sitios.items(), celdas):
            vertice = self._vertice_mas_cercano(centro.lat, centro.lon)
            regiones.append(Region(centro, sitio, celda, vertice))
        self.regiones = tuple(regiones)

    def region_de(self, lat: float, lon: float) -> Region:
        """Identifica la celda aplicando el mismo criterio geométrico del diagrama."""
        lat_valida = isfinite(lat) and -90 <= lat <= 90
        lon_valida = isfinite(lon) and -180 <= lon <= 180
        if not (lat_valida and lon_valida):
            raise ValueError("Latitud o longitud inválida.")
        x, y = self._a_metros.transform(lon, lat)
        oeste, sur, este, norte = self._limites
        if not (oeste <= x <= este and sur <= y <= norte):
            raise ValueError("La ubicación está fuera del área del mapa.")
        region_elegida = self.regiones[0]
        menor_distancia = float("inf")
        for region in self.regiones:
            x_centro, y_centro = region.sitio
            distancia_cuadrada = (x - x_centro) ** 2 + (y - y_centro) ** 2
            # Con <, si hay empate se queda el primer hospital.
            if distancia_cuadrada < menor_distancia:
                menor_distancia = distancia_cuadrada
                region_elegida = region
        return region_elegida

    def ruta_al_hospital(self, lat: float, lon: float) -> ResultadoEmergencia:
        region = self.region_de(lat, lon)
        origen = self._vertice_mas_cercano(lat, lon)
        destino = region.vertice
        if origen == destino:
            ruta = (origen,)
        else:
            camino = self._planear_ruta(origen, destino)
            ruta = tuple(camino) if camino is not None else ()
        return ResultadoEmergencia(region.centro, origen, destino, ruta)

    def regiones_geojson(self) -> dict:
        """Devuelve las celdas recortadas con coordenadas [longitud, latitud]."""
        elementos = []
        for region in self.regiones:
            anillo = [list(self._a_gps.transform(*punto)) for punto in region.poligono]
            anillo.append(anillo[0])
            elementos.append({
                "type": "Feature",
                "properties": {
                    "nombre": region.centro.nombre,
                    "tipo": region.centro.tipo,
                    "vertice": int(region.vertice),
                },
                "geometry": {"type": "Polygon", "coordinates": [anillo]},
            })
        return {"type": "FeatureCollection", "features": elementos}
