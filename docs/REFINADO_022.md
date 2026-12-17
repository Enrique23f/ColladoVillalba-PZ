# 0.2.2 · Canguro con Villalba Architecture Tiles (en desarrollo)

Candidato local sobre la 0.2.1 (feature/refinado-021). Checkpoint previo: cce953b. Mismo recorte, semilla e ID de mod. El instalador público sigue fijado a la 0.2. **No está terminada.**

## Villalba Architecture Tiles
Hoja propia `villalba_architecture_01` (tiles/build_tiles.py), empaquetada como `VillalbaArchitectureTiles.pack` + `.tiles` (tiledef 4637) dentro del propio mod. El lector y escritor de formatos `tdef`/`PZPK` v1 (tiles/pzformats.py) se ha verificado leyendo Erika's Tiles.
- La fachada de la Calle Real es un escalonado a 45° (x+y≈74 local) que en isométrico se ve horizontal. Los rótulos se dibujan en plano de pantalla y se cortan en columnas de 128 px, una por casilla en la línea exterior (diagonales x−y impares). Un desfase de 32 px por casilla mantiene el rótulo recto.
- Rótulo principal «CANGURO CENTRO COMERCIAL» con el canguro naranja (z1–z2, esquina de la glorieta). Rótulos de planta baja: ORENES, CANGURO, DAPHNE y GRETA ×2.
- Climatizador de cubierta propio (los industry_02 vanilla se leían como armarios naranjas).
- Propiedades mínimas (`CustomName=Sign`): sin colisión ni contenedor. La jugabilidad sigue siendo vanilla.

## Piezas vanilla añadidas
Toldos claros continuos, 4 farolas `lighting_outdoor_01_8`, 2 papeleras `trashcontainers_01_26`, 10 tramos de barandilla `fixtures_railings_01_112` en el bordillo y rejillas `industry_02_4` en cubierta. Las colocaciones de la Calle Real van dentro del TBX del Canguro, porque el compilador descarta los lotes solapados.

## Columnas y paneles
El escalonado de la fachada ya forma machones beige alternos de luz y sombra. La columna-sprite añadida chocaba con los rótulos y se ha desactivado (`PILASTERS = []`). Se puede reactivar con otro reparto de rótulos.

## Paquetes comunitarios
Erika's Tiles (Workshop 3346506593) y Melos Tiles (2879745353) ya están instalados y KnoxMap los admite como dependencia `require=`. Para rótulos con nombres reales no aportan nada: sus rótulos son de marcas ficticias estadounidenses. Licencias: son objetos de Workshop sin permiso explícito de redistribución. Solo se usarían como dependencia, nunca copiados. Pendiente de verificar en sus páginas.

## Nombres comerciales
El propietario del proyecto autorizó el 16-12-2026 reproducir los nombres y el logotipo reales de los comercios **solo en el prototipo local**. Esos recursos viven en `tiles/brands_private.py`, que no se versiona. La versión pública usa rótulos genéricos. No hay autorización de los titulares para redistribuirlos. Antes de cualquier publicación hay que pedir permiso o sustituirlos. El logotipo es un dibujo propio aproximado, no una copia del original. El color del panel de DAPHNE es aproximado.

## Verificación
- check022 sin errores. Salas y puertas iguales a la 0.2. Casillas cambiadas: Canguro 607, estación 855 y glorieta 137.
- Vistas en logs/v022: canguro, fachada, esquina, plaza, estacion y fuente, con Comparativa.html.
- Para los renders se copia el PNG de la hoja en `vendor/PZMappingTools/Tiles/2x` de KnoxMap (solo se añade un archivo).
- Prueba en juego: se preparó un perfil aislado `tmp/PZ022` (`-nosteam -debug -cachedir`, con el mod 0.2.2 y default.txt). El juego se quedó en la pantalla de condiciones del servicio, que debe aceptar el propietario. **Sin prueba en juego**: falta comprobar que el pack carga, que no faltan texturas, la profundidad B42 (no hay depthmaps propios), las colisiones y las puertas.

