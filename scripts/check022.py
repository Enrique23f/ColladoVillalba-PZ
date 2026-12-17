"""Check the staged mod against 0.2 and generate a local comparison page."""
from pathlib import Path
import xml.etree.ElementTree as ET
import json
import subprocess
import sys
from tools.render_lots import read_header, read_squares
from refine022 import ROOT, NAME, OUT, BASE, MOD, LOG, VIEWS


def require(value, message):
    if not value:
        raise ValueError(message)


def squares(file):
    header = file.with_name(file.name[6:].replace(".lotpack",".lotheader"))
    return read_squares(file,*read_header(header),(0,0,256,256))


def compare():
    for script in ("validate","check02"):
        with (LOG/(script+".txt")).open("w",encoding="utf8") as log:
            subprocess.run([sys.executable,ROOT/"scripts"/(script+".py"),"--v022"],
                           cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
    for code in ("0000","0183"):
        def layout(folder):
            root = ET.parse(folder/"buildings"/f"{NAME}_{code}.tbx")
            return [(floor.find("rooms").text,[o.attrib for o in floor.findall("object")
                    if o.get("type") in ("door","stairs")]) for floor in root.findall("floor")]
        require(layout(BASE)==layout(OUT),code+" room or door change")
    stats = {}
    for file in sorted((OUT/"lots").glob("*.lotpack")):
        old = BASE/"lots"/file.name
        if file.read_bytes()==old.read_bytes():
            continue
        a,b = map(int,file.stem[6:].split("_"))
        previous,current = squares(old),squares(file)
        for key in previous.keys() | current.keys():
            if current.get(key)==previous.get(key):
                continue
            u,v,z=key
            x,y = u+256*a,v+256*b
            if 385<=x<=448 and 41<=y<=82:
                zone="canguro"
            elif 210<=x<=258 and 510<=y<=554:
                zone="estacion"
            elif 456<=x<=472 and 26<=y<=42:
                zone="fuente"
            else:
                raise ValueError(("Out of bounds",x,y,z))
            stats[zone]=stats.get(zone,0)+1
        if (a,b)==(1,0):
            require("location_community_park_01_48" in current[208,34,0],"Missing centre")
            for x in (427,432,437,442,447):
                require(any(t.startswith("e_") for t in current[x-256,508-x,0]),"Missing tree")
            for x in range(203,214):
                for y in range(29,40):
                    if (x-208)**2+(y-34)**2<24:
                        sq=current[x,y,0]
                        require(sq[0].startswith("blends_natural_02_") and
                                not any(t.startswith("e_") for t in sq),"Basin")
    require(set(stats)=={"canguro","estacion","fuente"},"Missing changes")
    for f in ("spawnpoints.lua","map.info","streets.xml","objects.lua"):
        rel = Path("common/media/maps/Collado Villalba")/f
        require((MOD/NAME/rel).read_bytes()==(ROOT/"releases/v02"/NAME/rel).read_bytes(),f)
    print(stats)
    (LOG/"changes.json").write_text(json.dumps(stats,indent=2))


def review():
    page = """<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Villalba · Comparativa 0.2.2</title>
<style>
body{background:#121617;color:#eee9da;font:17px/1.5 system-ui;margin:4vw auto;max-width:1180px;padding:0 3vw}
h1{font-size:clamp(28px,5vw,62px);letter-spacing:-.05em;line-height:1.04;margin:.4em 0}
h2{font-size:28px;letter-spacing:-.03em;margin:0}section{border-top:1px solid #485451;margin-top:3rem;padding-top:1.4rem}
b,a{color:#bbdba4}a{margin-right:1em}div{position:relative}img{width:100%;display:block}
.after{position:absolute;inset:0;clip-path:inset(0 0 0 var(--split))}
i{position:absolute;left:var(--split);top:0;bottom:0;border-left:2px solid #d5ef91}
input{width:100%;accent-color:#c5e696;cursor:ew-resize}span{float:right}p{color:#c6cfc9}
</style><b>COLLADO VILLALBA / BUILD 42</b><h1>Tres lugares de Villalba</h1>
<p>Desliza la línea para comparar. A la izquierda está la versión publicada y a la derecha el refinado.
Son vistas de los lotes compilados con la misma cámara. No se ha probado la partida.</p>"""
    captions={"canguro":("Canguro","Escaparates, marquesina de la galería, toldos claros y tres paños de cubierta."),
              "estacion":("Estación","Vidrio de dos plantas, alero hacia la plaza y contorno de la cubierta central."),
              "fuente":("Glorieta","Vaso de agua, borde claro y seto con apertura al suroeste."),
              "plaza":("Calle Real y la glorieta","Comprueba el arbolado, la distancia a la fachada y la calzada."),
              "fachada":("Fachada Calle Real","Rótulos ORENES, CANGURO, DAPHNE y GRETA, toldos, farolas, papeleras y barandilla."),
              "esquina":("Esquina y logotipo","Rótulo principal CANGURO CENTRO COMERCIAL con el canguro naranja y maquinaria de cubierta.")}
    for tag in VIEWS:
        page+=f'<a href="#{tag}">{captions[tag][0]}</a>'
    for tag,(title,caption) in captions.items():
        page+=f"""<section id="{tag}" style="--split:50%"><h2>{title}</h2><p>{caption}</p>
<b>0.2 <span>0.2.1</span></b><div><img src="{tag}-02.png" alt="Antes">
<img class="after" src="{tag}-022.png" alt="Después"><i></i></div>
<input aria-label="Comparar {title}" type="range" min="0" max="100" value="50"
oninput="this.parentNode.style.setProperty('--split',this.value+'%')">
<a href="{tag}-02.png">Abrir antes</a><a href="{tag}-022.png">Abrir después</a></section>"""
    (LOG/"Comparativa.html").write_text(page+"</html>",encoding="utf8")


if __name__=="__main__":
    compare()
    review()
