"""KiCad schematic with project-local symbols and service notes. Grid = 50 mil."""
from design import *
import json
q=json.dumps
def v(n):return str(round(n*1.27,4))
def pt(x,y):return v(x)+' '+v(y)
def font(h=1.19,align='',hide=False):
    return f'(effects (font (size {h} {h})) '+(f'(justify {align})' if align else '')+(' (hide yes)' if hide else '')+')'
def prop(name,value,x,y,hide=False):
    return f'(property "{name}" {q(value)} (at {pt(x,y)} 0) {font(hide=hide)})'
lib={}
pins={}
def poly(*points,fill="none",w=.27):
    return '(polyline (pts '+' '.join('(xy '+pt(x,-y)+')' for x,y in points)+f') (stroke (width {w})(type default)) (fill (type {fill})))'
def rect(x,y,dx,dy):
    return poly((x,y),(x+dx,y),(x+dx,y+dy),(x,y+dy),(x,y),fill='background')
def string(x,y,txt,h=1.4):
    return f'(text {q(txt)} (at {pt(x,-y)} 0) {font(h)})'
def define(name,prefix,geom,pp,shown=True,numbers=True):
    pins[name]=pp
    hide=' (hide yes)' if not shown else ''
    contents=('' if numbers else '(pin_numbers (hide yes))')+'(pin_names (offset 0.72)'+hide+') (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    contents+=prop("Reference",prefix,0,6)+prop("Value",name,0,-6)+prop("Footprint","",0,0,True)+prop("Datasheet","",0,0,True)
    contents+=f'\n(symbol "{name}_0_1" {geom})\n(symbol "{name}_1_1"\n'
    for n,(nam,x,y,a,l,*kind) in enumerate(pp,1):
        typ=kind[0] if kind else "passive"
        contents+=f'(pin {typ} line (at {pt(x,-y)} {a}) (length {v(l)})(name "{nam}" {font(1.04)})(number "{n}" {font(1.04)}))\n'
    lib[name]=contents+'))'
pp=[('1',-5,0,0,3),('2',5,0,180,3)]
define('Res','R',rect(-2,-.8,4,1.6),pp,False,False)
cap=poly((-.6,-2),(-.6,2),w=.53)+poly((.6,-2),(.6,2),w=.53)
pp=[('1',-5,0,0,4.4),('2',5,0,180,4.4)]
define('Cap','C',cap,pp,False,False)
define('Polar','C',cap+string(-2.25,-1.4,'+',1.65),pp,False,False)
define('Schottky','D',poly((-1.4,0),(1.4,-1.7),(1.4,1.7),(-1.4,0),fill='outline')+poly((-2.1,-1.25),(-2.1,-1.7),(-1.4,-1.7),(-1.4,1.7),(-.7,1.7),(-.7,1.25)),[('K',-5,0,0,3.6),('A',5,0,180,3.6)],False,True)
define('Probe','TP','(circle (center 0 -1.27)(radius 1.27)(stroke(width 0.25)(type default))(fill(type none)))',[('~',0,2,90,2)],False,False)
define('Mount','H','(circle (center 0 0)(radius 1.8)(stroke(width 0.45)(type default))(fill(type none)))',[])
for sym,n in [('XH2',2),('XH3',3),('Tap3',3),('XH6',6),('Wire3',3),('Header2',2)]:
    geom=rect(-3,-2*n,6,4*n)
    direction=-1 if sym in ('Wire3','Tap3') else 1
    for i in range(n):
        geom+=poly((-direction,2-2*n+i*4),(3*direction,2-2*n+i*4))
    define(sym,'J',geom,[('~',8*direction,2-2*n+i*4,180 if direction==1 else 0,5) for i in range(n)],False)
geom=rect(-11,-22,22,46)
for ky in [-13,15]:
    geom+=poly((-7,ky-7),(-7,ky+7),(7,ky),(-7,ky-7))+string(-5,ky-4,'+')+string(-5,ky+4,'-')
    geom+=poly((7,ky),(11,ky))+poly((-11,ky-4),(-7,ky-4))+poly((-11,ky+4),(-7,ky+4))
geom+=string(0,0,"OPA1688")+string(0,-20,'V+')+string(0,22.3,'V-')

