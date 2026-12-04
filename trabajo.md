# trabajo.md: Plataforma de planeación de rutas a partir de algoritmos de búsqueda

> **Este archivo es la fuente única de verdad del proyecto.** Aquí está todo el contexto, los acuerdos, la división del trabajo y el avance de cada integrante. Si avanzas en algo, **actualízalo aquí**.

**Última actualización:** 2026-12-04 · Lepe (Componente 2: BFS, DFS, UCS, IDDFS, Primero el mejor y A* ahora usan SimpleAI; Bidireccional sigue siendo propia. Experimento vuelto a correr)

---

## 🤖 Instrucciones para asistentes de IA (Claude, ChatGPT, Copilot, Codex, etc.)

Si eres una IA ayudando a alguien del equipo en este repositorio:

1. **Lee este archivo completo antes de hacer cualquier cosa.** Aquí está el contexto del proyecto, las reglas del profesor y lo que ya está hecho.
2. **Pregunta (o deduce del contexto) quién del equipo te está usando** (Nicole, Lepe o Tania) y trabaja sobre **sus** tareas y **su** carpeta. No modifiques el código de otro integrante sin que la persona lo pida explícitamente.
3. **Al terminar una tarea, actualiza este archivo:**
   - Tacha la tarea en la sección [Avance por integrante](#-avance-por-integrante) cambiando `- [ ] tarea` por `- [x] ~~tarea~~`.
   - Si creaste funciones que otros van a usar, documéntalas en [Funciones compartidas](#-funciones-compartidas-contratos-entre-componentes).
   - Si se tomó una decisión nueva (parámetros, algoritmo por defecto, etc.), agrégala en [Decisiones tomadas](#-decisiones-tomadas).
   - Actualiza la línea de **Última actualización** de arriba (fecha, quién y qué).
   - Si cambió el estado de la estructura del repo, actualiza [Estructura del repositorio](#-estructura-del-repositorio).
4. **Respeta las reglas del proyecto** (sección [Reglas del profesor](#-reglas-del-profesor-no-romper)). La más importante: en el Componente 2 **solo se permite SimpleAI o implementación propia** para los algoritmos de búsqueda.
5. **No vuelvas a descargar el mapa.** Usa `cargar_grafo()` de `comun/grafo.py`.
6. **Explica todo en español** y con claridad: el equipo tiene que poder explicar cada parte en la entrevista con el profesor.
7. **Usa las presentaciones del curso** como base de los algoritmos cuando existan (están listadas en cada componente). Si te dan acceso al material, sigue el pseudocódigo del profesor.
8. Los scripts se corren **desde la raíz del repo como módulo**: `python -m carpeta.archivo`.
9. **No hagas `git commit` ni `git push`** a menos que la persona lo pida.

---

## 📌 ¿De qué trata el proyecto?

Es algo parecido a un mini Google Maps en Python. Se usa **OpenStreetMap** con la librería **OSMnx** para descargar las calles de una zona de Monterrey como un **grafo dirigido**:

- **Vértices (nodos):** cruces de calles. Cada uno tiene un ID único de OpenStreetMap y coordenadas (`y` = latitud, `x` = longitud; o en metros si el grafo está proyectado).
- **Aristas:** tramos de calle con dirección (hay calles de un solo sentido). Traen `length` (metros), `speed_kph` y `travel_time` (segundos).

El proyecto tiene **tres componentes conectados** y una interfaz:

```
Componente 1 (Árbol KD)  ──►  ubica cualquier punto GPS en su vértice más cercano
Componente 2 (Rutas)     ──►  encuentra el camino entre dos vértices
Componente 3 (Voronoi)   ──►  usa el 1 y el 2 para llegar al hospital más cercano
Interfaz                 ──►  junta los tres en un mapa interactivo (puntos extra)
```

### Componente 1: Búsqueda optimizada de vértices (Árbol KD)
Una ubicación GPS casi nunca cae justo en una esquina, así que primero hay que encontrar el vértice más cercano. La búsqueda exhaustiva revisa todos los vértices; el **árbol KD** divide el plano alternando líneas verticales y horizontales por la mediana, y así descarta regiones enteras.

Antes hay que **proyectar**: convertir latitud/longitud (grados) a coordenadas planas en metros (**UTM**, zona 14N para Monterrey), porque en grados las distancias no son euclidianas.

**Pide el profesor:** explicar la transformación lat/lon → coordenadas del grafo; construir el árbol KD y reportar el tiempo; buscar 20 coordenadas con el árbol y reportar tiempos; repetir con búsqueda exhaustiva y comparar.

### Componente 2: Planeador de rutas
Comparar 7 algoritmos para ir de un vértice a otro:

| Algoritmo | Idea | ¿Óptimo en metros? |
|---|---|---|
| BFS | Explora por niveles | No (minimiza número de aristas) |
| DFS | Se va al fondo y regresa | No, rutas absurdas |
| UCS | Expande el camino acumulado más barato (Dijkstra) | Sí |
| IDDFS | DFS con límite de profundidad creciente | No |
| Bidireccional | Busca desde origen y destino hasta encontrarse | Depende |
| Primero el mejor (greedy) | Va al nodo que parece más cerca del destino | No |
| A* | Costo acumulado + heurística (distancia en línea recta) | Sí, con heurística admisible |

**Pide el profesor:** 5 parejas a menos de 1000 m, 5 entre 1000 y 5000 m, 5 a más de 5000 m; correr los 7 algoritmos en cada pareja, reportar tiempos y elegir el algoritmo por defecto.

### Componente 3: Servicio de emergencias
Dada una ubicación, trazar la ruta al hospital más cercano. Un **diagrama de Voronoi** divide el mapa en una región por hospital: cada región contiene los puntos más cercanos a ese hospital que a cualquier otro.

**Pide el profesor:** localizar hospitales y centros de salud y asignarles un vértice cercano; generar la partición de Voronoi; aplicación que reciba una ubicación y trace la ruta al hospital de su región.

---

## 🚫 Reglas del profesor (no romper)

- **Componente 2:** para los algoritmos de búsqueda **solo SimpleAI o implementación propia**. Nada de `networkx.shortest_path`, `ox.shortest_path`, `ox.routing`, etc.
- **El reporte no lleva código.** Solo texto, tablas y gráficas.
- **El video** muestra cómo se usa la aplicación y cómo se ven los resultados; no explica algoritmos ni código.
- **Puntos extra (1 a 5 en el examen):** interfaz para elegir origen y destino. Para los 5 puntos hay que mostrar las particiones de Voronoi del servicio de emergencias y que impresione al profesor.
- **Evaluación:** 80 % entregables (código, reporte, video) + 20 % entrevista. Todos deben poder explicar su parte.

---

## 📦 Entregables

| Entregable | Contenido | Responsable |
|---|---|---|
| Código | Este repositorio (se sube a Canvas) | Todos |
| Reporte PDF (sin código) | Descripción de la aplicación · Resultados árbol KD · Resultados algoritmos de búsqueda · Resultados sistema de emergencias · Conclusiones personales | Cada quien su sección; Tania lo junta |
| Video corto | Demostración de la aplicación | Tania |
| Interfaz (puntos extra) | Mapa interactivo con rutas y Voronoi | Nicole |

---

## 🗺️ Decisiones tomadas

| Decisión | Valor |
|---|---|
| Ciudad / zona | **Monterrey, N.L.**, alrededor del Tec campus Monterrey |
| Centro del mapa | `(25.6514, -100.2895)` (se usan coordenadas porque Nominatim no reconoció la dirección del Tec) |
| Radio | `dist = 4000` m |
| Tipo de red | `network_type = "drive"` |
| Tamaño del grafo | **7,883 vértices** y **18,406 aristas** |
| Archivo del grafo | `data/monterrey.graphml` (incluye `speed_kph` y `travel_time`) |
| Proyección | `ox.project_graph` → UTM zona 14N (metros) |
| Árbol KD | Implementación propia según la presentación *Árboles KD* (no se usa scipy) |
| Medición de tiempos | `time.perf_counter()`, promediando repeticiones |
| Algoritmos de búsqueda (C2) | **SimpleAI** (`breadth_first`, `depth_first`, `uniform_cost`, `limited_depth_first`, `greedy`, `astar`, todos con `graph_search=True`) con un `SearchProblem` propio (`ProblemaRuta` en `base.py`), como el `eight_puzzle_solver.py` de clase. La búsqueda bidireccional es implementación propia porque SimpleAI no la incluye. Peso de arista = `length` en metros; heurística = distancia en línea recta (haversine); tiempo límite por defecto 30 s |
| Algoritmo por defecto del planeador | **A\*** (óptimo en las 15 parejas y 1.7–2.9× más rápido que UCS; ver notas del Componente 2) |
| Rangos de distancia de las parejas (C2) | Distancia en **línea recta** entre los dos vértices; parejas al azar con semilla 2026 y con ruta posible |
| Plan B si el grafo es muy pesado | Bajar `dist` a 3500 |
| Centros de salud (Voronoi) | **41**: 18 hospitales y 23 clínicas (`data/hospitales.csv`). Se usan todos; si se quisiera solo hospitales: `SOLO_HOSPITALES = True` en `componente3_emergencias/experimento.py` |

---

## 🔌 Funciones compartidas (contratos entre componentes)

Estas son las funciones que un componente le entrega a otro. **Si cambias una firma, avisa al equipo y actualiza esta tabla.**

| Función | Dónde | Recibe | Regresa | Estado |
|---|---|---|---|---|
| `cargar_grafo(proyectado=False)` | `comun/grafo.py` | `proyectado`: `False` → lat/lon, `True` → metros (UTM) | Grafo de OSMnx (`MultiDiGraph`) | ✅ Lista |
| `vertice_mas_cercano(lat, lon)` | `componente1_kdtree/buscador.py` | Latitud y longitud | ID del vértice (`int`) | ✅ Lista |
| `planear_ruta(origen, destino)` | `componente2_rutas/planeador.py` | IDs de vértices | Lista de IDs de vértices de la ruta (o `None` si no hay ruta). Usa A* | ✅ Lista |
| `planear_ruta_detallada(origen, destino, algoritmo=None)` | `componente2_rutas/planeador.py` | IDs de vértices y, opcional, otro algoritmo (`bfs`, `ucs`, ...) | `Resultado` con `.camino`, `.distancia_m`, `.nodos_expandidos`, `.tiempo_s`, `.estado` | ✅ Lista (útil para la interfaz) |
| `ServicioEmergencias(grafo, vertice_mas_cercano, planear_ruta, centros=None)` | `componente3_emergencias/emergencias.py` | Grafo y las dos funciones de arriba | Objeto con `.regiones`, `.region_de(lat, lon)`, `.ruta_al_hospital(lat, lon)`, `.regiones_geojson()` | ✅ Probado con el mapa real (`componente3_emergencias/experimento.py`) |

Ejemplo de uso (desde la raíz del repo):

```python
from comun.grafo import cargar_grafo
from componente1_kdtree.buscador import vertice_mas_cercano

G = cargar_grafo()                 # lat/lon
nodo = vertice_mas_cercano(25.6514, -100.2895)
```

---

## ✅ Avance por integrante

> Formato: `- [ ] pendiente` · `- [x] ~~hecho~~`

### Equipo (todos)
- [x] ~~Dividir el trabajo~~
- [x] ~~Crear el repositorio y la estructura de carpetas~~
- [x] ~~Elegir la ciudad (Monterrey)~~
- [x] ~~Subir el grafo, `comun/` y el Componente 1 al repo (PR #2)~~
- [x] ~~Revisar que las tres partes funcionen conectadas (el experimento del Componente 3 usa C1 + C2 + C3)~~
- [ ] Cada quien escribe sus conclusiones personales

### 🟣 Nicole: preparación del mapa, Componente 1 (Árbol KD) e interfaz
**Presentaciones de apoyo:** *Árboles KD*, *Geometría computacional 1*

Preparación
- [x] ~~Descargar el grafo de Monterrey y guardarlo en `data/monterrey.graphml`~~
- [x] ~~Hacer `cargar_grafo()` con opción de grafo proyectado (UTM)~~

Componente 1
- [x] ~~Implementar el árbol KD propio (`componente1_kdtree/kdtree.py`): construcción por mediana alternando ejes, búsqueda por región (como en la presentación) y vecino más cercano~~
- [x] ~~Implementar la búsqueda exhaustiva para comparar~~
- [x] ~~Hacer la transformación lat/lon → metros y la función `vertice_mas_cercano(lat, lon)` (`componente1_kdtree/buscador.py`)~~
- [x] ~~Elegir 20 coordenadas y hacer el script del experimento (`componente1_kdtree/experimento.py`)~~
- [x] ~~Correr el experimento (`python -m componente1_kdtree.experimento`) y guardar `resultados/c1_kdtree.csv` y `resultados/c1_kdtree_tiempos.png`~~
- [ ] (Opcional) Afinar con Google Maps las coordenadas de los 6 lugares conocidos del experimento
- [ ] Escribir en el reporte: "Descripción de la aplicación" y "Resultados de la evaluación del árbol KD" (incluye explicar la proyección UTM)

Interfaz (puntos extra)
- [x] ~~Mapa donde se eligen origen y destino con clic y se traza la ruta, con menú para elegir cualquiera de los 7 algoritmos (muestra distancia, tiempo estimado, nodos expandidos y ms)~~
- [x] ~~Botón "Ir al hospital más cercano" desde el origen (zona de Voronoi + A*) y casilla para mostrar las zonas de Voronoi y los centros de salud; avisa si otro centro queda más cerca por calle~~
- [ ] Probar la interfaz en su computadora (`pip install -r requirements.txt` y `streamlit run interfaz/app.py`) y ajustar detalles
- [ ] Que se vea bien (los 5 puntos dependen de impresionar al profe)

### 🔵 Lepe: Componente 2 (planeador de rutas)
**Presentaciones de apoyo:** *Búsqueda de caminos en un grafo*, *El camino más corto en un grafo*, *Grafos*

- [x] ~~Implementar BFS~~
- [x] ~~Implementar DFS~~
- [x] ~~Implementar UCS~~
- [x] ~~Implementar IDDFS~~
- [x] ~~Implementar búsqueda bidireccional~~
- [x] ~~Implementar búsqueda de primero el mejor (greedy)~~
- [x] ~~Implementar A* (heurística: distancia en línea recta)~~
- [x] ~~Poner tiempo límite a cada búsqueda (DFS/IDDFS pueden tardar demasiado)~~
- [x] ~~Seleccionar 5 parejas de vértices a menos de 1000 m~~
- [x] ~~Seleccionar 5 parejas entre 1000 y 5000 m~~
- [x] ~~Seleccionar 5 parejas a más de 5000 m~~
- [x] ~~Correr los 7 algoritmos en las 15 parejas (tiempo, longitud de ruta, nodos expandidos) y guardar en `resultados/c2_...`~~
- [x] ~~Hacer tablas y gráficas por rango de distancia~~
- [x] ~~Elegir el algoritmo por defecto y justificarlo (anotarlo en [Decisiones tomadas](#-decisiones-tomadas))~~
- [x] ~~Dejar lista `planear_ruta(origen, destino)` y documentarla en [Funciones compartidas](#-funciones-compartidas-contratos-entre-componentes)~~
- [ ] Escribir en el reporte: "Resultados de la evaluación de algoritmos de búsqueda"

### 🟢 Tania: Componente 3 (emergencias), reporte final y video
**Presentaciones de apoyo:** *Diagramas de Voronoi 1*, *Triangulación de Delaunay 1*, *Geometría computacional 1*

- [x] ~~Código para localizar hospitales y clínicas con OSMnx (`amenity: hospital/clinic`)~~
- [x] ~~Generar la partición de Voronoi (implementación propia recortando el mapa con mediatrices)~~
- [x] ~~Función que recibe una ubicación, identifica su región y traza la ruta al hospital (`ServicioEmergencias.ruta_al_hospital`)~~
- [x] ~~Exportar las regiones para la interfaz (`regiones_geojson()`)~~
- [x] ~~Conectar con `vertice_mas_cercano` y `planear_ruta` (`componente3_emergencias/experimento.py`, lo hizo Nicole; no modifica `emergencias.py`)~~
- [x] ~~Correr `python -m componente3_emergencias.experimento` (hospitales guardados en `data/hospitales.csv`)~~
- [x] ~~Revisar cuántos hospitales salen en la zona: 41 (18 hospitales y 23 clínicas); el mapa se lee bien, así que se usan todos~~
- [x] ~~Guardar los resultados: `resultados/c3_emergencias.csv`, `c3_resumen.txt` y el mapa `c3_voronoi_rutas.png`~~
- [ ] Escribir en el reporte: "Resultados de la evaluación del sistema de emergencias"
- [ ] Juntar las secciones de los tres en el PDF final
- [ ] Grabar y editar el video con la interfaz terminada

---

## 🗓️ Orden de trabajo y dependencias

```
Nicole: grafo + vertice_mas_cercano  ──►  Tania puede probar emergencias con el mapa real
Lepe: planear_ruta                   ──►  Tania (ruta al hospital) y Nicole (interfaz)
Tania: regiones_geojson              ──►  Nicole (dibujar Voronoi en la interfaz)
Interfaz terminada                   ──►  Tania graba el video
Secciones de los tres                ──►  Tania arma el PDF
```

---

## 📁 Estructura del repositorio

```
├── trabajo.md                  # ESTE archivo: contexto y avance (actualizarlo siempre)
├── requirements.txt
├── data/
│   ├── monterrey.graphml       # Grafo compartido (no volver a descargar)
│   └── hospitales.csv          # 41 centros de salud descargados de OpenStreetMap
├── comun/
│   └── grafo.py                # descargar_grafo(), cargar_grafo()
├── componente1_kdtree/         # Nicole (terminado)
│   ├── kdtree.py               # Árbol KD propio + búsqueda exhaustiva
│   ├── buscador.py             # lat/lon → metros y vertice_mas_cercano()
│   └── experimento.py          # 20 coordenadas: KD vs exhaustiva
├── componente2_rutas/          # Lepe (terminado)
│   ├── base.py                 # Grafo como listas de adyacencia, heurística, tiempo límite, Resultado
│   ├── no_informados.py        # BFS, DFS, UCS, IDDFS, Bidireccional
│   ├── informados.py           # Primero el mejor (greedy), A*
│   ├── planeador.py            # planear_ruta() con A*
│   └── experimento.py          # 15 parejas × 7 algoritmos
├── componente3_emergencias/    # Tania
│   ├── emergencias.py          # Hospitales, Voronoi y ruta al hospital
│   └── experimento.py          # Prueba con el mapa real: 15 ubicaciones, Voronoi vs. hospital más cercano por calle
├── interfaz/                   # Nicole
│   ├── app.py                  # Interfaz en Streamlit estilo Google Maps (origen, destino, algoritmo, hospital)
│   └── logica.py               # Lógica de la app (une C1 
+ C2 + C3), sin nada visual
└── resultados/                 # CSV y PNG para el reporte (c1_, c2_, c3_)
    ├── c1_kdtree.csv           # Tabla del experimento del árbol KD
    ├── c1_kdtree_tiempos.png   # Gráfica KD vs exhaustiva
    ├── c2_parejas.csv          # Las 15 parejas de vértices
    ├── c2_resultados.csv       # Una fila por pareja × algoritmo
    ├── c2_resumen.csv          # Promedios por rango × algoritmo
    ├── c2_tiempos.png          # Tiempo promedio
    ├── c2_nodos_expandidos.png # Nodos expandidos promedio
    ├── c2_longitud_ruta.png    # Longitud de ruta vs la óptima
    ├── c3_emergencias.csv      # 15 ubicaciones: hospital de Voronoi vs. más cercano por calle
    ├── c3_resumen.txt          # Resumen del experimento del Componente 3
    └── c3_voronoi_rutas.png    # Mapa con regiones de Voronoi, hospitales y rutas
```

---

## ⚙️ Instalación y uso

Requiere **Python 3.10 o más reciente**.

```bash
git clone <url-del-repo>
cd algoritmos-rutas
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Todo se corre **desde la raíz del repo**:

| Qué | Comando |
|---|---|
| Descargar el grafo (solo si no existe `data/monterrey.graphml`) | `python comun/grafo.py` |
| Experimento del árbol KD | `python -m componente1_kdtree.experimento` |
| Experimento del servicio de emergencias | `python -m componente3_emergencias.experimento` |
| **Aplicación (interfaz)** | `streamlit run interfaz/app.py` |
| Experimento de los algoritmos de búsqueda (~3 min) | `python -m componente2_rutas.experimento` |
| Prueba rápida de `planear_ruta` (Tec → Macroplaza) | `python -m componente2_rutas.planeador` |

---

## 📝 Acuerdos del equipo

- **Un solo grafo para todos:** se usa `data/monterrey.graphml` con `cargar_grafo()`.
- **Mismo método para medir tiempos:** `time.perf_counter()`; las mediciones finales de preferencia en la misma computadora.
- **Resultados en `resultados/`** con prefijo `c1_`, `c2_`, `c3_`.
- **Antes de `push`:** `git pull`.
- **No subir** `venv/`, `__pycache__/`, `cache/` (ya están en `.gitignore`).
- **Cada quien trabaja en su carpeta.** Lo compartido va en `comun/`.
- **Actualizar `trabajo.md`** cada vez que se termina una tarea.

---

## 📚 Notas técnicas para el reporte

### Componente 1 (Árbol KD)
- **Proyección:** el GPS da (latitud, longitud) en grados (EPSG:4326). El grafo se proyecta con `ox.project_graph` a UTM zona 14N, un sistema plano en metros. Para buscar, la ubicación se transforma al mismo sistema con `pyproj.Transformer` (`always_xy=True`, orden lon/lat). En el plano, la distancia es la euclidiana.
- **Construcción** (`build_kd_tree` de la presentación): con un punto se hace una hoja; en profundidad par se divide con línea vertical por la mediana de x, en impar con línea horizontal por la mediana de y. Mediana: el de en medio si son impares, promedio de los dos de en medio si son pares. Los puntos sobre la línea van a la izquierda. Caso especial agregado: si varios puntos comparten coordenada y la mediana no los separa, se divide por el otro eje; si son idénticos, quedan en la misma hoja.
- **Búsqueda del vecino más cercano:** baja por la región donde cae el punto, y solo revisa la otra rama si la distancia a la línea de división es menor que la mejor distancia encontrada. Es la misma idea de la presentación (`search_kd_tree`: solo se visitan subregiones que pueden contener la respuesta). También está implementada la búsqueda por región tal cual la presentación (`buscar_en_region`).
- **Complejidad:** construcción O(n log² n) en esta implementación (ordena en cada nivel; con preordenamiento sería O(n log n), como dice la presentación); búsqueda O(log n) en promedio contra O(n) de la exhaustiva.
- **Validación:** se comparó contra la búsqueda exhaustiva con 3,000 puntos aleatorios y dio el mismo resultado en todos.
- **Resultados oficiales** (computadora de Nicole, `resultados/c1_kdtree.csv` y `resultados/c1_kdtree_tiempos.png`):

  | Medida | Valor |
  |---|---|
  | Vértices en el grafo | 7,883 |
  | Altura del árbol KD | 14 |
  | Tiempo de construcción del árbol (promedio de 5) | **39.6 ms** |
  | Tiempo promedio por búsqueda con árbol KD | **8.53 µs** |
  | Tiempo promedio por búsqueda exhaustiva | **1,130.5 µs** |
  | Aceleración promedio | **≈ 133 veces más rápido** (entre 56 y 317 veces según el punto) |
  | ¿Mismo vértice con los dos métodos? | Sí, en las 20 coordenadas |
  | Distancia promedio de la coordenada a su vértice | ≈ 99 m |

- **Interpretación para el reporte:** construir el árbol cuesta casi lo mismo que unas 35 búsquedas exhaustivas, así que se paga muy rápido cuando se hacen muchas consultas (como en la interfaz o el servicio de emergencias). La búsqueda exhaustiva tarda casi siempre lo mismo (~1 ms) porque siempre revisa los 7,883 vértices; con el árbol KD el tiempo varía según cuántas regiones vecinas haya que revisar. Los puntos más lentos con KD (Tec y Fundidora) caen dentro de áreas grandes sin calles (campus y parque), donde el vértice más cercano está lejos (200–440 m) y el árbol tiene que revisar más ramas. Con millones de vértices la diferencia sería todavía mayor: O(log n) contra O(n).

### Componente 2 (Planeador de rutas)
- **Grafo:** dirigido (se respetan los sentidos de las calles). Peso de cada arista = `length` en metros; si hay varias calles entre dos esquinas se usa la más corta. Se guarda como listas de adyacencia `{vértice: [(vecino, metros), ...]}`, como el `WeightedGraph` de clase.
- **Implementación:** con **SimpleAI**. `ProblemaRuta(SearchProblem)` en `base.py` define estado = esquina, `actions` = esquinas vecinas (calles que salen), `result` = la esquina vecina, `cost` = metros de la calle, `heuristic` = línea recta al destino, `is_goal` = ¿es el destino?. BFS = `breadth_first`; DFS = `depth_first`; UCS = `uniform_cost`; IDDFS = `limited_depth_first` con límite 0, 1, 2, … (mismo ciclo que `iterative_limited_depth_first`, pero se detiene si ya no aparecen vértices nuevos, para no ciclarse cuando no hay ruta); Primero el mejor = `greedy`; A* = `astar`. Todos con `graph_search=True` (no repetir esquinas). **Bidireccional** = implementación propia (SimpleAI no la trae): dos BFS, hacia adelante desde el origen y hacia atrás desde el destino, que se detienen al cruzarse.
- **Validación del cambio a SimpleAI:** BFS, DFS, UCS, Primero el mejor y A* dan exactamente las mismas rutas y los mismos nodos expandidos que la implementación propia anterior. IDDFS cambia: con `graph_search=True` SimpleAI no vuelve a meter una esquina que ya vio en esa iteración, aunque después la alcance por un camino con menos calles, así que ya no garantiza el camino con menos calles (rutas algo más largas que BFS), pero expande muchos menos nodos. Sin `graph_search` el número de caminos crece exponencialmente por los ciclos del mapa. SimpleAI es más lento (~10–25×) porque con `graph_search` revisa toda la frontera en cada sucesor, pero A* sigue tardando milisegundos.
- **Heurística:** distancia en línea recta (haversine). Es admisible porque ninguna calle es más corta que la línea recta, por eso A* es óptimo.
- **Medición:** cada algoritmo se corrió 5 veces por pareja (promedio con `perf_counter`), tiempo límite de 30 s (ninguno lo alcanzó; con SimpleAI, IDDFS solo puede alcanzarlo cuando NO hay ruta, porque tiene que subir el límite hasta recorrer todo lo alcanzable). "Nodos expandidos" = vértices sacados de la frontera (se cuentan en `is_goal`, que SimpleAI llama una vez por cada nodo que saca). Validación: UCS y A* coincidieron con la distancia mínima en todas las pruebas.
- **Resultados oficiales** (computadora de Lepe, promedio de 5 parejas por rango, `resultados/c2_resumen.csv`):

  | Algoritmo | Tiempo < 1 km | Tiempo 1–5 km | Tiempo > 5 km | Expandidos > 5 km | Rutas óptimas | Ruta vs óptima |
  |---|---|---|---|---|---|---|
  | BFS | 2.84 ms | 55.0 ms | 68.3 ms | 4,762 | 2/15 | 1.11–1.16× |
  | DFS | 149 ms | 309 ms | 341 ms | 5,278 | 0/15 | 16–84× |
  | UCS | 4.66 ms | 126 ms | 155 ms | 5,162 | **15/15** | 1× |
  | IDDFS | 18.7 ms | 560 ms | 2,641 ms | 292,477 | 1/15 | 1.69–2.27× |
  | Bidireccional | 0.07 ms | 0.51 ms | 1.74 ms | 2,391 | 2/15 | 1.11–1.17× |
  | Primero el mejor | 0.39 ms | 2.15 ms | 3.27 ms | 130 | 1/15 | 1.08–1.31× |
  | **A\*** | 1.51 ms | 24.6 ms | 82.5 ms | 1,472 | **15/15** | 1× |

- **Interpretación para el reporte:** solo UCS y A* garantizan la ruta más corta en metros, y así fue en las 15 parejas. BFS y Bidireccional minimizan el número de calles, no los metros, por eso dan rutas 11–17 % más largas. DFS encuentra rutas absurdas (de 15 a 134 km, cuando la óptima mide de 0.6 a 8.2 km) porque se va al fondo sin importar la dirección. IDDFS es el más lento (hasta ~2.6 s en promedio) porque repite la búsqueda completa en cada nivel; además, con `graph_search=True` de SimpleAI ya no garantiza el camino con menos calles y sus rutas salen 1.7–2.3 veces la óptima. Primero el mejor expande muy pocos nodos porque va directo hacia el destino, pero no es óptimo (hasta 31 % más largo). Bidireccional (implementación propia) es la más rápida porque no tiene el costo extra de SimpleAI y expande dos "círculos" chicos en lugar de uno grande. **A\* combina lo mejor:** la ruta óptima de UCS, expandiendo de 3.5 a 4.6 veces menos nodos y siendo de 1.9 a 5.1 veces más rápido gracias a la heurística, por eso se eligió como algoritmo por defecto.

### Componente 3 (Servicio de emergencias)
- **Cómo funciona:** `ServicioEmergencias` (Tania) toma los hospitales y clínicas de OpenStreetMap, construye las regiones de Voronoi recortando el rectángulo del mapa con la mediatriz entre cada par de hospitales, y le asigna a cada hospital su vértice con `vertice_mas_cercano` (C1). Para una ubicación, busca el hospital cuyo sitio está más cerca (eso define su región) y traza la ruta con `planear_ruta` (A*, C2).
- **Experimento** (`componente3_emergencias/experimento.py`): 15 ubicaciones de prueba; para cada una se reporta el hospital de su región, la distancia en línea recta, la distancia de la ruta, el tiempo de la consulta y si ese hospital también es **el más cercano por calle** (se calcula la ruta con A* a todos los hospitales). Esta última comparación es útil para la discusión del reporte: Voronoi usa distancia en línea recta, pero las calles (sentidos, avenidas, ríos) pueden hacer que otro hospital quede más cerca manejando.
- **Archivos:** `data/hospitales.csv` (hospitales descargados, para que todos usen los mismos), `resultados/c3_emergencias.csv`, `resultados/c3_resumen.txt`, `resultados/c3_voronoi_rutas.png`.
- **Si el servidor de OpenStreetMap rechaza la conexión**, el script prueba solo con servidores alternos de Overpass. Solo se necesita internet la primera vez.
- **Resultados oficiales** (computadora de Nicole):

  | Medida | Valor |
  |---|---|
  | Centros de salud en la zona | 41 (18 hospitales, 23 clínicas) |
  | Tiempo para generar Voronoi y ubicar los vértices de los hospitales | 59.8 ms |
  | Ubicaciones probadas / con ruta | 15 / 15 |
  | Tiempo promedio por consulta (región + ruta con A*) | **0.36 ms** |
  | Distancia promedio de la ruta | 1,448 m |
  | El hospital de Voronoi también fue el más cercano por calle | **12 de 15** ubicaciones |
  | Cuando no coincidió, metros de más en promedio | 878 m |

- **Interpretación para el reporte:** Voronoi asigna el hospital más cercano **en línea recta**, que en 12 de 15 casos (80 %) también fue el más cercano **manejando**. En los 3 casos que no coincidió, los sentidos de las calles y las avenidas obligan a rodear: por ejemplo, desde el Barrio Antiguo el centro de su región está a 725 m en línea recta, pero la ruta mide 3,560 m, mientras que otro centro de salud quedaba a 1,371 m por calle. Desde el Tec la región asigna la clínica Tec Medical Center (314 m en línea recta, 1,461 m por calle) y el hospital María Luisa quedaba 359 m más cerca manejando. Es una limitación natural de Voronoi con distancia euclidiana; una mejora sería un Voronoi sobre la red de calles (calcular la distancia por ruta a todos los hospitales, como hace la evaluación). Aun así, Voronoi responde casi al instante y acierta en la mayoría de los casos.
