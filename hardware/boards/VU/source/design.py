"""Unda22 VU Rev B. One pin table for CAD, assembly data and simulation."""
import csv
import os
import uuid
from collections import defaultdict
from pathlib import Path

os.chdir(Path(__file__).resolve().parent.parent)
name = 'Unda22-VU'
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'unda22-vu-rev-b/' + s))

def n(x):
    return f"{x:.5f}".rstrip("0").rstrip(".") or "0"

def xy(x, y):
    return n(x) + " " + n(y)

parts = {}
nets = ['']
pins = defaultdict(list)
# Reserved body envelopes in mm, then THT pitch, nominal finished hole and pad.
# SMD spacings are land-centre spacings, not lead pitch.
specs = {
    'R_1206':       (3.30, 1.75, 0.65, 3.00, 0, 0),
    'C_0805':       (2.20, 1.45, 1.30, 2.00, 0, 0),
    'D_DO35':       (4.2, 2.0, 2.6, 7.62, .85, 1.8),
    'D_DO41':       (5.2, 2.8, 3.5, 10.16, 1.15, 2.3),
    'C_Radial_8':   (8.5, 8.5, 14, 3.5, .95, 1.95),
    'C_Radial_10':  (10.5, 10.5, 15, 5, .95, 2.0),
    'C_Film_5':     (7.6, 5.5, 11, 5, .90, 1.9),
    'SOIC14':       (4.0, 8.75, 1.75, 1.27, 0, 0),
    '3296W':        (10.1, 5.4, 12, 2.54, .90, 1.85),
    'Wire_5.08':    (8.7, 4, 4, 5.08, 1.35, 2.9),
    'XH2':          (8.0, 6.3, 8, 2.5, 1, 1.8),
    'Probe':        (2.4, 2.4, 0, 0, 1, 2.2),
    'M3':           (7.6, 7.6, 0, 0, 3.2, 3.2)
}
smd = {'R_1206': (1.4, 1.85), 'C_0805': (1.1, 1.45), 'SOIC14': (1.55, .60)}
tnpw = 'https://www.vishay.com/docs/28758/tnpw_e3.pdf'
jst = 'https://www.jst-mfg.com/product/pdf/eng/eXH.pdf'
wima = 'https://www.wima.de/wp-content/uploads/media/e_WIMA_MKS_2.pdf'
panasonic = 'https://industrial.panasonic.com/ww/products/pt/aluminum-cap-lead/models/'
res_codes = {'1k':'1K00','2.2k':'2K20', '10k':'10K0', '20k':'20K0', '47k':'47K0', '100k':'100K',
             '63.4k':'63K4', '634k':'634K', '5.23k':'5K23'}

def source(kind, value):
    if kind == 'R_1206':
        return 'Vishay', 'TNPW1206'+res_codes[value]+'BEEA', tnpw
    if kind == 'C_0805':
        code = {'100n':'C0805C104K5RACTU', '10p':'C0805C100J5GACTU', '47p':'C0805C470J5GACTU'}[value]
        return 'KEMET', code, 'https://search.kemet.com/component-documentation/download/specsheet/'+code
    if kind == 'C_Film_5':
        return 'WIMA', {'150n':'MKS2C031501A00JSSD', '470n':'MKS2C034701C00JSSD', '1u':'MKS2C041001F00JSSD'}[value], wima
    if kind.startswith('C_Radial'):
        code = {'100u':'EEUFR1V101', '470u':'EEUFR1E471'}[value]
        return 'Panasonic', code, panasonic+code
    return {
        'XH2': ('JST','B2B-XH-A(LF)(SN)',jst),
        'D_DO35': ('Vishay','1N4148-TAP','https://www.vishay.com/docs/81857/1n4148.pdf'),
        'D_DO41': ('Vishay','1N5819-E3/54','https://www.vishay.com/docs/88525/1n5817.pdf'),
        'SOIC14': ('Texas Instruments','OPA4197ID','https://www.ti.com/lit/ds/symlink/opa4197.pdf'),
        '3296W': ('Bourns','3296W-1-502LF','https://www.bourns.com/docs/product-datasheets/3296.pdf'),
    }.get(kind, ('','',''))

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
        pw,pd=smd.get(kind, (dia,dia))
        shape='roundrect' if kind in smd else 'rect' if i==1 and kind.startswith(('C_Radial','Wire','3296','D_','XH2')) else 'circle'
        pad=dict(ref=ref,num=num,x=x+dx,y=y+dy,dx=dx,dy=dy,hole=hole,shape=shape,w=pw,d=pd,net=net)
        pads.append(pad)
        pins[net].append(pad)
    if ty is None:
        ty=-d/2-1.20
    mfr,mpn,url=source(kind,val)
    assembly='fit' if mpn else 'bare'
    parts[ref]=dict(ref=ref,val=val,kind=kind,x=x,y=y,w=w,d=d,h=h,pads=pads,
                    tag=tag,tx=tx,ty=ty,mfr=mfr,mpn=mpn,url=url,assembly=assembly)

