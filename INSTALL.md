# Instalación de Mini Alpha 1 (v0.4.0-alpha.1) en Windows

Experimental. Descarga `ColladoVillalba-PZ-v0.4.0-alpha.1.zip` desde [la release](https://github.com/Enrique23f/ColladoVillalba-PZ/releases/tag/v0.4.0-alpha.1), comprueba su SHA-256 y extráelo fuera de Zomboid. Ejecuta `Instalar.bat`. Instala y verifica dos mods: **ColladoVillalba** (mapa de 8,7 × 6,6 km) y **ColladoVillalbaHistoria** (refugio de la estación, opcional). Actívalos en Mods y crea un mundo **nuevo**. Para jugar sin historia ni refugio activa solo ColladoVillalba. El mapa ampliado no es compatible con partidas de la 0.2 o la 0.3. Si el mundo se ve negro, prueba el modo de compatibilidad (`-safemode`), ver la incidencia #17.

## Instrucciones generales (heredadas de la 0.2)

Versión experimental dirigida a Project Zomboid 42.22.2. Cierra el juego. Descarga el ZIP del mod en Releases, comprueba el SHA-256 publicado y extrae todo fuera de Zomboid. No uses el ZIP de código fuente.

1. Ejecuta Instalar.bat sin elevar permisos. El lanzador usa Windows PowerShell con una política temporal para ese proceso. Comprueba antes el contenido del script. Para otro perfil arrastra la carpeta de usuario de PZ sobre el BAT o ejecuta desde la carpeta extraída lo siguiente.

   ```powershell
   .\Install-ColladoVillalba.ps1 -UserFolder (Join-Path $HOME "Mi perfil de prueba")
   ```

2. El instalador comprueba el manifiesto, prepara una copia nueva y guarda la versión anterior completa en ColladoVillalba-backups junto a mods. Si falla la verificación final intenta restaurarla. No edita opciones ni partidas. La carpeta indicada debe ser la raíz del perfil, fuera de Saves y mods.
3. Para instalar a mano mueve primero la carpeta anterior fuera de mods. Copia ColladoVillalba completa a %USERPROFILE%\Zomboid\mods. Comprueba que ColladoVillalba\42\mod.info y ColladoVillalba\common están al mismo nivel bajo el mod, sin anidamiento doble.
4. Activa Collado Villalba en Mods. Reinicia, crea un mundo nuevo y selecciona la región Collado Villalba. Comprueba que puedes salir del edificio, abrir M y localizar Calle Real. Si solo aparece Kentucky revisa el perfil y las carpetas. Nunca continúes una partida de otra versión.
5. Para volver atrás cierra el juego, aparta el mod de mods y devuelve la copia elegida con el nombre ColladoVillalba. La 0.1 y 0.2 comparten ID.

English · Exit the game, extract the release ZIP outside your profile and run Instalar.bat. Alternatively move the old folder outside mods and copy the entire ColladoVillalba directory into %USERPROFILE%\Zomboid\mods. Enable the map, restart and choose Collado Villalba in a new world. Backups are stored outside mods. Never reuse an earlier save.
