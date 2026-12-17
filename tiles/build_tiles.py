"""Villalba Architecture Tiles: shopping-centre facade signs and pilasters for the 0.2.2 prototype.

The Calle Real facade of the Canguro (local x+y ~ 74 in ColladoVillalba_0000.tbx) is a 45-degree
staircase, so it reads horizontally on screen. Signs are drawn flat in screen space and sliced into
128 px columns, one per square on the line just outside the facade (every second x-y diagonal).
Signs use generic labels. Real business names and logos are applied only by the untracked
tiles/brands_private.py (local prototype); public redistribution needs the owners' permission.
"""
from pathlib import Path
import os
import io, json, sys
import numpy as np
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import pzformats

HERE = Path(__file__).parent
SHEET = "villalba_architecture_01"
PACK = "VillalbaArchitectureTiles"
TW, TH, LV = 128, 256, 192          # 2x tile canvas and level height on screen
TOP = 2 * LV                         # canvas row where the z=0 sprite starts
CH = TOP + TH + 96                   # canvas height, with margin for per-column shifts
FONT = "C:/Windows/Fonts/"
ORANGE, YELLOW, DARK = (238, 98, 24), (255, 206, 22), (34, 30, 28)


def font(name, size):
    return ImageFont.truetype(FONT + name, size)


def emblem(d, cx, cy, s, fill=ORANGE, line=DARK):
    """Generic round emblem (public build). The real logo lives only in brands_private.py."""
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=fill, outline=line, width=4)


