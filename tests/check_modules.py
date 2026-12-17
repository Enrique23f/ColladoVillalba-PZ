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
ox, oy = map(int, re.search(r"OFFSET = \{ x = (\d+), y = (\d+)", cfg).groups())
perim = cfg[cfg.index("CVH.PERIMETER"):cfg.index("}", cfg.index("CVH.PERIMETER") + 20) + 1]
poly = [(int(a), int(b)) for a, b in re.findall(r"P\((\d+), (\d+)\)", perim)]
sx, sy = map(int, re.search(r"SPAWN = \{ x = (\d+) \+ O.x, y = (\d+) \+ O.y", cfg).groups())
def inside(x, y):
    c, j = False, len(poly) - 1
    for i, (ax, ay) in enumerate(poly):
        bx, by = poly[j]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: c = not c
        j = i
    return c
ok &= len(poly) >= 3 and inside(sx + .5, sy + .5)
ok &= all(0 <= x < 600 and 0 <= y < 600 for x, y in poly)          # measured in the 0.2 frame
ok &= "MISSIONS_ENABLED = false" in cfg
print("Modules OK" if ok else "Modules FAIL"); sys.exit(0 if ok else 1)
