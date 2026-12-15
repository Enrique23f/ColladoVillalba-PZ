# Collado Villalba · Project Zomboid

[Español](README.md) · [Releases](https://github.com/Enrique23f/ColladoVillalba-PZ/releases) · [Contribute](CONTRIBUTING.md)

A standalone 600 × 600 metre map around Villalba station, Calle Real, the Guadarrama river and Canguro shopping centre in Madrid, Spain. **Experimental 0.2 targets Build 42.22.2.** File checks passed. Gameplay, persistence and multiplayer still need testing.

![Generated terrain](assets/area.png)

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Generated with KnoxMap. The [0.2 audit](docs/AUDITORIA_02.md) compares two revised footprints against Spanish cadastre data. Interiors are fictional. Flat terrain, stepped diagonal tracks, signs and roof shapes remain limitations.

## Play on Windows

Exit the game. Extract **ColladoVillalba-PZ-v0.2.zip** from Releases and run Instalar.bat. For manual installation move any previous version out of mods and copy ColladoVillalba into `%USERPROFILE%\Zomboid\mods`. Enable it in Mods, restart and choose Collado Villalba in a **new world**. Never reuse a previous save. [Installation](INSTALL.md) · [Test route](docs/PRUEBAS.md).

## Help improve the map

Open an issue for a building or road with a public landmark and evidence you may share. Fork, branch and submit a PR against main. Python 3.13 and PowerShell can run `python tests/validate.py` and `./tests/install.ps1`. For generation use a dedicated Windows environment with the game, PowerShell 7 and KnoxMap 1.8.7.7. Set KNOXMAP_HOME, follow [base setup](docs/TECNICA.md), then run `./scripts/v02.ps1 all` and `./scripts/v02.ps1 check`. The dated inputs may become unavailable.

config holds profiles and checksums, scripts builds the map, docs records [OSM, Catastro, PNOA and LiDAR sources](docs/FUENTES_02.md), tests checks packaging. Generated data stays local. [Roadmap](ROADMAP.md) · [History](CHANGELOG.md) · [Terms and credits](LICENSES.md). Unofficial free community project. Original code licensing is pending.
