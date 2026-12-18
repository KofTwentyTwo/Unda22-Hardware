"""Unda22 Core A | single source for KiCad symbols, pads and purchasing data."""
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from dataclasses import dataclass
from collections import defaultdict
import csv
root = Path(__file__).resolve().parents[1]
title = "Core-A"
def uid(key):
    return str(uuid5(NAMESPACE_URL,"unda22:core:revA:"+key))
sheet = uid("sheet")
@dataclass
class Part:
    ref:str
    value:str
    model:str
    footprint:str
    nets:list
    xy:tuple
    rot:int
    label:tuple
    symbol:str
    spec:str
parts={}
def add(ref, val, model, fp, nets, xy, rot, label, sym, spec):
    parts[ref]=Part(ref,val,model,fp,nets.split(),xy,rot,label,sym,spec)
def xh(ref, val, nets, xy, label):
    n=len(nets.split())
    add(ref,val,f"JST B{n}B-XH-A(LF)(SN)",f"Core:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical",nets,xy,0,label,f"XH{n}","Vertical, keyed, 2.50 mm pitch")
xh("J1","12 V","VIN GND",(13,5),(9.5,10))
xh("J2","SOURCE","LINE_L GND LINE_R",(37.5,5),(32,5))
xh("J3","FIXED","FIX_L GND FIX_R",(57.5,5),(68,5))
parts["J3"].symbol="Tap3"
xh("J4","LEVEL","LINE_L WIP_L GND GND WIP_R LINE_R",(33.75,16),(27.5,16))
add("J5","ENABLE","Samtec TSW-102-07-G-S","Core:PinHeader_1x02_P2.54mm_Vertical","EN GND",(69,49),0,(69,46),"Header2","0 / 3.3 V active high, common ground")
add("J6","PHONES","Board pads","Connector_Wire:SolderWire-0.25sqmm_1x03_P4.2mm_D0.65mm_OD1.7mm","PH_L GND PH_R",(35.8,64),0,(31.5,64),"Wire3","Three soldered conductors to panel jack")
for r,pos,rot,lab,nets in [('D1',(13,13),90,(9.5,13),"VCC VIN"),('D2',(40,46),0,(40,43),"VCC COIL")]:
    add(r,"SS14","Vishay SS14-E3/61T","Core:D_SMA",nets,pos,rot,lab,"Schottky","1 A 40 V SMA, band at pin 1")
add("U1","OPA1688","TI OPA1688IDR","Core:SOIC-8_OPA1688","DRV_R DRV_R IN_R GND IN_L DRV_L DRV_L VCC",(40,34),180,(40,38.1),"OPA1688","SOIC-8 D, dual audio amplifier")
add("K1","G6K-2P","Omron G6K-2P DC12","Core:Relay_DPDT_Omron_G6K-2P","VCC NC_L AC_L PH_L PH_R AC_R NC_R COIL",(37.46,51),0,(40,48.8),"G6K_2P","12 V monostable, pin 1 positive, 2.54 mm pitch")
add("Q1","MMBT3904","onsemi MMBT3904LT1G","Core:SOT-23","BASE GND COIL",(46.2,47),180,(46.2,44.3),"MMBT3904","SOT-23 NPN, B E C")
for i,xy,rot,lab,nets in [(1,(19,14),0,(20.75,8.3),"VCC GND"),(3,(21,32),180,(17.5,39),"BIAS GND"),(6,(27,40),-90,(21,38.7),"CAP_L AC_L"),(7,(53,40),-90,(57,36),"CAP_R AC_R")]:
    isbulk=i==1
    add(f"C{i}","220u" if isbulk else "1000u","Panasonic EEUFR1E221" if isbulk else "Panasonic EEUFR1C102","Core:CP_Radial_"+("D8.0mm_P3.50mm" if isbulk else "D10.0mm_P5.00mm"),nets,xy,rot,lab,"Polar","25 V 8 x 11.5 mm" if isbulk else "16 V 10 x 16 mm")
add("C2","100n","KEMET C0805C104K5RACTU","Core:C_0805_2012Metric","VCC GND",(34,38),0,(34,40.4),"Cap","X7R 50 V 10%")
for i,ch,xy,rot,lab in [(4,"L",(29,25),0,(25.7,22.4)),(5,"R",(51,25),180,(54.3,22.4))]:
    add(f"C{i}","2u2","WIMA MKS2B042201F00JSSD","Core:C_Rect_L7.2mm_W5.0mm_P5.00mm",f"ATT_{ch} IN_{ch}",xy,rot,lab,"Cap","2.2 uF PET 50 V 5% P5 mm")
