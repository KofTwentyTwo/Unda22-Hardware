"""Unda22 Rev A. The pad order in this file is the source of truth for every export."""
import csv, math, uuid, os
from collections import defaultdict
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
name="Unda22-VU"
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'unda22-vu-rev-a/'+s))
def n(x):
    return f"{x:.5f}".rstrip("0").rstrip(".") or "0"
def xy(x,y):
    return n(x)+" "+n(y)
parts={}
nets=['']
pins=defaultdict(list)
specs={
 # name              w      d    ht    pad pitch    hole    pad dia
 'R_Axial_10':       (6.4,  2.5, 3.2,  10.16,       .85,    1.85),
 'D_DO35':           (4.2,  2.0, 2.6,  7.62,        .85,    1.8),
 'D_DO41':           (5.2,  2.8, 3.5,  10.16,       1.15,   2.3),
 'C_Radial_8':       (8,    8,   13,   3.5,         .9,     1.9),
 'C_Radial_10':      (10,   10,  17,   5,           .9,     2.0),
 'C_Film_5':         (7.5,  5,   10,   5,           .85,    1.8),
 'C_Ceramic_2.5':    (4.6,  3.2, 6,    2.5,         .8,     1.6),
 'SOIC14':           (3.9,  8.65,1.75, 1.27,        0,      0),
 '3296W':            (9.53, 4.83,11.5, 2.54,        .9,     1.85),
 'Wire_5.08':        (8.7,  4,   4,    5.08,        1.35,   2.9),
 'XH2':              (7.5,  5.85, 8,  2.5,          1,      1.8),
 'Probe':            (2.4,  2.4, 0,    0,           1,      2.2),
 'M3':               (7.6,  7.6, 0,    0,           3.2,    3.2)
}
def part(ref,val,kind,x,y,connections,tag='',tx=0,ty=None):
    w,d,h,pitch,hole,dia=specs[kind]
    nets_here=connections.split() if kind!='M3' else ['']
    if kind=='SOIC14':
        coords=[(-2.7,1.27*(i-3)) for i in range(7)]+[(2.7,1.27*(3-i)) for i in range(7)]
    elif kind=='XH2':
        coords=[(-1.25,-.525),(1.25,-.525)]
    elif kind=='3296W':
        coords=[(2.54,0),(0,0),(-2.54,0)]
    else:
        coords=[(-pitch/2,0),(pitch/2,0)] if pitch else [(0,0)]
    assert len(coords)==len(nets_here),ref
    pads=[]
    for i,((dx,dy),net) in enumerate(zip(coords,nets_here),1):
        if net not in nets:
            nets.append(net)
        num='' if kind=='M3' else str(i)
        pw,pd=(1.55,.6) if kind=='SOIC14' else (dia,dia)
        shape='roundrect' if kind=='SOIC14' else 'rect' if i==1 and kind.startswith(('C_Radial','Wire','3296','D_','XH2')) else 'circle'
        pad=dict(ref=ref,num=num,x=x+dx,y=y+dy,dx=dx,dy=dy,hole=hole,shape=shape,w=pw,d=pd,net=net)
        pads.append(pad)
        pins[net].append(pad)
    if ty is None:
        ty=-d/2-1.05
    parts[ref]=dict(ref=ref,val=val,kind=kind,x=x,y=y,w=w,d=d,h=h,pads=pads,tag=tag,tx=tx,ty=ty)
for i,(x,y) in enumerate([(5,5),(87,5),(5,94),(87,94)],1):
    part(f'H{i}','M3','M3',x,y,'')
