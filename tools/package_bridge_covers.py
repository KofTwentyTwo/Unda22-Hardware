"""Package the unpowered PCB cover fit study after running media/film/dock_parts.py."""
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
parts = Path(os.environ['UNDA_RENDER_WORK']) / 'pcb-parts'
dest = root / 'website/downloads/Unda22-bridge-covers.zip'
with ZipFile(dest, 'w', ZIP_DEFLATED) as z:
    z.write(root / 'manufacturing/bridge-covers/README.md', 'README.md')
    for ext, folder in [('step', 'mechanical'), ('stl', 'manufacturing')]:
        z.write(root / folder / 'dock' / f'desk-5.{ext}', f'desk/desk-5.{ext}')
        for part in ('left', 'right', 'bridge'):
            z.write(parts / f'{part}.{ext}', f'rack/{part}.{ext}')
    for rel in ('media/film/dock_parts.py', 'mechanical/cad/requirements.txt',
                'design/industrial/dock.json', 'mechanical/dock/rack-3.step'):
        z.write(root / rel, 'source/' + rel)
    for artwork in ('Unda22-white.svg', 'Unda22-symbol-white.svg'):
        z.write(root / 'website/brand' / artwork, 'marks/' + artwork)
with ZipFile(dest) as z:
    assert not z.testzip()
    assert len([f for f in z.namelist() if f.endswith('.stl')]) == 4
    print(dest.name, len(z.namelist()), 'files', dest.stat().st_size, 'bytes')
