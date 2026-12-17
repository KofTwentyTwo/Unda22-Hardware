"""Check the exported project and mechanical envelope, using cadquery-ocp-novtk."""
from pathlib import Path
import json, re
import xml.etree.ElementTree as ET
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from design import root,parts
check=root/'checks'
fab=root/'fabrication'
xml=ET.parse(check/'Connectivity.xml')
expected={(p.ref,str(idx)):net for p in parts.values() for idx,net in enumerate(p.nets,1)}
actual={(nd.get('ref'),nd.get('pin')):net.get('name').lstrip('/') for net in xml.findall('nets/net') for nd in net.findall('node') if not nd.get('ref').startswith('#')}
assert actual==expected,[(k,n,actual.get(k)) for k,n in expected.items() if actual.get(k)!=n]
job=json.loads((fab/'Core-A-job.gbrjob').read_text())
assert job['GeneralSpecs']['ProjectId']['Revision']=='A'
assert job['GeneralSpecs']['LayerNumber']==2
assert len(job['FilesAttributes'])==7
for item in job['FilesAttributes']:
    assert (fab/item['Path']).read_text().strip().endswith('M02*')
for kind,n in [('PTH',54),('NPTH',4)]:
    content=(fab/f'Core-A-{kind}.drl').read_text()
    assert len(re.findall(r'^X.*Y',content,re.M))==n
step=STEPControl_Reader()
assert step.ReadFile(str(check/'Core-A.step'))==IFSelect_RetDone
assert step.TransferRoots()>0
bb=Bnd_Box()
BRepBndLib.AddOptimal_s(step.OneShape(),bb,False,False)
box=tuple(round(k,3) for pt in (bb.CornerMin(),bb.CornerMax()) for k in (pt.X(),pt.Y(),pt.Z()))
x0,y0,z0,x1,y1,z1=box
assert abs((x1-x0)-80)<.01 and abs((y1-y0)-70)<.01
assert (z1-z0)<24
result=[f'{len(expected)} pin assignments on {len(set(expected.values()))} nets agree with the exported schematic.', 'Seven plotted Gerber files present and terminated. Drill counts match 54 PTH and four NPTH.',
        'STEP assembly extents in mm including component leads, with production harnesses omitted.',
        f'X {x0} to {x1}   Y {y0} to {y1}   Z {z0} to {z1}',
        'Model checks only. Confirm clearances on actual housings, screws, solder joints and wires.']
print('\n'.join(result))
(check/'Verification.txt').write_text('\n'.join(result)+'\n')
