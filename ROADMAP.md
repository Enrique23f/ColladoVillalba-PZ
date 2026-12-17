# Hoja de ruta actual (17/12/2026)

Proyecto en **alpha**. Publicado: Mini Alpha 1 (v0.4.0-alpha.1). En curso: `feature/station-onboarding` (estación según fotos, andén, plaza, tutorial, NPC). Tablero: [Kanban](https://github.com/users/Enrique23f/projects). Hitos en GitHub:
- **0.3.1-alpha**: cerrar el refugio (huecos, colisiones), quitar el selector de región, pulir la introducción, investigar el fallo que obliga a `-safemode`.
- **0.4.0**: fidelidad del Canguro (profundidad de rótulos, fachadas escalonadas) y estación según fotografías, Catastro y PNOA.
- **0.5.0**: NPC de bienvenida, misiones principales, persistencia personal y global.
- **0.6.0**: multijugador, protección de bases, antigriefing y construcción libre en la naturaleza.

Sin ampliar territorio hasta cerrar 0.4.0.

# Revisión del 14/12/2026

La prioridad vigente es validar el Canguro y la estación en la misma superficie. La ampliación del centro antes prevista como 0.2 se aplaza sin número de versión. Las estimaciones históricas que siguen no autorizan la ampliación.

# Plan de ampliación

## 0.1

Validar [partida nueva](docs/PRUEBAS.md). Revisar accesos de la estación, Canguro, diagonales ferroviarias, apariciones y conexiones de los puentes. Comparar densidad de zombis y vehículos en zonas comerciales y residenciales. Guardar una versión verificada antes de ampliar.

## 0.2

Tras validar, medir un recorte de 1,2 × 1,2 km (16 celdas de edición y 25 compiladas) centrado en el eje estación–Calle Real. Extender hasta 1,8 × 1,8 km solo tras controlar memoria, tiempos y espacio. Mantener el PBF, registrar coordenadas y volver a generar bajo una versión distinta. Al ampliar cambia la referencia local. No reutilizar partidas.

## 1.0

El término municipal mide 25,27 km². Su envolvente WGS84 va desde 40.6161878, −4.0296694 hasta 40.6807553, −3.9464332. Se contaron 8.407 vías building por primer nodo en el municipio, no edificios finales. El ajuste de la prueba (458 generados por 488 vías locales) sugeriría unos 7.900, con incertidumbre por tipología y parcelas adyacentes.

| Escenario a origen cero | Área de lienzo | Editor | B42 |
|---|---|---|---|
| Huellas urbanas y periferia a 1 m | 6.600 × 5.400 m, 35,64 km² | 22 × 18 | 26 × 22 |
| Envolvente municipal a 1 m | 7.200 × 7.500 m, 54 km² | 24 × 25 | 29 × 30 |
| Envolvente municipal a 2 m | 7.200 × 7.800 m, 56,16 km² | 12 × 13 | 15 × 16 |

Cálculo con Projector.build y redondeo independiente de los lotes. El escenario urbano usa 40.61625, −4.02855 a 40.664, −3.9538. En ambas envolventes limitar el contenido al área aprobada y comprobar bordes municipales antes de ejecutar.

Para 1 m, extrapolar por edificios y por área da órdenes distintos. 17 veces los edificios o 99–150 veces los tiles frente a la prueba. Presupuesto orientativo de 15–130 min y 1,6–15 GiB de resultados por versión antes de cachés y copias. Reservar 40–50 GiB. La fórmula de web/checks.py para construcción sin dividir (300 MB + 24 bytes/tile) daría 1,16–1,60 GB básicos. Añadir geometrías, procesos y compilador. Presupuestar provisionalmente 4–8 GiB disponibles y recalibrar en 0.2. No es un límite garantizado. El render en bloques de 8 × 8 celdas con halo y la compilación incremental permiten contener el pico. Mantener un compilador y dos procesos de edificios. Verificar los primeros bloques antes de seguir.

Revisar Villalba Estación y Pueblo, P-29, Planetocio, Los Valles, Canguro, Parque de la Laguna, hospital, biblioteca, ayuntamiento, colegios, comercio, río, ferrocarril y entorno natural. Comparar WorldCover en una muestra forestal antes de adoptarlo. Conservar 1 m en el centro.

## Futuro

Reservar una referencia UTM 30N común y manifestar origen, escala y solapes para Alpedrete, Galapagar, Moralzarzal, Guadarrama y Collado Mediano. Sin ampliaciones ejecutadas. Hacer pruebas dedicadas y revisar atribuciones antes de pedir autorización para Workshop.
