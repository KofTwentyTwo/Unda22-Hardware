"""Generate a single sheet with native KiCad symbols, wires and net names."""
from parts import *
import os,json,re
layers=[]
used={}
def t(v):
    return str(round(1.27*v,4))
def at(x,y,a=0):
    return f"(at {t(x)} {t(y)} {a})"
def xy(x,y):
    return f"(xy {t(x)} {t(y)})"
def emit(s):
    layers.append(s)
def uuid():
    return f'(uuid "{uid("layer"+str(len(layers)))}")'
def font(h=1.1,just=""):
    return f'(effects (font (size {h} {h})) '+("(justify "+just+")" if just else "")+")"
def wire(x,y,u,v):
    assert x==u or y==v
    emit(f'(wire (pts {xy(x,y)} {xy(u,v)}) (stroke (width 0) (type default)) {uuid()})')
def dot(x,y):
    emit(f'(junction (at {t(x)} {t(y)}) (diameter 0) (color 0 0 0 0) {uuid()})')
def label(name,x,y,a=0):
    side = "left" if a==0 else "right"
    emit(f'(label "{name}" {at(x,y,a)} {font(1.18,side+" bottom")} {uuid()})')
def note(message,x,y,h=1.35):
    emit(f'(text "{message}" (exclude_from_sim no) {at(x,y)} {font(h,"left")} {uuid()})')
def rule(y,end=218):
    emit(f'(polyline (pts {xy(15,y)} {xy(end,y)}) (stroke (width 0.24) (type default)) (fill (type none)) {uuid()})')
def part_at(ref,x,y,a=0,dx=0,dy=-5):
    sym,val,fp,nets,mfr,mpn,url=parts[ref]
    assert ref not in used
    used[ref]=sym
    prop=''
    for i,(k,v) in enumerate([("Reference",ref),("Value",val),("Footprint",fp),("Datasheet",url),("MPN",mpn)]):
        prop+=f'(property "{k}" "{v}" {at(x+dx,y+dy+2*i,a%180)} '+('(hide yes) ' if i>1 else '')+font(1.14)+')\n'
    pins=''.join(f'(pin "{i}" (uuid "{uid(ref+"p"+str(i))}"))' for i in range(1,len(nets)+1))
    emit(f"""(symbol (lib_id "{sym}") {at(x,y,a)} (unit 1)
        (exclude_from_sim no) (in_bom {'yes' if mpn else 'no'}) (on_board yes) (dnp no)
        (uuid "{uid(ref)}")
        {prop} {pins}
        (instances (project "{NAME}" (path "/{root}" (reference "{ref}") (unit 1)))))""")
note("UNDA22    /    POWER     +     DC DISTRIBUTION",15,14,2.3)
note("REV A     /     12 V DC     /     3.50 A external load",145,14,1.55)
rule(18)
note("01     INPUT AND REVERSE POLARITY PROTECTION",15,22,1.6)
part_at("J1",19,42,180,0,7)
emit(f'(no_connect (at {t(23)} {t(42)}) {uuid()})')
wire(23,40,31,40)
label(G,31,40,180)
wire(23,44,34,44)
label("VIN",25,44)
part_at("F1",37,44,90)
wire(40,44,58,44)
label("FUSED",44,44)
part_at("Q1",62,46,90,0,-9)
wire(62,50,62,59)
wire(58,59,62,59)
wire(62,59,71,59)
dot(62,59)
label("GATE",63,59)
part_at("R1",55,59,270,0,3)
wire(52,59,44,59)
label(G,44,59)
part_at("D1",74,59,180,0,3)
wire(77,59,81,59)
wire(81,59,81,44)
dot(81,44)
wire(66,44,81,44)
label(B,69,44)
part_at("C1",94,53,0,8,-1)
part_at("C2",115,53,0,8,-1)
part_at("R8",136,53,0,6,-1)
for x in (94,115,136):
    wire(x,44,x,50)
    wire(x,56,x,62)
    dot(x,44)
    if x!=94: dot(x,62)
for x,u in ((81,94),(94,115),(115,136),(136,152)):
    wire(x,44,u,44)
    if x!=81: wire(x,62,u,62)
