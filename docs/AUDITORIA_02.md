# De la huella al edificio · 0.2

**14 de diciembre de 2026. Candidato local para revisión visual.** Se conserva la extensión de 600 × 600 m y la semilla 28400. No se ha sustituido el mod instalado ni se ha probado la versión nueva dentro de una partida.

Atlas local en logs/v02/Atlas.html · [Procedencia de datos](FUENTES_02.md) · [Reconstruir](GEOENGINE.md)

## Resultados comparables

La intersección sobre unión (IoU) usa la superficie común dividida por la unión. El objetivo es el contorno conjunto de las partes seleccionadas, no todo el complejo ferroviario. La planta jugable es la unión de cuadrados ocupados de 1 m de lado. Se leyó la cuadrícula de habitaciones TBX de la 0.1. La 0.2 usa las mismas máscaras con las que crea sus habitaciones. Los polígonos están en metros UTM 30N.

| Medición | Canguro | Estación |
|---|---:|---:|
| Área de referencia | 1.115,02 m² | 575,84 m² |
| Huella OSM | 1.115,69 m² | 576,90 m² |
| IoU de OSM con referencia | 99,91 % | 81,04 % |
| Área ocupada 0.1 | 1.092 m² | 849 m² |
| Área ocupada 0.2 | 1.112 m² | 579 m² |
| Diferencia de superficie 0.2 | −3,02 m² | +3,16 m² |
| IoU 0.1 → 0.2 | 72,77 → 96,50 % | 56,05 → 95,49 % |
| Área en cada nivel 0.1 desde la baja | 1.092, 952, 952, 952 | 849, 849 |
| Área en cada nivel 0.2 desde la baja | 1.112, 1.112, 1.112, 51 | 579, 455 |
| Mediana / P90 MDSnE en OSM | 14 / 16 m | 10 / 12 m |
| Mediana MDS menos MDT en OSM | 14 m | 10 m |

Estos porcentajes solo valoran contornos. No hay equivalencia validada entre altura del sprite de una planta y metros de fachada. Por eso no se informa de un error vertical ficticio. La comparación de alturas se hace por cuerpos, niveles y contraste LiDAR histórico. Los acabados necesitan juicio visual independiente.

## Canguro · Calle Real 57

**Causa comprobada.** El registro OSM 27810148 ya era retail, shop=mall y building:levels=4. classify_building devolvió mall. En knoxbuild/build.py BORROWED_STYLE asocia mall a civic. El CSV resultante dice civic~painted. pick_style combina estilo disponible, densidad, entorno y semilla. La altura de OSM se aplica a la huella entera. La tabla de Catastro describe una cuarta planta mucho menor.

La versión 0.1 no contenía partes OSM separadas en el extracto procesado. El Catastro atribuye el edificio 5084101VK1958S a comercio, con cero viviendas y 5.743 m² de superficie construida declarada, una magnitud diferente de la huella. Hay tres POI comerciales en el polígono OSM, Bar La Galería, Zapatería Pisamorena y Greta. Eso no prueba su actividad actual ni la posición de cada puerta. Ninguna de las siete parejas de solapes de más de 1 m² afecta a este edificio. Los lotes residenciales vecinos tampoco invaden la nueva máscara. No hay evidencia de que KnoxMap fusionase una torre de viviendas con el Canguro. El recorte de los renders incluye edificios contiguos.

| Parte | Huella | Sobre / bajo rasante | Mediana de elevación relativa | Muestras |
|---|---:|---:|---:|---:|
| 1 | 1.021,97 m² | 3 / 2 | 14 m | 164 |
| 2 | 41,56 m² | 3 / 1 | 16 m | 5 |
| 3 | 51,50 m² | 4 / 2 | 15 m | 9 |

**Interpretación.** Las diferencias entre medianas no permiten contar plantas por sí solas. Se usa el registro de partes para la altura discreta. La cuarta planta pasó de 952 a 51 tiles. Se reconstruyeron dos niveles bajo rasante con alcances distintos. No se atribuye al supermercado, aparcamiento ni a otro uso concreto una planta histórica sin evidencia.

