"""Local 0.2.2 variant: 0.2.1 plus continuous pale awnings and Calle Real street lamps."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import xml.etree.ElementTree as ET

os.environ.update(KNOXMAP_NO_MOD_TILES="1", KNOXMAP_NO_DISCORD="1")
import numpy as np
from tools import compile_map, make_map_mod, validate_tbx
from tools.render_lots import render
from knoxbuild.structures import render_tiles_tbx

ROOT = Path(__file__).resolve().parents[1]
NAME = "ColladoVillalba"
BASE = ROOT / "compiled/v02" / NAME
OUT = ROOT / "compiled/v022" / NAME
LOG = ROOT / "logs/v022"
MOD = ROOT / "releases/v022"
PALE = "floors_interior_tilesandwood_01_011"
SAND = "floors_exterior_tilesandstone_01_080"
DARK = "floors_exterior_street_01_016"
PANEL = "floors_interior_tilesandwood_01_022"
VIEWS = {"canguro": (380,34,73,53,.28), "estacion": (207,508,51,51,.34),
         "fuente": (448,18,33,33,.43), "plaza": (380,10,109,80,.18),
         "fachada": (420,50,32,32,.6), "esquina": (436,40,30,30,.6)}


def layer(root, z, kind, tiles):
    table = root.find("user_tiles")
    names = [e.get("tile") for e in table]
    for name in sorted(set(tiles.values())-set(names)):
        ET.SubElement(table, "tile", tile=name)
        names.append(name)
    floor = root.findall("floor")[z]
    target = floor.find(f"tiles[@layer='{kind}']")
    if target is None:
        target = ET.SubElement(floor, "tiles", layer=kind)
    w, h = int(root.get("width")), int(root.get("height"))
    grid = np.zeros((h+1, w+1), int)
    for (x,y), name in tiles.items():
        grid[y,x] = names.index(name)+1
    target.text = "\n"+",\n".join(",".join(map(str,row)) for row in grid)+"\n"


def entry(root, category, west):
    entries = root.findall("tile_entry")
    new = ET.Element("tile_entry", category=category)
    for n, side in enumerate(("West","North","NorthWest","SouthEast")):
        ET.SubElement(new, "tile", enum=side, tile=f"walls_commercial_01_{west+n:03}")
    root.insert(list(root).index(entries[-1])+1, new)
    return str(len(entries)+1)


def glass(root, mall):
    ext = entry(root, "exterior_walls", 32)
    inside = entry(root, "interior_walls", 32)
    shades = {}
    count = 0
    for z, floor in enumerate(root.findall("floor")[:3 if mall else 2]):
        grid = np.fromstring(floor.find("rooms").text, sep=",", dtype=int).reshape(-1,int(root.get("width")))
        doors = {(int(o.get("x")),int(o.get("y")),o.get("dir")) for o in floor.findall("object[@type='door']")}
        for o in list(floor.findall("object[@type='window']")):
            x,y = int(o.get("x")), int(o.get("y"))
            if mall and (x < 41 or grid[y,x]):
                continue
            floor.remove(o)
        for y,x in zip(*np.nonzero(grid)):
            for dx,dy,d in [(1,0,"W"),(0,1,"N"),(-1,0,"W"),(0,-1,"N")]:
                if grid[y+dy,x+dx]:
                    continue
                i,j = int(x+max(dx,0)),int(y+max(dy,0))
                front = dx+dy > 0
                door = (i,j,d) in doors
                if mall:
                    if z or not front or i < 41:
                        continue
                    # Pale awnings on the corner, dark over the gallery entrance.
                    base = 70  # 0.2.2: one continuous run of pale striped awnings
                    shades[i,j] = f"walls_decoration_01_{base+(d=='W'):03}"
                    pane = j%6 != 0
                else:
                    # Central bays facing the taxi plaza, then grouped side panes.
                    plaza = not front and i <= 30
                    pane = (plaza and 11 <= i <= 29 and i not in (15,23,27)
                            and (z or 17 <= i <= 25)) or (
                                front and (i if d=="N" else j)%6 in (1,2,3,4)
                                and (z or j>=28 or 18<=j<=24))
                if not pane or door:
                    continue
                ET.SubElement(floor,"object",type="wall",length="1",InteriorTile=inside,
                              ExteriorTrim="0",InteriorTrim="0",x=str(i),y=str(j),
                              dir="N" if d=="W" else "W",Tile=ext)
                count += 1
    layer(root,0,"WallFurniture",shades)
    print("glass",count,"awnings",len(shades))


def mall_roof(root):
    mask = np.fromstring(root.findall("floor")[2].find("rooms").text,sep=",",dtype=int).reshape(-1,63)
    roof = {}
    for y,x in zip(*np.nonzero(mask)):
        if min(x,y)<1 or x>=62 or y>=40:
            raise ValueError("Roof outside pilot bounds")
        if not all((mask[y-1,x],mask[y+1,x],mask[y,x-1],mask[y,x+1])):
            roof[x,y] = "floors_exterior_tilesandstone_01_003"
        # Western roof has three adjoining spans. Keep a light seam at each ridge.
        if x<23 and y>=17 and 26<=x+y<=47:
            roof[x,y] = (SAND if (x+y)%8==0 else
                         "floors_exterior_street_01_017" if (x+y)%8<4 else DARK)
        if (20<=x<36 and 12<=y<=13 or 22<=x<33 and 16<=y<=17 or
            38<=x<43 and 15<=y<=16 or 44<=x<47 and 60<=x+y<=62):
            roof[x,y] = PANEL
    layer(root,3,"FloorFurniture",roof)
    # Recessed gallery entrance reads as a dark soffit, not a row of tiny shades.
    canopy = {(x,y):DARK for x in range(43,50) for y in range(27,35)
              if 77<=x+y<=78 and not mask[y,x]}
    # 0.2.2: the dark soffit is replaced by the canopy sprite (Villalba Architecture Tiles).
    # 0.2.2: modern street lamps between the Calle Real tree pits (world x,508-x).
    # Inside this lot: a separate overlapping lot is dropped by the compiler.
    ground = np.fromstring(root.findall("floor")[0].find("rooms").text,sep=",",dtype=int).reshape(-1,63)
    lamps = {}
    for x in (430,435,440,445):
        i,j = x-385, 508-x-41
        if ground[j,i]:
            raise ValueError("Lamp inside a room")
        lamps[i,j] = "lighting_outdoor_01_8"
    # Street furniture from vanilla tiles: bins and a kerb railing (sawtooth on the diagonal).
    from PIL import Image
    from generator.pz_colors import PALE_CONCRETE
    terrain = Image.open(BASE/(NAME+".bmp")).convert("RGB")
    pave = lambda i,j: terrain.getpixel((385+i,41+j)) == PALE_CONCRETE
    for i in (48,58):
        j = 82-i
        if ground[j,i] or not pave(i,j):
            raise ValueError("Bin not on pavement")
        lamps[i,j] = "trashcontainers_01_26"
    # Kerb railing: a continuous custom sprite on x+y=83 where the pavement meets the road.
    rail_ds = [2*i-83 for i in range(42,63) if 0<=83-i<41 and pave(i,83-i) and not pave(i+1,83-i)]
    rail = len(rail_ds)
    layer(root,0,"Furniture",lamps)
    print("lamps 4 bins 2 railing",rail)
    # Villalba Architecture Tiles: facade signs, logo and pilasters (tiles/build_tiles.py).
    import sys
    sys.path.insert(0,str(ROOT/"tiles"))
    import build_tiles
    place = build_tiles.build(ROOT/"tiles"/"media",rail_ds)
    # The offline renderer reads sheets from KnoxMap's mapping-tools tile folder.
    import knoxpaths
    shutil.copyfile(ROOT/"tiles"/(build_tiles.SHEET+".png"),
                    knoxpaths.mapping_tools_dir()/"Tiles"/"2x"/(build_tiles.SHEET+".png"))
    for z in range(int(os.environ.get("VAT_MAXZ","3"))+1):
        for kind in ("Furniture2","WallFurniture2"):
            tiles = {(p["x"],p["y"]):(os.environ.get("VAT_FAKE") or p["tile"]) for p in place if p["z"]==z and p["layer"]==kind and p["what"]!="hvac"}
            if any(not (0<=x<63 and 0<=y<41) for x,y in tiles):
                raise ValueError("Facade tile outside the lot")
            if tiles:
                layer(root,z,kind,tiles)
    # Roof plant: HVAC units and vents from vanilla industry_02, off the solar strips.
    top = np.fromstring(root.findall("floor")[2].find("rooms").text,sep=",",dtype=int).reshape(-1,63)
    unit = os.environ.get("VAT_FAKE") or next(p["tile"] for p in place if p["what"]=="hvac")
    plant = {(30,21):unit,(33,19):unit,(48,13):unit,(51,15):unit,(14,24):unit,(40,22):"industry_02_4",
             (26,26):"industry_02_4",(55,8):"industry_02_4"}
    for (x,y) in plant:
        if not top[y,x]:
            raise ValueError("Roof plant off the roof")
    layer(root,3,"Furniture",plant)

def station_roof(root):
    from shapely.geometry import Polygon, Point
    # The pale public building has no orange commercial frieze.
    exterior = root.findall("tile_entry")[int(root.get("ExteriorWall"))-1]
    from knoxbuild import catalog as C
    palette = C.SPECIAL_STYLES["civic"]["exterior"]["tiles"]
    for t in exterior:
        if t.get("enum") in palette:
            t.set("tile",palette[t.get("enum")])
    root.set("ExteriorWallTrim","0")
    top = root.findall("floor")[2]
    for obj in top.findall("object[@type='furniture']"):
        if (obj.get("x"),obj.get("y"))==("25","28"):
            top.remove(obj)
    inset = Polygon([(19,19),(24,13),(36,16),(38,20),(28,32),(23,31)])
    for z in (1,2):
        mask = np.fromstring(root.findall("floor")[z-1].find("rooms").text,sep=",",dtype=int).reshape(-1,48)
        above = np.fromstring(root.findall("floor")[z].find("rooms").text,sep=",",dtype=int).reshape(-1,48)
        roof = {}
        for y,x in zip(*np.nonzero(mask)):
            if above[y,x]:
                continue
            p = Point(x+.5,y+.5)
            edge = not all((mask[y-1,x],mask[y+1,x],mask[y,x-1],mask[y,x+1]))
            roof[x,y] = (PALE if edge else DARK if inset.boundary.distance(p)<.56
                         else SAND if inset.contains(p) else "floors_exterior_tilesandstone_01_004")
        layer(root,z,"FloorFurniture",roof)
    # A thin overhang follows the diagonal on the plaza side.
    lip = {}
    mask = np.fromstring(root.findall("floor")[1].find("rooms").text,sep=",",dtype=int).reshape(-1,48)
    for y in range(8,32):
        x = int(np.nonzero(mask[y])[0][0])
        lip[x-1,y] = PALE
        lip[x-2,y] = PALE
    layer(root,2,"Floor",lip)


def fountain(world):
    # OSM way 793646323. Keep the existing central ornament in structures_1_0.
    # Limit the outer edge to the original traffic island, including the SW break.
    from tools.render_lots import read_header, read_squares
    p = BASE/"lots"
    ground = read_squares(p/"world_1_0.lotpack",*read_header(p/"1_0.lotheader"),(198,24,219,45))
    from PIL import Image
    from generator.pz_colors import WATER
    ground_file, veg_file = NAME+".bmp", NAME+"_veg.bmp"
    terrain = Image.open(BASE/ground_file).convert("RGB")
    plants = Image.open(BASE/veg_file).convert("RGB")
    tiles = []
    for dy in range(-9,10):
        for dx in range(-9,10):
            r = (dx**2+dy**2)**.5
            old = ground[208+dx,34+dy,0]
            if r>6.56 or not old[0].startswith("blends_natural_"):
                continue
            def add(kind,tile):
                tiles.append((9+dx,9+dy,0,kind,tile))
            pos = (464+dx,34+dy)
            plants.putpixel(pos,(0,0,0))
            if r<4.9:
                terrain.putpixel(pos,WATER)
                if 2.45<r<=3 or 4.1<r<=4.32:
                    add("FloorFurniture","blends_natural_02_007")
            elif r<5.65:
                add("Floor",SAND)
            elif dx< -3 and dy>2:
                add("Floor","floors_exterior_tilesandstone_01_007")
            else:
                add("Furniture","vegetation_ornamental_01_007")
    path = OUT/"buildings"/"plaza021.tbx"
    path.write_text(render_tiles_tbx(19,19,tiles),encoding="utf8")
    errors = validate_tbx.check(str(path))
    if errors:
        raise ValueError(errors[:4])
    cell = world.find("cell[@x='1'][@y='0']")
    ET.SubElement(cell,"lot",x="155",y="25",level="0",width="19",height="19",map="buildings/plaza021.tbx")
    print("plaza",len(tiles))
    # Calle Real. Leave the walking strip against the facade clear.
    from generator.pz_colors import PALE_CONCRETE
    grass = terrain.getpixel((464,40))
    for x in (427,432,437,442,447):
        y = 508-x
        if terrain.getpixel((x,y)) != PALE_CONCRETE:
            raise ValueError("Not pavement")
        terrain.putpixel((x,y),grass)
        plants.putpixel((x,y),(255,0,0))
    terrain.save(OUT/ground_file)
    plants.save(OUT/veg_file)


def snapshot(tag):
    for suffix,src in (("02",BASE),("022",OUT)):
        file = LOG/f"{tag}-{suffix}.png"
        x,y,w,h,scale = VIEWS[tag]
        render(str(src),x,y,w,h,scale=scale).convert("RGB").save(file)


def run(stage):
    LOG.mkdir(exist_ok=True,parents=True)
    manifest = json.loads((ROOT/"config/release02.json").read_text())
    for f,sha in manifest.items():
        if hashlib.sha256((ROOT/"releases/v02"/NAME/f).read_bytes()).hexdigest()!=sha:
            raise ValueError(f)
    pzw = NAME+".pzw"
    source = (BASE/pzw).read_text(encoding="utf8")
    world = ET.fromstring(source.replace(BASE.as_posix(),OUT.as_posix()))
    for key in ("tmxexportdir","exportdir","ZombieSpawnMap"):
        dst = Path(world.find(".//"+key).get("path")).resolve()
        if not dst.is_relative_to(OUT.resolve()):
            raise ValueError(f"Relocate the base PZW before compiling: {key}")
    for f in (BASE/"lots").glob("*"):
        if f.is_file() and f.suffix in (".bin",".lotheader",".lotpack"):
            key = "common/media/maps/Collado Villalba/"+f.name
            if hashlib.sha256(f.read_bytes()).hexdigest()!=manifest[key]:
                raise ValueError(f.name)
    if OUT.exists():
        import uuid
        backup = ROOT/"backups"/("v022-"+uuid.uuid4().hex)
        backup.parent.mkdir(exist_ok=True)
        OUT.rename(backup)
    shutil.copytree(BASE,OUT,ignore=shutil.ignore_patterns("lots","tmx",".knoxlots-cells.json"))
    for d in ("lots","tmx"):
        (OUT/d).mkdir(exist_ok=True)
    for index,fn in enumerate(("0000","0183"),1):
        path = OUT/"buildings"/f"{NAME}_{fn}.tbx"
        root = ET.parse(BASE/"buildings"/path.name).getroot()
        if stage>=index:
            glass(root,index==1)
            if index==1:
                mall_roof(root)
            else:
                station_roof(root)
            ET.indent(root)
            ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
        else:
            shutil.copyfile(BASE/"buildings"/path.name,path)
        errors = validate_tbx.check(str(path))
        if errors:
            raise ValueError(errors[:4])
    if stage>=3:
        fountain(world)
    ET.ElementTree(world).write(OUT/pzw,encoding="utf8",xml_declaration=True)
    compile_map.compile_map(str(OUT),workers=1,backend="rust",fresh=True)
    if compile_map.failed_cells(OUT) or len(list((OUT/"lots").glob("*.lotheader")))!=9:
        raise ValueError("Incomplete compilation")
    for tag in list(VIEWS)[:stage]:
        snapshot(tag)
    if stage==3:
        snapshot("plaza")
        snapshot("fachada")
        snapshot("esquina")
        if (MOD/NAME).exists():
            import uuid
            archive = ROOT/"backups"/("mod022-"+uuid.uuid4().hex)
            archive.parent.mkdir(exist_ok=True)
            (MOD/NAME).rename(archive)
        MOD.mkdir(parents=True,exist_ok=True)
        make_map_mod.package(str(OUT),"Collado Villalba",NAME,mods_dir=str(MOD))
        shutil.copyfile(ROOT/"releases/v02"/NAME/"ATTRIBUTION.txt",MOD/NAME/"ATTRIBUTION.txt")
        # Ship Villalba Architecture Tiles inside the map mod (local prototype only).
        media = MOD/NAME/"common"/"media"
        shutil.copytree(ROOT/"tiles"/"media",media,dirs_exist_ok=True)
        for info in MOD.glob(NAME+"/**/mod.info"):
            text = info.read_text(encoding="utf8").rstrip("\n")
            info.write_text(text+"\npack=VillalbaArchitectureTiles\ntiledef=VillalbaArchitectureTiles 4637\n",encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--stage",type=int,choices=[1,2,3],default=3)
    run(parser.parse_args().stage)
