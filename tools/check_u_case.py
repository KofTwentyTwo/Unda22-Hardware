"""Fit checks for the purchased rail profile and printable U-Case kit."""
import csv
import json
from pathlib import Path

import cadquery as cq
import ezdxf
import numpy as np
import trimesh

root = Path(__file__).resolve().parents[1]
dst = root / 'manufacturing/u-case'
cad = root / 'mechanical/u-case'
design = root / 'design/industrial'
case = json.loads((design/'u-case-1.json').read_text())
series = json.loads((design/'series-a.json').read_text())
assert (case['width'], case['height'], case['depth'], case['pitch']) == (108,44.2,160,110)
assert series['panel']['controlX'] == [13,32,54.5,87]
assert case['ends']['thickness'] == 3 and case['ends']['recess'] == 1.8
assert case['body']['slot'] > case['tray']['railThickness']
assert case['width'] + case['pitch'] - case['body']['coverReduction'] == 201

with (dst/'dimensions.csv').open() as f:
    parts = {(r['group'],r['part']): [float(r[k]) for k in ('x_mm','y_mm','z_mm')]
             for r in csv.DictReader(f)}
assert len(parts) == len(list(dst.rglob('*.stl'))) == 26
if (dst/'slice-estimates.csv').exists():
    with (dst/'slice-estimates.csv').open() as f:
        sliced = list(csv.DictReader(f))
    assert {(r['group'],r['part']) for r in sliced} == set(parts)
    assert all(not r['slicer_warning'] and float(r['PETG_g']) > 0 for r in sliced)
solids = {}
for (group,name),dims in parts.items():
    mesh = trimesh.load_mesh(dst/group/(name+'.stl'))
    assert mesh.is_volume and mesh.is_watertight and len(mesh.split())==1, name
    assert np.allclose(mesh.extents,dims,atol=.001) and np.allclose(mesh.bounds[0],0,atol=.001), name
    part = cq.importers.importStep(str(cad/group/(name+'.step'))).val()
    assert part.isValid() and abs(part.Volume()-mesh.volume)/mesh.volume < .002, name
    solids[group,name]=part
    if group == 'controls' or name in ('VU-guide','VU-mask','VU-retainer'):
        continue
    narrow = group=='1-bay'
    if 'gauge' in name or 'tray' in name:
        assert dims[0]==(99.3 if narrow else 208.9)
        if 'tray' in name:
            assert dims[1:] == [159,5.6]
            model=name.split('-')[0]
            sx, sy = {'Core':(72,62),'VU':(82,89),'Power':(142,52)}[model]
            rear=case['tray']['boardRearByModule'][model]
            length=series['housing']['boards'][model][1]
            cy=rear-length/2
            front=rear-length
            rear_clearance=case['tray']['depth']-rear
            assert rear_clearance >= {'Core':23,'VU':18.5,'Power':45}[model]
            assert front >= {'Core':66,'VU':41.5,'Power':52}[model]
            assert (case['body']['componentHeight']-case['tray']['bossHeight']-1.6
                    >= case['tray']['componentHeightByModule'][model])
            for x in (-sx/2,sx/2):
                for y in (cy-sy/2,cy+sy/2):
                    assert not part.isInside((x,y,3)) and part.isInside((x+2,y,3)), name
        continue
    assert dims == [107.6 if narrow else 217.6,43.6,4.8]
    holes = [-50.5,50.5] if narrow else [-105.5,105.5]
    if group=='paired':
        holes += [-4.5,4.5]
    for x in holes:
        for y in (-18.6,18.6):
            assert not part.isInside((x,y,1)) and part.isInside((x+2.15,y,4)), (name,x,y)
    if name in ('Core-front','Player-front'):
        off=0 if narrow else 55
        for x in (-41,-22,.5,33):
            assert not part.isInside((off+x,0,1)), (name,x)
        for x in ([-22] if narrow else [-41,-22,.5]):
            assert not part.isInside((off+x+5.55,0,1)) and part.isInside((off+x+5.7,0,1))
    if name.split('-')[0] in ('VU','Spectrum','Scope','Player'):
        axis=0 if narrow else -55
        for sign in (-1,1):
            assert not part.isInside((axis+sign*48.9,0,2.5))
            assert part.isInside((axis+sign*49.1,0,2.5))
        assert part.isInside((axis,0,1)) == name.startswith('VU')

