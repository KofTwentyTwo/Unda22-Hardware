"""Check the exported project and mechanical envelope, using cadquery-ocp-novtk."""
from xml.sax.saxutils import escape
import json, re
import xml.etree.ElementTree as ET
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from design import root,parts,assembly
check=root/'checks'
fab=root/'fabrication'
# Keep resolved workstation paths out of a portable schematic netlist.
netlist=check/'Connectivity.xml'
netlist.write_text(netlist.read_text().replace(escape(str(root))+'/', ''))
xml=ET.parse(netlist)
for comp in xml.findall("components/comp"):
    part=parts[comp.get("ref")]
    assert comp.findtext("footprint")==part.footprint
    assert comp.findtext("fields/field[@name='Part']")==part.model,part.ref

expected={(p.ref,str(idx)):net for p in parts.values() for idx,net in enumerate(p.nets,1)}
actual={(nd.get('ref'),nd.get('pin')):net.get('name').lstrip('/') for net in xml.findall('nets/net') for nd in net.findall('node') if not nd.get('ref').startswith('#')}
assert actual==expected,[(k,n,actual.get(k)) for k,n in expected.items() if actual.get(k)!=n]
job=json.loads((fab/'Core-A-job.gbrjob').read_text())
assert job['GeneralSpecs']['ProjectId']['Revision']=='A1'
assert job['GeneralSpecs']['LayerNumber']==2
assert len(job['FilesAttributes'])==7
for item in job['FilesAttributes']:
    assert (fab/item['Path']).read_text().strip().endswith('M02*')
for kind,n in [('PTH',57),('NPTH',4)]:
    content=(fab/f'Core-A-{kind}.drl').read_text()
    assert len(re.findall(r'^X.*Y',content,re.M))==n
fitted={p.ref for p in parts.values() if assembly(p)!="bare"}
step_file=check/"Core-A.step"
step_file.write_text(re.sub(r"[ \t]+$", "", step_file.read_text(), flags=re.M))
models=re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+','([A-Z]+\d+)'",step_file.read_text())
assert sorted(fitted)==sorted(models),fitted.symmetric_difference(models)
step=STEPControl_Reader()
assert step.ReadFile(str(check/'Core-A.step'))==IFSelect_RetDone
assert step.TransferRoots()>0
bb=Bnd_Box()
BRepBndLib.AddOptimal_s(step.OneShape(),bb,False,False)
box=tuple(round(k,3) for pt in (bb.CornerMin(),bb.CornerMax()) for k in (pt.X(),pt.Y(),pt.Z()))
x0,y0,z0,x1,y1,z1=box
assert abs((x1-x0)-80)<.01 and abs((y1-y0)-70)<.01
assert -2.0 <= z0 and z1 <= 1.6+24
result=[f'{len(expected)} pin assignments on {len(set(expected.values()))} nets agree with the exported schematic.', 'Seven plotted Gerber files present and terminated. Drill counts match 57 PTH and four NPTH.',
        f'{len(models)} fitted part references in STEP. Harness, panel parts and fasteners excluded.',
        'STEP assembly extents in mm including component leads, with production harnesses omitted.',
        f'X {x0} to {x1}   Y {y0} to {y1}   Z {z0} to {z1}',
        'Model checks only. Confirm clearances on actual housings, screws, solder joints and wires.']
print('\n'.join(result))
(check/'Verification.txt').write_text('\n'.join(result)+'\n')

# Check actual plotted line apertures, including polarity marks from library graphics.
silk, = fab.glob("*-F_Silkscreen.*")
widths = [float(x) for x in re.findall(r"^%ADD[0-9]+C,([.0-9]+)\*%",silk.read_text(),re.M)]
assert min(widths) >= .15, widths
