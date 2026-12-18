# Estación y onboarding (rama `feature/station-onboarding`, módulo 0.4.1-dev)

Estado: **implementado y probado fuera del juego** (pruebas Lua con lupa y render de plano). **No se ha probado en Project Zomboid.**
No se fusiona hasta que pase la prueba en el juego.

## Qué cambia
- **Andén y plaza:** al cargar, las casillas de césped dentro del refugio se pavimentan:
  - adoquín en la plaza (`floors_exterior_tilesandstone_01_4`);
  - losas en el andén principal (`_01_0`), que son las 5 casillas al norte de la primera vía.

  Los árboles conservan su césped y el balasto junto a la vía no se toca. La línea de la vía (`CVH.RAIL_TOP`) se mide sobre el BMP del mapa base.
- **Andén:** bancos y farolas a lo largo del vestíbulo. El spawn queda en el andén (235,550 en el marco 0.2), a 3 casillas del borde. Las puertas del vestíbulo no se tocan.
- **Perímetro:**
  - **Huecos reales encontrados por la prueba Lua y corregidos:**
    - los puestos de guardia y los bloques de los accesos sustituían tramos de barrera (en B42 solo la barrera militar es sólida: sacos, bloques de hormigón y estacas se pueden saltar);
    - el acceso norte no estaba sobre el contorno.
  - Ahora la valla es un solo anillo continuo de barreras con tres aberturas. Los puestos de guardia quedan 2 casillas hacia dentro.
  - **Los 82 tramos dentro de edificios:** el edificio cierra con sus muros, y en esas casillas (±1) las puertas se cierran con llave y las ventanas se refuerzan con chapa (`IsoBarricade`). Además, los zombis que entran en el polígono se eliminan, de modo que el cierre no depende solo de la geometría.
- **Luz 24 h:** una luz cada 8 casillas en todo el exterior del refugio, más rejilla interior en el vestíbulo, el andén, los accesos y los puestos. Son luces del módulo (`IsoLightSource`), independientes de la red eléctrica. La alarma de edificios dentro del refugio sigue desactivada. Fuera del refugio, todo vanilla.
- **Onboarding (modo historia, `CVH.ONBOARDING`):**
  - punto de bienvenida en el andén, junto al spawn: mesa, radio, señal y foco, en lugar del NPC;
  - menú contextual «Hablar con la coordinadora del refugio»: diálogo tutorial, **kit básico una sola vez** por personaje (mochila, agua, judías, patatas, vendas, cerillas, linterna, pila, cuaderno y lápiz) y **desbloqueo del mapa**;
  - antes de hablar, M muestra un aviso y no abre el mapa (envuelve `ISWorldMap.IsAllowed` y `ToggleWorldMap`);
  - el mapa se completa al explorar (vanilla);
  - en multijugador, el servidor entrega el kit y guarda quién lo recibió (`ModData CVHKits`).
- **Sandbox sin narrativa:** activar solo `ColladoVillalba`, o `CVH.ONBOARDING = false`.

## Pruebas
- `python tests/lua_layout.py [--render plano.png]` ejecuta el Lua real del módulo con stubs. Comprueba:
  - sintaxis de todos los archivos;
  - valla como anillo 4-conexo con aberturas solo en los accesos;
  - puestos dentro;
  - spawn y bienvenida en el andén y cerca entre sí;
  - kit sin duplicados;
  - luz a ≤ 7 casillas en todo el refugio.

  Resultado: 1066 objetos, 683 barreras, 17 casillas de abertura y 380 luces. Se ejecuta en la CI.
- Render externo del plano: `logs/mini01/plano-refugio.png` (no versionado). **No es una captura del juego.**
- **Pendiente en el juego:**
  - aspecto del pavimento;
  - que el cambio de suelo se vea en multijugador;
  - barricadas de ventanas (la firma `AddBarricadeToObject(obj, bool)` está sin verificar y va protegida con `pcall`);
  - menú contextual, kit y bloqueo del mapa y del minimapa;
  - rendimiento con 380 luces.

