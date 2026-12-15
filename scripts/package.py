"""Package an already compiled 0.2. No calls to KnoxMap or the game."""
from pathlib import Path
import hashlib, json, os, shutil, tempfile, zipfile

ROOT = Path(__file__).resolve().parents[1]
MOD = "ColladoVillalba"
MAP = "common/media/maps/Collado Villalba/"
SOURCE = ROOT / "releases/v02" / MOD
OUT = ROOT / "dist"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package():
    manifest = json.loads((ROOT / "config/release02.json").read_text())
    actual = {f.relative_to(SOURCE).as_posix(): digest(f)
              for f in SOURCE.rglob("*") if f.is_file()}
    if actual != manifest:
        raise ValueError("Unexpected release contents or hashes")
    with zipfile.ZipFile(SOURCE / MAP / "spawnSelectImagePyramid.zip") as images:
        if images.testzip() or any(n.endswith(".exe") for n in images.namelist()):
            raise ValueError("Invalid selector")
    knox = Path(os.environ["KNOXMAP_HOME"])
    notice = knox / "LICENSE-MIT.txt"
    if digest(notice) != (ROOT / "config/knox-mit.sha256").read_text().strip():
        raise ValueError("Review KnoxMap licence")
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        stage = Path(tmp)
        shutil.copytree(SOURCE, stage / MOD)
        shutil.copyfile(notice, stage / MOD / "KNOXMAP-MIT.txt")
        shutil.copyfile(ROOT / "LICENSES.md", stage / MOD / "LICENSES.md")
        for f in ("KNOXMAP-MIT.txt", "LICENSES.md"):
            manifest[f] = digest(stage / MOD / f)
        for f in ("Install-ColladoVillalba.ps1", "Instalar.bat", "INSTALL.md"):
            shutil.copyfile(ROOT / f, stage / f)
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2))
        archive = OUT / "ColladoVillalba-PZ-v0.2.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(stage.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(stage).as_posix())
        archive.with_suffix(".zip.sha256").write_text(digest(archive)+"  "+archive.name+"\n")
        print(archive, digest(archive))


if __name__ == "__main__":
    package()
