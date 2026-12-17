"""Build a self-contained mechanical review ZIP, excluding any fabrication commands."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

root = Path(__file__).resolve().parents[1]
dest = root/'website/downloads/Unda22-dock.zip'
gallery = root/'website/assets/gallery'
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    z.writestr('README.md','# Unda22 dock\n\nStart with [fit checks](manufacturing/dock/README.md). This is an unpowered mechanical sample. See the views folder for assembly and standalone use.\n')
    for folder in ('manufacturing/dock','mechanical/dock'):
        for p in sorted((root/folder).iterdir()):
            if p.suffix in ('.csv','.md','.step','.stl'):
                z.write(p,p.relative_to(root))
    for rel in ['mechanical/cad/dock.py','mechanical/cad/requirements.txt',
                'design/industrial/dock.json','design/industrial/u-case-1.json']:
        z.write(root/rel,rel)
    for family in ['1-bay','2-bay','paired']:
        path=Path('mechanical/u-case')/family/'rear-blank.step'
        z.write(root/path,path)
    for name in ('connected','ports','open-dock','dock-detail','outputs','adapter'):
        z.write(gallery/(name+'.jpg'),'views/'+name+'.jpg',ZIP_STORED)
with ZipFile(dest) as z:
    assert not z.testzip()
    assert len([f for f in z.namelist() if f.endswith('.stl')]) == 13
    print(dest.name,len(z.namelist()),'files',dest.stat().st_size,'bytes')
