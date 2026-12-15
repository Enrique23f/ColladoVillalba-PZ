# Instalación y método

El 14 de diciembre de 2026 no quedaban procesos de KnoxMap ni Python. El asistente se había detenido antes de instalar los paquetes. logs/setup.log señalaba Visual C++ x64 14.44.35211 frente al mínimo 14.51.36247 de knoxruntime.py. No existía knoxmap.log. Se verificó la firma de Microsoft del redistribuible 14.52.37025 y se actualizó sin reinicio forzado. Setup.bat reutilizó .venv (Python 3.13.17 x64), instaló requirements.txt y configuró PZ Mapping Tools 43.00B261205, WorldEd, PZWorldEd_cli verificado, reglas y 530 de 543 hojas. Según Setup, las otras 13 ya no existen en B42. WebView2 158.0.4370.61. pip check y las nueve comprobaciones de setup-status pasaron.

La carpeta output de KnoxMap contiene la salida de la base 0.1.

Build de referencia en Steam 42.22.2.

## Datos y geometría

[Extracto de Madrid de Geofabrik](https://download.geofabrik.de/europe/spain/madrid/) del 13/12/2026, madrid-261213.osm.pbf. Comparación con el MD5 publicado, 7e0af841b13870d9baf4c91f7420eb3b. El script survey.py lee con osmium la relación municipal [346306](https://www.openstreetmap.org/relation/346306), forma el polígono y mide su área geodésica en WGS84. El inventario aproximado cuenta vías building por su primer nodo, sin deduplicar relaciones. La estación ferroviaria figura en 40.626382, −4.008153 y Calle Real pasa por 40.627092, −4.008394. El área elegida incluye el Canguro junto al límite norte.

El proyector de KnoxMap usa UTM 30N y redondea la envolvente a bloques de 300. La primera selección sobrepasaba 600 al proyectarla. Se detuvo antes de construir, se conservó y se acotó en config/v01.json. Rotación adicional cero, norte de cuadrícula con pequeña convergencia respecto al norte geográfico. El compilador usa celdas de 256 y rellena el borde. 2 × 2 del editor se convierten en 3 × 3 del juego. A 2 m por tile bastarían 300 × 300 tiles para esta prueba, con pérdida de anchura útil en calles, puertas y edificios pequeños.

## Automatización y límites

scripts/pipeline.py usa el cliente de prueba de Flask de app.py en el propio proceso, sin servidor expuesto. GET /api/setup-status. POST /api/generate, /api/placement/ColladoVillalba con standalone, /api/buildings, /api/compile con backend rust y /api/install. Consulta GET /api/compile-status?map=ColladoVillalba hasta terminar. Al reanudar, el compilador nativo comprueba qué necesita recompilar. La interfaz permite reintentar fallos con onlyFailed. Antes de regenerar guardar las ediciones manuales de WorldEd y BuildingEd. Pueden sobrescribirse. Se copian proyecto y mod en backups por fecha.

KNOXMAP_PBF_FILE fija OSM local. KNOXMAP_NO_MOD_TILES evita que las señales y los procesos de mobiliario incorporen recursos de Workshop. KNOXMAP_NO_DISCORD desactiva la presencia durante el proceso automatizado. KNOXBUILD_WORKERS limita construcción a dos. La interfaz abierta directamente no hereda estas variables. Para repetir la configuración usar el script.

City usa bloques de apartamentos y locales, sin perfil arquitectónico español específico en arch_style. ES fija la región y auto deja la elección al generador. El relieve es plano. Overture con DuckDB puede rellenar solares sin huella y ESA WorldCover aportar vegetación en zonas sin cobertura OSM. Se excluyeron ambos en el centro denso, junto con 3DEP, Natural Earth, HIFLD y clima. Las habitaciones y sus contenedores condicionan el loot que calcula el juego. Las zonas de vehículos y la densidad de zombis no garantizan apariciones concretas.

El código consultado está en README.md, docs, web, generator, knoxbuild, tools y worlded de la distribución. [Repositorio](https://github.com/spytheeuclidean-a11y/knoxmap) y [versiones](https://github.com/spytheeuclidean-a11y/knoxmap/releases). Los scripts oficiales tools/compile_map.py, make_map_mod.py y make_map_workshop.py separan compilación, empaquetado y preparación de Workshop. No se publicó nada.
