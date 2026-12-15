"""Standalone local review sheet. No remote resources are loaded."""
from pathlib import Path as P
import json,base64,math,xml.etree.ElementTree as ET
import numpy as np
from shapely import geometry as geom
root=P(__file__).resolve().parents[1]
def read(n):return json.loads((root/n).read_text(encoding='utf8'))
def image(n):
    raw=base64.b64encode((root/n).read_bytes()).decode()
    return f'<img alt="{n}" src="data:image/{("jpeg" if n.endswith("jpg") else "png")};base64,{raw}">'
def fig(title,content):return f'<figure><figcaption>{title}</figcaption>{content}</figure>'
def outline(m,which):
    pts={k:[tuple(map(float,p.split(','))) for p in v.split()] for k,v in m['lines'].items()}
    a,b,c,d=geom.Polygon(pts['target']).bounds
    scale=310/max(c-a,d-b)
    items=[]
    for key,col,dash in [('target','#0f7564',''),(which,'#bc4a23','stroke-dasharray="6 3"')]:
        xy=' '.join(f'{200+(i-(a+c)/2)*scale:.1f},{165-(j-(b+d)/2)*scale:.1f}' for i,j in pts[key])
        items.append(f'<polygon points="{xy}" stroke="{col}" fill="{col}" fill-opacity=".09" stroke-width="2.4" {dash}/>')
    return '<svg viewBox="0 0 400 330"><text x="14" y="27">↑ N</text>'+''.join(items)+'</svg>'
def volume(file,angle):
    t=ET.parse(file).getroot()
    z=sum((np.fromstring(f.findtext('rooms'),sep=',',dtype=int)>0).reshape(-1,int(t.get('width'))).astype(int) for f in t.findall('floor'))
    z=np.rot90(z,angle)
    h,w=z.shape
    def pos(i,j,k):return f'{(i-j+h)*4},{(i+j)*2-19*k+94}'
    parts=[]
    def quad(pts,c):
        pts=' '.join(pos(*pt) for pt in pts)
        parts.append(f'<polygon points="{pts}" fill="{c}" stroke="{c}" stroke-width="0.5"/>')
    for j in range(h):
        for i in range(w):
            n=int(z[j,i])
            if not n:continue
            u=int(z[j+1,i]) if j+1<h else 0
            v=int(z[j,i+1]) if i+1<w else 0
            if n>u:quad([(i,j+1,u),(i+1,j+1,u),(i+1,j+1,n),(i,j+1,n)],'#aa8060')
            if n>v:quad([(i+1,j,v),(i+1,j+1,v),(i+1,j+1,n),(i+1,j,n)],'#805842')
            quad([(i,j,n),(i+1,j,n),(i+1,j+1,n),(i,j+1,n)],['','#a6cfc3','#7ab7aa','#459485','#165d54'][min(n,4)])
    return f'<svg viewBox="-12 0 {4*(w+h)+24} {2*(w+h)+110}">'+''.join(parts)+'</svg>'
