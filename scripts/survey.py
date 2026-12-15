import osmium as o, shapely as s, hashlib, json
from pyproj import Geod
from pathlib import Path
src=Path("data/madrid.osm.pbf")
if hashlib.md5(src.read_bytes()).hexdigest()!="7e0af841b13870d9baf4c91f7420eb3b":raise ValueError("PBF incorrecto")
f=o.geom.WKBFactory()
areas=o.FileProcessor(src).with_areas().with_filter(o.filter.EntityFilter(o.osm.AREA)).with_filter(o.filter.TagFilter(("name","Collado Villalba")))
for a in areas:
    if a.tags.get("admin_level")=="8":
        town=s.from_wkb(f.create_multipolygon(a))
        print("relation",a.orig_id(),town.bounds,abs(Geod(ellps="WGS84").geometry_area_perimeter(town)[0])/1e6)
        Path("data/municipio.geojson").write_text(s.to_geojson(town))
        break
else: raise ValueError("municipio")
s.prepare(town)

pts=[]
for a in o.FileProcessor(src).with_locations().with_filter(o.filter.KeyFilter("building","name")):
    if a.is_relation(): continue
    if a.is_node(): x,y=a.location.lon,a.location.lat
    else:
        if not a.nodes or not a.nodes[0].location.valid():continue
        x,y=a.nodes[0].lon,a.nodes[0].lat
    if not (-4.1<x<-3.9 and 40.58<y<40.70):continue
    if not s.contains_xy(town,x,y):continue
    name=a.tags.get("name","")
    if a.is_way() and "building" in a.tags: pts.append((x,y))
    if any(w in name.lower() for w in ["calle real","canguro","planetocio","los valles","hospital general","ayuntamiento","biblioteca","laguna"]) or a.tags.get("railway")=="station":
        print(name,a.id,round(y,6),round(x,6))
print("buildings",len(pts),s.bounds(s.multipoints(pts)))
Path("data/points.json").write_text(json.dumps(pts))
