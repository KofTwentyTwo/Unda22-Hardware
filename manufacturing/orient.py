"""Export the Rev A assembly meshes in build orientation with the bed at Z=0."""
import json
from pathlib import Path
import numpy as np
import trimesh

BASE = Path(__file__).resolve().parents[1]
REG = json.loads((BASE/'design/industrial/series-a.json').read_text())
FIT = BASE/'mechanical/fit-study'
OUT = BASE/'manufacturing/print-files'


def orient(folder, item, angle, label):
    src = FIT / folder / (item+'.stl')
    mesh = trimesh.load_mesh(src)
    if angle:
        mesh.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(angle), [1,0,0]))
    mesh.apply_translation(-mesh.bounds[0])
    if not mesh.is_volume or not mesh.is_watertight or len(mesh.split()) != 1:
        raise ValueError(f'Invalid solid {item}')
    out = OUT/folder/(item+'.stl')
    out.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(out)
    checked = trimesh.load_mesh(out)
    if not np.allclose(checked.bounds[0],0,atol=1e-4) or not checked.is_volume:
        raise ValueError(f'Check export of {item}')
    return [folder,item,label,*np.round(checked.extents,3),round(checked.volume/1000,3)]


def build():
    rows = []
    for code,s in REG['housing']['stock'].items():
        rows += [orient(code,'gauge-12mm',90,'end'),orient(code,'rear-blank',-90,'exterior')]
        for front in sorted((FIT/code).glob('*-front.stl')):
            rows.append(orient(code,front.stem,90,'front'))
        for name in s['boards']:
            rows.append(orient(code,name+'-sled',0,'base'))
    for name,rotation,face in [('K01',-90,'shaft end'),('B01',-90,'flange'),('fit-strip',90,'flat')]:
        rows.append(orient('controls',name,rotation,face))
    import csv
    with (OUT/'sizes.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['stock','model','bed_face','x_mm','y_mm','z_mm','solid_cm3'])
        w.writerows(rows)
    print(len(rows),'oriented print files')


if __name__ == '__main__':
    build()