# Plate back is z=0, the outer flat web is +3 mm. Rear-mounted components
# extend toward negative z. These checks use the exchanged solids.
def controlled(name):
    return solids['controls',name]


def no_overlap(a,b):
    assert a.intersect(b).Volume() < 1e-6, (a.BoundingBox(),b.BoundingBox())


def cylinder(r,z0,h):
    return cq.Solid.makeCylinder(r,h,cq.Vector(0,0,z0))


k=series['dial']
web=case['ends']['thickness']
origin=web+k['backClearance']
shoulder=web-k['shoulderSetback']
hub=cq.importers.importStep(str(cad/'controls'/'K01-hub.step')).val().translate((0,0,origin))
grip=controlled('K01').translate((0,0,origin))
spacer=controlled('RV1-spacer').translate((0,0,shoulder))
shaft=cylinder(3,shoulder,k['shaftLength']).cut(
    cq.Solid.makeBox(8,5,12,cq.Vector(-4,1.5,shoulder+k['shaftLength']-12)))
bush=cylinder(3.5,shoulder,7)
nut=cylinder(6,shoulder+k['subpanel'],3.2)
assert abs(spacer.BoundingBox().zmax)<1e-6
assert abs(grip.BoundingBox().zmax-web-13.02)<1e-6
assert grip.distance(shaft)>1 and grip.distance(hub)>.149
assert hub.distance(shaft)>.024 and spacer.distance(bush)>.149
assert abs(hub.BoundingBox().zmin-origin)<1e-6
no_overlap(spacer,nut)
# Alps shaft faces the front, with the PCB half a millimetre back from the shoulder.
level=cq.Solid.makeBox(18.5,1.6,18.5,cq.Vector(-9.25,-8.1,shoulder-19))
for assembly_level in (level,level.rotate((0,0,0),(0,0,1),180)):
    assert assembly_level.distance(spacer)>.499
    assert assembly_level.distance(bush)>2.99
    assert assembly_level.distance(solids['1-bay','Core-front'].translate((-33,0,0)))>7.6
assert case['tray']['boardRearByModule']['Core']-70+level.BoundingBox().zmin>35
assert level.BoundingBox().ymin+case['height']/2>13
assert case['width']/2-33-level.BoundingBox().xmax>10
for group,model,x in (('1-bay','Core',33),('2-bay','Player',88),('paired','Player',88)):
    front=solids[group,model+'-front'].translate((-x,0,0))
    for component in (shaft,bush,nut,spacer):
        no_overlap(component,front)
    for sign in (-1,1):
        screw=cylinder(1,shoulder-1,12).translate((sign*k['screwOffset'],0,0))
        assert screw.distance(front)>.149 and screw.distance(spacer)>.149
    assert grip.distance(front)>.619

guide=controlled('B01-guide').translate((0,0,-controlled('B01-guide').BoundingBox().zlen))
mechanism=series['button']['switch']
fixture=cq.importers.importStep(str(cad/'controls'/'B01-backing-gauge.step')).val()
for sx in (-1,1):
    for sy in (-1,1):
        x,y=sx*mechanism['postX'],sy*mechanism['postY']
        assert not fixture.isInside((x,y,.8)) and not guide.isInside((x,y,-2))
        assert guide.isInside((x,y,-.4))
gap=guide.BoundingBox().zlen+mechanism['spacer']+mechanism['bondline']
installed=gap-mechanism['height']-series['button']['flangeThickness']
assert np.isclose(installed,mechanism['followerInstalled'])
assert .6<=mechanism['travel']+mechanism['complianceTravel']<=.9
for travel in (0,.6,.9):
    cap=controlled('B01').translate((0,0,-series['button']['flangeThickness']-travel))
    assert cap.distance(guide)>.099
    for group,model,points in (('1-bay','Core',[-22]),('2-bay','Power',[-96]),
                               ('2-bay','Player',[14,33,55.5]),('paired','Player',[14,33,55.5])):
        for x in points:
            no_overlap(cap.translate((x,0,0)),solids[group,model+'-front'])
