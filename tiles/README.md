# Villalba Architecture Tiles

Biblioteca propia de sprites para Project Zomboid Build 42. Se genera con Python y Pillow y se empaqueta dentro del mod del mapa. Pensada para reutilizarse en futuros edificios: arquitectura española y elementos característicos de Villalba.

## Archivos
- `pzformats.py`: lector y escritor de definiciones de tiles (`tdef`) y packs de texturas (`PZPK` v1). Verificado leyendo Erika's Tiles (111 hojas, 94 páginas).
- `build_tiles.py`: dibuja los sprites, genera `villalba_architecture_01.png` (vista previa y renders), `media/VillalbaArchitectureTiles.pack` y `.tiles`, y `placements.json` (casilla local, nivel, capa y tile).
- El mod declara `pack=VillalbaArchitectureTiles` y `tiledef=VillalbaArchitectureTiles 4637` en sus tres `mod.info`. 4637 es el número de archivo de tiledef: debe ser único entre mods.

## Técnica: arte en plano de pantalla
Las fachadas a 45° del recorte (x+y constante) se ven horizontales en la vista isométrica. El arte se dibuja como un lienzo plano de pantalla y `slices()` lo corta en columnas de 128 px, una por casilla en la línea exterior (cada segunda diagonal x−y). Cada columna se sube 32 px por cada casilla de más que esté alejada, así que el rótulo queda recto aunque la fachada sea irregular. Los niveles se reparten en bandas de 192 px (2x).

Piezas actuales (67 sprites):
- Piel de fachada (z1–z2): paneles beige, juntas, machones cada 3 columnas y rótulo principal incorporado. Oculta el diente de sierra.
- Pretil en z3 sobre el borde dentado de la cubierta.
- Rótulos de planta baja, marquesina de entrada, barandilla continua de bordillo y climatizador.

## Reglas
- Validar pocas piezas en el juego antes de crear muchas más.
- Propiedades mínimas (`CustomName=Sign`): decorativas, sin colisión. La jugabilidad se deja en piezas vanilla (puertas, muros, contenedores).
- Una fachada que en la vista queda de canto (x−y constante) no admite este método: necesitaría sprites de pared isométricos inclinados.
- Los renders sin conexión leen la hoja desde `KnoxMap/vendor/PZMappingTools/Tiles/2x`. `refine022.py` la copia allí.
- Profundidad B42: todavía sin mapas de profundidad propios. Hay que decidirlo cuando la prueba en el juego muestre si hacen falta (Erika's Tiles incluye `depthmaps` y `tileDepthTextureAssignments.txt` como referencia de formato).
- Marcas reales solo en el prototipo local, salvo permiso de sus titulares.
