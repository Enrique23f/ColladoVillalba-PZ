## 0.4.0-alpha.1 · 18/12/2026 · Mini Alpha 1 experimental

- **Probado en el juego** antes de las últimas correcciones: carga del mapa ampliado y del mapa completo, spawn en el andén, introducción, 0 zombis dentro del refugio, campamento, guardias, hospital, Alpedrete y monte, 44-60 FPS, sin errores Lua del módulo.
- **Corregido sin probar:** huecos en los postes del perímetro, alarma nocturna en la estación, luz del vestíbulo.
- **Defecto conocido (encontrado después, corregido en `feature/station-onboarding`):** los puestos de guardia y los bloques de los accesos ocupan algunas casillas del contorno con sacos y bloques que se pueden saltar. No son barreras, así que la valla no queda totalmente cerrada. Dentro, los zombis se siguen eliminando.
- **Sin probar:** 82 tramos del perímetro dentro de edificios, colisiones de vehículos y carreteras largas, servidor dedicado, rendimiento con hordas.
- Probado: empaquetado e instalación desde el ZIP en un perfil temporal.

## 0.3.0-alpha · 17/12/2026 · alpha

- **Probado en el juego** (perfil aislado, B42.23, `-safemode`): carga del mapa y de la hoja de tiles, spawn en la estación, limpieza de zombis en el refugio (64 eliminados), colocación de 142 objetos e introducción.
- **Sin probar:** colisión de las barreras, aviso de misión completada, servidor dedicado, rendimiento con hordas, día y noche en el Canguro.
- **Limitaciones:** rótulos cortados por profundidad, fachada escalonada, 24 huecos en el perímetro, pantalla de región aún visible. En el equipo de pruebas el mundo solo se dibuja con `-safemode`.

## 0.2.2-alpha · alpha con defectos visuales conocidos

Rótulos del Canguro cortados por profundidad y fachada escalonada. Objetivo visual: docs/img/objetivo-canguro-isometrico.jpg.

## 0.2.1 · candidato de desarrollo

[Informe y lista de comprobación](docs/REFINADO_021.md). Los tres hitos están compilados y revisados en render. Solo cambian dos lotpacks. Pendiente comprobar accesos, agua y rendimiento en un mundo nuevo. No instalado ni publicado.

# Estado · 0.2 arquitectónica

Candidato experimental compilado y verificado en disco. Pendiente de partida limpia. Área sin ampliar. Ver [informe 0.2](docs/AUDITORIA_02.md) y Atlas local en logs/v02/Atlas.html.

# Informe de la 0.1 · 14 de diciembre de 2026

**Instalada y comprobada en disco. Jugabilidad pendiente.** Build de referencia 42.22.2. [Instalación y auditoría](docs/TECNICA.md) · [Prueba de juego](docs/PRUEBAS.md).

## Resultado medido

| Concepto | Resultado |
|---|---|
| Área | 600 × 600 m, 0,36 km², origen 0,0, 1 m/tile |
| Parámetros | City, semilla 28400, bosque 141226, norte UTM, sin enderezado, trazado OSM, ajuste Smart 14°, standalone |
| Cartografía | 1.582 elementos leídos, 526 huellas antes del ajuste, 123 descartadas, algunas hileras subdivididas |
| Edificación | 458 edificios, 400 con alturas OSM, 241 bloques de apartamentos, 123 casas, 32 tiendas y un centro comercial |
| Interiores simulados | 15.040 habitaciones y 127.713 elementos de mobiliario |
| Compilación | 4 celdas de editor, 9 celdas B42, 0 fallidas. Los 27 archivos de celdas coinciden byte a byte con la instalación |
| Mapa y zonas | 98 entradas de calles con nombre, incluida Calle Real, 13 etiquetas, 814 elementos del mapa binario, 225 zonas de aparcamiento y 4 urbanas |
| Zombis | Densidad positiva en 83 % de bloques, máximo configurado 10. Pendiente equilibrar en partida |
| Archivos | 565/565 TBX válidos incluyendo sótanos y elementos auxiliares, 0/753 tramos con pared atravesada, 0/81.780 tiles de tejado sin apoyo según tbx_stats |
| Espacio | Generado 79,68 MiB incluyendo lotes 15,89 MiB. Mod 17,50 MiB. PBF 82,15 MiB. Las copias ocupan espacio adicional |

La serie logs/20261214-144711 midió 2,55 s de terreno con caché, 40,95 s de edificios, 8,03 s de compilación y 0,48 s de instalación. Sin caché OSM local tardó 12,40 s en una ejecución anterior. La instalación definitiva con filtrado de puntos tardó 1,29 s aparte, con copia e inicio de proceso unos 13 s. Pico observado de 577 MiB en la serie final y 1.190 MiB en la primera con mayor paralelismo. Muestreo cada medio segundo de conjuntos de trabajo de Python y compiladores, puede contar páginas compartidas y omitir picos breves. CPU acumulada de procesos presentes en cada muestra, no sumar la columna.

## Incidencias y alcance

- Corregidos el redondeo inicial de UTM, la comprobación de celdas 300/256, las dependencias inesperadas de Erika y Melos y el aviso de habitaciones sin entrada de la estación. El ajuste a 14° afecta al encaje de edificios. Los nombres de comercios y sus usos no son exhaustivos. La estación usa un interior comercial y las vías se ven escalonadas.
- Tres edificios de cinco plantas sin ascensor, identificadores 0014, 0302 y 0384. Revisar a pie. No se requieren paquetes de tiles. El script evita apariciones sobre muebles y junto al borde. Las ocho posiciones tienen solo suelo interior, al menos dos casillas contiguas libres y margen de 32 tiles. No se ha probado su navegación.
- Las imágenes logs/estacion.png y logs/canguro.png proceden de tools/render_lots.py leyendo los lotes. La primera muestra la planta baja. No son capturas de partida.
- El juego se inició en un perfil temporal. Se cerró con Quitar y el log confirmó GameThread exited. No se aceptaron condiciones en nombre del usuario. Llegó a 4,19 GiB de RAM del proceso y menos de 400 MiB disponibles de memoria virtual del sistema. El registro contiene errores de fuentes y saneamiento de nombres del juego antes de cargar el mod. No permite evaluar errores del mapa.
- Pendientes menú, selección, carga, accesibilidad, circulación, vehículos, zombis, botín, mapa M, FPS y persistencia. Sin pruebas de servidor. Ningún contenido publicado.
