# Validación en un mundo nuevo

1. Cierra programas de alto consumo y comprueba la memoria disponible en el Administrador de tareas. El arranque de prueba llegó a 4,19 GiB de conjunto de trabajo antes de entrar al mundo. Deja margen adicional. Si el sistema vuelve a quedarse sin memoria, sal del juego.
2. Inicia Project Zomboid 42.22.2 desde Steam. Si aparece el aviso de condiciones, revisa y decide personalmente. En Mods comprueba que aparece **Collado Villalba** con su cartel. Activa solo este mapa en un perfil de prueba. Si procede, reinicia. No uses Continuar ni Cargar.
3. En Un jugador crea una partida nueva de prueba con nombre único, por ejemplo Villalba_01_A. Selecciona un modo con vehículos, zombis y botín habilitados. Comprueba los mods de esa partida y elige Collado Villalba como región de aparición. Si solo aparece Kentucky, cancela y comprueba la estructura 42/mod.info y common/media/maps/Collado Villalba.
4. Crea un personaje de prueba, sin mods de aparición. Espera al control del personaje. Anota si aparece sobre suelo interior y si puede moverse y salir. Si repites, crea un mundo diferente. Hay ocho ubicaciones posibles en spawnpoints.lua. Una aparición exitosa no certifica las demás.
5. Pulsa M, explora si hay niebla y localiza Calle Real, el río y el ferrocarril. La estación está al sur, cerca de (231,537), y el Canguro al norte, cerca de (417,64). Son coordenadas locales en tiles. Comprueba las vías en diagonal y los puentes. Revisa puertas, escaleras, acceso al andén y comercios. En la 0.2 revisa vestíbulo, taquillas y asientos.
6. Comprueba contenedores de una vivienda y una tienda sin reiniciar el loot. Busca zombis y coches en varios aparcamientos. Si hay un vehículo utilizable, recorre Calle Real y cruza el río. Revisa colisiones, cortes y bordes, sin salir del área dibujada.
7. Registra FPS y tirones durante cinco minutos en exterior e interior. Sal normalmente y vuelve a entrar solo en esa partida de prueba. Revisa %USERPROFILE%\Zomboid\console.txt y Logs buscando excepciones, ColladoVillalba, texturas ausentes y errores de celdas. Anota hora, versión, lugar y pasos para reproducir cada fallo.

## Perfil separado

Usa un perfil de prueba aislado y activa el mod manualmente.

## Servidor

El README de KnoxMap indica que multijugador y servidores dedicados están sin probar. Para un ensayo futuro aislado, usa la misma build y copia local del mod en servidor y clientes. En una configuración nueva usa Mods=ColladoVillalba y Map=Collado Villalba. Mantén fuera Muldraugh. Sigue SERVER SETUP.txt del paquete y adapta server/Collado Villalba_spawnregions.lua al nombre de la instancia. Prueba dos clientes, aparición, sincronización, reconexión y persistencia tras reiniciar. No se ha desplegado servidor ni asignado ID de Workshop.
