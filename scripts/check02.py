"""Checks on the compiled cells, not on render previews."""
from pathlib import Path
import json, sys
from tools.render_lots import read_header,read_squares
root=Path(__file__).resolve().parents[1]
src=root/'generated/ColladoVillalba/lots'
d=root/'compiled/v02/ColladoVillalba/lots'
if '--v021' in sys.argv:
    d=root/'compiled/v021/ColladoVillalba/lots'
if '--v022' in sys.argv:
    d=root/'compiled/v022/ColladoVillalba/lots'
def check(ok,what):
    if not ok: raise ValueError(what)
    print('OK',what)
changed={f.name for f in d.glob('*.lotpack') if f.read_bytes()!=(src/f.name).read_bytes()}
check(changed=={'world_1_0.lotpack','world_0_2.lotpack'},'Solo dos lotes distintos')
for cell,window,stairs in [('1_0',(129,41,192,82),[(169,60,-2),(169,60,-1),(162,60,0),(162,60,1),(177,45,2)]),('0_2',(210,0,256,50),[(239,13,0)])]:
    tiles=read_squares(d/f'world_{cell}.lotpack',*read_header(d/f'{cell}.lotheader'),window)
    for x,y,z in stairs:
        check(all('stairs' in ' '.join(tiles.get((x,y+n,z),[])) for n in range(3)),f'Escalera {cell} {x} {y} {z}')
    if cell=='0_2':check(any('industry_railroad' in str(v) for v in tiles.values()),'Raíles')
for k,m in json.loads((root/'logs/metrics02.json').read_text()).items():
    check(m['after']['iou']>max(.94,m['before']['iou']),f'Huella {k}')
    check(m['levels']==([1112,1112,1112,51] if k=='27810148' else [579,455]),'Ocupación por planta')
