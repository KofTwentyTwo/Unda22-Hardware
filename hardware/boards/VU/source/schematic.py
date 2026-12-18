"""Create the single-sheet A3 schematic and the local symbol library."""
from design import *
def g(x,y):
    return xy(x*1.27,y*1.27)
def effect(size=1.18,align='',hide=False):
    loc=f'(justify {align})' if align else ''
    hidden='(hide yes)' if hide else ''
    return f'(effects(font(size {size} {size})){loc}{hidden})'
def line(*coords):
    pts=''.join(f'(xy {g(x,-y)})' for x,y in coords)
    return f'(polyline(pts {pts})(stroke(width .22)(type default))(fill(type none)))'
def box(x1,y1,x2,y2):
    return f'(rectangle(start {g(x1,-y1)})(end {g(x2,-y2)})(stroke(width .22)(type default))(fill(type background)))'
def ring(x,y,r):
    return f'(circle(center {g(x,-y)})(radius {n(r*1.27)})(stroke(width .22)(type default))(fill(type none)))'
def pin(num,x,y,d,l,lab='~',mode='passive'):
    return f'(pin {mode} line (at {g(x,-y)} {d})(length {n(l*1.27)})(name "{lab}" {effect()})(number "{num}" {effect(.97)}))'
lib={}
def define(key,ref,units,hide=False,names=False):
    sym=f'(symbol "Unda22:{key}" '
    if hide:
        sym+='(pin_numbers hide)'
    sym+='(pin_names(offset 0.55)'+('' if names else ' hide')+')'
    ex=key=='Flag'
    sym+=f'(exclude_from_sim no)(in_bom {"no" if ex else "yes"})(on_board {"no" if ex else "yes"})'
    sym+=f'(property "Reference" "{ref}"(at 0 5.08 0){effect()})(property "Value" "{key}"(at 0 2.54 0){effect()})'
    for i,unit in enumerate(units,1):
        sym+=f'(symbol "{key}_{i}_1" '+''.join(unit)+')'
    lib[key]=sym+')'
def horiz(key,ref,*graphics,invert=False,hide=True):
    define(key,ref,[[*graphics,pin(2 if invert else 1,-5,0,0,2),pin(1 if invert else 2,5,0,180,2)]],hide)
for rev in (False,True):
    horiz('ResR' if rev else 'Res','R',box(-3,-1,3,1),invert=rev)
    horiz('DiodeR' if rev else 'Diode','D',line((-3,0),(3,0)),line((-1.4,-1.5),(-1.4,1.5)),line((-1.4,0),(1.4,-1.5),(1.4,1.5),(-1.4,0)),hide=False)
for key in ('Cap','CapR'):
    horiz(key,'C',line((-3,0),(-.5,0)),line((.5,0),(3,0)),line((-.5,-1.7),(-.5,1.7)),line((.5,-1.7),(.5,1.7)),invert=key=='CapR')
for rev in (False,True):
    define('ResVRev' if rev else 'ResV','R',[[box(-1,-3,1,3),pin(2 if rev else 1,0,-5,270,2),pin(1 if rev else 2,0,5,90,2)]],True)
for key in ('CapV','CapVRev','Polar'):
    rev=key=='CapVRev'
    extra=[line((-2,-2),(-1,-2)),line((-1.5,-2.5),(-1.5,-1.5))] if key=='Polar' else []
    define(key,'C',[[pin(2 if rev else 1,0,-5,270,4.5),pin(1 if rev else 2,0,5,90,4.5),line((-1.7,-.5),(1.7,-.5)),line((-1.7,.5),(1.7,.5)),*extra]],True)
define('Trim','RV',[[box(-3,-1,3,1),line((-.6,-1.8),(0,-1),(.6,-1.8)),pin(1,5,0,180,2),pin(2,0,-5,270,4),pin(3,-5,0,0,2)]])
for rev in (False,True):
    s=-1 if rev else 1
    define('Output' if rev else 'Input','J',[[box(-2,-1.5,2,5.5),ring(0,0,.55),ring(0,4,.55),pin(1,5*s,0,0 if rev else 180,4.4),pin(2,5*s,4,0 if rev else 180,4.4)]])
define('Test','TP',[[ring(0,-2,.6),pin(1,0,0,90,1.4)]],True)
define('Hole','H',[[ring(0,0,1.4),ring(0,0,.95)]])
define('Flag','#FLG',[[pin(1,0,0,90,1,'PWR','power_out'),line((0,-1),(-1,-2),(0,-3),(1,-2),(0,-1))]],True)
units=[]
for i,(out,minus,plus) in enumerate([(1,2,3),(7,6,5),(8,9,10),(14,13,12)]):
    q=-2 if i in (0,3) else 2
    units.append([line((-5,-5),(-5,5),(5,0),(-5,-5)),pin(plus,-8,q,0,3,'+','input'),pin(minus,-8,-q,0,3,'-','input'),pin(out,8,0,180,3,'~','output')])