define("OPA1688","U",geom,[("OUT_R",16,15,180,5,"output"),("FB_R",-16,19,0,5,"input"),("IN_R",-16,11,0,5,"input"),("V-",0,24+5,90,5,"power_in"),("IN_L",-16,-17,0,5,"input"),("FB_L",-16,-9,0,5,"input"),("OUT_L",16,-13,180,5,"output"),("V+",0,-27,270,5,"power_in")],False)
geom=rect(-10,-23,20,58)
for y in (-14,14):
    geom+=poly((-10,y),(-6,y),(5,y-5),(10,y-5))+poly((5,y+5),(10,y+5))+string(5,y-8,'NC',1.1)+string(5,y+2,'NO',1.1)
geom+=rect(-4,28,8,5)+poly((-10,31),(-4,31))+poly((4,31),(10,31))+string(-6,29,'+')+string(0,30.5,'12 V',1.05)
define("G6K_2P","K",geom,[("COIL+",-15,31,0,5),("NC_L",15,-19,180,5),("COM_L",-15,-14,0,5),("NO_L",15,-9,180,5),("NO_R",15,19,180,5),("COM_R",-15,14,0,5),("NC_R",15,9,180,5),("COIL-",15,31,180,5)],False)
geom=poly((-2,-4),(-2,4),w=.7)+poly((-2,-1),(3,-4))+poly((-2,1),(3,4))+poly((3,4),(.45,3.5),(1.55,1.8),(3,4),fill='outline')
define("MMBT3904","Q",geom,[("B",-7,0,0,5,"input"),("E",3,8,90,4),("C",3,-8,270,4)],False)
out=[]
loc={}
def put(r,x,y,rot=0,txt=None):
    c=parts[r]
    assert r not in loc
    mat={0:(1,0),-90:(0,-1),180:(-1,0),90:(0,1)}[rot]
    co,si=mat
    loc[r]=[(x+xx*co+yy*si,y-xx*si+yy*co) for _,xx,yy,*_ in pins[c.symbol]]
    tx,ty=txt or ((x+5,y-1) if rot==-90 else (x,y-5))
    s=f'(symbol (lib_id "Core:{c.symbol}") (at {pt(x,y)} {rot%360}) (unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(r)}")\n'
    if assembly(c)=="bare": s=s.replace('(in_bom yes)','(in_bom no)')
    if rot==-90:
        s+=prop('Reference',r,x+3.8,y)+prop('Value',c.value,x+6.1,y)
    else:
        s+=prop('Reference',r,tx,ty)+prop('Value',c.value,tx,ty+2.3)
    s+=prop('Footprint',c.footprint,x,y,True)+prop("Datasheet","",x,y,True)+prop("Part",c.model,x,y,True)
    for n in range(len(c.nets)):s+=f'(pin "{n+1}" (uuid "{uid(r+str(n+1))}"))'
    s+=f'(instances(project "{title}"(path "/{sheet}" (reference "{r}")(unit 1)))))'
    out.append(s)
def use(t):
    if isinstance(t,str):
        r,n=t.split('.')
        return loc[r][int(n)-1]
    return t
def join(*pts):
    pts=list(map(use,pts))
    for a,b in zip(pts,pts[1:]):
        if a==b: continue
        assert a[0]==b[0] or a[1]==b[1],(a,b)
        out.append(f'(wire (pts (xy {pt(*a)})(xy {pt(*b)}))(stroke(width 0)(type default))(uuid "{uid("wire"+str(len(out)))}"))')
def dot(x,y):
    out.append(f'(junction (at {pt(x,y)})(diameter 0)(color 0 0 0 0)(uuid "{uid("dot"+str(len(out)))}"))')
def lab(name,t,a=0):
    align="right bottom" if a==180 else "left bottom"
    out.append(f'(label "{name}" (at {pt(*use(t))} {a}) {font(1.13,align)} (uuid "{uid("lab"+str(len(out)))}"))')
def tag(pin,x,y,a=0):
    r,n=pin.split('.')
    join(pin,(x,y));lab(parts[r].nets[int(n)-1],(x,y),a)
def text(x,y,txt,h=1.35):
    out.append(f'(text {q(txt)} (exclude_from_sim no) (at {pt(x,y)} 0) {font(h,"left")}(uuid "{uid("txt"+str(len(out)))}"))')
