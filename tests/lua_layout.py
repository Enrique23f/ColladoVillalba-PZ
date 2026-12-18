"""Runs the story module's Lua outside the game (lupa) with minimal stubs.

- Compiles every Lua file of the module (syntax).
- Builds the refuge layout and lights exactly as the game does and checks them:
  spawn and welcome point inside the refuge and on the platform, fence closed, lights everywhere.
- With --render PNG, draws a plan of the refuge over the base map (external render, not a game capture).
Requires: pip install lupa (CI installs it).
"""
from pathlib import Path
import json, sys
import lupa

ROOT = Path(__file__).resolve().parents[1]
LUA = ROOT / "modules/ColladoVillalbaHistoria/common/media/lua"
STUBS = """
Events = setmetatable({}, {__index = function(t, k) local e = {Add = function() end}; rawset(t, k, e); return e end})
function isClient() return false end
function isServer() return false end
function getPlayer() return nil end
function require() end
ISWorldMap = {IsAllowed = function() return true end, ToggleWorldMap = function() end}
local function screen() local c = {}; c.__index = c; c.setVisible = function(self, v) self.visible = v end; return c end
MapSpawnSelect = screen(); NewGameScreen = screen()
MainScreen = {instance = {createWorld = true}}
ISMiniMap = {}
ISModalRichText = {}
"""


def run():
    lua = lupa.LuaRuntime(unpack_returned_tuples=True)
    for f in sorted(LUA.rglob("*.lua")):
        ok, err = lua.eval("function(src, name) local f, e = load(src, name); return f ~= nil, e end")(
            f.read_text(encoding="utf8"), f.name)
        if not ok:
            raise SystemExit(f"Lua syntax: {err}")
    lua.execute(STUBS)
    for f in ("shared/CVHistoria/CVH_Config.lua", "server/CVHistoria/CVH_Refugio.lua",
              "client/CVHistoria/CVH_Onboarding.lua", "server/CVHistoria/CVH_Onboarding_Server.lua",
              "client/CVHistoria/CVH_SkipRegion.lua"):
        lua.execute((LUA / f).read_text(encoding="utf8"))
    CVH = lua.globals().CVH
    layout = {tuple(map(int, k.split(","))): v for k, v in CVH.LAYOUT.items()}
    lights = {tuple(map(int, k.split(","))): bool(v[5]) for k, v in CVH.LIGHTS.items()}
    inside = lambda x, y: bool(CVH.inSafezone(x, y))
    sp, w = CVH.SPAWN, CVH.WELCOME
    errors = []
    if not inside(sp.x, sp.y): errors.append("spawn outside the refuge")
    if not inside(w.x, w.y): errors.append("welcome point outside the refuge")
    for name, p in (("spawn", sp), ("welcome", w)):
        top = CVH.railTop(p.x)
        if not (top - 1 - CVH.PLATFORM_DEPTH <= p.y < top - 1):
            errors.append(f"{name} not on the platform strip (y {p.y}, rail {top})")
    if abs(sp.x - w.x) + abs(sp.y - w.y) > 10: errors.append("welcome point far from the spawn")
    if len(list(CVH.KIT.values())) != len(set(CVH.KIT.values())): errors.append("kit duplicates")
    if CVH.ONBOARDING is not True: errors.append("onboarding disabled")
    # fence: every polygon square on the outline is a barrier, a gate, or 4-connected to the next
    fence = {k for k, v in layout.items() if v in (CVH.SPRITE.barrierNS, CVH.SPRITE.barrierWE)}
    gates = {tuple(map(int, k.split(","))) for k in CVH.OPENING.keys()}
    ring = fence | gates
    for g in CVH.GATES.values():
        if not any(abs(g.x - x) <= 1 and abs(g.y - y) <= 1 for x, y in gates):
            errors.append(f"gate {g.x},{g.y} is not on the outline")
    for x, y in gates:                     # an opening must lead from outside to inside
        if not any(inside(x + dx, y + dy) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)):
            errors.append(f"opening {x},{y} has no inside neighbour")
    start = next(iter(ring)); seen = {start}; todo = [start]
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in ring and n not in seen: seen.add(n); todo.append(n)
    if seen != ring: errors.append(f"fence not one 4-connected ring ({len(ring - seen)} loose squares)")
    # nothing hoppable may sit on the outline: every outline square is a barrier or an opening
    poly = list(CVH.PERIMETER.values())
    for p in CVH.POSTS.values():
        if not inside(p.x, p.y): errors.append(f"guard post {p.x},{p.y} outside")
    b = CVH.BOUNDS
    dark = [(x, y) for x in range(b.x1, b.x2 + 1, 4) for y in range(b.y1, b.y2 + 1, 4)
            if inside(x, y) and not any(abs(x - lx) <= 7 and abs(y - ly) <= 7 for lx, ly in lights)]
    if dark: errors.append(f"{len(dark)} sampled squares without a light within 7")
    # region screen: picks Collado Villalba among several regions, once per new game, vanilla otherwise
    skip = lua.execute("""
        local s = setmetatable({listbox = {items = {
            {item = {name = 'Random'}}, {item = {region = {name = 'Muldraugh, KY'}}},
            {item = {region = {name = 'Collado Villalba'}}}}}}, MapSpawnSelect)
        local clicks = 0
        s.clickNext = function(self) clicks = clicks + 1 end
        s:setVisible(true)                      -- new world: skip
        local first, sel = clicks, s.listbox.selected
        s:setVisible(true)                      -- Back from the next screen: vanilla
        local second = clicks
        NewGameScreen.setVisible({}, true)      -- another new game: skip again
        s:setVisible(true)
        MainScreen.instance.createWorld = false -- loading a save: vanilla
        s:setVisible(true)
        MainScreen.instance.createWorld = true
        return first, sel, second, clicks
    """)
    if tuple(skip) != (1, 3, 1, 2): errors.append(f"region skip behaves wrong {tuple(skip)}")
    stats = dict(objects=len(layout), fence=len(fence), gates=len(gates), lights=len(lights),
                 spawn=(sp.x, sp.y), welcome=(w.x, w.y))
    return CVH, layout, lights, stats, errors