out=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Villalba · Atlas 0.2</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1280px;padding:4vw;background:#f4f1e8;color:#152f31;font:17px/1.53 Segoe UI,sans-serif}
h1,h2{font:normal clamp(40px,6vw,78px)/1.02 Georgia;letter-spacing:-.045em;margin:.42em 0}
h2{font-size:clamp(34px,4.4vw,56px)}h3{margin:1.75em 0 .45em}p{max-width:87ch}
b,a{color:#08665b}a{margin-right:1em}small,figcaption{font-size:13px;font-weight:650;letter-spacing:.045em}
section{margin-top:54px;border-top:3px solid;padding-top:24px}.row,.trio{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin:12px 0}
.trio{grid-template-columns:repeat(3,1fr)}figure{margin:0;background:#fff;border-radius:6px;overflow:hidden}figcaption{padding:10px 14px}
img,svg{width:100%;display:block}img{cursor:zoom-in}.data{background:#163f3f;color:white;padding:18px 24px;border-radius:6px}
dialog{max-width:96vw;padding:4px;border:none}dialog img{width:auto;max-width:92vw;max-height:90vh;cursor:zoom-out}
@media(max-width:700px){.row,.trio{grid-template-columns:1fr}}@media print{figure{break-inside:avoid}section{break-before:page}}
</style><small>VILLALBAGAMERS &nbsp; / &nbsp; CARTOGRAFÍA &nbsp; / &nbsp; 14 DIC 2026</small>
<h1>Collado Villalba<br>Dos edificios a escala</h1>
<p>Revisión visual 0.1 → 0.2 · 600 × 600 m · 1 m por tile. Pulsa una imagen para ampliarla. Las fotos externas se abren solo al pulsar su enlace.</p>
<a href="#canguro">01 · Canguro</a><a href="#estacion">02 · Estación</a>''']
specs=read('config/pilots.json')
for key,m in read('logs/metrics02.json').items():
    spec=specs[key]
    tag=spec['template']
    mall=tag=='canguro'
    b,a=m['before'],m['after']
    ref=('''<a href="https://commons.wikimedia.org/wiki/File:Centro_Comercial_Canguro,_Collado_Villalba.jpg">Sabbut · 2017 ↗</a><a href="https://www.loopnet.com/Listing/Calle-Real-57-Collado-Villalba/34191480/">Fachada y local ↗</a><a href="https://www.idealista.com/inmueble/101491019/">Galería comercial ↗</a>''' if mall else '''<a href="https://commons.wikimedia.org/wiki/Category:Villalba_train_station">Archivo fotográfico ↗</a><a href="https://www.soydemadrid.com/noticia-collado-villalba/una-estacion-de-cercanias-mejorada-en-villalba-86444.aspx">Fachada reformada ↗</a><a href="https://sammas2250.blogspot.com/2013/03/normal-0-21-false-false-false-es-x-none.html">Plaza histórica ↗</a>''')
    note=('''<b>Comercio · 1985 según Catastro</b><p>El extremo junto a la glorieta sube a cuatro plantas. Las superficies restantes tienen tres. Dos niveles bajo rasante salvo una franja con uno. En la ortofoto destacan una cubierta clara y bandas oscuras. El significado de las bandas no está verificado.</p><p>La fachada real tiene paños beige, toldos oscuros y letras amarillas. La versión jugable aproxima el color con paneles y toldos. Falta el rótulo físico y la modulación de los escaparates. La galería, sus locales y la sección bajo rasante son ficticios.</p>''' if mall else '''<b>Viajeros · conjunto de 1940 según Catastro</b><p>Se aislaron los cuerpos 3 y 10 del conjunto ferroviario. Una planta junto a la plaza y dos en el cuerpo principal. La ortofoto dibuja una cubierta poligonal con aristas. La TBX la aproxima con dos superficies planas.</p><p>Se conservaron tonos claros y acentos rojos. El vestíbulo, el mostrador y las hileras de espera son una propuesta jugable. Faltan la rotulación de fachada, el arco y una cubierta más fiel. Las vías conservan los quiebros de la cuadrícula.</p>''')
    height='14 / 16' if mall else '10 / 12'
    out.append(f"""<section id="{tag}"><small>OSM {key} &nbsp; · &nbsp; DGC {spec['ref']}</small><h2>{spec['name']}</h2>
    <div class="data">Huella IoU &nbsp; {b['iou']:.1%} → {a['iou']:.1%} &nbsp; · &nbsp; Área &nbsp; {b['area']:.0f} → {a['area']:.0f} m² &nbsp; · &nbsp; Catastro &nbsp; {m['target']:.1f} m²</div>
    <div class="row">{fig('PNOA · julio 2023 · norte arriba · 110 × 94 m',image('data/'+tag+'.jpg'))}<div>{note}{ref}</div></div>
    <h3>Geometría en planta</h3><p><b>Verde continuo</b> · perímetro catastral seleccionado. <span style="color:#bc4a23">Naranja discontinuo</span> · contorno comparado. IoU divide el área de intersección por el área de unión. Solo mide la planta baja.</p>""")
    out.append('<div class="trio">'+''.join(fig(f"{label} · {m[k]['iou']:.1%}",outline(m,k)) for label,k in [('OSM','osm'),('0.1','before'),('0.2','after')])+'</div>')
    out.append(f'<h3>Altura y volumen</h3><p>LiDAR sobre huella OSM · mediana / percentil 90 de {height} m. Estimación histórica. Superficie 0.2 por planta desde la baja, en m² aproximados · {", ".join(map(str,m["levels"]))}. Las vistas esquemáticas salen de las plantas TBX. Cada nivel tiene la misma altura gráfica.</p>')
    filename='ColladoVillalba_'+('0000' if mall else '0183')+'.tbx'
    for d,az in [(0,'sureste'),(2,'noroeste')]:
        out.append('<div class="row">'+''.join(fig(v+' · '+az,volume(root/path/'ColladoVillalba/buildings'/filename,d)) for v,path in [('0.1','generated'),('0.2','compiled/v02')])+'</div>')
    out.append('<h3>Lectura de los lotes compilados</h3><p>Cámara fija del juego. En los bordes, el recorte puede seccionar edificios vecinos. No incluye iluminación ni población de una partida.</p>')
    for mode,label in [('exterior','Fachada y cubierta'),('interior','Planta baja'),('detalle','Detalle de planta baja')]:
        out.append('<div class="row">'+''.join(fig(v+' · '+label,image(f'logs/v02/{tag}-{ver}-{mode}.png')) for v,ver in [('0.1','01'),('0.2','02')])+'</div>')
    out.append('</section>')
out.append('''<hr><small>Obra derivada de PNOA MA © IGN · DGC, INSPIRE BU 21/08/2026 · © OpenStreetMap contributors, ODbL · KnoxMap 1.8.7.7. Uso local. No redistribuir los renders del juego.</small>
<dialog onclick="this.close()"><img alt="Ampliación"></dialog><script>const d=document.querySelector("dialog");document.querySelectorAll("figure img").forEach(i=>i.onclick=()=>{d.firstChild.src=i.src;d.showModal()})</script></html>''')
(root/'logs/v02/Atlas.html').write_text(''.join(out),encoding='utf8')
