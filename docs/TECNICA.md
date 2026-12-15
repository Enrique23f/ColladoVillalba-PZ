# Entorno de desarrollo

Para jugar basta con el [instalador de la release](../INSTALL.md). Para contribuir a la documentación o probar el instalador no hace falta generar un mapa.

## Base 0.1 en un entorno de prueba

1. Usa Windows, PowerShell 7, Steam con Build 42.22.2 y una instalación separada de [KnoxMap 1.8.7.7](https://github.com/spytheeuclidean-a11y/knoxmap/releases). Ejecuta Setup.bat desde su carpeta definitiva y configura el juego. La referencia usó Python 3.13 de .venv, VC++ x64 14.52, PZ Mapping Tools, WorldEd y backend Rust. Comprueba las dependencias con pip check.
2. Cierra el juego y KnoxMap. Usa un perfil de Windows de pruebas. **generate instala la 0.1 en el perfil activo y puede reemplazar el mod del mismo ID**. No ejecutes estos pasos para revisar una 0.2 ya compilada. Conserva aparte los trabajos de edición.
3. En una copia limpia del repositorio ejecuta cada orden por separado y detente ante cualquier error. El enlace se crea solo si generated no existe. No borres una carpeta existente. Alternativamente copia la salida output/ColladoVillalba a generated/ColladoVillalba tras generar y antes de validar.

```powershell
$env:KNOXMAP_HOME = Read-Host 'Carpeta que contiene KnoxMap.exe'
& (Join-Path $env:KNOXMAP_HOME '.venv/Scripts/python.exe') -m pip check
New-Item -ItemType Junction -Path ./generated -Target (Join-Path $env:KNOXMAP_HOME output)
./scripts/map.ps1 check
./scripts/map.ps1 survey
./scripts/map.ps1 generate
./scripts/map.ps1 validate
```

survey recupera el PBF fechado. Si desaparece, hace falta una copia con la misma suma. Para reanudar, map.ps1 admite buildings, compile o install como primera fase y continúa hasta instalar. La validación 0.1 usa logs/install.json.

## Candidato 0.2

Con la base anterior ejecuta ./scripts/v02.ps1 all y consulta [GeoEngine](GEOENGINE.md). Para comprobar sin compilar usa ./scripts/v02.ps1 check. Los hashes de config/snapshot02.json fijan la edición de los servicios. Si cambian, documenta las diferencias en otra rama. No omitas los controles. Un clon sin datos históricos no garantiza una reconstrucción idéntica.

## Empaquetado y CI

Con Python 3.13 ejecuta python scripts/package.py tras validar la salida en releases/v02/ColladoVillalba. Solo admite los 50 archivos de config/release02.json y el aviso MIT verificado de KnoxMap. Añade dos avisos legales y crea dist/ColladoVillalba-PZ-v0.2.zip y su SHA-256. Verifica con python tests/validate.py dist/ColladoVillalba-PZ-v0.2.zip. Para otra versión revisa primero los nuevos hashes, las licencias y las pruebas.

La CI de PR comprueba el manifiesto, enlaces internos, sintaxis y una instalación simulada en Windows. El flujo de publicación verifica el ZIP real de la 0.2. Ninguno prueba jugabilidad. No hacen falta Git LFS ni datos originales en Git.

## Datos y geometría

[Extracto de Madrid de Geofabrik](https://download.geofabrik.de/europe/spain/madrid/) del 13/12/2026, madrid-261213.osm.pbf. Comparación con el MD5 publicado, 7e0af841b13870d9baf4c91f7420eb3b. El script survey.py lee con osmium la relación municipal [346306](https://www.openstreetmap.org/relation/346306), forma el polígono y mide su área geodésica en WGS84. El inventario aproximado cuenta vías building por su primer nodo, sin deduplicar relaciones. La estación ferroviaria figura en 40.626382, −4.008153 y Calle Real pasa por 40.627092, −4.008394. El área elegida incluye el Canguro junto al límite norte.

El proyector de KnoxMap usa UTM 30N y redondea la envolvente a bloques de 300. La primera selección sobrepasaba 600 al proyectarla. Se detuvo antes de construir, se conservó y se acotó en config/v01.json. Rotación adicional cero, norte de cuadrícula con pequeña convergencia respecto al norte geográfico. El compilador usa celdas de 256 y rellena el borde. 2 × 2 del editor se convierten en 3 × 3 del juego. A 2 m por tile bastarían 300 × 300 tiles para esta prueba, con pérdida de anchura útil en calles, puertas y edificios pequeños.

## Automatización y límites

scripts/pipeline.py usa el cliente de prueba de Flask de app.py en el propio proceso, sin servidor expuesto. GET /api/setup-status. POST /api/generate, /api/placement/ColladoVillalba con standalone, /api/buildings, /api/compile con backend rust y /api/install. Consulta GET /api/compile-status?map=ColladoVillalba hasta terminar. Al reanudar, el compilador nativo comprueba qué necesita recompilar. La interfaz permite reintentar fallos con onlyFailed. Antes de regenerar guardar las ediciones manuales de WorldEd y BuildingEd. Pueden sobrescribirse. Se copian proyecto y mod en backups por fecha.

KNOXMAP_PBF_FILE fija OSM local. KNOXMAP_NO_MOD_TILES evita que las señales y los procesos de mobiliario incorporen recursos de Workshop. KNOXMAP_NO_DISCORD desactiva la presencia durante el proceso automatizado. KNOXBUILD_WORKERS limita construcción a dos. La interfaz abierta directamente no hereda estas variables. Para repetir la configuración usar el script.

City usa bloques de apartamentos y locales, sin perfil arquitectónico español específico en arch_style. ES fija la región y auto deja la elección al generador. El relieve es plano. Overture con DuckDB puede rellenar solares sin huella y ESA WorldCover aportar vegetación en zonas sin cobertura OSM. Se excluyeron ambos en el centro denso, junto con 3DEP, Natural Earth, HIFLD y clima. Las habitaciones y sus contenedores condicionan el loot que calcula el juego. Las zonas de vehículos y la densidad de zombis no garantizan apariciones concretas.

El código consultado está en README.md, docs, web, generator, knoxbuild, tools y worlded de la distribución. [Repositorio](https://github.com/spytheeuclidean-a11y/knoxmap) y [versiones](https://github.com/spytheeuclidean-a11y/knoxmap/releases). Los scripts oficiales tools/compile_map.py, make_map_mod.py y make_map_workshop.py separan compilación, empaquetado y preparación de Workshop. La publicación del ZIP se realiza por separado.
