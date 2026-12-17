# Backlog (Kanban)

Columnas: **Por hacer → En curso → Revisión → Hecho**. Cada tarjeta es un issue de GitHub una vez publicado el repositorio. Etiquetas: `mapa`, `arquitectura`, `narrativa`, `npc`, `misiones`, `multijugador`, `rendimiento`, `seguridad`.

## En curso
- [arquitectura] Canguro 0.2.2-alpha: rótulos cortados por profundidad. Profundidad propia `DEPTH_villalba_architecture_01` o paredes rectas. Objetivo: docs/img/objetivo-canguro-isometrico.jpg.
- [mapa] 0.3.0 Refugio de la estación: huecos del perímetro en casillas ocupadas y colisión de barreras.

## Por hacer
- [arquitectura] Canguro: fachada escalonada (frente y lateral de la glorieta), barandilla continua con colisión.
- [arquitectura] Estación y plaza fieles a fotografías, Catastro y PNOA.
- [mapa] Pinchos y sacos de arena propios (Villalba Architecture Tiles) si no hay vanilla adecuado.
- [narrativa] Omitir del todo la pantalla de región en modo historia.
- [narrativa] Textos en archivos de traducción (ES/EN).
- [npc] Viabilidad de un NPC de bienvenida en B42 y multijugador. Alternativa: radio o diario.
- [misiones] Cadena de misiones progresivas con estado persistente por jugador.
- [multijugador] Persistencia global del servidor (evolución durante meses).
- [seguridad] Safehouse, antigriefing y protección contra la destrucción del refugio.
- [multijugador] Prueba en servidor dedicado: colocación, NonPvpZone y limpieza de zombis.
- [rendimiento] Coste de `OnZombieUpdate` con hordas grandes; alternativa por zonas de spawn.
- [seguridad] Marcas reales (Canguro, Orenes, Greta, Daphne): permiso de los titulares o sustitución antes de cualquier publicación.

## Hecho
- 0.2.2-alpha integrada en main (tag `v0.2.2-alpha`).
- 0.3.0: spawn fijo, refugio sin zombis, perímetro, campamento e introducción probados en el juego.