units.append([box(-3,-4,3,4),pin(4,0,-7,270,3,'V+','power_in'),pin(11,0,7,90,3,'V-','power_in')])
define('OPA4197','U',units,names=True)
sch=[]
def ident(kind):
    return uid(kind+str(len(sch)))
def place(ref,key,x,y,unit=1,dref=(0,-3.9),dval=(0,-2.25),al='',hideval=False):
    flag=key=='Flag'
    val='PWR_FLAG' if flag else parts[ref]['val']
    pkg='' if flag else 'Unda22:'+parts[ref]['kind']
    objid=uid('sym/'+ref+('' if unit==1 else '/'+str(unit)))
    yn='no' if flag else 'yes'
    sch.append(f'''(symbol(lib_id "Unda22:{key}")(at {g(x,y)} 0)(unit {unit})(exclude_from_sim no)(in_bom {yn})(on_board {yn})(dnp no)(uuid "{objid}")
    (property "Reference" "{ref}"(at {g(x+dref[0],y+dref[1])} 0){effect(1.25,al,flag)})
    (property "Value" "{val}"(at {g(x+dval[0],y+dval[1])} 0){effect(1.16,al,flag or hideval)})
    (property "Footprint" "{pkg}"(at {g(x,y)} 0){effect(hide=True)})
    (property "MPN" "{"" if flag else parts[ref]["mpn"]}"(at {g(x,y)} 0){effect(hide=True)})
    (property "Datasheet" "{"" if flag else parts[ref]["url"]}"(at {g(x,y)} 0){effect(hide=True)})
    (instances(project "{name}"(path "/{uid('sheet')}"(reference "{ref}")(unit {unit})))))''')
def wire(*pts):
    for a,b in zip(pts,pts[1:]):
        if a!=b:
            sch.append(f'(wire(pts(xy {g(*a)})(xy {g(*b)}))(stroke(width .20)(type default))(uuid "{ident("wire")}"))')
def dot(x,y):
    sch.append(f'(junction(at {g(x,y)})(diameter 0)(color 0 0 0 0)(uuid "{ident("junc")}"))')
def label(net,x,y,right=False):
    sch.append(f'(label "{net}"(at {g(x,y)} {180 if right else 0}){effect(1.15,"right bottom" if right else "left bottom")}(uuid "{ident("label")}"))')
def text(txt,x,y,size=1.5):
    sch.append(f'(text "{txt}" (exclude_from_sim no)(at {g(x,y)} 0){effect(size,"left")}(uuid "{ident("text")}"))')
def title(txt,x,y,x1):
    text(txt,x,y,2.0)
    sch.append(f'(polyline(pts(xy {g(x,y+2.5)})(xy {g(x1,y+2.5)}))(stroke(width .28)(type default))(fill(type none))(uuid "{ident("line")}"))')