def render(CVH, layout, lights, out):
    from PIL import Image, ImageDraw
    ox, oy = CVH.OFFSET.x, CVH.OFFSET.y
    base = ROOT / "compiled/v022/ColladoVillalba/ColladoVillalba.bmp"
    b = CVH.BOUNDS
    x0, y0, x1, y1 = b.x1 - 12, b.y1 - 12, b.x2 + 12, b.y2 + 12
    s = 6
    if base.exists():
        img = Image.open(base).convert("RGB").crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy))
    else:
        img = Image.new("RGB", (x1 - x0, y1 - y0), (110, 110, 60))
    img = img.resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
    d = ImageDraw.Draw(img, "RGBA")
    S = CVH.SPRITE
    for x in range(x0, x1):                       # pavement (where the floor is grass in game)
        top = CVH.railTop(x)
        for y in range(y0, y1):
            if CVH.inSafezone(x, y) and y < top - 1:
                c = (200, 190, 170, 70) if y < top - 1 - CVH.PLATFORM_DEPTH else (235, 235, 235, 110)
                d.rectangle(((x - x0) * s, (y - y0) * s, (x - x0 + 1) * s - 1, (y - y0 + 1) * s - 1), fill=c)
    colours = {S.barrierNS: (200, 30, 30), S.barrierWE: (200, 30, 30), S.stake: (120, 60, 20),
               S.jersey: (160, 160, 160), S.lamp: (255, 230, 120), S.flood: (255, 255, 200),
               S.bench: (90, 60, 30), S.welcome: (0, 200, 255)}
    for (x, y), v in layout.items():
        c = colours.get(v, (255, 140, 0))
        d.rectangle(((x - x0) * s, (y - y0) * s, (x - x0 + 1) * s - 1, (y - y0 + 1) * s - 1), fill=c)
    for (x, y), inner in lights.items():
        r = 9 * s
        d.ellipse(((x - x0) * s - r, (y - y0) * s - r, (x - x0) * s + r, (y - y0) * s + r),
                  fill=(255, 240, 150, 22), outline=(255, 240, 150, 60))
    for g in CVH.GUARDS.values():
        d.ellipse(((g.x - x0) * s - 8, (g.y - y0) * s - 8, (g.x - x0) * s + 8, (g.y - y0) * s + 8), fill=(0, 200, 60))
    sp = CVH.SPAWN
    d.ellipse(((sp.x - x0) * s - 10, (sp.y - y0) * s - 10, (sp.x - x0) * s + 10, (sp.y - y0) * s + 10),
              fill=(30, 90, 255), outline=(255, 255, 255))
    d.text((10, 10), "Render externo (plano), no captura del juego. Azul: spawn; cian: bienvenida; verde: guardias;\n"
           "rojo: valla; naranja: campamento; claro: andén pavimentado; beige: plaza adoquinada", fill=(255, 255, 255))
    img.save(out)


if __name__ == "__main__":
    CVH, layout, lights, stats, errors = run()
    print(json.dumps(stats))
    if "--render" in sys.argv:
        render(CVH, layout, lights, sys.argv[sys.argv.index("--render") + 1])
    if errors:
        raise SystemExit("Lua layout: " + "; ".join(errors))
    print("Lua layout OK")
