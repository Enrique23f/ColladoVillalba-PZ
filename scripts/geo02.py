from pathlib import Path as P
import requests,json,re,zipfile,io
from generator.rendering.projection import Projector
cfg=json.load(open('config/v01.json'))
p=Projector.build(*(cfg[x] for x in ('south','west','north','east','metersPerTile')))
x,y=p.min_x_m,p.min_y_m
box=f'{x},{y},{x+600},{y+600}'
import xml.etree.ElementTree as ET
import numpy as np, shapely as s
from shapely.ops import transform
from pyproj import Transformer
from PIL import Image
from collections import Counter
import hashlib
root=P('data')
for name,expected in json.load(open('config/snapshot02.json')).items():
 if hashlib.sha256((root/name).read_bytes()).hexdigest()!=expected:
  raise ValueError(f'La fuente {name} ha cambiado. Revisar la fecha y versionar los datos antes de sustituir la referencia.')
def read(t,field):
 return t.findtext('.//{*}'+field) or None
def parse(n):
 with zipfile.ZipFile(root/'bu.zip') as archive:
  for _,e in ET.iterparse(archive.open(next(k for k in archive.namelist() if k.endswith(('.building.gml','.buildingpart.gml')[n])))):
   if not e.tag.endswith('}featureMember'):continue
   elem=e[0]
   ident=read(elem,'localId')
   polys=[]
   for surf in elem.findall('.//{*}Surface'):
    if not surf.get('srsName','').endswith('25830'):raise ValueError('CRS')
    for patch in surf.findall('.//{*}PolygonPatch'):
     rings=[np.fromstring(t.text,sep=' ').reshape(-1,2) for t in patch.findall('.//{*}posList')]
     if rings and rings[0][:,0].max()>=x and rings[0][:,0].min()<=x+600 and rings[0][:,1].max()>=y and rings[0][:,1].min()<=y+600:
      polys.append(s.Polygon(rings[0],rings[1:]).buffer(0))
   if polys:
    poly=s.union_all(polys)
    info={field:read(elem,field) for field in (['beginning','currentUse','numberOfDwellings','value','horizontalGeometryEstimatedAccuracy'] if not n else ['numberOfFloorsAboveGround','numberOfFloorsBelowGround','heightBelowGround'])}
    yield ident,poly,info
   e.clear()
def layer(name,features):
 (root/(name+'.geojson')).write_text(json.dumps(dict(type='FeatureCollection',crs={'type':'name','properties':{'name':'urn:ogc:def:crs:EPSG::25830'}},features=features),ensure_ascii=False),encoding='utf8')
def feat(g,**p):return dict(type='Feature',geometry=s.geometry.mapping(g),properties=p)
def raster(n):
 im=Image.open(root/(n+'.tif'))
 res=im.tag_v2[33550][0]
 assert np.allclose(im.tag_v2[33922][3:5],[x,y+600],rtol=0,atol=.01)
 j,i=np.indices((im.height,im.width))
 return np.array(im).astype(float),x+(i+.5)*res,y+600-(j+.5)*res
h,X,Y=raster('mdsn_e025')
ground,I,J=raster('mdt')
diff=raster('mds05')[0]-ground
print('MDT',ground.min(),ground.max(),'vegetation pixels',int((raster('mdsn_v025')[0]>0).sum()))
def heights(g):
 a=h[s.contains_xy(g,X,Y)]
 b=diff[s.contains_xy(g,I,J)]
 return dict(n=len(a),p50=float(np.median(a)) if len(a) else None,p90=round(float(np.percentile(a,90)),1) if len(a) else None,mds_mdt=float(np.median(b)) if len(b) else None)
