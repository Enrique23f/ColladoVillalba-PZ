# Mini Alpha 1 — El último tren (en desarrollo, rama `feature/mini-alpha-1`)

Estado: **compilado y probado parcialmente en el juego; no publicado.** Pendiente de una segunda prueba después de las correcciones.

## Mapa ampliado
- Encuadre de la captura satelital georreferenciado con OSM: Planetocio, Hospital General, Carrefour, Peñacovacha y Alpedrete.
  Extensión de la captura: 40.61099–40.66523 N, −4.04241 a −3.94037 O.
- Proyección KnoxMap (UTM 30N), a 1 m por casilla: **8700 × 6600 m (57,4 km²)**. Son 29 × 22 celdas de edición y 884 celdas B42 compiladas.
  Bbox: `config/mini01.json` (S 40.6107663, O −4.0424956, N 40.6683055, E −3.9405798).
- **Alineación con 0.2.x:** el bbox se resolvió para que el mapa 0.2 caiga exactamente en las celdas de edición (9..10, 14..15). El desplazamiento es (+2700, +4200) casillas.
  `scripts/mini01.py` trasplanta sin cambios los lotes, objetos e imágenes del núcleo 0.2.2: Canguro con Villalba Architecture Tiles, estación, fuente y arbolado.
- Generación reanudable por fases:
  - `CV_CONFIG=mini01.json CV_PHASES=1 python scripts/pipeline.py generate` (3 min);
  - después `CV_PHASES=2 ... buildings` (12 min, 19 543 edificios);
  - después `python scripts/mini01.py` (fusión, compilación en 2 min y empaquetado).
  La salida va a `compiled/mini01` y `releases/mini01`, que no se versionan. El mod instalado no se toca.

## Refugio de la estación (módulo `ColladoVillalbaHistoria`, 0.4.0-alpha.1)
- **Perímetro:** sigue el contorno rojo dibujado por el propietario: 16 vértices en `CVH_Config.lua`, medidos en el marco 0.2 y desplazados con `CVH.OFFSET`.
  Barreras militares sólidas continuas, cerradas en las esquinas diagonales; estacas por fuera; tres accesos con bloques de hormigón, señal y foco.
- **Zombis:** se eliminan los que aparecen, migran o reaparecen dentro del polígono. La zona es no-PvP en servidor. No hay alarma de edificio dentro del refugio.
- **Spawn:** en el andén junto a las vías, fuera del vestíbulo. Introducción breve.
- **Misión:** desactivada (`CVH.MISSIONS_ENABLED = false`); el código se conserva.
- **Campamento** en la plaza (zona naranja): calles de tiendas, mercado con puestos y cajas, cocina comunitaria, zona médica, radio, almacén, zona de descanso y farolas con luz real.
- **Guardias** (puntos verdes): puestos con sacos terreros, foco y caja. Son marcadores de posición: no hay NPC en B42 sin mods externos.
- **Vestíbulo:** rejilla de luces cálidas.

## Prueba en el juego (perfil aislado, B42.23, `-safemode`, mundo nuevo)
Capturas en `logs/mini01` (no versionadas).

| Comprobación | Resultado |
|---|---|
| Carga del mapa ampliado y mapa completo | OK (Alpedrete y Villalba en el mapa del juego) |
| Spawn junto al andén | OK (2935,4756) |
| Introducción | OK |
| Zombis dentro tras cargar | 0 (69 eliminados al cargar) |
| Campamento, guardias, barreras HESCO | Visibles |
| Hospital, Alpedrete, bosque, centro, estación de noche | Cargan; zombis fuera |
| Rendimiento | 44–60 FPS |
| Errores Lua del módulo | 0 |
| Auditoría del perímetro | **Fallaba:** postes cada 6 casillas no bloqueaban → corregido (barrera continua); sin volver a probar |
| Alarma nocturna en la estación y poca luz | **Fallaba** → corregido; sin volver a probar |

## Limitaciones conocidas
- **Valla:** los puestos de guardia y los bloques de los accesos sustituyen algunas casillas de barrera por piezas que se pueden saltar. Se ha corregido en `feature/station-onboarding` y se ha verificado con la prueba Lua.
- 82 casillas del perímetro caen dentro de edificios y se dejan a sus muros. Sin comprobar que cierren por completo, sobre todo en el bloque de Maximino Idígoras y en el lateral este.
- **Estacas:** son vallas de palos de una sola orientación, no pinchos reales.
- **Sin tren estacionado:** B42 no tiene vagones como objeto.
- **Sin torres de vigilancia:** no hay sprites vanilla.
- La estación sigue con la arquitectura de la 0.2.1, sin la reconstrucción completa según fotos.
- La hoja Villalba Architecture Tiles de `tiles/media` se genera en local con rótulos reales. Antes de publicar hay que regenerarla sin `brands_private.py`.
