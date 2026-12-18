"""Generate ngspice decks from the same Rev B component data as the CAD.

Use the active model only at settled bias. The power envelope is a separate
slow model. The DC fault deck deliberately replaces the amplifier by a rail.
"""
from design import parts, Path

def nodes(ref):
    return ['0' if p['net']=='GND' else p['net'] for p in parts[ref]['pads']]

def component(ref):
    terminals = nodes(ref)
    if ref.startswith('RV'):
        assert terminals[1] == terminals[2]
        return f'{ref} {terminals[0]} {terminals[1]} 1451'
    if ref.startswith('D'):
        model = 'signal' if len(ref)>2 else 'power'
        return f'{ref} {terminals[1]} {terminals[0]} {model}'
    return f'{ref} {" ".join(terminals)} {parts[ref]["val"]}'

def save(name, lines):
    Path('checks',name+'.cir').write_text('\n'.join(lines)+'\n.end\n')

power_model = '.model power D(Is=2u Rs=0.15 N=1.08 Cjo=100p)'
s = ['''Unda22 VU B | stereo at bias | 1.228 V rms L and -20 dB R, 1 kHz
* Generic, not a TI macromodel. 10 MHz GBW, 20 V/us, 1e6 DC gain.
* No load-dependent rail sag or input clamps. Integrator anti-windup.
.model signal D(Is=2.5n Rs=0.6 N=1.75 Cjo=3p Tt=4n)
.subckt amp p n o vp vn
Gerr 0 state value={318.31u*tanh((v(p)-v(n))/.31831)}
Cdom state 0 15.9155p
Rdom state 0 1G
Blim drive 0 v={max(v(vn)+.025,min(v(vp)-.125,v(state)))}
Gclip state 0 value={(v(state)-v(drive))/100}
Rout drive o 10
Iq vp vn 1m
.ends
V1 VIN 0 12
Vleft L_IN 0 sin(0 1.73665425 1k)
Vright R_IN 0 sin(0 173.665425m 1k)
Rml L_M 0 649
Rmr R_M 0 649''',power_model]
for ref in parts:
    if ref[0] in 'RCD':
        s.append(component(ref))
    if ref[0] == 'U':
        for i,(a,b,c) in enumerate([(3,2,1),(5,6,7),(10,9,8),(12,13,14)]):
            s.append(f'X{ref}_{i} '+ ' '.join(nodes(ref)[k-1] for k in [a,b,c,4,11])+' amp')
s.append('''.option method=gear reltol=0.00025
.tran 8u 0.70 0 8u
.meas tran rail_v AVG v(VCC) from=690m to=700m
.meas tran midpoint_v AVG v(MID) from=690m to=700m
.meas tran rectifier_v AVG par('v(L_ABS)-v(MID)') from=690m to=700m
.meas tran driver_v AVG v(L_DRV) from=690m to=700m
.meas tran left_ua AVG par('1e6*v(L_M)/649') from=690m to=700m
.meas tran right_ua AVG par('1e6*v(R_M)/649') from=690m to=700m
.meas tran left_99ms_ua AVG par('1e6*v(L_M)/649') from=98m to=100m
.meas tran left_300ms_ua AVG par('1e6*v(L_M)/649') from=299m to=301m''')
save('stereo',s)

# Retain the real filter, divider, drivers' resistor loads and dummy networks.
# Ground each input through its actual series R, coupling C and MID bias R.
# With TONE=0, abs(AC-MID) is the ideal rectified input error. During tone
# intervals its sum with the imposed mean bounds the mean by triangle inequality.
p = ['''Unda22 VU B | uncharged start, overload, dip, restart and shutdown
* 50 mA-limited linear source. No input or supply clamp qualification.
* Fast edges are adverse tests, expected to violate the quiet-current threshold.
* Grounded inputs. Add the rectified MID tracking error to the imposed tone mean.
VquietL L_IN 0 0
VquietR R_IN 0 0
* Abs and last stage are ideal voltage sources. Load term approximates quiescent draw.
Vsrc SRC 0 pwl(0 0 10m 12.6 1.1 12.6 1.11 11 3.8 11 3.81 0 4.10 0 4.11 12.6 5.4 12.6 5.41 0)
Bsrc 0 VIN i={min(50m,max(0,(v(SRC)-v(VIN))/.5))}
Rleak VIN 0 100k
Rload VCC 0 1.5k
Vavg TONE 0 pwl(0 0 1.2 0 1.201 1.05615 2.2 1.05615 2.201 1.49187 3.2 1.49187 3.201 2.6 3.75 2.6 3.751 0)
Rml L_M 0 649
Rmr R_M 0 649''',power_model]
for ref in ['D1','D2','R1','R2','C1','C2']:
    p.append(component(ref))
