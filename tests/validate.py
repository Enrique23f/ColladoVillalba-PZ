from pathlib import Path
import json, re, sys, zipfile, hashlib

root = Path(__file__).resolve().parents[1]
for f in ["README.md","README.en.md","INSTALL.md","LICENSES.md","SECURITY.md",
          "CODE_OF_CONDUCT.md","CONTRIBUTING.md","CHANGELOG.md","ROADMAP.md","PROJECT_STATUS.md",
          "Install-ColladoVillalba.ps1","Instalar.bat",".github/PULL_REQUEST_TEMPLATE.md",
          "docs/TECNICA.md","docs/GEOENGINE.md","docs/AUDITORIA_02.md","docs/PRUEBAS.md",
          "docs/FUENTES_02.md","config/villalba.json","scripts/map.ps1","scripts/v02.ps1",
          *[f".github/ISSUE_TEMPLATE/{name}.md" for name in ("bug","building","road","idea")]]:
    assert (root/f).stat().st_size, f
for path in [*root.glob("*.md"), *root.glob("docs/*.md")]:
    for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding="utf8")):
        if not link.startswith(("https://","http://","#")):
            assert (path.parent/link.split("#")[0]).exists(), (path,link)
for f in root.glob("config/*.json"):
    json.loads(f.read_text(encoding="utf8"))
base = "common/media/maps/Collado Villalba/"
manifest = json.loads((root/"config/release02.json").read_text())
assert len(manifest)==50
for f,h in manifest.items():
    assert re.fullmatch("[0-9a-f]{64}",h) and ".." not in f and not f.startswith("/")
for f in ["42/mod.info","ATTRIBUTION.txt","42/poster.png",base+"map.info",base+"worldmap.xml.bin",
          base+"objects.lua",base+"spawnpoints.lua",base+"streets.xml",base+"spawnSelectImagePyramid.zip"]:
    assert f in manifest, f
for x in range(3):
    for y in range(3):
        for name in (f"{x}_{y}.lotheader",f"world_{x}_{y}.lotpack",f"chunkdata_{x}_{y}.bin"):
            assert base+name in manifest, name
print("Docs, config and 9-cell manifest OK")
if len(sys.argv)>1:
    with zipfile.ZipFile(sys.argv[1]) as z:
        assert not z.testzip()
        files=json.loads(z.read("manifest.json"))
        assert set(files)==set(manifest)|{"LICENSES.md","KNOXMAP-MIT.txt"}
        assert len(z.namelist())==len(files)+4
        for f,h in files.items():
            raw=z.read("ColladoVillalba/"+f)
            assert raw and hashlib.sha256(raw).hexdigest()==h==manifest.get(f,h), f
        for f in ("Install-ColladoVillalba.ps1","Instalar.bat","INSTALL.md"):
            assert z.read(f)==(root/f).read_bytes(), f
    print("Release ZIP OK")
