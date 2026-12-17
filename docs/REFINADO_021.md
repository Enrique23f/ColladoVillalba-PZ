# 0.2.1 · Calle Real, estación y glorieta

Candidato local de la rama feature/refinado-021. Se parte de la etiqueta v0.2 (3f722d7). La copia de desarrollo original conserva 9f9e094. Los 50 archivos del mod 0.2 coinciden con el manifiesto público. Misma semilla, escala, orientación y recorte de 600 × 600 m. La ficha de [0.2](AUDITORIA_02.md) documenta la geometría heredada.

## Contraste y decisiones

Las vistas de Google Maps se consultaron visualmente el 15 de diciembre de 2026. Los enlaces abren puntos aproximados y las imágenes pueden cambiar. Las formas jugables se apoyan en datos transformados de Catastro, el PBF de OSM y la [ortofoto y altimetría ya documentadas](FUENTES_02.md). No se incorporan imágenes externas. Las vistas locales son renders isométricos del compilado. La cámara fija oculta parte del frente de la estación.

| Zona | Discrepancia en 0.2 | Corrección y evidencia | Por comprobar |
|---|---|---|---|
| A · Canguro, origen 385,41 | Ventanillas con toldo verde, aspecto repetitivo y tejado occidental uniforme | La [galería](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.630739,-4.005643&heading=290&pitch=7) presenta un techo oscuro sobre la entrada. La [esquina desde Honorio Lozano](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.63088,-4.00539&heading=265&pitch=10) muestra toldos claros y paños altos ciegos. Se diferencian ambos frentes, con vidrio comercial y una marquesina sobre la puerta existente. La [vista aérea](https://www.google.com/maps/@?api=1&map_action=map&center=40.63088,-4.00574&zoom=20&basemap=satellite) y PNOA orientan los tres paños del oeste y las bandas oscuras. | A pie, comprobar la entrada en 431,71 y el giro de esquina en 443,58. Faltan rotulación propia, soportes verticales y un retranqueo real. |
| B · Estación, origen 210,510 | El acabado comercial naranja y los toldos rojos se alejaban de la reforma visible. Cubierta uniforme con bloque aislado | [Street View desde la plaza](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.626609,-4.008205&heading=160&pitch=6) muestra alero claro, paños de cristal oscuro y machones. Se sustituyen los toldos y se agrupan huecos en dos alturas. La [vista aérea](https://www.google.com/maps/@?api=1&map_action=map&center=40.62646,-4.00812&zoom=20&basemap=satellite) y PNOA muestran un contorno interior poligonal. Se traduce a una junta oscura, superficies diferenciadas y borde volado. | Revisar en 231,525 el alero y la puerta. Comprobar colisiones, oclusión, lluvia y visibilidad desde andén. No se han modelado pilares independientes ni un desnivel adicional. |
| C · Glorieta, centro 464,34 | Un adorno aislado sobre hierba, con dos árboles dentro del vaso real | [OSM 793646323](https://www.openstreetmap.org/way/793646323), PNOA y la vista aérea de A sitúan un vaso circular. El [seto desde la calle](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.63088,-4.00539&heading=330&pitch=0) oculta buena parte del interior. Se mantiene la pieza central, se pinta agua en el terreno y se añade borde y seto con hueco suroeste. El radio útil se limita a la isleta existente. | Comprobar el agua en juego y el paso por el borde. Sin surtidores animados. La trama de anillos apenas se distingue. |
| D · Calle Real | La acera quedaba vacía | Las vistas de A muestran arbolado alineado. Se disponen cinco alcorques sobre pavimento libre a intervalos regulares. Es una selección visual, no un censo ni una identificación botánica. | Revisar paso y visibilidad estacional. |

El acristalamiento y los voladizos usan piezas existentes. Las diagonales mantienen escalones de un metro. Las franjas de cubierta simulan material y juntas. El color y la anchura no son mediciones. Se conservaron las habitaciones ficticias, las alturas, las puertas y la circulación interior. La geometría de cubierta no equivale a una simulación de pendientes. Los mapas auxiliares y la vista de selección permanecen en la base 0.2.

## Reproducir la revisión

Se necesita una [base 0.2 compilada](TECNICA.md) con sus lotes, mod, salidas de 0.1 y logs/metrics02.json. Los archivos públicos por sí solos no contienen esos materiales. El PZW debe apuntar al directorio compiled/v02/ColladoVillalba del clon activo. En PowerShell 7 desde la raíz, tras configurar KNOXMAP_HOME, ejecuta cada orden por separado.

```powershell
$env:PYTHONPATH = $env:KNOXMAP_HOME
$env:PYTHONUTF8 = '1'
$python = Join-Path $env:KNOXMAP_HOME '.venv/Scripts/python.exe'
& $python scripts/refine021.py
& $python scripts/check021.py
```

Para revisar por bloques, añade --stage 1 para A o --stage 2 para A y B a refine021.py. Solo la fase completa genera el mod y permite check021.py. Se apartan las salidas previas en backups. Cada pasada recompila la copia con un trabajador. Los archivos compilados quedan en compiled/v021, el mod en releases/v021/ColladoVillalba y las ocho vistas en logs/v021 junto a Comparativa.html. El instalador público sigue fijado a la 0.2. El candidato conserva el mismo ID. Probar solo en un perfil aislado y mundo nuevo.

## Lista de control

- [x] A y B mantienen cuadrículas interiores y puertas de la 0.2. Se han cotejado fachadas y cubiertas en la misma perspectiva.
- [x] C conserva la pieza central y el agua queda libre de árboles. D tiene cinco árboles compilados.
- [x] 566 TBX válidos, 754 tramos de escalera sin pared cruzada, nueve celdas, 27 componentes coincidentes y ocho apariciones libres.
- [x] Solo cambian world_1_0 y world_0_2 entre los nueve lotpacks. Comparación de coordenadas x,y,z modificadas frente a la 0.2, incluyendo cambios en capas superpuestas. Canguro y acera 576, estación 855, glorieta 137. Cero fuera de los límites comprobados.
- [ ] Prioridad 1 · Recorrer accesos y comprobar el vidrio, las colisiones y la lluvia en Build 42.22.2.
- [ ] Prioridad 2 · Contrastar rotulación y detalles de fachada con fotografías propias autorizadas. Revisar la lectura de la esquina de Canguro desde la glorieta.
- [ ] Prioridad 3 · Medir rendimiento y persistencia en partida. Revisar los anillos del vaso y las juntas de la cubierta desde un zoom habitual antes de considerar publicación.
