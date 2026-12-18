"""Check the Rev B CAD export, load path, analytical corners and ngspice fixtures."""
from itertools import product
from pathlib import Path
import csv
import json
import math
import os
import re
import subprocess
import xml.etree.ElementTree as ET

from design import name, parts

def require(ok, info):
    if not ok:
        raise ValueError(info)

checks = Path('checks')
report = []

def note(line):
    print(line)
    report.append(line)

def check_board():
    import pcbnew
    project = json.loads(Path(name+'.kicad_pro').read_text())
    settings = project['board']['design_settings']
    require('ignore' not in settings['rule_severities'].values(), 'Ignored board rules')
    require(not settings['drc_exclusions'], 'Excluded DRC results')
    for key, minimum in {'min_track_width':.3, 'min_clearance':.2,
                         'min_via_annular_width':.2, 'min_silk_clearance':.15, 'min_hole_clearance':.35,
                         'min_hole_to_hole':.45, 'solder_mask_to_copper_clearance':.10,
                         'min_text_height':1, 'min_text_thickness':.15}.items():
        require(settings['rules'][key] >= minimum, 'Constraint '+key)
    require('Errors 0  Warnings 0' in (checks/'ERC.txt').read_text(), 'ERC')
    drc = (checks/'DRC.txt').read_text()
    for item in ('DRC violations','unconnected pads','Footprint errors'):
        require('Found 0 '+item in drc, item)
    path = checks/'connectivity.xml'
    # Remove local absolute prefixes from the portable netlist.
    path.write_text(path.read_text().replace(str(Path.cwd())+'/', ''))
    xml = ET.parse(path)
    require(xml.findtext('./design/sheet/title_block/rev')=='B','Wrong schematic revision')
    symbols = {s.get('ref'):s for s in xml.findall('./components/comp')}
    board = pcbnew.LoadBoard(str(Path(name+'.kicad_pcb').resolve()))
    require(board.GetTitleBlock().GetRevision()=='B','Wrong PCB revision')
    fps = {fp.GetReference():fp for fp in board.GetFootprints()}
    require(fps.keys()==parts.keys()==symbols.keys(), 'Board, netlist and design references')
    for ref,p in parts.items():
        obj = symbols[ref]
        require(obj.findtext('value') == p['val'], 'Schematic value '+ref)
        require(obj.findtext('footprint') == 'Unda22:'+p['kind'], 'Schematic footprint '+ref)
        require((obj.findtext('fields/field[@name="MPN"]') or '') == p['mpn'], 'MPN '+ref)
    expected = {(r,p['num']):p['net'] for r,v in parts.items() for p in v['pads'] if p['num']}
    actual = {(r,p.GetNumber()):p.GetNetname().removeprefix('/') for r,fp in fps.items()
              for p in fp.Pads() if p.GetNumber()}
    sch = {(pin.get('ref'),pin.get('pin')):net.get('name').removeprefix('/')
           for net in xml.findall('./nets/net') for pin in net}
    require(actual==expected==sch,'CAD net assignment mismatch')
    note(f'KiCad {pcbnew.GetBuildVersion()} B. Zero ERC, DRC, open or parity findings. No ignored DRC rules or exclusions.')
    note(f'{len(fps)} PCB references, {len(actual)} numbered pads. XML, board and model assignments agree.')
    for i,ch in enumerate('LR',1):
        amp = f'U{i}'
        meter = f'J{i+3}'
        def members(net):
            return {r+'.'+n for (r,n),v in actual.items() if v==ch+'_'+net}
        require(actual[meter,'2']=='GND' and actual[amp,'11']=='GND', 'Unreferenced load')
        require(actual[amp,'14']==actual[f'RV{i}','2']==actual[f'RV{i}','3']==ch+'_DRV','Driver or trim')
        prev = f'RV{i}.1'
        for j,num in enumerate([11,14,15,16,17,18]):
            ref=f'R{i}{num}'
            require(members(f'LIM{j}') == {prev,ref+'.1'}, ref+' series path')
            require(fps[ref].GetValue()=='5.23k', ref+' limiter value')
            prev = ref+'.2'
        require(members('M')=={prev,meter+'.1'},'Unexpected connection at '+meter)
        for num,value in {1:'2.2k',2:'47k',3:'10k',4:'10k',5:'20k',6:'10k',
                          7:'20k',8:'100k',9:'10k',10:'63.4k',13:'634k',19:'10k',20:'10k'}.items():
            ref=f'R{i}{num:02}'
            require(fps[ref].GetValue()==value, ref+' signal path')
        require(actual[amp,'4']=='VCC' and actual[amp,'5']==actual[amp,'10']==ch+'_REF', 'Input reference')
        require(actual[amp,'12']==ch+'_SNS', 'Sense input')
    note('J4/J5 returns ground. Both drivers go through wiper-strapped 5 k trim and six unbranched 5.23 k sections.')
    for ch in 'LR':
        nets = [ch+'_'+s for s in ('SNS','INV','FB','SUM')]
        tracks = [t for t in board.GetTracks() if t.GetNetname().removeprefix('/') in nets]
        detail=[]
        for net in nets:
            traces = [t for t in tracks if t.GetNetname()=='/'+net]
            require(traces and all(t.GetLayer()==pcbnew.F_Cu and not isinstance(t,pcbnew.PCB_VIA)
                                   for t in traces),'Check feedback route '+net)
            mm = sum(pcbnew.ToMM(t.GetLength()) for t in traces)
            detail.append(f'{net} {mm:.2f}')
        note('Front only, no vias, total segment lengths mm including branches. '+', '.join(detail))

