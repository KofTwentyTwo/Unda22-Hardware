"""Build visualization solids for the removable PCB cover. No retention hardware.

Run in the CadQuery environment with UNDA_RENDER_WORK pointing at the studio cache.
The split cover is an illustration. Side windows and retainer fit are unverified.
"""
import json
import os
from pathlib import Path

import cadquery as cq
import trimesh

project=Path(__file__).resolve().parents[2]
out=Path(os.environ['UNDA_RENDER_WORK'])/'pcb-parts'
out.mkdir(exist_ok=True,parents=True)
spec=json.loads((project/'design/industrial/dock.json').read_text())
step=spec['rackStep']
span=spec['span']
assert step==44.45 and span==61.6

def export(part,name):
    assert part.val().isValid() and len(part.solids().vals())==1
    path=out/(name+'.stl')
    cq.exporters.export(part,str(path),tolerance=.012,angularTolerance=.08)
    mesh=trimesh.load_mesh(path)
    assert mesh.is_volume and len(mesh.split())==1
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(path)
    print(name,mesh.extents.round(3))

blank=cq.importers.importStep(str(project/'mechanical/dock/rack-3.step'))
shells={}
for side,name in [(1,'left'),(-1,'right')]:
    # Local Y folds down when the existing upright shell is fitted over the rear.
    cut=cq.Workplane('XY',origin=(side*8,-step,-1)).rect(49,21.6).extrude(9).edges('|Z').fillet(.72)
    modified=blank.cut(cut)
    assert modified.val().Volume()<blank.val().Volume()
    shells[side]=modified
    export(modified,name)

bridge=cq.Workplane('XY').rect(256,24.5).extrude(2.32).edges('|Z').fillet(2.21).edges('<Z').fillet(.62)
clear=2*spec['pitch']-span-.44
for sign in (-1,1):
    rail=cq.Workplane('XY',origin=(0,sign*11.47,2.2)).rect(clear,1.56).extrude(17.54).edges('|Z').fillet(.31)
    bridge=bridge.union(rail)
export(bridge,'bridge')

# Check only the board outline, the shell cuts and cap. Use the print orientation,
# with the three dock rows centered on Y = +44.45, 0 and -44.45.
stack=6.6+1.6+8+1.6
outer=22.1
y=-step
test_board=cq.Solid.makeBox(250,20,1.6,cq.Vector(-125,y-10,outer-stack))
cover=bridge.val().translate((0,y,-2.4))
for side in (1,-1):
    offset=(-110*side,0,0)
    old=blank.val().translate(offset)
    new=shells[side].val().translate(offset)
    assert old.intersect(test_board).Volume()>0
    assert new.distance(test_board)>.79
    assert new.distance(cover)>.07
print('Nominal board to return clearance',round(cover.distance(test_board),3))
assert cover.distance(test_board)>.68