part_at("TP1",152,44,0,0,-6)
part_at("TP2",152,62,0,0,-6)
label(G,96,62)
note("J1    1 = +12 V     2 = vacant     3 = return",15,30)
note("Tab is live.  Q1 drain faces F1.  D1 cathode faces the bus.",15,34)
note("USE AN ISOLATED 12 V SOURCE",162,28,1.5)
note("Regulated DC only   /   5 A current limit",162,33)
note("Connect all loads with power off.",162,38)
note("J2 through J7",162,45,1.5)
note("1 = fused output    2 = return",162,50)
note("Green LED senses voltage after fuse.",162,55)
note("The Player needs its own regulator.",162,60)
rule(66)
note("02     FUSED OUTPUTS     /     CONTINUOUS LOAD BUDGET",15,70,1.6)
for i,_,load,ma,amps,code in branches:
    n=i-2
    x=15+105*(n//3)
    y=79+19*(n%3)
    note(f"{load}    {ma} mA",x,y-4,1.25)
    label(B,x,y)
    wire(x,y,x+25,y)
    part_at("F"+str(i),x+28,y,90)
    wire(x+31,y,x+39,y)
    wire(x+39,y,x+74,y)
    label(load,x+43,y)
    dot(x+39,y)
    wire(x+39,y,x+39,y+10)
    wire(x+39,y+10,x+44,y+10)
    part_at("R"+str(i),x+47,y+10,90,0,-5)
    wire(x+50,y+10,x+61,y+10)
    label("LED"+str(i),x+52,y+10)
    part_at("D"+str(i),x+64,y+10,180,0,-5)
    wire(x+67,y+10,x+69,y+10)
    wire(x+69,y+10,x+85,y+10)
    label(G,x+85,y+10,180)
    part_at("J"+str(i),x+78,y,0,7,-3)
    wire(x+74,y+2,x+69,y+2)
    wire(x+69,y+2,x+69,y+10)
    dot(x+69,y+10)
rule(133,106)
note("03     M3 CLEARANCE HOLES",15,137,1.25)
for i in range(1,5):
    part_at(f"H{i}",16+14*(i-1),142,0,5,-1)
assert set(used)==set(parts)
libs=[]
for addr in sorted(set(used.values())):
    lib,sym=addr.split(':')
    src=(Path(os.environ["KICAD9_SYMBOL_DIR"])/(lib+".kicad_sym")).read_text()
    body=src.split('\n\t(symbol "'+sym+'"',1)[1].split('\n\t)',1)[0]
    libs.append('(symbol "'+addr+'"'+body+'\n\t)')
sch=f"""(kicad_sch
(version 20250114)
(generator "eeschema")
(uuid "{root}")
(paper "A4")
(title_block (title "Unda22   /   Power distribution") (date "2026-12-17") (rev "A") (company "Unda22") (comment 1 "12 V isolated supply only   /   Engineering prototype"))
(lib_symbols {chr(10).join(libs)})
{chr(10).join(layers)}
(sheet_instances (path "/" (page "1")))
(embedded_fonts no))"""
(BASE/(NAME+".kicad_sch")).write_text(sch)
for kind,ind in [('fp',2),('sym',0)]:
    libs=sorted(set(v[ind].split(':')[0] for v in parts.values()))
    hd=f"({kind}_lib_table\n"
    suffix='.pretty' if kind=='fp' else '.kicad_sym'
    key='KICAD9_FOOTPRINT_DIR' if kind=='fp' else 'KICAD9_SYMBOL_DIR'
    for n in libs:
        hd+=f'  (lib (name "{n}")(type "KiCad")(uri "${{{key}}}/{n}{suffix}")(options "")(descr "KiCad 9"))\n'
    (BASE/(kind+"-lib-table")).write_text(hd+")\n")
project=BASE/(NAME+".kicad_pro")
data=json.loads(project.read_text())
rules=data['board']['design_settings']['rules']
rules.update(min_clearance=.25,min_track_width=.25,min_silk_clearance=.1,min_copper_edge_clearance=.5)
data['net_settings']['classes'][0]['clearance']=.25
project.write_text(json.dumps(data,indent=2)+"\n")
