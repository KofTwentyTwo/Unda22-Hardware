"""Audit electrical margins, simulation measurements, CAD reports and output files."""
from design import *
from itertools import product
import re,zipfile
logs=[]
def note(txt):
    print(txt)
    logs.append(txt)
f=1000
# R105 changes positive vs negative gain in opposite directions and cancels
# out of the ideal cycle mean for a symmetric sine wave.
dims=[(1000,.01),(47000,.01),(470e-9,.10),(10000,.001),(10000,.001),
      (10000,.001),(20000,.001),(10000,.01),(12000,.01),(56200,.01)]
limits=[(v*(1-r),v*(1+r)) for v,r in dims]+[(0,200),(500,1500)]
trims={1.228:[],2.0:[]}
for rin,rb,cap,ri,rf,rh,rs,rg,rt,rl,source,coil in product(*limits):
    hp=rb/math.hypot(rb+rin+source,1/(2*math.pi*f*cap))
    rect=rs*rf/(2*ri*rh)
    for v in trims:
        mean=v*hp*rect*math.sqrt(8)/math.pi
        gain=100e-6*10**(-3/20)*(rl+coil)/mean
        trims[v].append((gain-1)*rg-rt)
note('Nominal 100 uA FSD, 500 to 1500 ohm coils, 0 to 200 ohm sources')
note('Ideal active stages, 1 kHz sine at 0 VU, all resistor endpoints, 10% C101/C201')
for v,values in trims.items():
    note(f'{v:g} Vrms, {len(values)} corners, required RV range {min(values):.1f} to {max(values):.1f} ohm')
assert min(trims[1.228])>275 and max(trims[1.228])<22275
note('Default sensitivity lies within the conservative modeled trim span of 275 to 22275 ohms.')
for hz in (20,40,100,1000):
    gain=48000/math.hypot(48000,1/(2*math.pi*hz*470e-9))
    note(f'Input high-pass only, {hz:g} Hz relative to passband {20*math.log10(gain):.3f} dB')
t=Path('checks/transient.log').read_text()+Path('checks/shutdown.log').read_text()
for var,lo,hi in [('left_ua',69,72),('right_ua',6.9,7.2),('left_82ms_ua',43,46),('left_300ms_ua',67,71),('led_ma',3,5),('peak_mid_excess_v',0,.4)]:
    value=float(re.search(rf'^{var}\s+=\s+([\d.\-+e]+)',t,re.M)[1])
    assert lo<value<hi, var
    note(f'PASS {var} {value:.5g} [{lo}, {hi}]')
assert 'Errors 0  Warnings 0' in Path('checks/ERC.txt').read_text()
drc=Path('checks/DRC.txt').read_text()
assert all('Found 0 '+a in drc for a in ['DRC violations','unconnected pads','Footprint errors'])
files=sorted(Path('fabrication').glob('Unda22-VU*'))
assert len(files)==11
def drills(label):
    p=Path('fabrication')/(name+'-'+label+'.drl')
    return [(float(x),-float(y)) for x,y in re.findall('^X([-0-9.]+)Y([-0-9.]+)',p.read_text(),re.M)]
assert sorted(drills('NPTH'))==[(5,5),(5,94),(87,5),(87,94)]
assert len(drills('PTH'))==135
for path in files:
    if path.suffix not in ('.drl','.gbrjob'):
        assert path.read_text().strip().endswith('M02*')
outline=Path('fabrication/Unda22-VU-Edge_Cuts.gm1').read_text()
assert 'X92000000Y-99000000D01*' in outline
note('PASS CAD reports, 92 x 99 mm profile, 135 plated and four unplated holes, 11 fabrication files')
with zipfile.ZipFile('Unda22-VU-RevA-fabrication.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files:
        z.write(p,p.name)
with zipfile.ZipFile('Unda22-VU-RevA-fabrication.zip') as z:
    assert z.testzip() is None
Path('checks/verification.txt').write_text('\n'.join(logs)+'\n')
