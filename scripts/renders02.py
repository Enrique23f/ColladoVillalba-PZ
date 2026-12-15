from pathlib import Path
from tools.render_lots import render
out=Path('logs/v02')
out.mkdir(exist_ok=True)
for name,a,b,w,h in [('canguro',380,34,73,53),('estacion',207,508,51,51)]:
    for mode,crop,scale,level in [('exterior',(a,b,w,h),.25,None),('interior',(a,b,w,h),.27,0),('detalle',((427,44,26,32) if name=='canguro' else (224,519,27,27)),.47,0)]:
        for version,src in [('02','compiled/v02'),('01','generated')]:
            file=out/f'{name}-{version}-{mode}.png'
            if version=='01' and file.exists():continue
            img=render(str(Path(src)/'ColladoVillalba'),*crop,scale=scale,max_level=level)
            img.convert('RGB').save(file)
            print(file,img.size)