def evaluate():
    # EOL guard, not a manufacturer drift guarantee. Eleven resistor variables,
    # C101, load, source and the settling MID reference have independent endpoints.
    def ends(v,d=.002):
        return v*(1-d), v*(1+d)
    variables=[ends(v) for v in [2200,47000,10000,10000,10000,20000,
                                   100000,634000,10000,63400,6*5230]]
    variables += [ends(470e-9,.05),(585,715),(0,200),(5.0,6.5)]
    trims=[]
    levels=[]
    offsets=[]
    for rin,rb,ri,rf,rh,rs,ravg,rsh,rg,rt,rchain,c,coil,z,mid in product(*variables):
        # R105's AC term has zero mean over full periods of a symmetric sine.
        hp=rb/math.hypot(rb+rin+z,1/(2*math.pi*1e3*c))
        mean=1.228*hp*math.sqrt(8)/math.pi*rs*rf/(2*ri*rh)
        gain=(1+rt/rg)*rsh/(rsh+ravg)
        offset=(gain-rt/rg)*mid
        trims.append((gain*mean+offset)/200e-6-rchain-coil)
        levels.append(gain*mean*10**(3/20)+offset)
        offsets.append(abs(offset))
    note(f'Analysis only. {len(trims)} ideal 1 kHz sine corners, 1.228 Vrms before 0 to 200 ohms.')
    note('Resistance +/-0.2% guard, input film +/-5%, 585 to 715 ohms, MID 5.0 to 6.5 V.')
    note(f'200 uA trim {min(trims):.1f} to {max(trims):.1f} ohms. Required +3 dB output {max(levels):.4f} V max.')
    note(f'Worst absolute DC from difference ratio error alone {max(offsets)*1e3:.2f} mV before output clipping.')
    require(min(trims)>55 and max(trims)<4445,'Out of 5 k trim adjustment range')
    require(max(levels)<11-.60-.50, 'Low-line design allowance exceeded')
    note(f'Low-line budget 11.0 minus 0.60 diode and 0.50 amplifier allowance leaves {9.9-max(levels):.4f} V.')
    require(12.6/(5*5230*.998)<500e-6,'One short + zero trim exceeds limit')
    note(f'Upper bound at 12.6 V and one section shorted, zero trim and zero load resistance {12.6e6/(5*5230*.998):.3f} uA.')
    for hz in [20,1000,20000]:
        db=20*math.log10(49200/math.hypot(49200,1/(2*math.pi*hz*470e-9)))
        note(f'Input high-pass at {hz} Hz, {db:.4f} dB relative to passband. No detector dynamics.')

