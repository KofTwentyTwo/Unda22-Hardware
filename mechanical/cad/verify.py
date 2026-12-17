"""Verify every printable solid, assembly datum and the common control rules."""
from pathlib import Path
import json
import math
import trimesh

root = Path(__file__).resolve().parents[2]
record = json.loads((root/'design/industrial/series-a.json').read_text())
fit = root/'mechanical/fit-study'
h=record['housing']
P=record['panel']
j=record['phones']
assert P['depth']-P['thickness']-h['collar']-h['rear']==110
assert P['controlX'][0]-j['reliefDiameter']/2 > 2.0
assert P['controlX'][0]-19/2 > 2
sizes=[]
for file in sorted(fit.rglob('*.stl')):
    mesh=trimesh.load_mesh(file)
    if not (mesh.is_volume and mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1):
        raise ValueError(f'Not a single closed shell: {file}')
    sizes.append([str(file.relative_to(fit).as_posix()),*[round(float(x),3) for x in mesh.extents]])
    if file.name.endswith('-sled.stl'):
        spec=h['stock'][file.parent.name]
        fitWidth=spec['outerWidth']-2*(spec['wall']+h['slideGap'])
        assert math.isclose(mesh.extents[0],fitWidth,abs_tol=.02)
assert len(sizes)==35, sizes
print('Validated',len(sizes),'connected, oriented printable solids')
for row in sizes:print(*row)