text('UNDA22     /     STEREO VU DRIVER      +      REV B',13,12,2.9)
text('1.228 Vrms at 1 kHz = 0 VU     /     200 uA nominal at 0 VU     /     649 ohm dummy loads to GND',157,12,1.6)
for i,(ch,Y) in enumerate([('L',49),('R',120)],1):
    for tx,lab,end in [(13,'0'+str(i)+'     '+('LEFT' if i==1 else 'RIGHT')+'     /     AC INPUT + BUFFER',80),(85,'ACTIVE HALF-WAVE',154),(159,'ABSOLUTE VALUE',213),(218,'AVERAGING + DRIVE',317)]:
        title(lab,tx,Y-31,end)
    def P(ref,key,x,y=0,*opts):
        place(ref.replace('#',str(i)),key,x,Y+y,*opts)
    def W(*pts):
        wire(*[(x,Y+y) for x,y in pts])
    def L(net,x,y=0):
        label(net.replace('@',ch+'_'),x,Y+y)
    def N(*pts):
        for x,y in pts: dot(x,Y+y)
    def V(ref,key,x,y):
        P(ref,key,x,y,1,(2,-1),(2,1),'left')
    P('J'+str(i+1),'Input',15)
    W((20,0),(25,0))
    L('@IN',20)
    W((20,4),(23,4))
    L('GND',23,4)
    P('R#01','Res',30)
    W((35,0),(39,0))
    L('@RC',35)
    P('C#01','Cap',44)
    W((49,0),(52,0),(58,0))
    L('@AC',52)
    N((52,0))
    V('R#02','ResVRev',52,10)
    W((52,0),(52,5))
    W((52,15),(52,18))
    L('MID',52,18)
    def op(u,x,y):
        P('U#','OPA4197',x,y,u,(0,-6.7),(0,-5.1),'',True)
    op(1,66,2)
    W((58,4),(57,4),(57,11),(77,11),(77,2))
    W((74,2),(77,2),(91,2))
    N((77,2))
    L('@BUF',79,2)
    P('R#03','ResR',96,2)
    W((101,2),(108,2),(114,2))
    N((108,2))
    L('@INV',102,2)
    op(2,122,4)
    W((114,6),(109,6))
    L('@REF',109,6)
    P('R#20','Res',97,14)
    W((92,14),(87,14))
    L('MID',87,14)
    W((102,14),(103,14))
    L('@REF',103,14)
    W((130,4),(136,4),(139,4))
    L('@SW',131,4)
    N((136,4))
    P('D#02','Diode',144,4)
    W((149,4),(151,4),(159,4))
    N((151,4))
    L('@HALF',152,4)
    P('D#01','Diode',122,-7)
    P('C#06','Cap',122,-15)
    P('R#04','ResR',122,-23)
    W((108,2),(108,-7),(108,-15),(108,-23),(117,-23))
    W((108,-7),(117,-7))
    W((108,-15),(117,-15))
    N((108,-7),(108,-15))
    W((127,-7),(136,-7))
    W((127,-15),(136,-15),(136,-7),(136,4))
    N((136,-7))
    W((127,-23),(151,-23),(151,4))
    P('R#06','Res',164,4)
    W((169,4),(176,4),(181,4),(188,4))
    L('@SUM',169,4)
    N((176,4),(181,4))
    P('R#05','Res',164,19)
    W((159,19),(153,19))
    L('@BUF',153,19)
    W((169,19),(176,19),(176,4))
    op(3,196,6)
    W((188,8),(182,8))
    L('@REF',182,8)
    P('R#07','ResR',196,-8)
    P('C#05','CapR',196,-18)
    W((181,4),(181,-8),(181,-18),(191,-18))
    W((181,-8),(191,-8))
    W((201,-18),(209,-18),(209,-8),(209,6))
    W((201,-8),(209,-8))
    W((204,6),(209,6),(213,6),(217,6))
    N((181,-8),(209,-8),(209,6),(213,6))
    L('@ABS',205,6)
    P('TP'+str(3+i),'Test',213,-3,1,(0,-4),(0,-6),'',True)
    W((213,-3),(213,6))
    P('R#08','Res',222,6)
    W((227,6),(228,6),(234,6),(236,6))
    N((228,6))
    P('C#07','CapV',228,-4,1,(-2.2,-1),(-2.2,1),'right')
    W((228,6),(228,1))
    W((228,-9),(228,-12))
    L('GND',228,-12)
    P('R#19','ResR',241,6)
    W((246,6),(247,6),(248,6))
    W((247,6),(247,0))
    N((247,6))
    L('@SNS',247,0)
    V('R#13','ResV',234,-4)
    W((234,6),(234,1))
    W((234,-9),(234,-12))
    L('GND',234,-12)
    N((234,6))
    L('@AVG',228,6)
    V('C#02','CapVRev',234,15)
    W((234,6),(234,10))
    W((234,20),(234,22))
    L('MID',234,22)
    op(4,256,8)
    W((248,10),(241,10),(241,17),(241,27))
    L('@FB',241,10)
    N((241,17),(241,27))
    P('C#04','CapR',256,17)
    W((241,17),(251,17))
    W((261,17),(272,17))
    P('R#09','ResR',228,27)
    W((223,27),(219,27))
    L('MID',219,27)
    W((233,27),(241,27),(251,27))
    P('R#10','ResR',256,27)
    W((261,27),(272,27),(272,17),(272,8))
    W((264,8),(266,8),(272,8))
    N((266,8),(272,8),(272,17))
    L('@DRV',267,8)
    P('TP'+str(5+i),'Test',266,-2,1,(0,-4),(0,-6),'',True)
    W((266,-2),(266,8))
    P('RV#','Trim',280,-16,1,(0,2.7),(0,4.2))
    W((272,8),(272,-16),(274,-16),(275,-16))
    W((280,-21),(274,-21),(274,-16))
    N((274,-16))
    W((285,-16),(289,-16))
    L('@LIM0',285,-16)
    P('R#11','Res',294,-16)
    W((299,-16),(303,-16))
    L('@LIM1',299,-16)
    P('R#14','Res',308,-16)
    W((313,-16),(316,-16),(316,-11),(316,-5),(313,-5))
    L('@LIM2',311,-11)
    W((311,-11),(316,-11))
    N((316,-11))
    P('R#15','ResR',308,-5)
    W((303,-5),(299,-5))
    L('@LIM3',299,-5)
    P('R#16','ResR',294,-5)
    W((289,-5),(285,-5))
    L('@LIM4',285,-5)
    P('R#17','ResR',280,-5)
    W((275,-5),(274,-5),(274,8),(281,8))
    L('@LIM5',274,8)
    P('R#18','Res',286,8)
    W((291,8),(302,8))
    L('@M',294,8)
    P('J'+str(i+3),'Output',307,8)
    W((302,12),(296,12))
    L('GND',296,12)
    text('649 ohm dummy load only',285,Y+18)
    text('Pin 1 positive    Pin 2 GND',285,Y+22)
    text('x = BUF - MID',15,Y+24)
    text('47 k input bias   /   6.88 Hz corner',15,Y+28)
    text('HALF - MID = -max(x, 0)',86,Y+24)
    text('ABS - MID = |x|',159,Y+24)
    text('Keep ratio resistors at 0.1%',159,Y+28)