## Revisión visual pendiente
- El logotipo es legible pero esquemático frente a la referencia.
- Las barandillas en diente de sierra no son continuas.
- La rotonda y las vistas desde la glorieta no se han comparado aún con las fotos.

## Iteración 2 (16-12-2026)
- **Prueba en el juego, perfil aislado tmp/PZ022** (`-nosteam -debug -cachedir`): El propietario aceptó las condiciones. El mod aparece y se activa, y el registro confirma `texturepack: loading VillalbaArchitectureTiles` sin errores propios (los ERROR del registro son del juego base: fuentes y FluidContainer). Al crear el mundo (Mundo abierto, Collado Villalba, sin zombis) el juego dejó de responder cargando. La RAM libre del sistema cayó a 0 de 15,2 GB y, con el juego cerrado, solo quedaban 539 MB. Se cerró el proceso de prueba. Registro local (no versionado) en logs/v022/console-prueba1.txt. **No hay capturas reales del juego todavía.** Hace falta liberar memoria (cerrar aplicaciones o revisar qué consume la RAM) y repetir.
- Pendiente de esa prueba: rótulos en el juego, profundidad y oclusión, zoom, día y noche, colisiones, puertas, escaleras, interiores y rendimiento.
- **Refinado (renders externos, no capturas del juego):** piel continua de fachada con machones y pretil, rótulo principal completo, marquesina propia (sustituye el sofito oscuro de z1), barandilla continua como sprite y ORENES en las diagonales 9–11. Canguro: 652 casillas cambiadas. check022 sin errores.
- **Limitaciones:** el lateral hacia la glorieta sigue escalonado (queda de canto en la vista). La piel está en casillas exteriores de z1–z2 y podría tapar al jugador en esas plantas cuando se recorte la vista (comprobar en el juego). La barandilla propia no tiene colisión.
- Sistema documentado en [tiles/README.md](../tiles/README.md).

## Cierre 0.2.2-alpha (17-12-2026): defectos visuales conocidos

Versión **0.2.2-alpha**: jugable, con defectos visuales conocidos. El Canguro no está terminado.

Objetivo visual definitivo: `docs/img/objetivo-canguro-isometrico.jpg`. Solo está en la copia local, porque contiene logotipos de terceros.
Prueba real en el juego (perfil aislado PZ022, mundo nuevo, B42.23): `docs/img/juego-022-canguro.jpg`. Solo está en la copia local, porque contiene rótulos reales.

Resultado de la prueba:
- La hoja Villalba Architecture Tiles **carga y se dibuja** (pack + tiledef 4637 + `tileDepthTextureAssignments.txt`), sin errores propios en el registro.
- En este equipo el juego solo dibuja el mundo con `-safemode` (modo compatibilidad de Steam). Sin él, la pantalla queda negra con o sin el mod, porque el hilo de render sigue vivo pero no pinta nada. No es un fallo del mapa.
- **Profundidad y oclusión:** los machones de pared vanilla del escalonado tapan una columna de cada dos de los sprites en plano de pantalla. Los rótulos se ven cortados («CE TRO OM RCI L», «DAP E», «GR A»). Ni alinear todas las columnas en una sola línea ni adelantarlas lo ha resuelto todavía. La causa probable es la textura de profundidad prestada (`signs_one-off_02_274`, de rótulo de pared), que no corresponde a un plano diagonal.
- **Fachada escalonada:** el frente sigue leyéndose como dientes de sierra detrás de la piel beige. El lateral de la glorieta sigue sin resolver.
- **Barandillas:** son decorativas y sin colisión, y en el juego se ven como tramos sueltos.
- Colisiones, puertas, escaleras e interiores: los de la 0.2 siguen funcionando, con sus edificios vanilla. Día y noche, zoom y rendimiento no se han medido.

Siguiente intento técnico, que va en un issue: profundidad propia (`DEPTH_villalba_architecture_01.png`) con un plano diagonal, o paredes reales rectas en lugar del escalonado.
