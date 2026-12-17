"""Package Mini Alpha 1 (map + story module) from releases/mini01. No KnoxMap or game calls.

Refuses to package if the tile sheet is not the public one or if brand names leak into text files.
"""
from pathlib import Path
import hashlib, json, os, re, shutil, tempfile, zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "v0.4.0-alpha.1"
MODS = {"ColladoVillalba": ROOT / "releases/mini01/ColladoVillalba",
        "ColladoVillalbaHistoria": ROOT / "modules/ColladoVillalbaHistoria"}
OUT = ROOT / "dist"
BRANDS = re.compile(rb"ORENES|GRETA|DAPHNE|kangaroo", re.I)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package():
    public = ROOT / "tiles/media_public/texturepacks/VillalbaArchitectureTiles.pack"
    shipped = MODS["ColladoVillalba"] / "common/media/texturepacks/VillalbaArchitectureTiles.pack"
    if digest(public) != digest(shipped):
        raise ValueError("The map mod does not carry the public tile sheet: run scripts/mini01.py --package-only")
    # every custom sprite the compiled map uses must exist in the public sheet
    used = set()
    for tbx in (ROOT / "compiled/mini01").rglob("core022_*.tbx"):
        used |= {int(n) for n in re.findall(rb"villalba_architecture_01_(\d+)", tbx.read_bytes())}
    count = len(json.loads((ROOT / "tiles/placements.json").read_text()))
    if not used or max(used) >= count:
        raise ValueError(f"Sprite indices {max(used, default=-1)} outside the public sheet ({count})")
    knox = Path(os.environ["KNOXMAP_HOME"])
    notice = knox / "LICENSE-MIT.txt"
    if digest(notice) != (ROOT / "config/knox-mit.sha256").read_text().strip():
        raise ValueError("Review KnoxMap licence")
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        stage = Path(tmp)
        manifest = {}
        for name, src in MODS.items():
            shutil.copytree(src, stage / name)
            if name == "ColladoVillalba":
                shutil.copyfile(notice, stage / name / "KNOXMAP-MIT.txt")
                shutil.copyfile(ROOT / "LICENSES.md", stage / name / "LICENSES.md")
            files = {}
            for f in sorted((stage / name).rglob("*")):
                if f.is_file():
                    if f.suffix in (".lua", ".txt", ".info", ".md", ".xml") and BRANDS.search(f.read_bytes()):
                        raise ValueError(f"Brand text in {f}")
                    files[f.relative_to(stage / name).as_posix()] = digest(f)
            manifest[name] = files
        for f in ("Install-ColladoVillalba.ps1", "Instalar.bat", "INSTALL.md"):
            shutil.copyfile(ROOT / f, stage / f)
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=1))
        archive = OUT / f"ColladoVillalba-PZ-{VERSION}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for f in sorted(stage.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(stage).as_posix())
        archive.with_suffix(".zip.sha256").write_text(digest(archive) + "  " + archive.name + "\n")
        print(archive, archive.stat().st_size // 2**20, "MiB", {k: len(v) for k, v in manifest.items()})


if __name__ == "__main__":
    package()
