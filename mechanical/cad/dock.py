"""Build the printed dock, vent and metal rack plates. Dimensions in mm."""
import csv
from pathlib import Path
import json
import math
import re

import cadquery as cq
import trimesh

root = Path(__file__).resolve().parents[2]
cad = root / 'mechanical'
out = root / 'manufacturing/dock'
out.mkdir(parents=True,exist_ok=True)
(cad/'dock').mkdir(parents=True,exist_ok=True)
data = root / 'design/industrial'
u = json.loads((data/'u-case-1.json').read_text())
d = json.loads((data/'dock.json').read_text())
A, B = d['post'],d['postZ']
H,W = d['height'],d['span']
z0 = d['originZ']
X = d['portX']
S = d['deskStep']
R = d['retainer']
bridge = d['bridge']
assert z0 == u['height']/2 and d['pitch'] == u['pitch']
assert math.isclose(S,d['caseHeight']+d['pad']) and d['rackStep']==u['rackPitch']
assert u['tray']['depth']-max(u['tray']['boardRearByModule'].values())-d['bodyDepth'] >= 3
assert z0-d['portHeight']/2 >= 10.45
assert d['portX']-d['portWidth']/2-1 >= 6
assert A-X-d['portWidth']/2 >= 2.75
summary = []
def export(part,name,metal=False):
    assert len(part.solids().vals()) == 1 and part.val().isValid(),name
    p=cad/'dock'/(name+'.step')
    cq.exporters.export(part,str(p))
    body='\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n'
    # Use the design epoch instead of a new wall clock stamp for each export.
    p.write_text(re.sub(r"(?<=Model',')\d{4}-[\dT:-]+", "2026-12-17T00:00:00", body),newline='\n')
    if metal:
        return
    stl=out/(name+'.stl')
    cq.exporters.export(part,str(stl),tolerance=.012,angularTolerance=.07)
    mesh=trimesh.load_mesh(stl)
    assert mesh.is_volume and len(mesh.split())==1,name
    assert math.isclose(mesh.volume,part.val().Volume(),rel_tol=.0004),name
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(stl)
    summary.append([name,*mesh.extents.round(3)])
    print(*summary[-1],flush=True)

def block(x,y,w,h,depth,corner=0,z=-1):
    base=cq.Workplane('XY',origin=(x,y,z)).rect(w,h).extrude(depth)
    return base.edges('|Z').fillet(corner) if corner else base

def bore(x,y,dia,depth=10,z=-1):
    return cq.Workplane('XY',origin=(x,y,z)).circle(dia/2).extrude(depth)

def mount(obj,post,clearance=2.85):
    for x in post:
        for y in (-B,B):obj=obj.cut(bore(x,y,clearance,25))
    return obj

def rear(model):
    group='paired' if model=='Player' else '1-bay' if model in ('Core','Meter') else '2-bay'
    single=group=='1-bay'
    w=108 if single else 218
    p=cq.importers.importStep(str(cad/'u-case'/group/'rear-blank.step'))
    for x in d['panels'].get(model,[]):
        cutter=block(x-w/2,0,d['portWidth'],d['portHeight'],10,.8)
        p=p.cut(cutter)
        assert not p.val().isInside((x-w/2,0,1))
        assert abs(x-(109 if single else w/2))==X
    if model=='Vent':
        for x in range(-100,101,4):
            if abs(x)>31:
                p=p.cut(block(x,0,1.8,22,10,.8))
    for kind,x,_ in d['external'].get(model,[]):
        if kind=='usb':
            bit=block(x-w/2,0,10.2,4.6,10,1.9)
        elif kind=='supply':
            bit=block(x-w/2,0,13.4,12,10,.85)
        else:
            bit=bore(x-w/2,0,8.5)
        p=p.cut(bit)
        assert not p.val().isInside((x-w/2,0,1))
    return mount(p,[55-A] if single else [-A,A])

