# Collado Villalba · Project Zomboid

**Proyecto en ALPHA · Mini Alpha 1 (v0.4.0-alpha.1, experimental).** Mapa de unos 57 km² (Villalba, Alpedrete, Los Negrales, Fontenebro, A-6 y monte) con el núcleo detallado de la 0.2.2. Incluye un modo historia opcional: llegas en tren a un refugio en la estación. Hay correcciones aún no probadas en el juego: consulta [PROJECT_STATUS](PROJECT_STATUS.md). [Descarga](https://github.com/Enrique23f/ColladoVillalba-PZ/releases/tag/v0.4.0-alpha.1) · [Instalación](INSTALL.md) · [Kanban](https://github.com/users/Enrique23f/projects/2)

Módulos independientes: **mapa base** (`ColladoVillalba`, jugabilidad vanilla), **Villalba Architecture Tiles** (`tiles/`), **historia y refugio** (`modules/ColladoVillalbaHistoria`) y, en el futuro, **servidor**. Los rótulos de comercios reales solo se usan en copias locales. Esta versión pública lleva rótulos genéricos.

[English](README.en.md) · [Descargas](https://github.com/Enrique23f/ColladoVillalba-PZ/releases) · [Cómo contribuir](CONTRIBUTING.md) · [Informar de un problema](https://github.com/Enrique23f/ColladoVillalba-PZ/issues/new/choose)

Un mapa independiente de **600 × 600 metros** en la sierra de Madrid. Desde la estación se puede seguir Calle Real, cruzar el Guadarrama y buscar el Centro Comercial Canguro. El objetivo es que los vecinos reconozcan las calles y que los jugadores puedan recorrerlas en un mundo nuevo.

**0.2 experimental · objetivo Build 42.22.2**. Verificada en disco. Falta probar carga, navegación, botín, vehículos, guardado y multijugador. Ninguna versión se considera estable.

![Plano generado del área de juego](assets/area.png)

*Vista del terreno generada con KnoxMap. Datos © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. La imagen representa la base geográfica. Las fachadas e interiores se revisan aparte.*

## Jugar en Windows

1. En [Releases](https://github.com/Enrique23f/ColladoVillalba-PZ/releases) descarga **ColladoVillalba-PZ-v0.2.zip** y extrae todo con el juego cerrado. El archivo Source code solo contiene fuentes.
2. Ejecuta **Instalar.bat** o copia la carpeta ColladoVillalba completa en `%USERPROFILE%\Zomboid\mods`. Guarda primero fuera de mods cualquier versión anterior. El BAT lo hace automáticamente.
3. Activa Collado Villalba en Mods, reinicia y elige su región en una **partida nueva**. La 0.1 comparte identificador. No mezcles versiones en un mundo guardado.

[Instalación y restauración](INSTALL.md) · [Recorrido de prueba](docs/PRUEBAS.md). Solo necesitas el juego. El paquete incluye las funciones Lua de KnoxMap para reinicio de botín, cachés y compatibilidad opcional con Spawn Selector.

## Qué cambia en la 0.2

La 0.1 estableció la red viaria, 458 edificios generados y ocho puntos de aparición. La 0.2 ajusta dos edificios sin ampliar el mapa. El porcentaje mide la intersección dividida por la unión de las huellas en planta baja con la referencia seleccionada.

| Edificio | 0.1 | 0.2 |
|---|---:|---:|
| Centro Comercial Canguro | 72,77 % | 96,50 % |
| Estación de Villalba | 56,05 % | 95,49 % |

Los interiores son ficticios. Quedan pendientes los rótulos físicos, la cubierta de la estación y los escalones visuales de las vías diagonales. El terreno es plano. [Auditoría](docs/AUDITORIA_02.md) · [Estado](PROJECT_STATUS.md) · [Versiones](CHANGELOG.md) · [Hoja de ruta](ROADMAP.md).

## Colaborar

¿Conoces el barrio? Abre una incidencia con el tramo de calle, un punto de referencia público y qué debería cambiar. Para edificios sirven fotos propias autorizadas sin personas identificables. Para código, trabaja en un fork y envía un PR a main. [Guía de contribución](CONTRIBUTING.md).

## Desarrollo

Con Python 3.13 y PowerShell puedes ejecutar `python tests/validate.py` y `./tests/install.ps1` sin juego ni generador. Para generar, consulta primero [el entorno de desarrollo](docs/TECNICA.md). Requiere Windows, PowerShell 7, el juego, KnoxMap 1.8.7.7 configurado y las fuentes fechadas. Con la base 0.1 preparada, `./scripts/v02.ps1 all` construye la 0.2 y `./scripts/v02.ps1 check` la valida. Los servicios externos pueden haber cambiado.

| Ruta | Contenido |
|---|---|
| config/ | Área, semillas, perfil villalba.json, pilotos y hashes publicados |
| scripts/ | Generación, GeoEngine, compilación, revisión y empaquetado |
| docs/ | [GeoEngine](docs/GEOENGINE.md), [fuentes](docs/FUENTES_02.md), pruebas y auditoría |
| tests/ y .github/ | Validación independiente, plantillas y CI |
| data/, generated/, compiled/, logs/, backups/ | Entradas y resultados locales excluidos de Git |
| releases/v02/ y dist/ | Mod local y ZIP para GitHub Releases |

Proyecto comunitario no oficial, gratuito y sin afiliación con The Indie Stone. Se combinan OSM, Catastro INSPIRE, PNOA y modelos derivados de LiDAR. [Créditos, condiciones y licencia propia pendiente](LICENSES.md).
