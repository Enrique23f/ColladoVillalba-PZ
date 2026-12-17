"""Mini Alpha 1: expanded map (config/mini01.json) with the 0.2.2 core transplanted unchanged.

The 0.2.2 map (600 x 600, 2 x 2 edit cells) sits exactly on edit cells (9..10, 14..15) of the
expanded map, because config/mini01.json was solved so the offset is (2700, 4200) m, a
multiple of the 300 m edit cell. The core's lots, objects and ground images are copied over the
procedural ones, so the Canguro, the station, the fountain and the custom tiles keep working.

Run with the KnoxMap venv and PYTHONPATH=<KnoxMap>:  python scripts/mini01.py [--package-only]
"""
from pathlib import Path
import json, os, shutil, subprocess, sys, time, xml.etree.ElementTree as ET
from PIL import Image
from tools import compile_map, make_map_mod

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config/mini01.json").read_text(encoding="utf8"))
OX, OY = CFG["expect"]["offsetFromV01"]
CELL = 300
DX, DY = OX // CELL, OY // CELL
KNOX = Path(compile_map.__file__).resolve().parents[1]
SRC = KNOX / "output" / CFG["mapName"]
CORE = ROOT / "compiled/v022/ColladoVillalba"
OUT = ROOT / "compiled/mini01" / CFG["mapName"]
MOD = ROOT / "releases/mini01"
MOD_ID = "ColladoVillalba"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def merge():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("lots", "tmx", ".knoxlots-cells.json", ".compiling", "pictures"))
    for d in ("lots", "tmx"):
        (OUT / d).mkdir(exist_ok=True)
    name = CFG["mapName"]
    pzw = OUT / f"{name}.pzw"
    world = ET.fromstring(pzw.read_text(encoding="utf8").replace(SRC.as_posix(), OUT.as_posix()))
    core = ET.parse(CORE / "ColladoVillalba.pzw").getroot()
    cells = {(int(c.get("x")), int(c.get("y"))): c for c in world.iter("cell")}
    # 1. drop procedural lots of neighbouring cells that reach into the core area
    x0, y0, x1, y1 = OX, OY, OX + 600, OY + 600
    dropped = 0
    for (cx, cy), cell in cells.items():
        if DX <= cx < DX + 2 and DY <= cy < DY + 2:
            continue
        for lot in list(cell.findall("lot")):
            gx, gy = cx * CELL + int(lot.get("x")), cy * CELL + int(lot.get("y"))
            if gx < x1 and gx + int(lot.get("width")) > x0 and gy < y1 and gy + int(lot.get("height")) > y0:
                cell.remove(lot); dropped += 1
    # 2. replace the four core cells with the 0.2.2 ones
    for f in (CORE / "buildings").iterdir():           # knoxlots wants flat building names
        shutil.copyfile(f, OUT / "buildings" / ("core022_" + f.name))
    for c in core.iter("cell"):
        key = (int(c.get("x")) + DX, int(c.get("y")) + DY)
        cell = cells[key]
        for ch in list(cell):
            cell.remove(ch)
        for ch in c:
            if ch.tag == "lot":
                ch.set("map", "buildings/core022_" + Path(ch.get("map")).name)
            cell.append(ch)
    ET.ElementTree(world).write(pzw, encoding="utf8", xml_declaration=True)
    # 3. ground, vegetation and zombie images: paste the core at the same offset
    pasted = []
    for img in sorted(OUT.glob(f"{name}*.bmp")):
        suffix = img.name[len(name):]
        old = CORE / ("ColladoVillalba" + suffix)
        if not old.exists():
            continue
        with Image.open(img) as f:
            big = f.copy()
        with Image.open(old) as f:
            small = f.copy()
        sx, sy = big.width / (CELL * CFG["expect"]["editCells"][0]), big.height / (CELL * CFG["expect"]["editCells"][1])
        if small.mode != big.mode:
            small = small.convert(big.mode)
        if big.mode == "P":
            small.putpalette(big.getpalette())
        small = small.resize((round(600 * sx), round(600 * sy)), Image.NEAREST)
        big.paste(small, (round(OX * sx), round(OY * sy)))
        big.save(img)
        pasted.append(img.name)
    log("merge: dropped", dropped, "edge lots; core cells", DX, DY, "; images", pasted)


def compile_():
    log("compile start")
    compile_map.compile_map(str(OUT), workers=2, backend="rust", fresh=True)
    failed = compile_map.failed_cells(OUT)
    n = len(list((OUT / "lots").glob("*.lotheader")))
    log("compile done", n, "cells, failed", failed)
    if failed:
        raise RuntimeError(failed)


def package():
    if (MOD / MOD_ID).exists():
        shutil.move(str(MOD / MOD_ID), str(ROOT / "backups" / f"mini01-{time.strftime('%Y%m%d-%H%M%S')}"))
    MOD.mkdir(parents=True, exist_ok=True)
    make_map_mod.package(str(OUT), "Collado Villalba", MOD_ID, mods_dir=str(MOD))
    shutil.copyfile(ROOT / "releases/v02" / MOD_ID / "ATTRIBUTION.txt", MOD / MOD_ID / "ATTRIBUTION.txt")
    # Public build: generic signs only (no tiles/brands_private.py), rebuilt every time.
    public = ROOT / "tiles" / "media_public"
    env = dict(os.environ, VAT_PUBLIC="1")
    subprocess.run([sys.executable, str(ROOT / "tiles" / "build_tiles.py"), str(public)], check=True, env=env)
    shutil.copytree(public, MOD / MOD_ID / "common" / "media", dirs_exist_ok=True)
    for info in MOD.glob(MOD_ID + "/**/mod.info"):
        text = info.read_text(encoding="utf8").rstrip("\n")
        if "tiledef=" not in text:
            info.write_text(text + "\npack=VillalbaArchitectureTiles\ntiledef=VillalbaArchitectureTiles 4637\n", encoding="utf8")
    log("packaged", MOD / MOD_ID)


if __name__ == "__main__":
    if "--package-only" not in sys.argv:
        merge()
        compile_()
    package()