**Fachada y cubierta.** Se observan tonalidad arena, superficies verticales con poco hueco en altura, escaparates, toldos oscuros y letras amarillas con emblema naranja en las referencias. La 0.2 usa panel comercial beige, huecos bajos, toldos oscuros, terraza clara y bandas de cubierta correspondientes a la ortofoto. No se conoce la función de las bandas. Los escalones de la retícula, el color exacto, la marquesina y las juntas son aproximaciones. El rótulo CANGURO existe en el mapa M. Falta el rótulo físico y no se copió el logotipo. La planta baja cuenta con locales, percheros, maniquíes, vitrinas y asientos. Los recorridos son ficticios. El criterio fue mantener pasos transitables y diferenciar usos, sin replicar planos privados.

## Villalba · estación de viajeros

**Causa comprobada.** Para el objeto 805811469, building=train_station y dos niveles, classify_building devuelve None y uses_of sobre el edificio solo devuelve una lista vacía. Dentro del polígono original aparece el nodo 4932294336, Paladar de Galicia. uses_of lo asigna a bar y barstorage. El código de build.py promueve un objeto sin clase con uso comercial a shop. El CSV 0.1 y los nombres de habitaciones confirman el resultado comercial. La secuencia es coherente con ese POI, aunque no hay una traza histórica de adjudicación del nodo. El tag por sí solo no justificaba una tienda.

La entidad 5080101VK1958S agrupa otras instalaciones ferroviarias. Su fecha catastral de 1940 y el uso industrial se refieren al conjunto. La coincidencia con el edificio global es solo 43,27 % y sus centroides distan 39,06 m. La selección manual usa las partes 3 y 10, con dos y una plantas respectivamente, ambas sin sótano. Su huella combina el cuerpo alto con una franja baja hacia la plaza. No se ha extendido la zona jugable.

**Cambio.** La estación deja de ser tienda. Se trazó un vestíbulo de viajeros con reloj, asientos agrupados, mostrador y máquinas, con dos plantas de distinta extensión. La señalización en M dice VILLALBA | TREN. Los tonos claros y acentos rojos aproximan las referencias de la reforma. Las aristas de cubierta reales se simplifican en superficies planas. Faltan identidad tipográfica física y arco histórico. No se pretende haber reproducido la distribución actual.

**Vías.** generator/pz_colors.py reserva RGB magenta para instrucciones RAIL_*. La lectura del archivo world_0_2.lotpack devuelve industry_railroad_01 y el render muestra carriles de color normal. No se cambió la capa de vías. Su aspecto escalonado sí es visible y responde a la cuantización de direcciones. Corregir el color de entrada habría roto las reglas.

## Validación y límites

- 9 celdas, 27 componentes cotejados con el paquete, 565/565 TBX válidos y 754 tramos sin pared transversal según tbx_stats. Se leyeron los seis tramos específicos en las celdas compiladas, cinco en el Canguro y uno en la estación.
- Se mantuvieron 458 edificios y ocho apariciones libres. Solo difieren world_1_0.lotpack y world_0_2.lotpack respecto al original. No hay dependencias de tiles adicionales en mod.info. Las tres observaciones anteriores de ascensor proceden de la caché 0.1.
- La población, mapas auxiliares de generación y la caché de edificios de KnoxMap no son una auditoría de los interiores nuevos. La distribución de zombis se conserva. El atlas muestra vistas del compilado con cámara fija y dos vistas geométricas por versión y edificio. Los ángulos adicionales son esquemas, no capturas del motor.
- Pendiente explorar puertas, iluminación, escaleras, fugas de lluvia, colisiones y loot en una partida nueva. No reutilizar partidas de la 0.1. No publicar. Prioridad siguiente, cotejar el frente de Calle Real y la fachada hacia la plaza antes de ampliar.
