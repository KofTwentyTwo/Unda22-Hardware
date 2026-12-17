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
assert len(parts) == len(list(dst.rglob('*.stl'))) == 21
if (dst/'slice-estimates.csv').exists():
    with (dst/'slice-estimates.csv').open() as f:
        sliced = list(csv.DictReader(f))
    assert {(r['group'],r['part']) for r in sliced} == set(parts)
    assert all(not r['slicer_warning'] and float(r['PETG_g']) > 0 for r in sliced)
for (group,name),dims in parts.items():
    mesh = trimesh.load_mesh(dst/group/(name+'.stl'))
    assert mesh.is_volume and mesh.is_watertight and len(mesh.split())==1, name
    assert np.allclose(mesh.extents,dims,atol=.001) and np.allclose(mesh.bounds[0],0,atol=.001), name
    part = cq.importers.importStep(str(cad/group/(name+'.step'))).val()
    assert part.isValid() and abs(part.Volume()-mesh.volume)/mesh.volume < .002, name
    if group == 'controls':
        continue
    narrow = group=='1-bay'
    if 'gauge' in name or 'tray' in name:
        assert dims[0]==(99.3 if narrow else 208.9)
        if 'tray' in name:
            assert dims[1:] == [159,5.6]
            model=name.split('-')[0]
            sx, sy = {'Core':(72,62),'VU':(82,89),'Power':(142,52)}[model]
            cy=136-{'Core':70,'VU':99,'Power':62}[model]/2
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
            assert not part.isInside((axis+sign*48.9,0,1))
            assert part.isInside((axis+sign*49.1,0,1))
        assert part.isInside((axis,0,1)) == name.startswith('VU')
drawing=ezdxf.readfile(dst/'quote-only-cover-201x160-2mm.dxf')
outline=list(drawing.modelspace())
assert drawing.units==ezdxf.units.MM and len(outline)==1 and outline[0].closed
assert np.allclose(outline[0].get_points('xy'),[(0,0),(201,0),(201,160),(0,160)])
print('Verified 21 printable STL/STEP pairs, rail gauges, mounting patterns, apertures and 201 x 160 mm cover drawing.')