def base():
    # Four standoffs hold the carrier above the end screws and printed rims.
    p=block(0,0,W-5,d['carrierHeight'],2.4,2,0)
    for x in (-X,X):
        p=p.cut(block(x,0,12.5,23.5,8,1.1))
    p=p.cut(block(0,0,14,22,8,2))
    for s in (-1,1):
        # Two low-profile M2 screw heads behind the breakout, viewed from rear.
        p=p.cut(bore(s*bridge['spacerX'],s*bridge['spacerY'],4.5))
        # Press the threaded inserts from the flat PCB side, before fitting boards.
        y=s*R['offset']
        p=p.union(block(0,y,8,4.8,1.4,.8,2.3))
        p=p.cut(bore(0,y,R['insertBore']))
    for x in (-A,A):
        for y in (-B,B):
            p=p.union(bore(x,y,5,4.25,2.35))
    return mount(p,[-A,A])

def cover(rows,step):
    # Printed exterior face down. The connector carrier is independently removable.
    h=H+step*(rows-1)
    depth=d['depth']
    p=block(0,0,W,h,depth,4,0).edges('<Z').fillet(1.1)
    p=p.cut(block(0,0,W-3.6,h-3.6,depth,2.25,2.0))
    # The end lugs seat on thin resilient washers against the exposed carrier.
    for s in (-1,1):
        y=s*((h-H)/2+R['offset'])
        p=p.union(block(0,y,8,4.6,R['lugEnd']-1.7,1.0,1.7))
        p=p.cut(bore(0,y,2.6,depth+1))
        p=p.cut(bore(0,y,4.6,R['seat']+1))
    return p

def adapter():
    # Direct-use cap for the small analogue meters, shown beside the bare socket.
    p=block(0,0,30,37,16,3,0).edges('<Z').fillet(.8)
    p=p.cut(block(0,0,26.4,33.4,18,1.4,2.2))
    return p.cut(bore(0,-7.7,9.7)).cut(bore(0,7.7,6.5))

def rack_frame(rows):
    """Matched flat plates between extrusions and printed ends. No shelves."""
    r=d['rack']
    p=block(0,0,r['plateWidth'],rows*d['rackStep']-.8,r['thickness'],1,0)
    for i in range(rows):
        center=(i-(rows-1)/2)*d['rackStep']
        p=p.cut(block(0,center,440,r['openingHeight'],6,.8))
        for side in (-1,1):
            for edge in (-1,1):
                p=p.cut(block(side*r['railCenters']/2,center+edge*r['slotOffset'],10.4,7.2,6,3.5))
        for module in (-1.5,-.5,.5,1.5):
            for side in (-1,1):
                for edge in (-1,1):
                    p=p.cut(bore(module*u['pitch']+side*(u['width']/2-u['ends']['screwOffset']),
                                 center+edge*(z0-u['ends']['screwOffset']),3.6))
    return p


def check_stack(shell,carrier,rows,step):
    """Intersect actual solids in print coordinates, including the end rows."""
    outer=d['outer']
    z=outer-d['carrierBack']
    assert math.isclose(z-R['lugEnd'],R['washer'])
    assert R['screwLength']-z+R['seat'] >= R['insertDepth']
    assert R['screwLength']-z+R['seat'] < 3.7
    for i in range(rows):
        support=carrier.val().translate((0,(i-(rows-1)/2)*step,z))
        assert shell.val().intersect(support).Volume()<1e-6
        assert shell.val().distance(support)>.49


for name in [*d['panels'],'Vent']:
    export(rear(name),name+'-rear')
carrier=base()
export(carrier,'carrier')
export(adapter(),'meter-adapter')
for count in (1,3):
    export(rack_frame(count),f'rack-frame-{count}U',metal=True)
for count,step,name in [(n,S,'desk-'+str(n)) for n in range(1,6)]+[(3,d['rackStep'],'rack-3')]:
    shell=cover(count,step)
    check_stack(shell,carrier,count,step)
    export(shell,name)
for model,x,row in d['stack']:
    single=model not in ('Player','Power','Amp')
    ports=d['panels'].get(model,d['panels']['Meter'])
    for px in ports:
        world=x+((108-px) if single and x else px)
        assert abs(world-109)==X
assert all(H+i*d['deskStep']<240 for i in range(5))
with (out/'dimensions.csv').open('w',newline='') as f:
    csv.writer(f,lineterminator='\n').writerows([['part','width_mm','height_mm','depth_mm'],*summary])
print('Verified dock alignment, six fitted covers, carriers, lug gaps and fastener reach.')
