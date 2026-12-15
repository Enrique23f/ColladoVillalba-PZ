# Villalba GeoEngine · arquitectura de la prueba

La capa está dentro del repositorio. Usa osmium, Shapely, PyProj, NumPy, Pillow y el lector de celdas que ya acompañan a la instalación. No se instaló otro entorno. La fuente de KnoxMap permanece sin editar.

## Reproducir en PowerShell 7

Desde la raíz del repositorio, con la salida original de la 0.1 presente, ejecutar `./scripts/v02.ps1 all`. La secuencia completa reutiliza descargas y compila incrementalmente. Para una recompilación íntegra añadir -Fresh. El parámetro -Knox admite otra ruta a la misma versión. Dejar libre el proyecto y no ejecutar dos procesos a la vez.

| Orden | Efecto |
|---|---|
| ./scripts/v02.ps1 sources | Recupera únicamente las respuestas ausentes en data |
| ./scripts/v02.ps1 geo | Valida hashes, analiza GML y crea capas en EPSG:25830 |
| ./scripts/v02.ps1 build | Hace copia de trabajo, reconstruye TBX, modifica PZW y el mapa M de la copia, compila, empaqueta y verifica |
| ./scripts/v02.ps1 check | Comprueba el candidato sin instalarlo |
| ./scripts/v02.ps1 review | Regenera imágenes y atlas a partir de ambas versiones |

Los scripts operan sobre generated/ColladoVillalba y escriben en compiled/v02/ColladoVillalba, releases/v02/ColladoVillalba y logs/v02. El mod conserva ID ColladoVillalba. Mantener una única versión por perfil. Para una prueba futura copiar la carpeta de releases/v02 dentro de mods de un perfil nuevo, nunca sobre la partida actual. No cargar una partida de la 0.1. La carpeta de copias backups/v01 contiene generated y mods. Los respaldos posteriores de la 0.2 quedan fechados. La rama main conserva la base en el primer commit público. No ejecutar el antiguo map.ps1 generate para revisar la 0.2 porque instala la versión anterior.

Los originales descargados se conservan localmente y están excluidos de Git. Una fuente pública actualizada puede variar. config/snapshot02.json controla los hashes de los insumos usados. El proceso se detiene si cambian. Archivar el paquete de datos antes de evaluar otra edición oficial. Las vistas 0.1 ya existentes se reutilizan para comparar con la misma referencia.

## Datos

El archivo ATOM incluye Building, BuildingPart, OtherConstruction y metadatos. Se leen solo los dos primeros por streaming. En esta edición las superficies usan gml:Surface, PolygonPatch, anillo exterior y eventuales interiores con posList XY. El lector controla CRS, repara polígonos y agrupa fragmentos de una misma entidad. Se retienen los parches cuya envolvente toca el área. Las geometrías de borde no representan necesariamente el edificio catastral completo.

Se obtuvieron 422 registros de edificios y 1.548 de partes. data/bu.geojson incluye fecha de construcción, uso, número de viviendas, superficie oficial grossFloorArea en value y precisión horizontal declarada cuando figuran. data/parts.geojson conserva los niveles sobre y bajo rasante y heightBelowGround. Los atributos sin contenido permanecen vacíos. La referencia de cada cuerpo proviene de localId. La precisión horizontal declarada de 0,1 m en los dos edificios no garantiza que fotos, OSM o la retícula coincidan a esa escala.

data/registry.geojson incluye 526 claves únicas de las huellas de origen. El registro no equivale al número de TBX. Se emplea STRtree, solape superior a 1 m², IoU, fracción cubierta, distancia de centroides y atributos para revisión. La asignación automática pide IoU ≥ 0,55 y que el segundo candidato cubra menos del 20 %. Se retiran enlaces múltiples ambiguos. Quedaron 392 enlaces únicos iniciales y 393 tras identificar el conjunto de la estación. data/overlaps.json conserva las siete parejas OSM con solape superior a 1 m². No se fusionan por proximidad. La normalización de niveles y superficies de los dos pilotos se realiza por unión de partes. Para el resto se mantiene la resolución de conflictos original de KnoxMap.

Los valores VERIFIED describen lo que declara una fuente o la existencia de una selección explícita. ESTIMATED cubre el enlace espacial, los colores y alturas inferidos. PROCEDURAL identifica la plantilla jugable. UNKNOWN conserva ausencias. El número de niveles etiquetado en OSM se conserva incluso cuando hay un desglose catastral más útil. No se sobrescribe. El perfil config/villalba.json propone categorías para 434 huellas y deja 92 sin asignar. El material y los componentes son candidatos que requieren revisión. No se ha aplicado un estilo general a los otros 456 edificios.

## Integración persistente

KnoxMap hace terreno y construcción base. Antes de generar la arquitectura específica se calculan geometrías y atributos. Después se sustituyen únicamente los dos TBX y el sótano del Canguro en una copia, antes de compilar. El proyecto fuente conserva el resto. config/pilots.json identifica cada edificio por ID OSM y partes, con anclaje métrico, nombre de contraste y tamaño de plantilla. El CSV base se busca por nombre único verificado contra la entidad, sin depender de un ordinal de salida. Si desaparece la entidad, su nombre es ambiguo, la huella no cabe, cambia el CRS o invade a un vecino, el proceso falla. Una futura ampliación necesita recalcular el proyector, reextraer datos, revisar anclajes y actualizar los controles de área y celdas. Las reglas por ID y las plantillas se conservan. Tras actualizar KnoxMap comprobar compatibilidad de las clases internas antes de usarlo.

El constructor usa Plan, Room, Building y render_tbx con máscaras por planta. Los locales se admiten solo si queda circulación conectada. Se reservan los tramos de escalera y se contrasta el resultado compilado. Se retira la escalera mecánica procedural anterior de la escena y se conservan los ocho puntos de inicio. Se actualizan placements, worldmap.xml y worldmap-annotations.lua antes de escribir worldmap.xml.bin. El CSV diferencia station de shop. La caché original, el censo, la previsualización del terreno y el informe de layout generados por KnoxMap son auxiliares de la 0.1 y no reflejan las plantillas. Para evaluar, usar los lotes, el atlas y logs/metrics02.json. Los renders de detalle usan otra escala de cámara. Los esquemas girados proceden del volumen de cada TBX y no incluyen mobiliario.

KnoxMap ofrece Change what is here para remodelar la fuente, edición WorldEd/BuildingEd y Hand-built buildings con intercambio .knoxbuilding.json. web/presets.py activa los modelos por tipo. Cambiar todas las tiendas o centros a la vez sería demasiado amplio. Por ello se usa una sustitución específica y regenerable. Aplicar una edición permanente en config y scripts/pilots.py. Las ediciones directas a compiled no se reaplican, aunque quedan respaldadas. El paquete local no necesita tiles de terceros.

## Siguiente iteración

Para añadir letras de fachada, investigar un atlas dibujado desde cero, sprites con perspectivas N/W y estados de iluminación, definición de tiles y empaquetado con las herramientas B42. Validar identificadores, transparencia, oclusión, zoom y carga en partida limpia. No se incorporó un pack sin verificar. La opción de bajo coste actual son nombres en M y el catálogo base. Priorizar fotos autorizadas antes de definir perfiles de granito, persianas y balcones.

En ampliaciones, separar las candidatas automáticas de las correcciones manuales, versionar cada fuente, medir por bloques, limitar workers y probar los bordes. El cambio en la escala del mapa requiere una decisión de diseño. Mantener un metro por tile mientras se revisan los pilotos.
