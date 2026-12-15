# Collado Villalba · Project Zomboid 42

**0.2 · revisión arquitectónica local.** Atlas local en logs/v02/Atlas.html · [Auditoría](docs/AUDITORIA_02.md) · [Fuentes y fotos solicitadas](docs/FUENTES_02.md) · [Reproducción](docs/GEOENGINE.md).

El candidato está en releases/v02/ColladoVillalba. El mod instalado sigue en 0.1. Para verificar la 0.2 usa scripts/v02.ps1 check. No se debe instalar encima de una partida existente.

## Base técnica 0.1


Prueba local 0.1 de VillalbaGamers. Estación, tramo de Calle Real y río Guadarrama en 600 × 600 tiles. Las fachadas, plantas e interiores son interpretaciones del generador. Consulta [estado y mediciones](PROJECT_STATUS.md), [pruebas](docs/PRUEBAS.md) y [ampliación](ROADMAP.md).

## Jugar

Con el juego cerrado, el mod debe estar en `%USERPROFILE%\Zomboid\mods\ColladoVillalba`, con 42 y common directamente debajo. Al instalar en otro perfil, copia la carpeta completa desde una versión verificada. Activa Collado Villalba en Mods. Reinicia y crea un mundo nuevo. Nunca uses una partida anterior para probar una regeneración.

## Repetir la prueba en la torre

Desde PowerShell 7 en la raíz del proyecto, con KnoxMap 1.8.7.7 configurado y el juego cerrado, ejecuta cada línea por separado. Generar incluye construcción, compilación e instalación y guarda una copia anterior. Comprueba el espacio de las copias antes de repetir.

```powershell
./scripts/map.ps1 check
./scripts/map.ps1 survey
./scripts/map.ps1 generate
./scripts/map.ps1 validate
```

Para continuar, sustituye generate por buildings, compile o install según la primera fase pendiente. El compilador reutiliza su estado si las entradas siguen siendo válidas. Comprueba logs antes de reintentar. No ejecutes dos procesos sobre el mismo proyecto. Abre la interfaz con el acceso directo KnoxMap o con `./scripts/map.ps1 open`.

La ruta de la aplicación se puede indicar con -Knox. El entorno .venv pertenece a la instalación. En esta torre output es una unión NTFS a generated en SSD. En otra máquina configura esa unión sobre una salida vacía o adapta la ruta de validación. El extracto fechado puede dejar de estar disponible, conserva data/madrid.osm.pbf. [Detalle técnico](docs/TECNICA.md).

## Directorios

- config y scripts contienen los parámetros y el código propio. La fuente original permanece con KnoxMap.
- data conserva el PBF y los cálculos GIS. generated contiene el proyecto WorldEd y sus lotes en lots. compiled se reserva para instantáneas de compilación.
- logs contiene respuestas JSON, tiempos, errores y muestreos. backups conserva versiones locales. tmp aloja la prueba aislada. releases queda reservado a candidatos revisados.

[Licencias y atribución](LICENSES.md). Proyecto local, sin publicación.
