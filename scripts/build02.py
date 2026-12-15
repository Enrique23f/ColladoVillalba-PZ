from pathlib import Path as P
import os,json,shutil,csv,time,sys,xml.etree.ElementTree as ET
import numpy as np,shapely as s
os.environ.update(KNOXMAP_NO_MOD_TILES='1',KNOXMAP_NO_DISCORD='1',KNOXBUILD_WORKERS='2')
from generator.rendering.projection import Projector
from pilots import model
from tools import compile_map,make_map_mod,validate_tbx

root=P(__file__).resolve().parents[1]
def read(path):return json.loads(path.read_text(encoding='utf8'))
def coords(geom):
    return ' '.join(f'{a:.2f},{b:.2f}' for a,b in geom.exterior.coords)
def run():
    name='ColladoVillalba'
    src=root/'generated'/name
    dst=root/'compiled/v02'/name
    release=root/'releases/v02'
    cfg=read(root/'config/v01.json')
    p=Projector.build(*(cfg[t] for t in ('south','west','north','east','metersPerTile')))
    x,y=p.min_x_m,p.min_y_m+p.height
    specs=read(root/'config/pilots.json')
    parts=read(root/'data/parts.geojson')['features']
    osm=read(src/f'{name}_buildings.geojson')['features']
    rows=list(csv.DictReader((src/f'{name}_placements.csv').open(encoding='utf8')))
    if (src/'.compiling').exists():raise RuntimeError('Proyecto ocupado')
    if dst.exists():
        snap=root/'backups'/time.strftime('v02-%Y%m%d-%H%M%S')
        shutil.copytree(dst,snap/name)
        if release.exists():shutil.copytree(release,snap/'package')
    shutil.copytree(src,dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('lots','.knoxlots-cells.json','.compiling','pictures','tmx'))
    for d in ['lots','tmx']:(dst/d).mkdir(exist_ok=True)
    pzw=dst/f'{name}.pzw'
    world=ET.fromstring(pzw.read_text(encoding='utf8').replace(src.as_posix(),dst.as_posix()))
    paper=ET.parse(dst/'worldmap.xml')
    ann=(src/'worldmap-annotations.lua').read_text(encoding='utf8').rstrip().removesuffix('end')
    report={}
    for key,spec in specs.items():
        feature,=[f for f in osm if str(f['properties'].get('osm_id'))==key]
        row,=[r for r in rows if r['name']==feature['properties']['name']]
        fn=row['file']
        mall=spec['template']=='canguro'
        oldX,oldY=int(row['tile_x']),int(row['tile_y'])
        u,v=spec['utm_nw']
        X,Y=round(u-x),round(y-v)
        w,h=spec['size']
        j,i=np.indices((h,w))
        levels=np.zeros((h,w),int)
        basement=levels.copy()
        ids=[spec['ref']+'_part'+str(n) for n in spec['parts']]
        polys=[]
        for f in parts:
            a=f['properties']
            if a['ref'] not in ids:continue
            g=s.geometry.shape(f['geometry'])
            polys.append(g)
            hit=s.contains_xy(g,x+X+i+.5,y-Y-j-.5)
            levels[hit]=int(a['numberOfFloorsAboveGround'])
            basement[hit]=int(a['numberOfFloorsBelowGround'])
        if len(polys)!=len(ids):raise ValueError(ids)
        target=s.union_all(polys)
        if not s.box(x+X,y-Y-h,x+X+w,y-Y).covers(target):raise ValueError('Actualizar anclaje')
        def footprint(mask,ox,oy):
            b,a=np.nonzero(mask)
            return s.union_all(s.box(x+ox+a,y-oy-b-1,x+ox+a+1,y-oy-b)).simplify(.001)
        def metric(g):
            return dict(area=round(g.area,2),iou=round(g.intersection(target).area/g.union(target).area,5),delta=round(g.area-target.area,2))
        old=ET.parse(src/'buildings'/fn).getroot()
        oldmask=np.fromstring(old.find('floor/rooms').text,sep=',',dtype=int).reshape(-1,int(old.get('width')))
        built=footprint(levels,X,Y)
        from pyproj import Transformer
        geo=s.transform(s.geometry.shape(feature['geometry']),Transformer.from_crs(4326,25830,always_xy=True).transform,interleaved=False)
        previous=footprint(oldmask,oldX,oldY)
        report[key]=dict(target=target.area,before=metric(previous),after=metric(built),osm=metric(geo),origin=[X,Y],levels=[int((levels>l).sum()) for l in range(levels.max())],lines={t:coords(g) for t,g in [('before',previous),('after',built),('osm',geo),('target',target)]})
        print(key,report[key]['before'],report[key]['after'])
        if metric(built)['iou']<.94:raise ValueError('coverage')
        # Abort if a neighbour would occupy any new square.
        for other in rows:
            if other==row:continue
            dx,dy=int(other['tile_x'])-X,int(other['tile_y'])-Y
            if dx>=w or dy>=h or dx+int(other['width'])<=0 or dy+int(other['height'])<=0:continue
            t=ET.parse(src/'buildings'/other['file']).getroot()
            m=np.fromstring(t.find('floor/rooms').text,sep=',',dtype=int).reshape(-1,int(t.get('width')))
            if any(0<=a+dx<w and 0<=b+dy<h and levels[b+dy,a+dx] for b,a in zip(*np.nonzero(m))):raise ValueError(other['file'])
        cell,=[c for c in world.findall('cell') if c.find(f"lot[@map='buildings/{fn}']") is not None]
        cx,cy=int(cell.get('x'))*300,int(cell.get('y'))*300
        for below in ([False,True] if mall else [False]):
            file=fn.replace('.tbx','_bsmt.tbx') if below else fn
            lot=cell.find(f"lot[@map='buildings/{file}']")
            lot.attrib.update(x=str(X-cx),y=str(Y-cy),width=str(w),height=str(h),level='-2' if below else '0')
            xml,n,furn=model(basement if below else levels,mall,spec['name'],below)
            path=dst/'buildings'/file
            path.write_bytes(xml)
            errors=validate_tbx.check(str(path))
            if errors:raise ValueError(errors[:4])
            if not below:
                row.update(tile_x=X,tile_y=Y,width=w,height=h,offset_x=X-cx,offset_y=Y-cy,rooms=n,furniture=furn,style=spec['template'],kind='mall' if mall else 'station',levels=int(levels.max()),levels_from_osm=0)
        if mall:
            for lot in list(cell.findall('lot')):
                if 'escalators_' in lot.get('map','') and X<=cx+int(lot.get('x'))<X+w and Y<=cy+int(lot.get('y'))<Y+h:
                    cell.remove(lot)
        updates=0
        for c in paper.findall('cell'):
            for feat in c.findall('feature'):
                if feat.find('.//property[@name="building"]') is None:continue
                pts=feat.findall('.//point')
                if not pts:continue
                a,b=int(c.get('x'))*300,int(c.get('y'))*300
                if (a+min(int(t.get('x')) for t in pts),b+min(int(t.get('y')) for t in pts))!=(oldX,oldY):continue
                points=feat.find('geometry/coordinates')
                points.clear()
                for u,v in list(built.exterior.coords)[:-1]:
                    ET.SubElement(points,'point',x=str(round(u-x-a)),y=str(round(y-v-b)))
                updates+=1
        if updates!=1:raise ValueError('paper')
        ann+=f'\n  symbol = symbolsAPI:addUntranslatedText("{spec["label"]}", "text-building", {X+w//2}, {Y+h//2})\n  symbol:setScale(0.5)\n  symbol:setAnchor(0.5,0.5)\n  symbol:setMatchPerspective(true)\n  symbol:setUserDefined(false)\n'
    ET.ElementTree(world).write(pzw,encoding='utf8',xml_declaration=True)
    paper.write(dst/'worldmap.xml',encoding='utf8',xml_declaration=True)
    (dst/'worldmap-annotations.lua').write_text(ann+'end\n',encoding='utf8')
    with (dst/f'{name}_placements.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
    (root/'logs/metrics02.json').write_text(json.dumps(report,indent=2))
    t=time.monotonic()
    n=compile_map.compile_map(str(dst),workers=1,backend='rust',fresh='--fresh' in sys.argv)
    print('compile',n,time.monotonic()-t)
    if len(list((dst/'lots').glob('*.lotheader')))!=9 or compile_map.failed_cells(dst):raise ValueError('cells')
    release.mkdir(exist_ok=True,parents=True)
    output,total,_=make_map_mod.package(str(dst),'Collado Villalba',name,mods_dir=str(release))
    print(output,total)
    with (release/name/'ATTRIBUTION.txt').open('a',encoding='utf8') as f:
        f.write('\nPilotos 0.2. Cartografía derivada de Dirección General del Catastro, INSPIRE BU 28047, 21/08/2026. Ortofotos PNOA y modelos de elevación © Instituto Geográfico Nacional de España, CC BY 4.0.\n')
if __name__=='__main__':run()
