# Cómo participar

Para informar de errores puedes usar Issues sin programar. Busca duplicados y elige edificio, carretera, fallo o mejora. Describe la versión, el punto de referencia público, el cambio propuesto y cómo comprobarlo. No publiques domicilios particulares, planos privados, caras, matrículas, metadatos de ubicación de fotos ni registros sin depurar.

## Cambios mediante fork

1. Haz Fork en GitHub. No necesitas permisos de escritura en el original.
2. Clona tu copia y entra en el directorio.
3. Crea una rama feature/nombre, fix/nombre, docs/nombre o building/nombre.

```sh
git clone https://github.com/TU_USUARIO/ColladoVillalba-PZ.git
cd ColladoVillalba-PZ
git switch -c building/estacion
```

4. Cambia solo lo necesario. Para un edificio conserva su ID en config/pilots.json y documenta plantas, acceso y procedencia. Para carreteras aporta tramo, anchura, sentido, cruce y prueba de circulación. Revisa [GeoEngine](docs/GEOENGINE.md). No edites directamente lotes compilados.
5. Ejecuta `python tests/validate.py` y en Windows `./tests/install.ps1`. Añade pruebas de partida si procede. Revisa el diff y haz commits descriptivos.

```sh
git add config/pilots.json
git diff --cached
git commit -m "Documenta los accesos de la estación"
git push -u origin building/estacion
```

6. Abre un pull request desde tu fork hacia main. Relaciona el issue y explica pruebas y limitaciones.
7. Espera la CI y la revisión del mantenedor antes de integrar. Identifica autores, permisos y fuentes. La licencia propia sigue pendiente. Consulta [condiciones](LICENSES.md) y [conducta](CODE_OF_CONDUCT.md).

English contributions are welcome. Open an issue or fork the repository, create a topic branch, test and submit a pull request targeting main. Include provenance and permission for any material you add.

## Flujo de trabajo (desde 0.3.0-alpha)
- `main` es estable y está protegida: todo entra mediante pull request con CI en verde y revisión.
- Una rama por funcionalidad (`feature/...`) o corrección (`fix/...`), enlazada a su issue y a su columna del [Kanban](https://github.com/users/Enrique23f/projects).
- Respeta los módulos: mapa base (vanilla), `tiles/`, `modules/ColladoVillalbaHistoria` y, en el futuro, el servidor. Un módulo no debe incluir `media/maps/<mapa>/` del mapa base.
- Antes del PR: `python tests/validate.py`, `python tests/check_modules.py` y, si cambia el juego, una partida nueva con capturas reales.
- No subas logotipos ni rótulos de comercios reales sin permiso de sus titulares.
- Los forks y las versiones alternativas son bienvenidos. Indica las diferencias en tu README.