for i,ch in enumerate('LR',1):
    for prefix in ['R#01','C#01','R#02','C#02','C#03','C#07','R#08','R#09','R#10','RV#','R#11','R#13',
                   'R#14','R#15','R#16','R#17','R#18','R#19']:
        p.append(component(prefix.replace('#',str(i))))
    p.extend([f'Babs{i} {ch}_ABS 0 v={{min(v(VCC),v(MID)+abs(v({ch}_AC)-v(MID))+v(TONE))}}',
              f'Bdrv{i} {ch}_DRV 0 v={{max(0,min(v(VCC)-.5,7.34*v({ch}_SNS)-6.34*v(MID)))}}'])
# Fixture candidate. Both directions at 4 V/s. Exercise settled shutdown
# separately from overload, rapid restart and low-line tests.
quiet = [line for line in p]
quiet[0] = '\n'.join(
    'Unda22 VU B | grounded L/R | proposed 4 V/s bench ramp, 12 V and 50 mA limit' if n==0 else
    '* No tone. Verify both directions and both channels.' if line.startswith('* Fast edges') else
    'Vsrc SRC 0 pwl(0 0 3 12 6 12 9 0)' if line.startswith('Vsrc ') else
    'Vavg TONE 0 0' if line.startswith('Vavg ') else line
    for n,line in enumerate(p[0].splitlines()))
quiet.append('.tran 250u 12 0 250u')
for ch in 'LR':
    for direction,lo,hi in [('start',0,6),('stop',6,12)]:
        quiet.append(f".meas tran {ch.lower()}_{direction}_ua MAX par('1e6*v({ch}_M)/649') from={lo} to={hi}")
    quiet.append(f".meas tran {ch.lower()}_lag_v MAX par('abs(v({ch}_AC)-v(MID))') from=0 to=6")
quiet.extend(['.meas tran rail_end_v FIND v(VCC) at=12','.meas tran mid_end_v FIND v(MID) at=12'])
save('ramp',quiet)

p.append('''.tran 100u 9
.meas tran peak_mid_excess_v MAX par('v(MID)-v(VCC)')
.meas tran filter_residual_v MAX par('v(L_AVG)-v(VCC)')
.meas tran start_ua MAX par('1e6*v(L_M)/649') from=0 to=1.1
.meas tran low_line_ua AVG par('1e6*v(L_M)/649') from=2.18 to=2.20
.meas tran plus_three_ua AVG par('1e6*v(L_M)/649') from=3.18 to=3.20
.meas tran envelope_max_ua MAX par('1e6*v(L_M)/649')
.meas tran stop_ua MAX par('1e6*v(L_M)/649') from=5.4 to=9
.meas tran rail_end_v FIND v(VCC) at=9
.meas tran mid_end_v FIND v(MID) at=9''')
save('shutdown',p)

limiter=['R111','R114','R115','R116','R117','R118']
f=['''Unda22 VU B | DC single failure sensitivity
* Worst positive driver stuck high, zero trim, minus 0.2% guard on each resistor.
* No reliance on output-stage current limiting. Chassis = source 0 V.
Vrail RAIL 0 0''']
measure=[]
for k,case in enumerate(['intact','short1','short2','short3','short4','short5','short6',
                         'ground','open','wiper','miswire']):
    f.append(f'* {case}')
    previous='RAIL'
    if case=='wiper':
        f.append(f'Rtrim{k} RAIL rv{k} 5k')
        previous=f'rv{k}'
    for j,ref in enumerate(limiter,1):
        value=float(parts[ref]['val'].removesuffix('k'))*1000
        if case==f'short{j}':
            value=.001
        terminal=f'q{k}_{j}'
        f.append(f'R{k}_{j} {previous} {terminal} {value*.998:g}')
        previous=terminal
    if case=='ground':
        f.append(f'Rcase {terminal} 0 .001')
    if case=='miswire':
        f.append(f'Rforce {terminal} RAIL .001')
    f.append(f'Vsense{k} {terminal} d{k} 0')
    f.append(f'Rdummy{k} d{k} 0 '+('1e12' if case=='open' else '649'))
    measure.append(f".meas dc {case}_ua MAX par('1e6*i(Vsense{k})')")
save('faults',f+['.dc Vrail 0 12.6 .1']+measure)
