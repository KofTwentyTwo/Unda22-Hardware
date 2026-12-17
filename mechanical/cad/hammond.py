"""Hammond 1455L trial parts. See mechanical/rail-study/README.md for datums."""
from pathlib import Path

import cadquery as cq
import trimesh

from series_a import D, P, ROOT, block, drill

OUT = ROOT / 'mechanical/rail-study'
WIDTH, RAIL = 99.0, 1.6
BOARD, LIFT = 1.6, 1.6
SLOT_HEIGHT = 2.0
# Limit checks use only the tolerances called out on Hammond drawing 1455L1201.
SPAN, SPAN_TOL, RIB = 100, .51, 2.5
LOW_SLOT = 5.69  # from the exterior bottom, mirror of the top slot datum
ROOF = (30.51 + 27.36) / 2  # nominal, with symmetric wall allowance


def save(name, part):
    if len(part.solids().vals()) != 1 or not part.val().isValid():
        raise ValueError(f'Invalid solid {name}')
    for ext in ('step', 'stl'):
        file = OUT / (name + '.' + ext)
        cq.exporters.export(part, str(file), tolerance=.02, angularTolerance=.08)
        if ext == 'step':
            file.write_text('\n'.join(line.rstrip() for line in file.read_text().splitlines()) + '\n')
    mesh = trimesh.load_mesh(file)
    if not mesh.is_volume or not mesh.is_watertight or len(mesh.split()) != 1:
        raise ValueError(f'Invalid printed mesh {name}')
    print(name, mesh.extents.round(3))


def rail(depth):
    return block(WIDTH, depth, RAIL, 0, 0, 0).edges('|Z').fillet(1)


def build():
    OUT.mkdir(exist_ok=True)
    bw, bd, inset, component = D['boards']['Core']
    if not (SPAN + SPAN_TOL - 2*RIB < WIDTH < SPAN - SPAN_TOL and RAIL < SLOT_HEIGHT):
        raise ValueError('Rail engagement or clearance lost')
    gap = ROOF - LOW_SLOT - RAIL - LIFT - BOARD - component
    if gap <= 0 or bw > SPAN - SPAN_TOL - 2*RIB:
        raise ValueError('Nominal component envelope too large')
    print(f'Core nominal clearance to roof {gap:.2f} mm')
    save('slot-gauge-12mm', rail(12))

    depth = bd + 12
    tray = rail(depth).cut(block(bw-3, bd-3, 4, 0, 7.5, -1).edges('|Z').fillet(4))
    for x in (-bw/2+inset, bw/2-inset):
        for y in (6+inset, depth-6-inset):
            tray = tray.union(drill(x, y, 0, 3.5, RAIL+LIFT))
            tray = tray.cut(drill(x, y, -.1, 1.65, RAIL+LIFT+.2))
    save('Core-rail-tray', tray)
    # Flat trial plate. Plain clearance holes only. Do not countersink this template.
    plate = block(P['width'], P['height'], P['thickness'], 0, -P['height']/2, 0)
    plate = plate.edges('|Z').fillet(P['corner'])
    for x in (-95/2, 95/2):
        for y in (-22.48/2, 22.48/2):
            plate = plate.cut(drill(x, y, -.1, 2.1, P['thickness']+.2))
    save('rear-pattern', plate)


if __name__ == '__main__':
    build()
