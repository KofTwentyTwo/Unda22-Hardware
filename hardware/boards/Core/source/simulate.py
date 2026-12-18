"""Model only. Rebuild decks and CSV from the production values and both signal paths."""
import subprocess, csv, math, re, os
from design import *
dst=root/'simulation'
def deck(load=32,slow=False,tran=False):
    kind='settling' if tran else 'response'
    name=f'{kind}-{load}'+('-slow' if slow else '')
    dc='PWL(0 0 .20 11.7 6 11.7)' if tran else 'DC 11.7'
    timing='PWL(0 0 5.20 0 5.2001 1)' if tran else 'DC 1'
    lines=[f'Core A1 | {kind} | ideal closed-loop buffer, maximum volume, {load} ohm loads',
           '* 11.7 V assumed after D1. Relay switch timing is imposed externally.',
           '* Input sources and buffers ideal. No IC leakage, output limiting, noise or parasitics.',
           f'VREG VCC 0 {dc}',f'VCTL CTL 0 {timing}',
           'VLEFT LINE_L 0 DC 0 AC 2','VRIGHT LINE_R 0 DC 0 AC 0',
           '.model SWNO SW(Ron=0.100 Roff=1e12 Vt=0.55 Vh=0)',
           '.model SWNC SW(Ron=0.100 Roff=1e12 Vt=-0.45 Vh=0)']
    if tran:
        lines[3:4]=[
            '* 100 mA cap after idealized D1. 0.1 ohm source. Positive buffer currents reflected to VCC.',
            '* Linear idle-current approximation and imposed coil load, no IC or relay startup model.',
            f'VREG CMD 0 {dc}',
            'BFEED 0 SENSE I=max(0,min(0.1,(v(cmd)-v(vcc))/0.1))',
            'VSENSE SENSE VCC 0',
            'BDEMAND VCC 0 I=0.0032*v(vcc)/11.7+max(0,-i(EBUFL))+max(0,-i(EBUFR))+0.0089*v(ctl)']
    values={'2u2':'2.2u','4R7':'4.7','680R':'680','220R':'220','100R':'100','470R':'470'}
    for r,p in parts.items():
        if (r[0] in "RC" and r not in ('R11','R12')):
            val=values.get(p.value,p.value)
            if slow:
                if r in ('R1','R2'):val='686.8'
                if r=='C1':val='264u'
                if r in ('R9','R10'):val='222.2'
                if r in ('C3','C6','C7'):val='1200u'
                if r in ('C4','C5'):val='2.31u'
            nodes=' '.join('0' if node=='GND' else node for node in p.nets)
            lines.append(f'{r} {nodes} {val}')
    for side in 'LR':
        lines.extend([f'RPOT{side} LINE_{side} 0 10k',f'RWIP{side} LINE_{side} WIP_{side} .001',
                      f'RMTR{side} FIX_{side} 0 47k',f'EBUF{side} DRV_{side} 0 IN_{side} 0 1',
                      f'SDIS{side} AC_{side} NC_{side} 0 CTL SWNC ON' if tran else f'RDIS{side} AC_{side} NC_{side} 1e12',f'SOUT{side} AC_{side} PH_{side} CTL 0 SWNO OFF' if tran else f'ROUT{side} AC_{side} PH_{side} 0.1',
                      f'RLOAD{side} PH_{side} 0 {load}'])
    if tran:
        lines+=['.tran 100u 5.4 0 100u','.meas tran peak_input max i(vsense) from=0 to=5.4',
                '.meas tran rail_250ms find v(vcc) at=.25',
                '.meas tran bias_at_5s find v(bias) at=5.1999',
                '.meas tran precharge_left find v(ac_l) at=5.1999',
                '.meas tran peak_out max v(ph_l) from=5.20 to=5.4',
                '.meas tran low_out min v(ph_l) from=5.20 to=5.4']
    else:
        lines+=['.control','ac dec 200 1 100k','let output=mag(v(ph_l))','let fixed=mag(v(fix_l))','let residual=mag(v(ph_r))',
                'meas ac out20 find output at=20','meas ac out1k find output at=1000','meas ac out20k find output at=20000',
                'meas ac fixed1k find fixed at=1000','meas ac mute1k find residual at=1000','quit','.endc']
    lines+=['.end']
    (dst/(name+'.cir')).write_text('\n'.join(lines)+'\n')
    log=subprocess.run(['ngspice','-n','-b',name+'.cir'],env=dict(os.environ,SPICE_SCRIPTS=str(root/'source')),cwd=dst,capture_output=True,text=True,check=True)
    s=log.stdout+log.stderr
    (dst/(name+'.log')).write_text(s.split('Total analysis time')[0])
    return {a:float(b) for a,b in re.findall(r'(?m)^([a-z0-9_]+)\s+=\s+([0-9e+.-]+)',s)}
with (dst/'response.csv').open("w",newline="") as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(["Load_ohms","Vrms_20Hz","Vrms_1kHz","Vrms_20kHz","mW_1kHz","Peak_load_mA_1kHz","dB_20Hz_relative_to_1kHz","Vrms_fixed_47k"])
    for load in [32,80,300,600]:
        m=deck(load)
        u=m['out1k']
        assert 1.1<u<1.4 and .95<m['out20']/u<=1.001
        w.writerow([load,m['out20'],u,m['out20k'],round(u**2/load*1e3,4),round(u*math.sqrt(2)/load*1e3,4),round(20*math.log10(m['out20']/u),4),m['fixed1k']])
with (dst/'settling.csv').open("w",newline="") as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(["Case","BIAS_V_5s","AC_L_V_before_switch","PH_L_max_V","PH_L_min_V","Peak_input_mA","VCC_250ms_V"])
    for slow in [False,True]:
        m=deck(32,slow,True)
        assert abs(m['bias_at_5s']-5.85)<.01
        assert m['peak_input'] < .100 and m['rail_250ms'] > 11.6
        w.writerow(['slow' if slow else 'nominal',m['bias_at_5s'],m['precharge_left'],m['peak_out'],m['low_out'],round(m['peak_input']*1000,3),m['rail_250ms']])