# The jack and its adjacent mute guide must leave space behind the face.
assert cylinder(9.6,-25.2,25.2).distance(guide.translate((19,0,0)))>.99
assert cylinder(9.525/2,-1,7).distance(solids['1-bay','Core-front'].translate((41,0,0)))>.28

vu=case['meters']
meter=cq.Solid.makeBox(vu['width'],vu['height'],vu['depth'],
                       cq.Vector(-vu['width']/2,-vu['height']/2,0))
assert solids['1-bay','VU-guide'].distance(meter)>.29
assert case['tray']['boardRearByModule']['VU']-99-vu['depth'] >= vu['terminalAllowance']
# Assembly sequence, rear of the panel at Z = 0. The body seats forward of the guide.
shim=ezdxf.readfile(dst/'1-bay'/'VU-shim.dxf')
assert shim.units==ezdxf.units.MM and len(shim.modelspace())==2
for edge,key in zip(shim.modelspace(),('shimOuter','shimOpening')):
    x,y=vu[key]
    assert edge.closed and np.allclose(edge.get_points('xy'),[(-x/2,-y/2),(x/2,-y/2),(x/2,y/2),(-x/2,y/2)])
for sign in (-1,1):
    x=25.5*sign
    panel=solids['1-bay','VU-front']
    mask=solids['1-bay','VU-mask'].translate((x,0,vu['maskSeat']))
    assert mask.distance(panel)>.099
    movement=meter.translate((x,0,mask.BoundingBox().zmin-vu['depth']))
    guide=solids['1-bay','VU-guide'].translate((x,0,-vu['guideBond']-vu['depth']))
    retainer=solids['1-bay','VU-retainer']
    back=retainer.translate((x,0,guide.BoundingBox().zmin-retainer.BoundingBox().zmax))
    thickness=movement.BoundingBox().zmin-back.BoundingBox().zmax
    assert np.isclose(thickness,vu['shimInstalled']) and thickness<vu['shimTrialFree']
    assert movement.distance(panel)>.37 and movement.distance(guide)>.29
    assert movement.distance(mask)<.001 and np.isclose(guide.distance(panel),vu['guideBond'])
    assert np.isclose(movement.distance(back),thickness)
    assert case['tray']['boardRearByModule']['VU']-99+movement.BoundingBox().zmin>=vu['terminalAllowance']
    assert all((outside-inside)/2>=.5 for outside,inside in [(vu['width'],vu['maskWidth']),(vu['height'],vu['maskHeight'])])
    def shim_box(w,h):
        return cq.Solid.makeBox(w,h,thickness,cq.Vector(x-w/2,-h/2,back.BoundingBox().zmax))
    pad=shim_box(*vu['shimOuter']).cut(shim_box(*vu['shimOpening']))
    assert pad.distance(guide)>.29 and pad.distance(back)<.001 and pad.distance(movement)<.001
    no_overlap(movement,mask)
    no_overlap(pad,movement)
    no_overlap(pad,back)

drawing=ezdxf.readfile(dst/'quote-only-cover-201x160-2mm.dxf')
outline=list(drawing.modelspace())
assert drawing.units==ezdxf.units.MM and len(outline)==1 and outline[0].closed
assert np.allclose(outline[0].get_points('xy'),[(0,0),(201,0),(201,160),(0,160)])
proof=ezdxf.readfile(dst/'controls'/'K01-scale-300.dxf')
ticks=list(proof.modelspace())
assert proof.units==ezdxf.units.MM and len(ticks)==k['marks']
for i,tick in enumerate(ticks):
    angle=np.radians(k['startDegrees']+i*k['stepDegrees'])
    assert tick.dxf.layer=='PROOF_ONLY'
    assert np.allclose(tick.get_points('xy')[-1],(15.5*np.sin(angle),15.5*np.cos(angle)))
print(f'Verified {len(parts)} printable pairs, metal hub and D-shaft, bushing and nut, '
      'shared cap travel, guides, meter, trays and 201 x 160 mm cover drawing.')
