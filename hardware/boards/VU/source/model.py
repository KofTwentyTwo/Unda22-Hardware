"""Generate a two-channel transient deck directly from the board connection table."""
from design import *
s=['''Unda22 stereo VU | Rev A | behavioral bench
* 1.228 Vrms at left, 0.1228 Vrms at right. Initialized near quiescent bias. No supply startup.
* Generic models only. 10 MHz GBW, open loop gain 1e6 and 20 V/us slew.
.model signal D(Is=2.5n Rs=0.6 N=1.75 Cjo=3p Tt=4n)
.model power D(Is=2u Rs=0.15 N=1.08 Cjo=100p)
.model white D(Is=1e-27 N=2 Rs=20)
.subckt amp p n o vp vn
Gerr 0 state value={318.31u*tanh((v(p)-v(n))/.31831)}
Cdom state 0 15.9155p
Rdom state 0 1G
Blim drive 0 v={max(v(vn)+.08,min(v(vp)-.08,v(state)))}
Rout drive o 10
Iq vp vn 1m
.ends
V1 VIN 0 DC 12
Vleft L_IN 0 sin(0 1.73665425 1k)
Vright R_IN 0 sin(0 173.665425m 1k)
Rml L_M MID 1k
Rmr R_M MID 1k
Dled1 L_LED 0 white
Dled2 R_LED 0 white''']
for ref,p in parts.items():
    nodes=['0' if a['net']=='GND' else a['net'] for a in p['pads']]
    val=p['val']
    if ref.startswith('RV'):
        assert nodes[1]==nodes[2]
        s.append(f'{ref} {nodes[0]} {nodes[1]} 15406.4')
    elif ref[0] in 'RC':
        s.append(f'{ref} {nodes[0]} {nodes[1]} {val}')
    elif ref[0]=='D':
        model='power' if ref in ('D1','D2') else 'signal'
        s.append(f'{ref} {nodes[1]} {nodes[0]} {model}')
    elif ref[0]=='U':
        for i,(a,b,c) in enumerate([(3,2,1),(5,6,7),(10,9,8),(12,13,14)]):
            s.append(f'X{ref}_{i} '+ ' '.join(nodes[k-1] for k in [a,b,c,4,11])+' amp')
s.append('''.ic v(VCC)=11.737 v(MID)=5.8685 v(L_LED)=2.959 v(R_LED)=2.959
+ v(L_AC)=5.8685 v(L_BUF)=5.8685 v(L_INV)=5.8685 v(L_SUM)=5.8685 v(L_FB)=5.8685 v(L_DRV)=5.8685
+ v(R_AC)=5.8685 v(R_BUF)=5.8685 v(R_INV)=5.8685 v(R_SUM)=5.8685 v(R_FB)=5.8685 v(R_DRV)=5.8685
+ v(L_ABS)=5.8685 v(L_SW)=5.8685 v(L_AVG)=5.8685 v(L_HALF)=5.8685 v(L_ADJ)=5.8685
+ v(R_ABS)=5.8685 v(R_SW)=5.8685 v(R_AVG)=5.8685 v(R_HALF)=5.8685 v(R_ADJ)=5.8685
+ v(L_M)=5.8685 v(R_M)=5.8685 v(vin)=12
+ v(xu1_0.state)=5.8685 v(xu1_1.state)=5.8685 v(xu1_2.state)=5.8685 v(xu1_3.state)=5.8685
+ v(xu2_0.state)=5.8685 v(xu2_1.state)=5.8685 v(xu2_2.state)=5.8685 v(xu2_3.state)=5.8685
.option method=gear reltol=0.00025
.tran 8u 0.50 0 8u uic
.meas tran rail_v AVG v(VCC) from=490m to=500m
.meas tran midpoint_v AVG v(MID) from=490m to=500m
.meas tran rectifier_v AVG par('v(L_ABS)-v(MID)') from=490m to=500m
.meas tran left_ua AVG par('1e3*(v(L_M)-v(MID))') from=490m to=500m
.meas tran right_ua AVG par('1e3*(v(R_M)-v(MID))') from=490m to=500m
.meas tran left_82ms_ua AVG par('1e3*(v(L_M)-v(MID))') from=81m to=83m
.meas tran left_300ms_ua AVG par('1e3*(v(L_M)-v(MID))') from=299m to=301m
.meas tran led_ma AVG par('1e3*(v(VCC)-v(L_LED))/2200') from=490m to=500m
.end''')
Path('checks/stereo.cir').write_text('\n'.join(s)+'\n')