part('J1','12V DC','XH2',46,5.5,'VIN GND','JST B2B-XH-A. 1 = +12 V / 2 = GND',-6.5,0)
part('D1','1N5819','D_DO41',46,13,'VCC VIN','Cathode pad 1')
part('D2','1N5819','D_DO41',21,29.3,'VCC MID','Cathode pad 1')
part('R1','1k','R_Axial_10',46,19,'VCC MID','1% 0.25 W')
part('R2','1k','R_Axial_10',46,25,'GND MID','1% 0.25 W')
part('C1','100u','C_Radial_8',46,33,'VCC GND','25 V aluminium')
part('C2','470u','C_Radial_10',46,46,'MID GND','16 V aluminium')
part('TP1','VCC','Probe',46,55,'VCC')
part('TP2','GND','Probe',46,61,'GND')
part('TP3','MID','Probe',46,67,'MID')
for i,(ch,x) in enumerate([('L',23),('R',69)],1):
    def chan(ref,val,kind,dx,y,net,tag='',tx=0,ty=None):
        part(ref.replace('#',str(i)),val,kind,x+dx,y,net.replace('@',ch+'_'),tag,tx,ty)
    def res(num,val,dx,y,net):
        precision='0.1%' if num in [3,4,5,6,7] else '1%'
        chan('R#%02d'%num,val,'R_Axial_10',dx,y,net,precision+' 0.25 W')
    def cap(num,val,dx,y,net,kind='C_Ceramic_2.5',tag='50 V C0G'):
        chan('C#%02d'%num,val,kind,dx,y,net,tag)
    chan('J'+str(1+i),'LINE '+ch,'Wire_5.08',0,5.5,'@IN GND','1 = signal / 2 = GND')
    chan('J'+str(3+i),'METER '+ch,'Wire_5.08',0,91,'@M MID','1 = meter + / 2 = meter -')
    chan('U#','OPA4197ID','SOIC14',0,44,'@BUF @BUF @AC VCC MID @INV @SW @ABS @SUM MID GND @AVG @FB @DRV','Texas Instruments D package')
    res(1,'1k',-8,16,'@IN @RC')
    cap(1,'470n',6,16,'@RC @AC','C_Film_5','50 V polyester')
    res(2,'47k',-6,24,'MID @AC')
    res(3,'10k',-12,33,'@INV @BUF')
    res(4,'10k',-13,54,'@HALF @INV')
    res(5,'20k',0,61,'@BUF @SUM')
    res(6,'10k',0,55,'@HALF @SUM')
    res(7,'20k',11,49,'@ABS @SUM')
    res(8,'82k',13,55,'@ABS @AVG')
    cap(2,'1u',13,63,'MID @AVG','C_Film_5','50 V polyester')
    cap(3,'100n',-6.5,44,'GND VCC','C_Ceramic_2.5','50 V X7R')
    cap(4,'47p',6,35,'@DRV @FB')
    cap(5,'10p',13,43,'@ABS @SUM')
    cap(6,'10p',-13,48,'@INV @SW')
    chan('D#01','1N4148','D_DO35',-13,39,'@INV @SW','Cathode pad 1')
    chan('D#02','1N4148','D_DO35',-13,60,'@SW @HALF','Cathode pad 1')
    res(9,'10k',11,29,'MID @FB')
    res(10,'12k',7,23,'@ADJ @FB')
    chan('RV#','25k','3296W',12,73,'@DRV @ADJ @ADJ','Bourns 3296W-1-253LF')
    res(11,'56.2k',0,80,'@M @DRV')
    lamp_x=12 if ch=='L' else -12
    chan('J'+str(5+i),'LED '+ch,'Wire_5.08',lamp_x,91,'@LED GND','1 = anode / 2 = cathode')
    res(12,'2.2k',lamp_x,84,'VCC @LED')
    chan('TP'+str(3+i),'ABS '+ch,'Probe',0,68,'@ABS')
    chan('TP'+str(5+i),'DRV '+ch,'Probe',-12,79,'@DRV')
def save_tables():
    with open('placement.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['reference','value','package','center_x_mm','center_y_mm','body_width_mm','body_depth_mm','body_height_mm','pads_xy_mm'])
        for p in parts.values():
            out.writerow([p[k] for k in ('ref','val','kind','x','y','w','d','h')]+[' | '.join(xy(a['x'],a['y']) for a in p['pads'])])
    with open('BOM.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['quantity','references','value','specification','package','lead_pitch_mm','max_body_mm'])
        groups=defaultdict(list)
        for p in parts.values():
            groups[p['val'],p['tag'],p['kind']].append(p['ref'])
        for (val,tag,kind),refs in groups.items():
            w,d,h,pitch,*_=specs[kind]
            if kind in ('Probe','M3'): continue
            out.writerow([len(refs),' '.join(refs),val,tag,kind,pitch,f'{w} x {d} x {h}'])
        out.writerow([2,'LED1 LED2','Warm white','External 3 mm diffuse LED rated at least 10 mA','panel','','confirm fit'])
        out.writerow([1,'Harness','XHP-2','Two SXH-001T-P0.6 contacts per end. Verify against wire gauge','2-pin','2.5',''])
        out.writerow([2,'M1 M2','100 uA DC','External moving coil 1 kohm nominal. See README','panel','','confirm fit'])
if __name__=='__main__':
    save_tables()
    print(len(parts),'footprints',len(nets)-1,'nets')
