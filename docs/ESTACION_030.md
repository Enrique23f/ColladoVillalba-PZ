# 0.3.0 · El último tren (en desarrollo)

Rama `feature/estacion-safezone`. Módulo separable `modules/ColladoVillalbaHistoria` (id `ColladoVillalbaHistoria`, requiere `ColladoVillalba`). El mapa base no cambia: sin el módulo, la jugabilidad es vanilla.

## Qué hace
| Pieza | Implementación | Prueba en el juego (17-12-2026, perfil aislado, `-safemode`) |
|---|---|---|
| Spawn fijo | `OnNewGame` lleva a todo personaje nuevo a la estación (234,532). | OK: aparece en el vestíbulo. |
| Sin selector | El mapa solo ofrece una región. El punto lo fija el módulo. | OK. Sigue apareciendo la pantalla de región, pero con una sola opción (issue). |
| Refugio | Rectángulo 212–254 × 510–544. `OnZombieUpdate` elimina cualquier zombi dentro. | OK: 64 zombis eliminados al cargar y ninguno dentro. |
| Perímetro | Barreras militares vanilla (`fencing_01_96/97`) con postes y accesos norte y este, colocadas al cargar cada casilla, una sola vez. | 142 objetos colocados. Se saltan 24 casillas ocupadas, que dejan huecos (issue). El acceso norte deja pasar. Colisión de las barreras sin verificar. |
| Campamento | Tiendas, cajas, zona médica (botiquín y camas), radio improvisada, hoguera y farolas. | Visible: [juego-030-refugio.jpg](img/juego-030-refugio.jpg). |
| Narrativa | Ventana de introducción y primera misión (mochila, tres alimentos y un arma). Comprobación cada diez minutos de juego. | La introducción se ve con tildes (bytes UTF-8 escapados en Lua). El aviso de misión completada no se ha probado. |
| Multijugador | Zona no PvP (`NonPvpZone`) al arrancar el servidor. La colocación y la limpieza de zombis solo corren en el servidor. | Sin probar en servidor. |

## Aprendizajes
- Un módulo **no debe** incluir `media/maps/<mapa>/`: tapa la carpeta del mapa base y el juego carga terreno vanilla. El spawn se fija con Lua.
- Las cadenas Lua con tildes deben ir como `\195\173` dentro de comillas, no en `[[ ]]`.
- En este equipo hay que probar con `-safemode`, con `-cachedir` en el perfil aislado.

## Pendiente (issues)
NPC de bienvenida, persistencia global del servidor, antigriefing y safehouse, selector omitido del todo, huecos del perímetro, colisión de barreras, estación y plaza fieles a fotos, Catastro y PNOA, iluminación diurna y nocturna, y traducción por archivos.