def resistor(i, value, nets, xy, rot, lab):
    add(f"R{i}",value,"Yageo RC1206FR-07"+value.upper()+"L","Core:R_1206_3216Metric",nets,xy,rot,lab,"Res","1206 thick film 1% 0.25 W")
resistor(1,"680R","VCC BIAS",(14,23),0,(14,20.7))
resistor(2,"680R","BIAS GND",(21,23),0,(21,20.7))
for i,ch,x,rot in [(0,"L",1,0),(1,"R",-1,180)]:
    def pos(offset,y):return (40-x*offset,y)
    resistor(3+i,"10K",f"WIP_{ch} ATT_{ch}",pos(12,19.8),180-rot,pos(12,17.7))
    resistor(5+i,"22K",f"BIAS IN_{ch}",pos(6,30),rot,pos(10.3,30))
    resistor(7+i,"4R7",f"DRV_{ch} CAP_{ch}",pos(10,34.635+i*1.27),180-rot,pos(10,32.45+i*1.27))
    resistor(9+i,"220R",f"NC_{ch} GND",pos(8,53.54),180-rot,pos(8,51.2))
    resistor(15+i,"470R",f"PH_{ch} GND",pos(9,59.5),180-rot,pos(9,61.6))
resistor(11,"2K2","EN BASE",(62,49),180,(62,46.7))
resistor(12,"100K","BASE GND",(58.5,52.5),-90,(62.3,52.5))
resistor(13,"100R","LINE_L FIX_L",(50,2.5),0,(50,4.8))
resistor(14,"100R","LINE_R FIX_R",(50,7.5),0,(50,9.8))
for i,xy in enumerate(((4,4),(76,4),(4,66),(76,66)),1):
    add(f"H{i}","M3","NPTH","MountingHole:MountingHole_3.2mm_M3","",xy,0,None,"Mount","3.2 mm non-plated")
for r,net,xy,label in [("TP1","VCC",(11,28),(11,25.7)),
                       ("TP2","GND",(5,28),(5,25.7)),
                       ("TP3","BIAS",(24.7,27.7),(24.7,25.4))]:
    add(r,net,"Board pads","Core:TestPoint_THTPad_D2.0mm_Drill1.0mm",net,xy,0,label,"Probe","1 mm plated hole in 2 mm land")

def assembly(p):
    if p.ref.startswith(("H","TP")) or p.ref=="J6":
        return "bare"
    return "smt" if p.ref.startswith(("R", "D")) or p.ref in ("Q1", "U1", "C2") else "manual"

def bom():
    groups=defaultdict(list)
    for p in parts.values():
        groups[(p.value,p.model,p.footprint,p.spec,assembly(p))].append(p.ref)
    with (root/"BOM.csv").open('w',newline='',encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["Refs","Quantity","Value","Manufacturer","Part number","Footprint","Specification","Assembly"])
        for (value,model,fp,spec,fit),refs in groups.items():
            mfr,mpn=model.split(" ",1) if fit!="bare" else ("","")
            w.writerow([" ".join(refs),len(refs),value,mfr,mpn,fp,spec,fit])
        w.writerows([
            ["J7",1,"6.35 mm TRS","REAN","NYS230","Front panel","Sleeve and strain-relieve all terminals","fixture"],
            ["W1",1,"J1 mate","JST","XHP-2","Harness","Power input, red pin 1","fixture"],
            ["W2 W3",2,"J2 and J3 mates","JST","XHP-3","Harness","Label SOURCE and FIXED at both ends","fixture"],
            ["W4",1,"J4 mate","JST","XHP-6","Harness","Separate low returns","fixture"],
            ["W1-W4",14,"Crimp contacts","JST","SXH-001T-P0.6","Harness","24 AWG, verify insulation diameter","fixture"],
            ["W5",1,"Enable socket","Harwin","M20-1060200","Harness","Unkeyed, mark EN end","fixture"],
            ["W5",2,"Enable crimp","Harwin","M20-1180042","Harness","Loose gold contacts, 24 AWG","fixture"],
            ["W7",6,"LevelCard leads","Alpha Wire","3050 BK005","LevelCard to W4","Six cut lengths, 24 AWG, number 1-6 at both ends","fixture"],
            ["W6",3,"Jack leads","Alpha Wire","3050 BK005","J6 to J7","Three cut lengths, 24 AWG, mark L/G/R at both ends","fixture"]])
    with (root/"Placement.csv").open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["Reference","Value","Part number","Footprint","Origin X mm right","Origin Y mm forward","Angle degrees CCW","Side","Assembly"])
        for p in parts.values():
            mpn=p.model.split(" ",1)[1] if assembly(p)!="bare" else ""
            w.writerow([p.ref,p.value,mpn,p.footprint,*p.xy,p.rot,"top",assembly(p)])
if __name__=="__main__":bom()