def text(d, xy, s, f, fill, stroke=DARK, sw=3, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


# ---- artwork, drawn in screen space; y is canvas row (z=0 sprite starts at TOP) ----
SHOP_Y = TOP + 50                    # just below the pale awnings of the shop fronts

def main_sign(w):
    im = Image.new("RGBA", (w, CH)); d = ImageDraw.Draw(im)
    emblem(d, w / 2, 150, 56)
    text(d, (w / 2, 280), "CENTRO", font("ariblk.ttf", 92), YELLOW, sw=5)
    text(d, (w / 2, 342), "COMERCIAL", font("ariblk.ttf", 46), YELLOW, sw=4)
    return im

def panel(w, label, bg, fg, f, sub=None, border=None):
    im = Image.new("RGBA", (w, CH)); d = ImageDraw.Draw(im)
    d.rectangle([6, SHOP_Y, w - 7, SHOP_Y + 54], fill=bg, outline=border or DARK, width=3)
    if sub:
        text(d, (w / 2, SHOP_Y + 20), label, f, fg, sw=2)
        text(d, (w / 2, SHOP_Y + 43), sub, font("ariblk.ttf", 15), fg, sw=1)
    else:
        text(d, (w / 2, SHOP_Y + 28), label, f, fg, sw=2)
    return im

def pilaster(_w):
    im = Image.new("RGBA", (TW, CH)); d = ImageDraw.Draw(im)
    x0, x1 = 52, 76
    d.rectangle([x0, 70, x1, TOP + 205], fill=(226, 205, 168))
    d.rectangle([x1 - 7, 70, x1, TOP + 205], fill=(188, 166, 130))     # shaded return
    d.rectangle([x0, 70, x0 + 3, TOP + 205], fill=(240, 224, 194))     # lit edge
    for y in range(70 + LV // 2, TOP + 205, LV // 2):                  # panel joints
        d.line([x0, y, x1, y], fill=(176, 156, 122), width=2)
    return im

SIGNS = {   # slot: (art, columns on x-y diagonals (odd), levels). Generic labels in the public build.
    "shop_a":  (lambda w: panel(w, "TIENDA", (18, 18, 18), (124, 232, 52), font("ariblk.ttf", 32)), [9, 11], [0]),
    "shop_b":  (lambda w: panel(w, "GALERIA", (18, 18, 18), YELLOW, font("ariblk.ttf", 30), sub="COMERCIAL"), [21, 23, 25], [0]),
    "shop_c":  (lambda w: panel(w, "MODA", (32, 42, 66), (250, 250, 250), font("ariblk.ttf", 30)), [29, 31], [0]),
    "shop_d":  (lambda w: panel(w, "MODA", (246, 244, 238), DARK, font("ariblk.ttf", 34)), [35, 37], [0]),
    "shop_e":  (lambda w: panel(w, "MODA", (246, 244, 238), DARK, font("ariblk.ttf", 34)), [45, 47], [0]),
    "main":    (main_sign, [41, 43, 45, 47, 49], [1, 2]),
}
if os.environ.get("VAT_PUBLIC") != "1":  # local prototype only: real names and logo
    try:
        import brands_private
        brands_private.apply(globals())
    except ImportError:
        pass
PILASTERS = []  # the stepped wall already reads as piers; see docs
_UNUSED = [d for d in range(8, 52, 4) if not any(min(c) - 1 <= d <= max(c) + 1 for _, c, _ in SIGNS.values())]


def hvac(_w):
    """Rooftop air-handling unit: grey isometric box with a fan grille (one 2x tile)."""
    im = Image.new("RGBA", (TW, TH)); d = ImageDraw.Draw(im)
    h = 46
    top = [(64, 150 - h), (112, 174 - h), (64, 198 - h), (16, 174 - h)]
    d.polygon([(16, 174 - h), (64, 198 - h), (64, 198), (16, 174)], fill=(150, 152, 150))
    d.polygon([(64, 198 - h), (112, 174 - h), (112, 174), (64, 198)], fill=(118, 120, 120))
    d.polygon(top, fill=(186, 188, 186), outline=(90, 92, 92))
    d.ellipse([46, 160 - h, 82, 178 - h], fill=(70, 72, 74), outline=(40, 40, 40), width=2)
    for x in range(22, 62, 6):
        d.line([x, 180 - h + (x - 16) // 2, x, 168 + (x - 16) // 2], fill=(120, 122, 122))
    return im


BEIGE, SHADE, LIGHT, JOINT = (224, 207, 176), (190, 170, 138), (240, 228, 204), (178, 158, 126)


def skin(cols):
    """Flat continuous facade for floors 1-2: hides the 45-degree sawtooth behind beige panels,
    with piers every three columns, a parapet cap and the main sign baked in."""
    w = len(cols) * TW
    im = Image.new("RGBA", (w, CH)); d = ImageDraw.Draw(im)
    d.rectangle([0, 6, w, TOP - 2], fill=BEIGE)
    d.rectangle([0, 0, w, 12], fill=LIGHT)                      # parapet cap
    d.line([0, 13, w, 13], fill=JOINT, width=2)
    for y in range(13 + LV // 2, TOP, LV // 2):                  # horizontal panel joints
        d.line([0, y, w, y], fill=JOINT, width=1)
    for k in range(0, len(cols) + 1, 3):                         # piers
        x = k * TW - 14
        d.rectangle([x, 0, x + 28, TOP - 2], fill=LIGHT)
        d.rectangle([x + 20, 14, x + 28, TOP - 2], fill=SHADE)
    if 41 in cols:
        k = cols.index(41)
        sign = main_sign(5 * TW)
        im.alpha_composite(sign.crop((0, 0, 5 * TW, TOP)), (k * TW, 0))
    return im


def canopy(w):
    """Dark entrance marquee projecting over the gallery door."""
    im = Image.new("RGBA", (w, CH)); d = ImageDraw.Draw(im)
    d.rectangle([4, TOP + 8, w - 5, TOP + 30], fill=(52, 50, 48), outline=(25, 25, 25), width=2)
    d.rectangle([4, TOP + 30, w - 5, TOP + 38], fill=(120, 116, 108))
    return im


def railing(w):
    """Continuous galvanised kerb railing, drawn flat along the diagonal kerb."""
    im = Image.new("RGBA", (w, CH)); d = ImageDraw.Draw(im)
    top, bot = TOP + 168, TOP + 214
    for y in (top, top + 20):
        d.line([0, y, w, y], fill=(150, 156, 160), width=3)
        d.line([0, y + 2, w, y + 2], fill=(90, 94, 98), width=1)
    for x in range(8, w, 32):
        d.line([x, top, x, bot], fill=(120, 126, 130), width=3)
    return im


def facade_edges():
    tbx = HERE.parent / "compiled/v02/ColladoVillalba/buildings/ColladoVillalba_0000.tbx"
    g = np.fromstring(ET.parse(tbx).getroot().findall("floor")[0].find("rooms").text,
                      sep=",", dtype=int).reshape(-1, 63)
    edge = {}
    for y, x in zip(*np.nonzero(g)):
        edge[int(x - y)] = max(edge.get(int(x - y), -1), int(x + y))
    return edge


def slices(art, cols, levels, edge):
    """Yield (local x, local y, z, sprite) for each column/level of a screen-space artwork."""
    s0 = min(edge[d] + 2 for d in cols)
    # All columns on ONE x+y line in front of the most protruding step: per-diagonal squares
    # left half the slices behind the vanilla piers in game (seen in PZ022, 17-12-2026).
    S = max(edge[d] + 2 for d in cols) + int(os.environ.get("VAT_AHEAD", "4"))
    S += (S + cols[0]) % 2                    # x=(S+d)/2 must be whole for odd d
    for k, d in enumerate(cols):
        s = min(S, 124 - d, 80 + d); s -= (s + d) % 2   # stay inside the 63x41 lot
        off = (s - s0) * 32                   # a farther square sits lower: lift the art
        x, y = (s + d) // 2, (s - d) // 2
        for z in levels:
            top = TOP - z * LV + off
            band = (max(0, (2 - z) * LV - top), max(0, (3 - z) * LV + 64 - top))
            crop = art.crop((k * TW, top, (k + 1) * TW, top + TH))
            mask = Image.new("L", (TW, TH), 0)
            ImageDraw.Draw(mask).rectangle([0, band[0], TW, min(TH, band[1]) - 1], fill=255)
            sprite = Image.new("RGBA", (TW, TH)); sprite.paste(crop, (0, 0), mask)
            if sprite.getbbox():
                yield x, y, z, sprite


def build(out_media, rail_ds=()):
    edge = facade_edges()
    sprites, place = [], []
    def add(art, cols, levels, layer, what, edges=edge):
        for x, y, z, sp in slices(art, cols, levels, edges):
            place.append(dict(x=x, y=y, z=z, layer=layer, idx=len(sprites), what=what))
            sprites.append(sp)
    front = [d for d in range(9, 50, 2) if d in edge]
    add(skin(front), front, [1, 2], "WallFurniture2", "skin")
    # Parapet on the roof level: covers the stepped roof edge above the skin (canvas rows -30..12).
    s0 = min(edge[d] + 2 for d in front)
    for d in front:
        s = edge[d] + 2; off = (s - s0) * 32
        sp = Image.new("RGBA", (TW, TH)); g = ImageDraw.Draw(sp)
        r0, r1 = LV - 30 - off, LV + 12 - off
        g.rectangle([0, r0, TW - 1, r1], fill=BEIGE)
        g.rectangle([0, r0, TW - 1, r0 + 8], fill=LIGHT)
        g.line([0, r1, TW, r1], fill=JOINT, width=2)
        place.append(dict(x=(s + d) // 2, y=(s - d) // 2, z=3, layer="WallFurniture2", idx=len(sprites), what="parapet"))
        sprites.append(sp)
    add(canopy(3 * TW), [13, 15, 17], [0], "WallFurniture2", "canopy")
    if rail_ds:
        add(railing(len(rail_ds) * TW), list(rail_ds), [0], "Furniture2", "railing", {d: 81 for d in rail_ds})
    for name, (draw, cols, levels) in SIGNS.items():
        if name == "main":
            continue  # baked into the facade skin
        art = draw(len(cols) * TW)
        for x, y, z, sp in slices(art, cols, levels, edge):
            place.append(dict(x=x, y=y, z=z, layer="Furniture2", idx=len(sprites), what=name))
            sprites.append(sp)
    pil = pilaster(TW)
    cache = {}
    for d in PILASTERS:
        for x, y, z, sp in slices(pil, [d], [0, 1, 2], edge):
            key = sp.tobytes()
            if key not in cache:
                cache[key] = len(sprites); sprites.append(sp)
            place.append(dict(x=x, y=y, z=z, layer="WallFurniture2", idx=cache[key], what="pilaster"))
    place.append(dict(x=-1, y=-1, z=3, layer="Furniture", idx=len(sprites), what="hvac"))
    sprites.append(hvac(TW))
    cols = 8
    rows = -(-len(sprites) // cols)
    sheet = Image.new("RGBA", (cols * TW, rows * TH))
    for i, sp in enumerate(sprites):
        sheet.paste(sp, (i % cols * TW, i // cols * TH))
    out_media.mkdir(parents=True, exist_ok=True)
    sheet.save(HERE / f"{SHEET}.png")
    # Texture pack: one page, trimmed frames with offsets, as Erika's Tiles does.
    atlas = Image.new("RGBA", (2048, 2048)); entries = []; px = py = rowh = 0
    for i, sp in enumerate(sprites):
        bx = sp.getbbox(); fr = sp.crop(bx)
        if px + fr.width > 2048:
            px, py, rowh = 0, py + rowh + 1, 0
        atlas.paste(fr, (px, py))
        entries.append((f"{SHEET}_{i}", px, py, fr.width, fr.height, bx[0], bx[1], TW, TH))
        px += fr.width + 1; rowh = max(rowh, fr.height)
    atlas = atlas.crop((0, 0, 2048, py + rowh + 1))
    buf = io.BytesIO(); atlas.save(buf, "PNG")
    (out_media / "texturepacks").mkdir(exist_ok=True)
    pzformats.write_pack(out_media / "texturepacks" / f"{PACK}.pack", [(PACK + "0", buf.getvalue(), entries)])
    tiles = [{"CustomName": "Sign"} for _ in range(cols * rows)]
    pzformats.write_tdef(out_media / f"{PACK}.tiles",
                         [dict(name=SHEET, image=SHEET, w=cols, h=rows, id=1, tiles=tiles)])
    # B42 needs a depth texture per sprite. Borrow vanilla ones, as Erika's Tiles does:
    # flat wall-mounted sign depth for facade pieces, a box for the rooftop unit.
    hv = {q["idx"] for q in place if q["what"] == "hvac"}
    lines = [f"\t{SHEET}_{i} = {'trashcontainers_01_16' if i in hv else 'signs_one-off_02_274'}," for i in range(len(sprites))]
    (out_media / "tileDepthTextureAssignments.txt").write_text(
        "tileDepthTextureAssignments\n{\n\tVERSION = 1,\n" + "\n".join(lines) + "\n}\n", encoding="utf8")
    for p in place:
        p["tile"] = f"{SHEET}_{p.pop('idx')}"
    (HERE / "placements.json").write_text(json.dumps(place, indent=1))
    print("sprites", len(sprites), "placements", len(place))
    return place


if __name__ == "__main__":
    # python build_tiles.py [out_dir]; set VAT_PUBLIC=1 for the redistributable sheet (generic signs)
    # Keep sprite indices stable: reuse the railing diagonals recorded by the last full build
    # (scripts/refine022.py derives them from the map), so the compiled Canguro keeps matching.
    recorded = (HERE / "placements.json").read_bytes()
    rails = sorted({p["x"] - p["y"] for p in json.loads(recorded) if p["what"] == "railing"})
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "media"
    place = build(out, rails)
    if out != HERE / "media":                 # side builds must not rewrite the recorded placements
        (HERE / "placements.json").write_bytes(recorded)
