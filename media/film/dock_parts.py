"""Build the removable PCB cover and verify carrier, standoff and board envelopes.

Run in the CadQuery environment with UNDA_RENDER_WORK pointing at the studio cache.
Use a bench fixture to verify printed dimensions, inserts and cable access.
"""
import json
import os
import re
from pathlib import Path

import cadquery as cq
import trimesh

project=Path(__file__).resolve().parents[2]
out=Path(os.environ['UNDA_RENDER_WORK'])/'pcb-parts'
out.mkdir(exist_ok=True,parents=True)
spec=json.loads((project/'design/industrial/dock.json').read_text())
step=spec['rackStep']
span=spec['span']
b=spec['bridge']
seat=spec['retainer']['seat']
assert step==44.45 and span==61.6

def pin(x,y,r,z,depth):
    return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(depth)

def export(part,name):
    assert part.val().isValid() and len(part.solids().vals())==1
    path=out/(name+'.stl')
    cq.exporters.export(part,str(path),tolerance=.012,angularTolerance=.08)
    mesh=trimesh.load_mesh(path)
    assert mesh.is_volume and len(mesh.split())==1
    # Use the same flat, positive print coordinates for both exchange formats.
    shift=-mesh.bounds[0]
    exchange=out/(name+'.step')
    cq.exporters.export(part.translate(cq.Vector(*shift)),str(exchange))
    body='\n'.join(line.rstrip() for line in exchange.read_text().splitlines())+'\n'
    exchange.write_text(re.sub(r"(?<=Model',')\d{4}-[\dT:-]+","2026-12-17T00:00:00",body),newline='\n')
    mesh.apply_translation(shift)
    mesh.export(path)
    exchanged=cq.importers.importStep(str(out/(name+'.step')))
    assert exchanged.val().isValid() and len(exchanged.solids().vals())==1
    assert abs(exchanged.val().Volume()-part.val().Volume())<.001
    print(name,mesh.extents.round(3))

blank=cq.importers.importStep(str(project/'mechanical/dock/rack-3.step'))
support=cq.importers.importStep(str(project/'mechanical/dock/carrier.step')).val()
shells={}
for side,name in [(1,'left'),(-1,'right')]:
    # Local Y folds down when the existing upright shell is fitted over the rear.
    # Open through the inner return so the shell can pass over a fitted PCB.
    cut=cq.Workplane('XY',origin=(side*8,-step,-1)).rect(49,22.4).extrude(spec['depth']+2).edges('|Z').fillet(.72)
    modified=blank.cut(cut)
    # Threaded M2 insert on the solid outer side of each window.
    cx=-side*b['capFastener']
    modified=modified.union(pin(cx,-step,3.6,1.8,4.2))
    modified=modified.cut(pin(cx,-step,spec['retainer']['insertBore']/2,-1,7.5))
    assert modified.val().Volume()<blank.val().Volume()
    shells[side]=modified
    export(modified,name)

bridge=cq.Workplane('XY').rect(b['capWidth'],b['capHeight']).extrude(b['capSkin']).edges('|Z').fillet(2.21).edges('<Z').fillet(.62)
clear=b['returnSpan']
for sign in (-1,1):
    rail=cq.Workplane('XY',origin=(0,sign*(b['capHeight']-1.56)/2,2.2)).rect(clear,1.56).extrude(17.54).edges('|Z').fillet(.31)
    bridge=bridge.union(rail)
    x=sign*(b['centers']/2+b['capFastener'])
    bridge=bridge.cut(pin(x,0,1.35,-1,5)).cut(pin(x,0,2.4,-1,1+seat))
export(bridge,'bridge')

# In print coordinates the upper row is at Y = -44.45. X is right in a rear view.
stack=spec['carrierBack']+2*b['board']+b['mated']
outer=spec['outer']
y=-step
board_min=cq.Vector(-b['width']/2,y-b['height']/2,outer-stack)
test_board=cq.Solid.makeBox(b['width'],b['height'],b['board'],board_min)
cover=bridge.val().translate((0,y,-b['capOffset']))
carrier_z=outer-spec['carrierBack']
assert 6+seat-b['capOffset'] >= spec['retainer']['insertDepth']
for side in (1,-1):
    x=-b['centers']/2*side
    offset=(x,0,0)
    old=blank.val().translate(offset)
    new=shells[side].val().translate(offset)
    assert old.intersect(test_board).Volume()>0
    # Sweep the full shell depth on the rear insertion axis.
    sweep=cq.Solid.makeBox(b['width'],b['height'],outer,board_min)
    assert new.distance(sweep)>1.19
    assert new.distance(cover)>.67
    for row in (-step,0,step):
        carrier=support.translate((x,row,carrier_z))
        assert new.distance(carrier)>.49 and new.intersect(carrier).Volume()<1e-6
    carrier=support.translate((x,y,carrier_z))
    breakout=cq.Solid.makeBox(b['breakoutWidth'],b['breakoutHeight'],b['board'],
        cq.Vector(x-b['breakoutWidth']/2,y-b['breakoutHeight']/2,carrier_z-b['board']))
    assert new.distance(breakout)>.49 and cover.distance(breakout)>1
    # Check full footprint of both fastener heads and the spacer against the housing.
    for s in (-1,1):
        px,py=x+s*b['spacerX'],y+s*b['spacerY']
        head=pin(px,py,2,carrier_z,1.3).val()
        spacer=pin(px,py,b['spacerOD']/2,outer-stack+b['board'],b['mated']).val()
        top=pin(px,py,2,outer-stack-1.3,1.3).val()
        assert carrier.distance(head)>.24 and new.distance(spacer)>.49
        assert cover.distance(top)>1 and new.distance(top)>.49
        assert abs(py-y)+b['spacerOD']/2 < b['height']/2
        assert abs(py-y)+b['spacerBore']/2 <= b['height']/2-1.19
        for sx in (-1,1):
            assert not carrier.isInside((x+sx*spec['post'],y+s*spec['postZ'],carrier_z+1))
    print('Upright',side,'board sweep / cap / end carrier (mm)',
          *(round(new.distance(obj),3) for obj in (sweep,cover,carrier)))
print('Nominal board to return clearance',round(cover.distance(test_board),3))
assert cover.distance(test_board)>1.23