title('12 V DC     /     REVERSE PROTECTION + VIRTUAL MIDPOINT',13,157,118)
title('OPA4197ID     /     DECOUPLING',124,157,198)
title('METER OUTPUTS',204,157,264)
title('M3     /     NPTH',271,157,317)
place('J1','Input',16,174)
wire((21,174),(31,174))
label('VIN',23,174)
wire((21,178),(24,178))
label('GND',24,178)
# D1 has the same cathode-first convention as the signal diodes. Here its cathode faces right.
define('Schottky','D',[[line((-3,0),(3,0)),line((.5,-1.5),(1.4,-1.5),(1.4,1.5),(2.3,1.5)),line((1.4,0),(-1.4,-1.5),(-1.4,1.5),(1.4,0)),pin(1,5,0,180,2),pin(2,-5,0,0,2)]])
place('D1','Schottky',36,174)
place('D2','Diode',98,174)
wire((93,174),(87,174))
label('VCC',87,174)
wire((103,174),(107,174))
label('MID',107,174)
text('Shutdown clamp',90,179,1.3)
wire((41,174),(47,174),(55,174),(63,174),(69,174))
label('VCC',48,174)
place('#FLG01','Flag',47,174)
for x in (47,55,63): dot(x,174)
def pv(ref,kind,x,y):
    place(ref,kind,x,y,1,(2.5,-1),(2.5,1),'left')
pv('C1','Polar',55,188)
wire((55,174),(55,183))
wire((55,193),(55,202))
pv('R1','ResV',69,181)
pv('R2','ResVRev',69,195)
wire((69,174),(69,176))
wire((69,186),(69,188),(69,190))
wire((69,200),(69,202))
wire((69,188),(85,188),(100,188))
dot(69,188)
dot(85,188)
label('MID',74,188)
pv('C2','Polar',85,195)
wire((85,188),(85,190))
wire((85,200),(85,202))
wire((47,202),(55,202),(63,202),(69,202),(85,202))
for x in (55,63,69): dot(x,202)
label('GND',47,202)
place('#FLG02','Flag',47,202)
for ref,x,y in [('TP1',63,174),('TP2',63,202),('TP3',100,188)]:
    place(ref,'Test',x,y-3,1,(0,-4),(0,-6),'',True)
    wire((x,y-3),(x,y))
for i,x in [(1,132),(2,169)]:
    place('U'+str(i),'OPA4197',x,186,5,(-4,0),(-4,2),'right',True)
    pv('C'+str(i)+'03','CapVRev',x+12,186)
    wire((x,179),(x,173),(x+12,173),(x+12,181))
    wire((x,193),(x,199),(x+12,199),(x+12,191))
    label('VCC',x,173)
    label('GND',x,199)
text('J4 L   /   J5 R   /   grounded returns',205,173)
text('Each channel uses six 5.23 k resistors',205,179)
text('in series after the 5 k trim.',205,183)
text('Do not fit lamps or movements.',205,191)
text('No external power at either output.',205,197)
for i,x in enumerate([277,288,299,310],1):
    place('H'+str(i),'Hole',x,175,1,(0,-4),(0,3))
text('Two layers   /   92 x 99 x 1.6 mm',272,185)
text('Hole pitch 82 x 89 mm',272,189)
text('J1  /  XH 2.5 mm   +12 V on pin 1',13,211)
text('Grounded meter returns. Keep MID internal. No external supply, LEDs or lamps on J4 or J5.',13,216)
text('Full-wave average   /   99.3 ms RC   /   electrical response only',13,221)
Path('Unda22.kicad_sym').write_text('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(s.replace('symbol "Unda22:','symbol "') for s in lib.values())+')\n')
Path(name+'.kicad_sch').write_text(f'''(kicad_sch(version 20231120)(generator "eeschema")
(uuid "{uid('sheet')}")(paper "A3")
(title_block(title "Unda22   /   Stereo VU driver")(rev "B")(comment 1 "Engineering sample   /   Dummy loads only"))
(lib_symbols {' '.join(lib.values())})
'''+ '\n'.join(sch)+'\n(sheet_instances(path "/"(page "1"))))\n')
