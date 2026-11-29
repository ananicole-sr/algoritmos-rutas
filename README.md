# Plataforma de planeación de rutas a partir de algoritmos de búsqueda

Proyecto de Algoritmos. Es una aplicación en Python que usa datos reales de **OpenStreetMap** (con la librería **OSMnx**) para:

1. Encontrar rápido el vértice del mapa más cercano a una ubicación GPS (**Árbol KD**).
2. Planear rutas entre dos puntos comparando 7 algoritmos de búsqueda (**BFS, DFS, UCS, IDDFS, Bidireccional, Primero el mejor y A\***).
3. Trazar la ruta al hospital más cercano usando zonas de influencia (**Diagrama de Voronoi**).

Además tiene una **interfaz** para elegir origen y destino en el mapa y ver las regiones de Voronoi.

---

## Integrantes

| Integrante | Responsabilidad |
|---|---|
| **Nicole** | Preparación del mapa (grafo compartido), Componente 1 (Árbol KD) e interfaz de usuario |
| **Lepe** | Componente 2 (planeador de rutas y evaluación de algoritmos) |
| **Tania** | Componente 3 (servicio de emergencias con Voronoi), reporte final y video |

---

## ¿Cómo funciona el mapa?

OSMnx descarga las calles de una zona como un **grafo dirigido**:

- **Vértices:** cruces de calles. Cada uno tiene un ID único y sus coordenadas (`y` = latitud, `x` = longitud).
- **Aristas:** tramos de calle con dirección (hay calles de un solo sentido). Traen la longitud en metros (`length`) y, si se agregan, la velocidad (`speed_kph`) y el tiempo de recorrido (`travel_time`).

Los tres componentes trabajan sobre **el mismo grafo**, que se descarga una sola vez y se guarda en `data/`.

```
Componente 1 (Árbol KD)  ──►  ubica cualquier punto en su vértice más cercano
Componente 2 (Rutas)     ──►  encuentra el camino entre dos vértices
Componente 3 (Voronoi)   ──►  usa el 1 y el 2 para llegar al hospital más cercano
Interfaz                 ──►  junta los tres en un mapa interactivo
```

---

## Estructura del repositorio

```
├── data/                       # Grafo compartido (.graphml) y datos de hospitales
├── comun/                      # Código compartido: cargar el grafo, proyección, utilidades
├── componente1_kdtree/         # Nicole: árbol KD vs. búsqueda exhaustiva
├── componente2_rutas/          # Lepe: los 7 algoritmos y su evaluación
├── componente3_emergencias/    # Tania: hospitales, Voronoi y ruta al hospital
├── interfaz/                   # Nicole: interfaz de usuario
├── resultados/                 # Tablas y gráficas que van al reporte
├── requirements.txt
└── README.md
```

Cada quien trabaja en **su carpeta**. Lo que usan varios (cargar el grafo, por ejemplo) va en `comun/`.

---

## Instalación

Se necesita **Python 3.10 o más reciente**.

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd <nombre-del-repo>

# 2. (Recomendado) Crear un entorno virtual
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

Librerías principales:

| Librería | Para qué se usa |
|---|---|
| `osmnx` | Descargar y manipular el mapa de OpenStreetMap |
| `simpleai` | Algoritmos de búsqueda (Componente 2) |
| `scipy` | Árbol KD y diagrama de Voronoi |
| `geopy` | Distancias reales entre coordenadas |
| `matplotlib` | Gráficas de resultados |

---

## Uso

> Esta sección se va actualizando conforme se terminen los componentes.

### Componente 1: Árbol KD
Construye el árbol KD con los vértices del grafo y compara contra la búsqueda exhaustiva con 20 coordenadas.

Función principal: `vertice_mas_cercano(lat, lon)` → devuelve el ID del vértice más cercano.

### Componente 2: Planeador de rutas
Evalúa los 7 algoritmos con 15 parejas de vértices en tres rangos de distancia:

| Rango | Parejas |
|---|---|
| Menos de 1000 m | 5 |
| Entre 1000 y 5000 m | 5 |
| Más de 5000 m | 5 |

Función principal: `planear_ruta(origen, destino)` → devuelve la lista de vértices de la ruta, usando el algoritmo por defecto.

> Los algoritmos están hechos **solo con SimpleAI o con implementación propia**, como pide el proyecto. No se usan funciones de rutas ya hechas como `networkx.shortest_path`.

### Componente 3: Servicio de emergencias
Localiza los hospitales y centros de salud del mapa, genera la partición de Voronoi y, dada una ubicación, traza la ruta al hospital de su región.

### Interfaz
Permite elegir origen y destino en el mapa, ver la ruta y activar el modo de emergencias con las regiones de Voronoi.

---

## Acuerdos del equipo

- **Un solo grafo para todos:** nadie vuelve a descargar el mapa por su cuenta. Se usa el `.graphml` de `data/`.
- **Mismo método para medir tiempos:** `time.perf_counter()`. De preferencia las mediciones finales se corren en la misma computadora.
- **Resultados en `resultados/`:** tablas (CSV) y gráficas (PNG) listas para el reporte.
- **Antes de hacer `push`:** hacer `git pull` para traer los cambios de los demás.
- **No subir archivos pesados ni temporales** (entornos virtuales, `__pycache__`, cachés de OSMnx).

---

## Entregables

- Código (este repositorio, se sube a Canvas)
- Reporte en PDF (sin código)
- Video corto mostrando el uso de la aplicación
