# trabajo.md: Plataforma de planeación de rutas a partir de algoritmos de búsqueda

> **Este archivo es la fuente única de verdad del proyecto.** Aquí está todo el contexto, los acuerdos, la división del trabajo y el avance de cada integrante. Si avanzas en algo, **actualízalo aquí**.

**Última actualización:** 2026-12-01 · Nicole (Componente 1 terminado: experimento corrido y resultados en `resultados/`)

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
| Algoritmo por defecto del planeador | **Pendiente** (lo decide Lepe con su evaluación) |
| Plan B si el grafo es muy pesado | Bajar `dist` a 3500 |
| Plan B si hay demasiados hospitales | Usar solo `amenity=hospital` (sin `clinic`) |

---

## 🔌 Funciones compartidas (contratos entre componentes)

Estas son las funciones que un componente le entrega a otro. **Si cambias una firma, avisa al equipo y actualiza esta tabla.**

| Función | Dónde | Recibe | Regresa | Estado |
|---|---|---|---|---|
| `cargar_grafo(proyectado=False)` | `comun/grafo.py` | `proyectado`: `False` → lat/lon, `True` → metros (UTM) | Grafo de OSMnx (`MultiDiGraph`) | ✅ Lista |
| `vertice_mas_cercano(lat, lon)` | `componente1_kdtree/buscador.py` | Latitud y longitud | ID del vértice (`int`) | ✅ Lista |
| `planear_ruta(origen, destino)` | `componente2_rutas/` (pendiente) | IDs de vértices | Lista de IDs de vértices de la ruta (o `None` si no hay ruta) | ⏳ Pendiente (Lepe) |
| `ServicioEmergencias(grafo, vertice_mas_cercano, planear_ruta, centros=None)` | `componente3_emergencias/emergencias.py` | Grafo y las dos funciones de arriba | Objeto con `.regiones`, `.region_de(lat, lon)`, `.ruta_al_hospital(lat, lon)`, `.regiones_geojson()` | ✅ Código listo, falta probar con el mapa real |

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
- [ ] Subir el grafo, `comun/` y el Componente 1 al repo (`git push`, lo hace Nicole)
- [ ] Revisar juntos que las tres partes funcionen conectadas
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
- [ ] Mapa donde se eligen origen y destino con clic y se traza la ruta (usa `planear_ruta` de Lepe)
- [ ] Modo emergencias: elegir ubicación, mostrar regiones de Voronoi y ruta al hospital (usa `ServicioEmergencias` de Tania, `regiones_geojson()`)
- [ ] Que se vea bien (los 5 puntos dependen de impresionar al profe)

### 🔵 Lepe: Componente 2 (planeador de rutas)
**Presentaciones de apoyo:** *Búsqueda de caminos en un grafo*, *El camino más corto en un grafo*, *Grafos*

- [ ] Implementar BFS
- [ ] Implementar DFS
- [ ] Implementar UCS
- [ ] Implementar IDDFS
- [ ] Implementar búsqueda bidireccional
- [ ] Implementar búsqueda de primero el mejor (greedy)
- [ ] Implementar A* (heurística: distancia en línea recta)
- [ ] Poner tiempo límite a cada búsqueda (DFS/IDDFS pueden tardar demasiado)
- [ ] Seleccionar 5 parejas de vértices a menos de 1000 m
- [ ] Seleccionar 5 parejas entre 1000 y 5000 m
- [ ] Seleccionar 5 parejas a más de 5000 m
- [ ] Correr los 7 algoritmos en las 15 parejas (tiempo, longitud de ruta, nodos expandidos) y guardar en `resultados/c2_...`
- [ ] Hacer tablas y gráficas por rango de distancia
- [ ] Elegir el algoritmo por defecto y justificarlo (anotarlo en [Decisiones tomadas](#-decisiones-tomadas))
- [ ] Dejar lista `planear_ruta(origen, destino)` y documentarla en [Funciones compartidas](#-funciones-compartidas-contratos-entre-componentes)
- [ ] Escribir en el reporte: "Resultados de la evaluación de algoritmos de búsqueda"

### 🟢 Tania: Componente 3 (emergencias), reporte final y video
**Presentaciones de apoyo:** *Diagramas de Voronoi 1*, *Triangulación de Delaunay 1*, *Geometría computacional 1*

- [x] ~~Código para localizar hospitales y clínicas con OSMnx (`amenity: hospital/clinic`)~~
- [x] ~~Generar la partición de Voronoi (implementación propia recortando el mapa con mediatrices)~~
- [x] ~~Función que recibe una ubicación, identifica su región y traza la ruta al hospital (`ServicioEmergencias.ruta_al_hospital`)~~
- [x] ~~Exportar las regiones para la interfaz (`regiones_geojson()`)~~
- [ ] Conectar con `vertice_mas_cercano` (ya disponible) y probar con el mapa real de Monterrey
- [ ] Conectar con `planear_ruta` cuando Lepe la tenga
- [ ] Revisar cuántos hospitales salen en la zona (si son demasiados, usar solo `hospital`)
- [ ] Probar con varias ubicaciones y guardar resultados en `resultados/c3_...`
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
│   └── monterrey.graphml       # Grafo compartido (no volver a descargar)
├── comun/
│   └── grafo.py                # descargar_grafo(), cargar_grafo()
├── componente1_kdtree/         # Nicole (terminado)
│   ├── kdtree.py               # Árbol KD propio + búsqueda exhaustiva
│   ├── buscador.py             # lat/lon → metros y vertice_mas_cercano()
│   └── experimento.py          # 20 coordenadas: KD vs exhaustiva
├── componente2_rutas/          # Lepe (pendiente)
├── componente3_emergencias/    # Tania
│   └── emergencias.py          # Hospitales, Voronoi y ruta al hospital
├── interfaz/                   # Nicole (pendiente)
└── resultados/                 # CSV y PNG para el reporte (c1_, c2_, c3_)
    ├── c1_kdtree.csv           # Tabla del experimento del árbol KD
    └── c1_kdtree_tiempos.png   # Gráfica KD vs exhaustiva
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