def rule(x,y,x2):
    out.append(f'(polyline(pts(xy {pt(x,y)})(xy {pt(x2,y)}))(stroke(width 0.25)(type default))(fill(type none))(uuid "{uid("line"+str(len(out)))}"))')
text(15,16,"UNDA22    /    CORE   A1",2.8)
text(75,16,"STEREO HEADPHONE DRIVER     /     12 V ANALOGUE BOARD     /     PROTOTYPE",1.95)
rule(15,21,315)
text(15,27,"01    SOURCE   /   LEVEL",1.65)
text(92,27,"02    INPUT COUPLING   /   UNITY GAIN BUFFERS",1.65)
text(235,27,"03    PRECHARGE   /   OUTPUT",1.65)
put('J2',20,43,txt=(20,32))
put('J3',80,43,0,txt=(80,32))
put('R13',50,39);put('R14',50,47,txt=(50,50))
join('J2.1','R13.1'); lab('LINE_L',(30,39))
join('R13.2','J3.1');lab('FIX_L',(59,39))
join('J2.3','R14.1');lab('LINE_R',(30,47))
join('R14.2','J3.3');lab('FIX_R',(59,47))
tag('J2.2',32,43);tag('J3.2',67,43,180)
put('J4',20,81,txt=(20,64))
for i,t in enumerate(loc['J4'],1):tag(f'J4.{i}',34,t[1])
text(46,69,'J4 to LevelCard BENCH-01 via W7')
text(46,76,'1 / 6     L / R clockwise ends')
text(46,83,'2 / 5     L / R wipers')
text(46,90,'3 / 4     grounded ends')
put('U1',160,61,txt=(173,34))
tag('U1.8',160,31);tag('U1.4',160,95)
put("K1",251,62,txt=(251,33))
tag("K1.1",230,93,180);tag("K1.8",272,93)
put('J6',309,65,0,txt=(309,54))
tag('J6.2',298,65,180)
for i,(ch,y) in enumerate([("L",44),("R",72)]):
    r,c,rb,ro,co,nc,pd=[f'{k}{n+i}' for k,n in [('R',3),('C',4),('R',5),('R',7),('C',6),('R',9),('R',15)]]
    put(r,100,y);put(c,118,y);put(rb,132,y-7,-90)
    tag(r+'.1',89,y,180);join(r+'.2',c+'.1');lab('ATT_'+ch,(106,y))
    join(c+'.2',(132,y),'U1.'+str(5-i*2));dot(132,y);join(rb+'.2',(132,y));tag(rb+'.1',127,y-12,180);lab("IN_"+ch,(133,y))
    put(ro,201,y+4);put(co,219,y+4)
    join("U1."+str(7-i*6),(183,y+4),ro+".1");dot(183,y+4);lab("DRV_"+ch,(185,y+4))
    join((183,y+4),(183,y+14),(140,y+14),(140,y+8),"U1."+str(6-i*4))
    join(ro+".2",co+".1");lab("CAP_"+ch,(207,y+4));join(co+".2","K1."+str(3+3*i));lab("AC_"+ch,(225,y+4))
    put(nc,282,y-1,txt=(282,y+2.2))
    join("K1."+str(2+5*i),nc+".1");lab("NC_"+ch,(267,y-1));tag(nc+".2",288,y-1)
    put(pd,279,y+16,-90);join("K1."+str(4+i),(279,y+9));dot(279,y+9)
    join((279,y+9),pd+".1");tag(pd+".2",279,y+23,180)
    join((279,y+9),(294,y+9),(294,61+8*i),"J6."+str(1+2*i));lab("PH_"+ch,(267,y+9))
rule(15,103,315)
text(15,110,"04    REGULATED INPUT   /   HALF RAIL",1.7)
text(168,110,"05    RELAY CONTROL   /   MUTED BY DEFAULT",1.7)
put('J1',20,128,txt=(20,119));put('D1',44,126,180)
join("J1.1","D1.2");lab("VIN",(31,126))
join("J1.2",(28,136),(37,136));lab("GND",(37,136))
for r,x in [('C1',68),('C2',90),('R1',115)]:
    put(r,x,135,-90);join((x,126),r+".1")
    if x!=115:dot(x,126)