precision='0.1% 25 ppm/K thin film 0.27 W at 70 C'
for i,(x,y) in enumerate([(5,5),(87,5),(5,94),(87,94)],1):
    part(f'H{i}','M3','M3',x,y,'','Unplated mounting hole')
part('J1','12V DC','XH2',46,5.5,'VIN GND','1 = +12 V / 2 = GND',-6.5,0)
part('D1','1N5819','D_DO41',46,13,'VCC VIN','Cathode pad 1')
part('D2','1N5819','D_DO41',46,24,'VCC MID','Cathode pad 1')
part('R1','1k','R_1206',41,19,'VCC MID',precision)
part('R2','1k','R_1206',51,19,'GND MID',precision)
part('C1','100u','C_Radial_8',46,33,'VCC GND','35 V aluminium 20%')
part('C2','470u','C_Radial_10',46,46,'MID GND','25 V aluminium 20%')
part('TP1','VCC','Probe',46,55,'VCC')
part('TP2','GND','Probe',46,61,'GND')
part('TP3','MID','Probe',46,67,'MID')
for i,(ch,x) in enumerate([('L',23),('R',69)],1):
    def chan(ref,val,kind,dx,y,net,tag='',tx=0,ty=None):
        part(ref.replace('#',str(i)),val,kind,x+dx,y,net.replace('@',ch+'_'),tag,tx,ty)
    def res(num,val,dx,y,net,tx=0,ty=None):
        chan('R#%02d'%num,val,'R_1206',dx,y,net,precision,tx,ty)
    def cap(num,val,dx,y,net,kind='C_0805',tag='50 V C0G 5%',tx=0,ty=None):
        chan('C#%02d'%num,val,kind,dx,y,net,tag,tx,ty)
    chan('J'+str(1+i),'LINE '+ch,'Wire_5.08',0,5.5,'@IN GND','1 = signal / 2 = GND')
    chan('J'+str(3+i),'METER '+ch,'Wire_5.08',0,91,'@M GND','1 = limited output / 2 = GND')
    chan('U#','OPA4197ID','SOIC14',0,44,'@BUF @BUF @AC VCC @REF @INV @SW @ABS @SUM @REF GND @SNS @FB @DRV','D package')
    res(1,'2.2k',-8,16,'@IN @RC')
    cap(1,'470n',6,16,'@RC @AC','C_Film_5','63 V PET 5%')
    res(2,'47k',-5,30,'MID @AC')
    res(3,'10k',-10,35,'@INV @BUF')
    res(4,'10k',-10,54,'@HALF @INV')
    res(5,'20k',0,60,'@BUF @SUM')
    res(6,'10k',0,54,'@HALF @SUM')
    res(7,'20k',10,52,'@ABS @SUM')
    # The filter and feedback ratios are equal. Only the difference from MID is amplified.
    res(8,'100k',6,30.25,'@ABS @AVG')
    cap(2,'1u',12,24,'MID @AVG','C_Film_5','63 V PET 5%')
    cap(7,'150n',3,24,'GND @AVG','C_Film_5','63 V PET 5%')
    cap(3,'100n',-6.3,44,'GND VCC',tag='50 V X7R 10%',tx=-5,ty=0)
    cap(4,'47p',7,40,'@DRV @FB',tx=5,ty=0)
    cap(5,'10p',7,47,'@ABS @SUM',tx=5,ty=0)
    cap(6,'10p',-7,48,'@INV @SW',tx=-5,ty=0)
    chan('D#01','1N4148','D_DO35',-12,40,'@INV @SW','Cathode pad 1')
    chan('D#02','1N4148','D_DO35',-13,60,'@SW @HALF','Cathode pad 1')
    res(9,'10k',14,35,'@FB MID')
    res(10,'63.4k',6,35,'@DRV @FB')
    res(13,'634k',14,30.25,'GND @AVG')
    res(19,'10k',8,43,'@SNS @AVG',5.3,0)
    res(20,'10k',-5,54,'MID @REF')
    chan('RV#','5k','3296W',-10,70,'@LIM0 @DRV @DRV','Wiper bonded to pad 3')
    # Six individual top-layer resistors, with no shared bypass around the chain.
    for j,ref in enumerate([11,14,15,16,17,18]):
        terminal='@M' if j==5 else '@LIM'+str(j+1)
        res(ref,'5.23k',-15+6*j,81,'@LIM'+str(j)+' '+terminal)
    chan('TP'+str(3+i),'ABS '+ch,'Probe',0,68,'@ABS')
    chan('TP'+str(5+i),'DRV '+ch,'Probe',0,75,'@DRV')
