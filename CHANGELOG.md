## Sin publicar (main) · 18/12/2026 · Llegada a la estación

Probado en el juego en un perfil aislado con un mundo nuevo. [Detalles y capturas](docs/STATION_ONBOARDING.md).
- En modo Historia se saltan las pantallas «Seleccionar mundo» y de región; el personaje aparece en el andén.
- Recorrido andén → vestíbulo → coordinadora → plaza. Hablar con la coordinadora da un kit básico una sola vez y desbloquea el mapa, que empieza mostrando solo el refugio.
- Guardias y coordinadora como maniquíes vestidos de militar (marcadores sin IA).
- Andén y plaza pavimentados, marquesina, valla continua (0 huecos en la auditoría), 0 zombis dentro, luz las 24 horas y sin alarma.
- Correcciones de la Mini Alpha 1 ya probadas: barrera continua, alarma desactivada y vestíbulo iluminado.

## 0.4.0-alpha.1 · 18/12/2026 · Mini Alpha 1 — El último tren (experimental)

- Mapa ampliado de 8,7 × 6,6 km (57,4 km², 884 celdas), georreferenciado con OSM. El núcleo de la 0.2.2 conserva sus coordenadas relativas, con un desplazamiento de (+2700, +4200). [Detalles](docs/MINI_ALPHA_1.md).
- Refugio de la estación: perímetro según el contorno real, accesos, puestos de guardia de marcador, campamento organizado y luces. Spawn en el andén; misión desactivada.
- Hoja Villalba Architecture Tiles pública regenerada sin marcas (`VAT_PUBLIC=1`).
- El instalador admite varios mods y se verifica con el ZIP real.
- **Correcciones sin probar en el juego:** barrera continua (antes había postes que no bloqueaban), alarma de la estación desactivada dentro del refugio, más luz en el vestíbulo.

## 0.3.0-alpha · 17/12/2026 · El último tren

- Nuevo módulo opcional `ColladoVillalbaHistoria`: spawn fijo en la estación, refugio sin zombis con perímetro de barreras vanilla, campamento, introducción narrativa y primera misión. [Detalles](docs/ESTACION_030.md).
- Rótulos de comercios reales fuera del repositorio público: la hoja de tiles pública usa rótulos genéricos.
- Backlog Kanban, test estático de módulos en la integración continua.

## 0.2.2-alpha · 17/12/2026 · defectos visuales conocidos

- Villalba Architecture Tiles: hoja propia (pack, tiledef 4637 y profundidad), con rótulos reales del Canguro solo para el prototipo local, toldos, farolas, papeleras, marquesina y cubierta.
- Probada en el juego con perfil aislado: los tiles cargan. Rótulos cortados por oclusión y fachada escalonada pendientes. [Detalles](docs/REFINADO_022.md).

## 0.2.1 · en desarrollo

- Vidrio y marquesina del Canguro, alero y paños de cubierta de la estación, vaso y seto de la glorieta y cinco árboles de Calle Real.
- Comparativa local y pruebas de regresión contra el mod publicado. [Detalles](docs/REFINADO_021.md).

# Distribución comunitaria · 0.2 experimental

- Instalación con verificación SHA-256, copias, validación continua y guía para forks. Las celdas permanecen intactas.
- Historial público reconstruido por etapas para omitir rutas personales y metadatos privados. Los identificadores originales se conservan en el repositorio de desarrollo.

# 0.2 · 14/12/2026

- Catastro INSPIRE y contraste de alturas LiDAR. Perfil local inicial y dos plantillas persistentes por entidad.
- 0.2 preparada separadamente, sin modificar la instalación de la 0.1. Atlas local, lectura de lotes y pruebas de regresión.

# Cambios

## 0.1 técnica · 2026-12-14

- Recuperación de KnoxMap 1.8.7.7 y salida en SSD.
- Recorte OSM de la estación, Calle Real y Canguro. Compilación standalone B42.
- Automatización local con copias, reanudación, validación y ocho apariciones filtradas.
- Retiradas dependencias de tiles adicionales y corregida la advertencia de acceso de la estación. Pendiente validar dentro del juego.