## Investigación (18/12/2026)
- **NPC:**
  - [Bandits](https://steamcommunity.com/sharedfiles/filedetails/?id=3268487204) es el mod NPC de referencia en B42 (B42.20+, un jugador y multijugador) y la base de otros, como Week One.
  - Tiene NPC amistosos básicos. No se ha confirmado que tenga guardias estáticos como función propia.
  - [Knox Event Expanded](https://steamcommunity.com/sharedfiles/filedetails/?id=3397396843) es otra opción, compatible con Bandits según su página.
  - Superb Survivors no funciona en multijugador.
  - **Decisión:** las posiciones de guardias y de la coordinadora quedan preparadas (`CVH.POSTS`, `CVH.WELCOME`) para una dependencia opcional de Bandits. Antes hay que revisar su licencia y su API, y probarlo en el juego.
- **Ferrocarril:**
  - Hay mods B42 de [Monorails](https://top-mods.com/mods/project-zomboid/car/16576-b42-monorails.html) y Railroader. Según la página de Monorails, el juego base tiene vagones en Ekron.
  - **Siguiente paso:** identificar esos sprites y colocar un tren estacionado, antes de crear tiles propios.
- **Marquesinas:** no hay pieza vanilla adecuada; se harán como tiles propios de Villalba Architecture Tiles, cuando la técnica de profundidad esté validada en el juego.
- **Reconstrucción de la estación (volumetría, fachada y pasarela):** pendiente. Requiere rehacer el lote del edificio con fotos, Catastro y PNOA, y no se hará hasta validar en el juego la base actual.

## Diagnóstico del 18/12/2026: «no aparece el mapa ampliado» y «sigue el selector de región»
- **Mapa:** en el perfil del jugador seguía instalada la **0.2**: 9 celdas `.lotheader` y sin `ColladoVillalbaHistoria`. La v0.4.0-alpha.1 no se había instalado. No había copias duplicadas en `mods` ni en Workshop.
  **Corregido:** se ha instalado el ZIP de la release con su instalador, tras verificar el SHA-256. Ahora hay 884 celdas, los dos mods están verificados y la 0.2 queda en `Zomboid\ColladoVillalba-backups`. No se han tocado las partidas.
  Hay que activar **Collado Villalba (Historia)** en Mods y crear un mundo nuevo: `default.txt` solo tenía activo el mapa base.
- **Selector de región:** B42 muestra siempre `MapSpawnSelect` al crear un mundo (`NewGameScreen`: `createWorld or hasChoices()`), porque en esa pantalla también se eligen el nombre del mundo y la semilla. Además, lista las regiones de todos los mapas activos. La Mini Alpha 1 no lo trataba.
  **Corregido en esta rama** (`CVH_SkipRegion.lua`): con el módulo de historia activo, la pantalla elige la región «Collado Villalba» y avanza sola, una vez por partida nueva. Si se pulsa Atrás en la pantalla siguiente se vuelve a ver la vanilla. Si no encuentra la región o falla, se queda la pantalla vanilla.
  Sin el módulo de historia (sandbox), todo sigue siendo vanilla. El spawn en el andén lo hace `CVH_Spawn` (`OnNewGame`).
  Cubierto por `tests/lua_layout.py`, que simula el salto, el Atrás, una nueva partida y la carga de un guardado. **Sin probar en el juego.**

## Estación y recorrido de llegada (18/12/2026, sin probar en el juego)
- **Geometría real:** el vestíbulo es el edificio 0183 del mapa 0.2, girado 14° (`ColladoVillalba_0183.tbx`). Su huella está en `CVH.STATION_SPANS`/`STATION_HOLES` y el test la compara casilla a casilla con el TBX cuando está compilado.
  La cara suroeste da a las vías, con la puerta del andén en 226,543; la cara noroeste da a la plaza, con la puerta en 231,525.
- **Recorrido:** spawn en el andén (224,547), fuera del edificio, a 3 casillas del balasto y a 4 de la puerta → vestíbulo → mesa de bienvenida con la coordinadora (231,537) → puerta de la plaza → campamento.
  Las puertas del vestíbulo se abren siempre, sin llave; cada puerta tiene foco y señal. El test comprueba el recorrido.
- **Marquesina:** toldos vanilla (`walls_decoration_01_68/70`, Facing S) en las casillas exteriores pegadas a la cara sur del vestíbulo, en toda su longitud. **Sin verificar** su orientación ni su profundidad en el juego. Si no sirven, se hará un tile propio.
- **Guardias y coordinadora:** maniquíes vanilla vestidos (`media/scripts/CVH_mannequins.txt`):
  - guardias con `ArmyCamoGreen` en los 9 puestos;
  - coordinadora con `ArmyInstructor`.

  Son marcadores estáticos sin IA, a la espera de la decisión sobre Bandits. Los jugadores pueden cogerlos como muebles, una limitación conocida.
- **Cristales:** las ventanas rotas de los edificios del refugio se reparan al cargar, excepto en los tramos del perímetro, que van con chapa.
- **Mapa progresivo:** al hablar con la coordinadora se revela solo el refugio en el mapa (`WorldMapVisited:setKnownInSquares`); el resto se descubre al explorar, como en vanilla.
- **Visibilidad:** luces permanentes del módulo dentro y fuera. Las «sombras negras» son el cono de visión y la oscuridad de las zonas no vistas, mecánicas vanilla globales que no se tocan (pedido explícito). Tampoco se modifica el clima.
- **Tren estacionado:** no hay sprites de vagones en las definiciones de tiles de B42.23 (búsqueda por nombre y por `CustomName`). Queda como tile propio pendiente.
- **Reconstrucción de la volumetría, la fachada, la cubierta y la pasarela:** no se ha hecho. Exige rehacer el lote del edificio y recompilar el mapa, y conviene validar antes en el juego la técnica de profundidad de los tiles propios (issue #2).
- **Render externo:** `logs/mini01/plano-refugio.png` y `plano-refugio-estacion.png`. Son planos, no capturas del juego.
- **Instalación de desarrollo:** el módulo de esta rama está instalado en el perfil del jugador sobre la Mini Alpha 1, y los dos mods están activados en `mods/default.txt`. La versión pública del módulo queda en `ColladoVillalba-backups`.

## Prueba en el juego (18/12/2026, perfil aislado PZ022, mundo nuevo)

Build 42.23, `-safemode -debug`, mapa de 884 celdas y módulo Historia 0.4.1-dev. Capturas reales en `docs/img/onboarding/`.

| Comprobación | Resultado |
|---|---|
| Pantalla «Seleccionar mundo» | Se saltaba solo la de región; aparecía la de mundo (hay dos grupos de mapas). Corregido: también se salta. Probado. |
| Pantalla de región | Se salta. Probado. |
| Spawn | 2924,4747, sobre el andén pavimentado, junto a las vías. Probado. |
| Mapa antes de la bienvenida | Bloqueado (M no abre nada). Probado. |
| Puertas andén y plaza | Abiertas, transitables. Probado andando. |
| Bienvenida | Menú contextual real del juego sobre la mesa (abierto por el script de prueba, porque el clic derecho simulado no llega al juego) con la opción «Hablar con la coordinadora del refugio», pulsada con el ratón. Diálogo correcto; kit una sola vez (8→18 objetos); después la opción desaparece. M abre el mapa centrado en la Plaza de la Estación y el minimapa muestra el refugio. Probado. |
| Maniquíes | Salían blancos: el `outfit` del script no viste un maniquí colocado. Corregido con prendas reales (`CVH.WARDROBE`). Probado: guardias con camuflaje y coordinadora de verde. |
| Perímetro | Auditoría en 9 paradas: 0 huecos. |
| Zombis dentro | 0 tras cargar y durante el recorrido. |
| Marquesinas | 36 colocadas en la fachada del andén. Se ven bien orientadas. |
| Noche | Andén, vestíbulo y plaza iluminados; sin alarma. |
| Consola | Sin errores del mod; solo avisos del juego base. |

Limitaciones vistas: lo que el personaje aún no ha visto sale negro (niebla de visión del juego base, sin cambios); los maniquíes siguen siendo maniquíes, sin animación.