def save_tables():
    with open('placement.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['reference','value','package','center_x_mm','center_y_mm','body_width_mm',
                      'body_depth_mm','body_height_mm','pads_xy_mm','side','rotation_deg','assembly'])
        for p in parts.values():
            out.writerow([p[k] for k in ('ref','val','kind','x','y','w','d','h')]
                         + [' | '.join(xy(a['x'],a['y']) for a in p['pads']), 'top', 0, p['assembly']])
    with open('BOM.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['quantity','references','value','specification','package','lead_pitch_mm',
                      'max_body_mm','manufacturer','mpn','assembly','datasheet'])
        groups=defaultdict(list)
        for p in parts.values():
            key=tuple(p[k]for k in ('val','tag','kind','mfr','mpn','assembly','url'))
            groups[key].append(p['ref'])
        for (val,tag,kind,mfr,mpn,assembly,url),refs in groups.items():
            w,d,h,pitch,*_=specs[kind]
            if kind in ('R_1206','C_0805'):
                pitch=''
            out.writerow([len(refs),' '.join(refs),val,tag,kind,pitch,f'{w} x {d} x {h}',mfr,mpn,assembly,url])
        out.writerow([2,'RL RR','649R','0.1% dummy load on external fixture','1206','','',
                      'Vishay','TNPW1206649RBEEA','fixture',tnpw])
        out.writerow([1,'W1','Housing','J1 board end','2-pin',2.5,'','JST','XHP-2','fixture',jst])
        out.writerow([2,'W1A W1B','Contacts','22 AWG for W1','crimp','','','JST','SXH-001T-P0.6','fixture',jst])
        out.writerow([2,'M1 M2','500 uA','650 ohm DC, vertical, no lamp, custom scale, supplier confirmation pending',
                      'panel','','39 x 18 x 33','DER EE','DE-1435','exclude','https://www.deree.com.tw/de-1435.html'])

if __name__=='__main__':
    save_tables()
    print(len(parts),'footprints',len(nets)-1,'nets')
