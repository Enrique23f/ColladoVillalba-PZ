from pathlib import Path
import re, json, hashlib, sys, subprocess
from PIL import Image
root=Path(__file__).resolve().parents[1]
k=Path(sys.executable).parents[2]
g=root/'generated/ColladoVillalba'
if '--v022' in sys.argv:
    g=root/'compiled/v022/ColladoVillalba'
    mod=root/'releases/v022/ColladoVillalba'
elif '--v021' in sys.argv:
    g=root/'compiled/v021/ColladoVillalba'
    mod=root/'releases/v021/ColladoVillalba'
elif '--v02' not in sys.argv:
    mod=Path(json.loads((root/'logs/install.json').read_text(encoding='utf8'))['modRoot'])
if '--v02' in sys.argv:
    g=root/'compiled/v02/ColladoVillalba'
    mod=root/'releases/v02/ColladoVillalba'
maps=mod/'common/media/maps/Collado Villalba'
def require(ok, label):
    if not ok: raise RuntimeError(label)
    print('OK',label)
require('id=ColladoVillalba' in (mod/'42/mod.info').read_text(),'ID Build 42')
require('require=' not in (mod/'42/mod.info').read_text(),'Sin paquetes de tiles obligatorios')
require((mod/'ATTRIBUTION.txt').stat().st_size>0,'Atribución')
require('lots=' not in (maps/'map.info').read_text() and json.loads((g/'placement.json').read_text())['standalone'],'Standalone')
require(Image.open(g/'ColladoVillalba.bmp').size==(600,600),'Terreno')
z=Image.open(g/'ColladoVillalba_ZombieSpawnMap.bmp').convert('L')
require(z.getextrema()[1]>0,'Densidad de zombis')
for x in range(3):
    for y in range(3):
        for f in (f'{x}_{y}.lotheader', f'world_{x}_{y}.lotpack',f'chunkdata_{x}_{y}.bin'):
            source=(g/'lots'/f).read_bytes()
            if not source or source!=(maps/f).read_bytes():raise ValueError(f)
print('OK 27 componentes de celdas idénticos')
spawns=re.findall(r'posX = (\d+), posY = (\d+), posZ = (\d+)',(maps/'spawnpoints.lua').read_text())
require(len(set(spawns))==8 and all(int(x)<600 and int(y)<600 and int(h)==0 for x,y,h in spawns),'8 puntos dentro del área')
require((maps/'worldmap.xml.bin').stat().st_size>0 and b'Calle Real' in (maps/'streets.xml').read_bytes(),'Mapa binario y Calle Real')
require((maps/'objects.lua').stat().st_size>0,'Zonas')
cache=json.loads((g/'build_cache.json').read_text(encoding='utf8'))['buildings']
print('Incidencias',[(key,v['result'][5]) for key,v in cache.items() if v['result'][5]])
print('Edificios',len(cache))
for folder in [g,g/'lots',mod]:
    print(folder.name,sum(p.stat().st_size for p in folder.rglob('*') if p.is_file()),'bytes')
for tool in ['validate_tbx','tbx_stats']:
    subprocess.run([sys.executable,k/'tools'/f'{tool}.py',g/'buildings'],cwd=k,check=True)

sys.path.insert(0,str(k))
from tools.render_lots import read_header,read_squares
for point in spawns:
    x,y,z=map(int,point)
    cell=f'{x//256}_{y//256}'
    u,v=x%256,y%256
    tiles=read_squares(maps/f'world_{cell}.lotpack',*read_header(maps/f'{cell}.lotheader'),(u,v,u+1,v+1))
    print(x,y,tiles.get((u,v,z)))
    require(len(tiles[(u,v,z)])==1 and tiles[(u,v,z)][0].startswith('floors_interior') and min(x,y,599-x,599-y)>=32,'Suelo libre')
