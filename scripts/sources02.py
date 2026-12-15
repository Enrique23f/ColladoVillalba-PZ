from pathlib import Path as P
import requests,json,re,zipfile,io
from generator.rendering.projection import Projector
cfg=json.load(open('config/v01.json'))
p=Projector.build(*(cfg[x] for x in ('south','west','north','east','metersPerTile')))
x,y=p.min_x_m,p.min_y_m
box=f'{x},{y},{x+600},{y+600}'
def get(n,u):
 d=P('data')/n
 if not d.exists():
  r=requests.get(u,timeout=25); print(n,r.status_code,len(r.content),r.content[:50]);r.raise_for_status();d.write_bytes(r.content)
 return d
from concurrent.futures import ThreadPoolExecutor
urls={'bu.zip':'https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/28/28047-COLLADO VILLALBA/A.ES.SDGC.BU.28047.zip','ortho.jpg':'https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=OI.OrthoimageCoverage&STYLES=&CRS=EPSG:25830&BBOX='+box+'&WIDTH=2000&HEIGHT=2000&FORMAT=image/jpeg','mdt.tif':f'https://servicios.idee.es/wcs-inspire/mdt?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=Elevacion25830_5&SUBSET=x({x},{x+600})&SUBSET=y({y},{y+600})&FORMAT=image/tiff','wfs.xml':'https://ovc.catastro.meh.es/INSPIRE/wfsBU.aspx?service=WFS&request=GetCapabilities'}
def fetch(n):
 try:get(n,urls[n])
 except Exception as e:print(n,str(e)[:120])
with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,urls))
for key in ['mdsn_e025','mdsn_v025','mds05']:
 urls[key+'.tif']=f'https://wcs-mds.idee.es/mds?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID={key}&SUBSET=x({x},{x+600})&SUBSET=y({y},{y+600})&FORMAT=image/tiff'
 fetch(key+'.tif')
for name,a,b in [('canguro',416,62),('estacion',231,531)]:
 box=f'{x+a-55},{y+600-b-47},{x+a+55},{y+600-b+47}'
 get(name+'.jpg',urls['ortho.jpg'].split('BBOX=')[0]+'BBOX='+box+'&WIDTH=550&HEIGHT=470&FORMAT=image/jpeg')
for label,col,row in [('mall',1387,207),('rail',770,1770)]:
 url=urls['ortho.jpg'].replace('OI.OrthoimageCoverage','OI.MosaicElement').replace('GetMap','GetFeatureInfo')+f'&I={col}&J={row}&QUERY_LAYERS=OI.MosaicElement&INFO_FORMAT=text/plain'
 print(get(label+'-flight.txt',url).read_bytes()[:470])