def simulate():
    results=[]
    def run(label,deck):
        # Native circuit elements. Do not load a user's startup file.
        p=subprocess.run(['ngspice','-n','-b'], input=deck, capture_output=True, text=True,
                         env=dict(os.environ,SPICE_SCRIPTS=str(Path('source').resolve())))
        data=p.stdout+p.stderr
        require(p.returncode==0 and not re.search(r'(?i)error:|failed|aborted|timestep too small',data),
                label+' ngspice failure '+data[-1500:])
        values={k:float(v) for k,v in re.findall(r'^([a-z][a-z0-9_]+)\s+=\s+([-+.e\d]+)',data,re.M)}
        planned=re.findall(r'^\.meas \w+ (\w+)',deck,re.M)
        require(set(planned)==values.keys(),label+' incomplete measurements')
        for key in planned:
            results.append((label,key,values[key]))
        return values
    version=subprocess.check_output(['ngspice','--version'],text=True).splitlines()[1].strip()
    note('Simulations only. '+version.split()[1])
    def read(stem):
        return (checks/(stem+'.cir')).read_text()
    stereo=run('stereo',read('stereo'))
    for var,lo,hi in [('left_ua',197,203), ('right_ua',19,21), ('left_99ms_ua',120,133),
                     ('left_300ms_ua',186,194), ('rail_v',11.4,12), ('midpoint_v',5.7,6.0),
                     ('rectifier_v',1.04,1.07),('driver_v',6.5,6.9)]:
        require(lo<stereo[var]<hi,var)
        note(f'{var} {stereo[var]:.6g} inside [{lo}, {hi}]')
    faults=run('faults',read('faults'))
    require(390<faults['intact_ua']<400 and faults['wiper_ua']<350,'Stuck rail')
    require(faults['ground_ua']<.01 and faults['open_ua']<.01, 'Ground or open')
    require(all(465<faults[f'short{i}_ua']<480 for i in range(1,7)), 'Resistor short')
    require(faults['miswire_ua']>19000,'Forced external voltage must be identified')
    note(f"649 ohm DC fixture. Intact {faults['intact_ua']:.3f} uA, one resistor short {faults['short1_ua']:.3f} uA.")
    note(f"HOLD. Imposed 12.6 V downstream of protection gives {faults['miswire_ua']/1e3:.2f} mA. Require isolated wiring.")
    envelope=read('shutdown')
    ramp=read('ramp')
    # Match both charging paths and their actual AC nodes to the board model.
    for deck in [envelope,ramp]:
        for i,ch in enumerate('LR',1):
            for suffix in ('R#01','C#01','R#02'):
                ref=suffix.replace('#',str(i))
                part=parts[ref]
                terminals=' '.join(p['net'] for p in part['pads'])
                require(f"{ref} {terminals} {part['val']}" in deck.splitlines(),'Coupling path '+ref)
            require(f'Vquiet{ch} {ch}_IN 0 0' in deck.splitlines(),'Grounded input '+ch)
            require(f'Babs{i} {ch}_ABS 0 v={{min(v(VCC),v(MID)+abs(v({ch}_AC)-v(MID))+v(TONE))}}'
                    in deck.splitlines(),'Rectified MID tracking error '+ch)
    all_cases=[run('envelope',envelope)]
    for c2,c7 in product(['950n','1050n'],['142.5n','157.5n']):
        variant=envelope
        for i,ch in enumerate('LR',1):
            variant=variant.replace(f'C{i}02 MID {ch}_AVG 1u', f'C{i}02 MID {ch}_AVG {c2}')
            variant=variant.replace(f'C{i}07 0 {ch}_AVG 150n',f'C{i}07 0 {ch}_AVG {c7}')
        require(variant.count(c2)==variant.count(c7)==2,'Corner not applied')
        all_cases.append(run('envelope_'+c2+'_'+c7,variant))
    for key,lo,hi in [('peak_mid_excess_v',0,.35), ('filter_residual_v',-.001,.15),
                      ('start_ua',40,80),('stop_ua',0,30),('low_line_ua',197,203),
                      ('plus_three_ua',279,286),('envelope_max_ua',300,320),
                      ('rail_end_v',-.001,.01),('mid_end_v',-.001,.01)]:
        vals=[case[key]for case in all_cases]
        require(lo<min(vals) and max(vals)<hi,key)
        note(f'Envelope {key} {min(vals):.6g} to {max(vals):.6g} inside [{lo}, {hi}]')
    note('FAIL for direct application of power. The fast start exceeds the unchanged 20 uA quiet stop.')
    def variant(deck,updates):
        for ref,value in updates.items():
            deck,n=re.subn('^'+ref+r' (.+) \S+$',
                           lambda m:ref+' '+m[1]+' '+value,deck,flags=re.M)
            require(n==1,'Missing or ambiguous component '+ref)
        return deck
    def command(rise,volts):
        source=f'Vsrc SRC 0 pwl(0 0 {rise} {volts} 6 {volts} {6+rise:g} 0)'
        deck,n=re.subn(r'^Vsrc .+$',source,ramp,flags=re.M)
        require(n==1,'Missing source command')
        return deck
    keys=['l_start_ua','r_start_ua','l_stop_ua','r_stop_ua']
    def transition(label,deck,fast=False):
        case=run(label,deck)
        peak=max(case[k] for k in keys)
        require(max(abs(case[k]) for k in ['rail_end_v','mid_end_v'])<.01,label+' discharge')
        if fast:
            require(min(case[k] for k in keys[:2])>20,label+' missing adverse start')
        else:
            require(0<min(case[k] for k in keys) and peak<20,label+' quiet transition')
        return case
    for rise,trim in [(.01,'5k'),(.01,'1451'),(1,'1451'),(3,'1451'),(3,'5k')]:
        case=transition(f'quiet_{rise}s_{trim}',variant(command(rise,12),{'RV1':trim,'RV2':trim}),rise<3)
        note(f"Quiet 12 V, {rise} s both directions, trim {trim}. "
             f"Start {case['l_start_ua']:.3f} uA, stop {case['l_stop_ua']:.3f} uA. "
             f"L/R simulated. {'FAIL' if rise<3 else 'Below 20 uA in model only.'}")
    # 12.6 V in 3.15 s at zero trim. Pair opposite input film corners in
    # L and R, then vary bulk and averaging caps over all endpoint pairs.
    cases=[]
    for bulk,mid,avg,split in product(['80u','120u'],['376u','564u'],['950n','1050n'],['142.5n','157.5n']):
        changes={'C1':bulk,'C2':mid,'C101':'446.5n','C201':'493.5n','C102':avg,'C202':avg,
                 'C107':split,'C207':split,'RV1':'1m','RV2':'1m'}
        cases.append(transition(f'guard_{bulk}_{mid}_{avg}_{split}',variant(command(3.15,12.6),changes)))
    for direction in ['start','stop']:
        vals=[case[ch+'_'+direction+'_ua'] for case in cases for ch in 'lr']
        note(f'4 V/s 12.6 V, near-zero trim, {len(vals)} capacitor cases. {direction} {min(vals):.3f} to {max(vals):.3f} uA.')
    note('HOLD. Need physical 4 V/s ramp and abrupt supply loss evidence. 20 uA stop unchanged.')
    with (checks/'measurements.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['simulation','quantity','value'])
        out.writerows(results)
    note('The average-envelope model assumes ideal stages outside their valid voltage range. Actual startup, movement and EMC are unverified.')

if __name__=='__main__':
    check_board()
    evaluate()
    simulate()
    (checks/'verification.txt').write_text('\n'.join(report)+'\n')
