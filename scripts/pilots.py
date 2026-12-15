"""Two local, explicitly designed TBX models. Coordinates are tiles within each lot."""
import numpy as np
from collections import deque
from copy import deepcopy
from knoxbuild.layout import Building,Plan,Room
from knoxbuild.layout.access import door_sides,stair_tiles
from knoxbuild.tbx import render_tbx
from knoxbuild import catalog as C
import xml.etree.ElementTree as ET

def connected(cells):
    if not cells:return False
    seen={next(iter(cells))}
    todo=list(seen)
    while todo:
        a,b=todo.pop()
        for p in [(a+1,b),(a-1,b),(a,b+1),(a,b-1)]:
            if p in cells and p not in seen:
                seen.add(p)
                todo.append(p)
    return seen==cells

def floor(mask,z,mall,stairs):
    h,w=mask.shape
    cells={(int(i),int(j)) for j,i in zip(*np.nonzero(mask))}
    hall=cells.copy()
    reserved=set()
    for sx,sy,d in stairs:
        if not set(stair_tiles((sx,sy,d)))<=cells:raise ValueError(('stairs',sx,sy,z))
        reserved.update((i,j) for i in range(sx-1,sx+2) for j in range(sy-2,sy+7))
    units=[]
    if mall and z<3:
        boxes=[(5,24,10,29),(11,24,16,32),(17,23,21,28),(14,15,19,19),
               (20,11,25,16),(26,10,31,16),(32,10,37,16),(38,11,43,16),
               (47,12,53,16),(54,10,58,14),(36,22,40,26),(41,22,46,27),
               (47,21,50,24),(26,20,30,23)]
        kinds=['shoestore','cafe','clothesstore','bookstore','clothingstore','generalstore','clothesstore',
               'cornerstore','clothesstore','optometrist','electronicsstore','housewarestore','storage','sewingstore']
        if z<0:kinds=['grocery','grocerystorage','foodcourt','storage']*4 if z==-1 else ['storage']*16
    elif not mall:
        boxes=[(31,20,35,24),(30,26,34,30)] if z==0 else [(24,23,28,28),(31,20,35,24),(30,26,34,30)]
        kinds=['office','storage','office']
    else:boxes=[]
    for n,(x0,y0,x1,y1) in enumerate(boxes):
        block={(i,j) for i in range(x0,x1+1) for j in range(y0,y1+1)}
        if not block<=hall or block&reserved or not connected(hall-block):continue
        hall-=block
        units.append((block,kinds[(n+max(0,z)*2)%len(kinds)]))
    rooms=[(hall,('concourse' if z>=0 and z<3 else 'storage') if mall else ('lobby' if not z else 'hall'))]+units
    plan=Plan(w,h,grid=[[0]*w for _ in range(h)],mask=mask.tolist(),drawn=True,kind='mall' if mall else 'civic')
    for idx,(tiles,kind) in enumerate(rooms,1):
        xs,ys=zip(*tiles)
        plan.rooms.append(Room(min(xs),min(ys),max(xs),max(ys),kind))
        for i,j in tiles:plan.grid[j][i]=idx
    edges=[(i,j,d) for j in range(h+1) for i in range(w+1) for d in ('W','N')]
    def between(a,b):
        return [e for e in edges if (lambda u,v:(u in a and v in b) or (v in a and u in b))(*door_sides(e))]
    def door(opts,pt):
        edge=min(opts,key=lambda e:(e[0]-pt[0])**2+(e[1]-pt[1])**2)
        plan.doors.append(edge)
        reserved.update(door_sides(edge))
    for block,kind in units:
        opts=between(hall,block)
        if not opts:raise ValueError(('unit',z,block))
        door(opts,(31,19) if mall else (24,23))
    outside={(i,j) for i in range(-1,w+1) for j in range(-1,h+1)}-cells
    boundary=between(hall,outside)
    if z==0:
        for pt in ([(57,17),(46,30),(10,32)] if mall else [(20,15),(16,33),(37,23)]):
            door(boundary,pt)
    occupied=set()
    def put(role,i,j,d='N',area=hall):
        parts={(i+int(t.split(',')[0]),j+int(t.split(',')[1])) for t in C.FURNITURE[role][d]}
        if parts<=area and not parts&(reserved|occupied) and connected(area-(occupied|parts)):
            plan.furniture.append((role,i,j,d))
            occupied.update(parts)
    for group,kind in rooms:
        opts=[e for e in edges if e[:2] in group and door_sides(e)[0] not in group and e not in plan.doors]
        if opts:
            i,j,d=opts[len(opts)//2]
            plan.furniture.append(('switch',i,j,d))
    for n,(block,kind) in enumerate(units):
        xs,ys=zip(*block)
        fixture={'clothesstore':'clothes_rack_small','clothingstore':'clothes_rack_small','cafe':'bar_stool','bookstore':'bookshelf','storage':'metal_rack','grocerystorage':'crate','shoestore':'shop_display','grocery':'shop_display_bakery','optometrist':'shop_display'}.get(kind,'shop_shelf')
        if mall:
            put('mannequin' if 'clo' in kind else 'shop_display',min(xs)+1,min(ys),area=block)
            put('register',max(xs)-1,min(ys)+1,area=block)
        for j in range(min(ys)+1,max(ys),2):
            put(fixture if mall else 'desk',min(xs)+1,j,area=block)
        put('shop_counter_red' if mall else 'office_chair',max(xs)-1,max(ys)-1,area=block)
        put('bin',min(xs),min(ys),area=block)
    if mall and z<3:
        for a,b in [(21,20),(32,18),(43,19),(14,22),(25,18),(38,19),(51,18)]:
            put('plant',a,b)
            put('chair',a+1,b,'S')
            put('chair',a+2,b,'S')
        for a,b in [(18,21),(33,20),(52,16)]:put('shop_counter',a,b)
    if not mall:
        if not z:
            for j in [22,23,26,27]:
                for i in [17,18,19,20,23,24,25]:
                    put('chair',i,j,'N' if j%2==0 else 'S')
            for i in range(26,30):put('shop_counter_red',i,19)
            for i in [26,28]:put('office_chair',i,18)
            for i,j in [(18,29),(19,29),(24,16)]:put('vending',i,j)
            for i,j in [(15,29),(27,29),(33,18)]:put('bin',i,j)
        else:
            for i in (21,24,27):
                put('desk',i,30)
                put('office_chair',i,31)
    if z>=0:
        for i,j,d in between(cells,outside):
            if (i,j,d) in plan.doors or set(door_sides((i,j,d)))&reserved:continue
            if mall:
                show=(z==0 and (i+j)%3!=0) or (z in (1,2) and j>15 and (i+j)%8==0)
            else:show=(i+j)%3!=0
            if show:plan.windows.append((i,j,d))
        if not z:
            clocks=[e for e in boundary if e[:2] in cells and e not in plan.windows+plan.doors]
            if clocks:
                i,j,d=min(clocks,key=lambda e:abs(e[0]-23)+abs(e[1]-13))
                plan.furniture.append(('clock',i,j,d))
    if not connected(hall-occupied):raise ValueError('blocked')
    return plan

def model(levels,mall,name,below=False):
    h,w=levels.shape
    main=(33,18,'N') if mall else (29,14,'N')
    down=(40,18,'N')
    top=(48,3,'N')
    stairs=[down,down] if below else ([main,main,top] if mall else [main])
    floors=[]
    for idx in range(int(levels.max())):
        active=stairs[max(0,idx-1):idx+1]
        if mall and idx==0 and not below:active=active+[down]
        plan=floor(levels>(1-idx if below else idx),idx-2 if below else idx,mall,active)
        if mall and idx==0 and not below:
            plan.holes.update(stair_tiles(down)[2:5])
        floors.append(plan)
    building=Building(w,h,floors,stairs=stairs)
    style=deepcopy(C.SPECIAL_STYLES['civic'])
    style['exterior']=deepcopy(C.SPECIAL_STYLES['industrial' if mall else 'shop']['exterior'])
    style.update(plain_front=True,windows_by_levels=[],curtains=None,shutters=None,grime=None)
    style['window']=C.SPECIAL_STYLES['shop']['window']
    style['roof']['peaked']=False
    for side in style['roof']['tops']['tiles']:
        style['roof']['tops']['tiles'][side]='floors_exterior_tilesandstone_01_080' if mall else 'floors_exterior_street_01_000'
    xml=ET.fromstring(render_tbx(building,name,style,roof=not below))
    if not below:
        # External canopies on the viewer-facing southern and eastern edges.
        tiles={}
        for i,j,d in floors[0].windows+floors[0].doors:
            u,v=door_sides((i,j,d))
            if 0<=u[0]<w and 0<=u[1]<h and levels[u[1],u[0]] and (v[0]>=w or v[1]>=h or not levels[v[1],v[0]]):
                tiles[i,j]=C.AWNINGS[2 if mall else 5][d]
        strips={}
        if mall:
            # Contrasting roof bands visible in PNOA, decorative only.
            for x0,y0,n in [(20,12,16),(22,15,12),(39,15,4),(43,18,4)]:
                for a in range(x0,x0+n):
                    for b in range(y0,y0+2):
                        if levels[b,a]==3:strips[a,b]='floors_exterior_street_01_016'
        names=sorted(set(tiles.values())|set(strips.values()))
        tab=ET.Element('user_tiles')
        for t in names:ET.SubElement(tab,'tile',tile=t)
        xml.insert(list(xml).index(xml.find('used_tiles')),tab)
        layer=ET.SubElement(xml.find('floor'),'tiles',layer='WallFurniture')
        layer.text='\n'+',\n'.join(','.join(str(names.index(tiles[i,j])+1) if (i,j) in tiles else '0' for i in range(w+1)) for j in range(h+1))+'\n'
        if strips:
            roof=ET.SubElement(xml.findall('floor')[3],'tiles',layer='FloorFurniture')
            roof.text='\n'+',\n'.join(','.join(str(names.index(strips[i,j])+1) if (i,j) in strips else '0' for i in range(w+1)) for j in range(h+1))+'\n'
    ET.indent(xml)
    return ET.tostring(xml,encoding='utf-8',xml_declaration=True),len(building.rooms),sum(len(f.furniture) for f in floors)
