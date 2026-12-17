import sys,os,json,time,shutil,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
k=Path(sys.executable).parents[2]
sys.path.insert(0,str(k))
os.chdir(k)
src=root/'data/madrid.osm.pbf'
os.environ['KNOXMAP_PBF_FILE']=str(src)
os.environ['KNOXMAP_NO_DISCORD']='1'
os.environ['KNOXBUILD_WORKERS']='2'
os.environ['KNOXMAP_NO_MOD_TILES']='1'
from app import app
from tools.make_map_mod import default_mods_dir
from web import common
from knoxbuild.settings import Settings
client=app.test_client()
def call(path,body=None):
    response=client.get('/api/'+path) if body is None else client.post('/api/'+path,json=body)
    if not response.is_json or response.status_code!=200:
        raise RuntimeError(response.get_data(as_text=True)[:900])
    return response.json
def save(name,value):
    (root/'logs'/f'{name}.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    phase=sys.argv[1]
    if phase=='check':
        report=call('setup-status')
        save('check',report)
        print(str(report)[:950])
        sys.exit()
    cfg=json.loads((root/'config'/os.environ.get('CV_CONFIG','v01.json')).read_text(encoding='utf8'))
    exp=cfg.get('expect',{'tiles':[600,600],'editCells':[2,2]})
    ncells=None
    name=cfg['mapName']
    folder=common.OUTPUT_DIR/name
    mod=Path(default_mods_dir())/name
    phases=['generate','buildings','compile','install'][:int(os.environ.get('CV_PHASES','4'))]
    start=phases.index(phase)
    if not src.is_file() or hashlib.md5(src.read_bytes()).hexdigest()!='7e0af841b13870d9baf4c91f7420eb3b':
        raise ValueError('Revisar el extracto de Madrid')
    from generator.rendering.projection import Projector
    proj=Projector.build(*(cfg[x] for x in ('south','west','north','east','metersPerTile')))
    if [proj.width,proj.height]!=exp['tiles']: raise ValueError(('Proyección',proj.width,proj.height))
    actual=Settings.from_dict(cfg['settings']).to_dict()
    cfg={k:v for k,v in cfg.items() if k not in ('expect','capture')}
    for key,v in cfg['settings'].items():
        if key!='preset' and actual.get(key)!=v:raise ValueError((key,v,actual.get(key)))
    stamp=time.strftime('%Y%m%d-%H%M%S')
    for item in [folder,mod]:
        if item.exists():
            if item.is_symlink() or item.is_junction():raise ValueError(item)
            shutil.copytree(item,root/'backups'/stamp/item.parent.name/name)
    base={'mapName':name}
    for step in phases[start:]:
        t=time.monotonic()
        print(step,flush=True)
        body=dict(base)
        if step=='generate':body=cfg
        if step=='buildings':call('placement/'+name,{'standalone':True})
        if step=='compile':body.update(backend='rust')
        if step=='install':
            from spawns import select_spawns
            select_spawns(folder)
            body.update(title='Collado Villalba',modId=name)
        out=call(step,body)
        if step=='compile':
            while True:
                time.sleep(1)
                out=call('compile-status?map='+name)
                if out['state'] not in ['running','stopping']:break
        save(step,out)
        print(step,round(time.monotonic()-t,2),str(out)[:320],flush=True)
        if step=='generate' and (out['cellsX'],out['cellsY'],out['rotation'])!=(*exp['editCells'],0):raise ValueError('Revisar área')
        if step=='buildings' and not out['count']:raise ValueError('Sin edificios')
        if step=='compile' and (out['state']!='done' or out['failed']):raise RuntimeError(out)
        if step=='install' and (not out['paperMap']):raise ValueError(out)