put("R2",115,151,-90);put("C3",138,151,-90)
join("D1.1",(68,126),(90,126),(115,126));lab("VCC",(56,126))
join("R1.2",(115,143),"R2.1");dot(115,143);join((115,143),(138,143),"C3.1");lab("BIAS",(123,143))
join("C1.2",(68,160),(90,160),(115,160),(138,160),"C3.2")
for r,x in [('C2',90),('R2',115)]:
    join(r+".2",(x,160));dot(x,160)
lab("GND",(68,160))
put("J5",176,140,txt=(176,131));tag("J5.2",190,142)
put("R11",202,138);put("R12",221,150,-90);put("Q1",241,138,txt=(255,137))
join("J5.1","R11.1");lab("EN",(190,138));join("R11.2",(221,138),"Q1.1");lab("BASE",(210,138))
join((221,138),"R12.1");dot(221,138)
join("R12.2",(221,160),(244,160),"Q1.2");lab("GND",(221,160))
put("D2",274,124,180);join("Q1.3",(244,124),"D2.2");lab("COIL",(250,124));tag("D2.1",284,124)
text(265,146,"Pin 1 high closes K1.")
text(265,153,"Drive at 3.3 V after 5 s.")
text(265,160,"Mute before shutdown.")
rule(15,169,315)
text(15,177,"06    BENCH CHECKS",1.7)
text(15,185,"Use 32 ohm dummy loads. Monitor tip and ring against sleeve during every transition.")
text(15,192,"J6 goes to the REAN NYS230 panel jack. Pin 1 is tip L, 2 is sleeve and 3 is ring R.")
text(15,199,"Provide a low impedance line source up to 2 Vrms and a current limited 12 V supply.")
text(15,206,"No automatic delay or DC fault detector. Test with EN low before connecting a controller.")
text(164,177,"M3    /    3.2 mm NPTH",1.55)
for i in range(4):put(f"H{i+1}",165+i*12,191,txt=(165+i*12,184))
text(220,177,"BENCH-01    /    PROBE POINTS",1.55)
for i in range(3):
    r,x=f"TP{i+1}",225+i*20
    put(r,x,192,txt=(x,184))
    tag(r+".1",x,196)
define('FedRail','#FLG',poly((-2,-3),(0,-4),(2,-3),(0,-2),(-2,-3)),[('~',0,0,90,2,'power_out')],False,False)
lib['FedRail']=lib['FedRail'].replace('(in_bom yes)','(in_bom no)').replace('(on_board yes)','(on_board no)')
for r,x,y in [('#FLG01',68,126),('#FLG02',37,136)]:
    s=f'(symbol(lib_id "Core:FedRail")(at {pt(x,y)} 0)(unit 1)(exclude_from_sim yes)(in_bom no)(on_board no)(dnp no)(uuid "{uid(r)}")'
    s+=prop('Reference',r,x,y-5,True)+prop('Value','FedRail',x,y-6,True)+prop('Footprint','',x,y,True)+prop('Datasheet','',x,y,True)
    s+=f'(pin "1" (uuid "{uid(r+"1")}")) (instances(project "{title}"(path "/{sheet}"(reference "{r}")(unit 1)))))'
    out.append(s)
assert set(parts)==set(loc)
def symbols(prefix):return '\n'.join('(symbol "'+prefix+k+'" '+val for k,val in lib.items())
(root/"Core.kicad_sym").write_text('(kicad_symbol_lib (version 20231120)(generator "unda22")\n'+symbols("")+')\n')
(root/"sym-lib-table").write_text('(sym_lib_table (version 7)(lib (name "Core")(type "KiCad")(uri "${KIPRJMOD}/Core.kicad_sym")(options "")(descr "Unda22 Core")))\n')
head=f'(kicad_sch (version 20231120)(generator "unda22")(uuid "{sheet}")(paper "A3") (title_block(title "Unda22  /  Core headphone driver") (rev "A1")(company "Analogue prototype")(comment 1 "Bench evaluation only"))\n(lib_symbols\n'+symbols("Core:")+')\n'
(root/(title+".kicad_sch")).write_text(head+'\n'.join(out)+'\n(sheet_instances(path "/"(page "1"))))\n')