cat=list(parse(0))
parts=list(parse(1))
print('BU, parts',len(cat),len(parts))
layer('parts',[feat(g,ref=k,**attr,**heights(g)) for k,g,attr in parts])
layer('bu',[feat(g,ref=k,**attr) for k,g,attr in cat])
tree=s.STRtree([g for _,g,_ in cat])
to=Transformer.from_crs(4326,25830,always_xy=True).transform
osm=json.load(open('generated/ColladoVillalba/ColladoVillalba_buildings.geojson',encoding='utf8'))['features']
rules=json.load(open('config/pilots.json',encoding='utf8'))
profile=json.load(open('config/villalba.json',encoding='utf8'))['templates']
records=[]
def attr(v,status='VERIFIED'):return dict(value=v,confidence=status if v is not None else 'UNKNOWN')
for i,f in enumerate(osm):
 tags=f['properties']
 g=s.transform(s.geometry.shape(f['geometry']),to,interleaved=False).buffer(0)
 key=str(tags.get('osm_id') or hashlib.sha256(g.wkb).hexdigest()[:14])
 scores=[]
 for idx in tree.query(g):
  ref,b,info=cat[idx]
  a=g.intersection(b).area
  if a>1:scores.append(dict(ref=ref,area=round(b.area,2),iou=round(a/g.union(b).area,4),coverage=round(a/g.area,4),distance=round(g.centroid.distance(b.centroid),2),**info))
 scores.sort(key=lambda t:-t['iou'])
 best=scores[0] if scores and scores[0]['iou']>=.55 and (len(scores)==1 or scores[1]['coverage']<.2) else None
 pilot=rules.get(key,{})
 vals=dict(osm_id=attr(tags.get('osm_id')),cat_id=attr(best['ref'] if best else None,'ESTIMATED'),usage=attr(tags.get('building')),levels=attr(tags.get('building:levels')),height_m=attr(heights(g)['p50'],'ESTIMATED'),template=attr(pilot.get('template','KnoxMap'),'PROCEDURAL'))
 for prop in ['material','colour','roof']:vals[prop]=attr(pilot.get(prop),'ESTIMATED')
 kind=next((k for k,t in profile.items() if tags.get('building') in t['building']),None)
 if tags.get('shop')=='mall':kind='centro'
 vals['typology']=attr(kind,'ESTIMATED')
 if pilot:
  vals['cat_id']=attr(pilot['ref'],'ESTIMATED')
  vals['parts']=attr([pilot['ref']+'_part'+str(q) for q in pilot['parts']])
  vals['selection']=attr('manual','VERIFIED')
  vals['height_m']=attr(heights(s.union_all([b for k,b,_ in parts if k in vals['parts']['value']]))['p50'],'ESTIMATED')
 records.append(feat(g,key=key,source_index=i,attributes=vals,sources=['OSM 2026-12-13','DGC 2026-08-21','IGN MDSnE25']+pilot.get('refs',[]),area=round(g.area,2),candidates=scores,heights=heights(g)))
 if pilot:
  print(key,g.area,heights(g),scores[:3])
  print('parts',[(k,round(b.area),a['numberOfFloorsAboveGround'],a['numberOfFloorsBelowGround'],heights(b)['p50']) for k,b,a in parts if b.intersection(g).area>2][:25])
  print('local',[(round(a-x,1),round(y+600-b,1)) for a,b in g.simplify(1).exterior.coords][:25])
groups=Counter(t['properties']['attributes']['cat_id']['value'] for t in records)
for f in records:
 props=f['properties']; c=props['attributes']['cat_id']
 if props['key'] not in rules and c['value'] and groups[c['value']]>1:c.update(attr(None))
print('unique',sum(v==1 for k,v in groups.items() if k),'ambiguous links',sum(v for k,v in groups.items() if k and v>1))
geoms=[s.geometry.shape(f['geometry']) for f in records]
tree=s.STRtree(geoms)
pairs=[]
for i,g in enumerate(geoms):
 for j in tree.query(g):
  if i>=j:continue
  area=g.intersection(geoms[j]).area
  if area>1:pairs.append([records[i]['properties']['key'],records[j]['properties']['key'],round(area,2)])
(root/'overlaps.json').write_text(json.dumps(pairs))
print('overlap >1 m2',len(pairs),[t for t in pairs if any(q in rules for q in t[:2])])
layer('registry',records)
