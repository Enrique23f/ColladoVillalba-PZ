"""Static checks for separable modules (no game needed)."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parents[1] / "modules"
ok = True
for mod in root.iterdir():
    info = (mod / "42/mod.info").read_text(encoding="utf8")
    ok &= "require=" in info and "id=" in info
    ok &= not (mod / "common/media/maps").exists()          # must not shadow the base map
    for lua in mod.rglob("*.lua"):
        t = lua.read_text(encoding="utf8")
        ok &= t.isascii() or all(l.lstrip().startswith("--") for l in t.splitlines() if not l.isascii())
cfg = (root / "ColladoVillalbaHistoria/common/media/lua/shared/CVHistoria/CVH_Config.lua").read_text()
z = dict(re.findall(r"(x1|y1|x2|y2) = (\d+)", cfg))
sx, sy = map(int, re.search(r"SPAWN = \{ x = (\d+), y = (\d+)", cfg).groups())
ok &= int(z["x1"]) <= sx <= int(z["x2"]) and int(z["y1"]) <= sy <= int(z["y2"])
ok &= all(0 <= int(v) < 600 for v in z.values())
print("Modules OK" if ok else "Modules FAIL"); sys.exit(0 if ok else 1)
