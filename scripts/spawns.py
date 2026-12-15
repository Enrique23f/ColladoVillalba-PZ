from tools.make_map_mod import _spawn_tiles
from tools.render_lots import read_header, read_squares

def select_spawns(folder):
    lots=folder/'lots'
    points=[]
    for x,y in _spawn_tiles(str(folder),180):
        if min(x,y,599-x,599-y)<32:continue
        if any((x-i)**2+(y-j)**2<85**2 for i,j in points):continue
        u,v=x%256,y%256
        if not (1<=u<255 and 1<=v<255):continue
        cell=f'{x//256}_{y//256}'
        tiles=read_squares(lots/f'world_{cell}.lotpack',*read_header(lots/f'{cell}.lotheader'),(u-1,v-1,u+2,v+2))
        def clear(i,j):
            names=tiles.get((i,j,0),[])
            return len(names)==1 and names[0].startswith('floors_interior')
        if clear(u,v) and sum(clear(u+i,v+j) for i,j in [(0,1),(0,-1),(1,0),(-1,0)])>=2:
            points.append((x,y))
        if len(points)==8:break
    if len(points)!=8:raise ValueError(points)
    print('Spawns',points)
    body=',\n'.join(f'      {{ posX = {x}, posY = {y}, posZ = 0 }}' for x,y in points)
    (folder/'spawnpoints.lua').write_text('function SpawnPoints()\n  return {\n    unemployed = {\n'+body+'\n    }\n  }\nend\n',encoding='utf8')
