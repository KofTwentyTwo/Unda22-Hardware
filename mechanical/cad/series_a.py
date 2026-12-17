"""Generate dimensioned Series A fit studies. Axes are right, back, up in mm."""
import argparse
import json
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[2]
REG = json.loads((ROOT/'design/industrial/series-a.json').read_text())
P, G, J, B = [REG[k] for k in ('panel','glass','phones','button')]
D = REG['housing']
FRONT = P['thickness']
NECK = D['collar']
START = FRONT + NECK
END = P['depth'] - D['rear']
AX = P['axis']
SLACK = D['slideGap']
W = P['width']
Z = P['height']
R = P['corner']
OUT = None

def block(w,d,h,x,y,z):
    return cq.Workplane('XY').box(w,d,h).translate((x,y+d/2,z+h/2))

def axial(x,y,z,r,d):
    return cq.Workplane('XZ',origin=(x,y,z)).circle(r).extrude(-d)

def drill(x,y,z,r,h):
    return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(h)

def emit(folder,name,part,stl=True):
    path=OUT/folder/name
    path.parent.mkdir(parents=True,exist_ok=True)
    solids=part.solids().vals()
    if len(solids)!=1 or not all(s.isValid() for s in solids):
        raise ValueError(f'{name} is not one valid solid ({len(solids)})')
    cq.exporters.export(part,str(path)+'.step')
    if stl:
        cq.exporters.export(part,str(path)+'.stl',tolerance=.025,angularTolerance=.08)
    return part

def plate(name):
    n=2 if name in ('Player','Power','Amp') else 1
    width=W+P['pitch']*(n-1)
    left=-width/2
    part=block(width,FRONT,Z,0,0,0).edges('|Y').fillet(R)
    def window(x,w,ht,r):
        nonlocal part
        part=part.cut(block(w,FRONT+2,ht,x,-1,AX-ht/2).edges('|Y').fillet(r))
    if name in ('Player','Spectrum','Scope','VU'):
        count=2 if name=='VU' else 1
        width1=(G['width']-(count-1)*G['bridge'])/count
        for i in range(count):
            x=left+G['reveal']+width1/2+i*(width1+G['bridge'])
            window(x,width1-2*G['lip'],G['height']-2*G['lip'],.6)
            part=part.cut(block(width1,1.9,G['height'],x,-.5,G['reveal']).edges('|Y').fillet(G['radius']))
    for loc,mode in zip(P['controlX'],REG['controls'].get(name.lower(),[])):
        if not mode:continue
        x=left+loc+(P['pitch'] if name=='Player' else 0)
        if mode=='J01':
            part=part.cut(axial(x,-.5,AX,J['bore']/2,FRONT+1))
            part=part.cut(axial(x,J['localThickness'],AX,J['reliefDiameter']/2,FRONT))
        if mode.startswith('B01'):
            part=part.cut(axial(x,-1,AX,B['pocketDiameter']/2,FRONT+2))
        if mode=='readout':window(x,25,13,1)
        if mode=='K01':
            part=part.cut(axial(x,-1,AX,4.1,FRONT+2))
            part=part.cut(axial(x,-1,AX,12.94,1.28))
    if name=='Amp':
        for j in range(27):window(left+105+j*3.8,1.61,19,.79)
        for x in (77,90):part=part.cut(axial(left+x,-1,18,1.77,6))
    if name=='Power':
        for j in range(5):part=part.cut(axial(left+86+10*j,-1,AX,1.68,6))
        window(left+181,45,15,1)
    return emit('faces',name,part)

def profile(code,spec,panels):
    ow,oh,t = spec['outerWidth'],spec['outerHeight'],spec['wall']
    inner,clear=ow-2*t,oh-2*t
    floor=(Z-clear)/2
    top=Z-floor
    shellW=W+P['pitch']*(spec['bays']-1)
    stop=END-START
    tube=block(ow,stop,oh,0,START,(Z-oh)/2).edges('|Y').fillet(t+1.4)
    tube=tube.cut(block(inner,stop+2,clear,0,START-1,floor).edges('|Y').fillet(1.4))
    # Retain carriers with 2 accessible holes per end. Verify print-specific pilot diameter.
    keyZ=top-SLACK-3.9
    at=inner*.325
    collar=block(shellW,NECK,Z,0,FRONT,0).edges('|Y').fillet(R)
    collar=collar.cut(block(shellW-4,NECK+2,Z-4,0,FRONT-1,2).edges('|Y').fillet(.8))
    rear=block(shellW,D['rear'],Z,0,END,0).edges('|Y').fillet(R)
    for sign in (-1,1):
        x=sign*at
        # Tie the front tongues into the roof without narrowing the opening at the jack.
        collar=collar.union(block(12,4.8,Z-1-keyZ,x,START-4.8,keyZ))
        collar=collar.union(block(12,15,3.9,x,START-4,keyZ))
        rear=rear.union(block(12,11.5,3.9,x,END-11,keyZ))
        for y in [START+6,END-6]:
            tube=tube.cut(drill(x,y,top-.5,1.36,t+2))
            if y<80:collar=collar.cut(drill(x,y,keyZ-.1,1.01,5))
            else:rear=rear.cut(drill(x,y,keyZ-.1,1.01,5))
    for x in (-12,12):tube=tube.cut(drill(x,77,floor-t-1,1.36,t+2))
    emit(code,'sleeve',tube,False)
    emit(code,'front-carrier',collar)
    emit(code,'rear-blank',rear)
    # A short gauge presents the actual tray and tongue clearances to the stock.
    tw=inner-2*SLACK
    bottom=floor+SLACK
    strip=block(tw,12,clear-2*SLACK,0,0,bottom).edges('|Y').fillet(2.1)
    strip=strip.cut(block(tw-7,15,clear-2*SLACK-7,0,-1,bottom+3.5).edges('|Y').fillet(1.8))
    emit(code,'gauge-12mm',strip)
    report=[]
    for name in spec['boards']:
        bw,bd,pad,maxh = D['boards'][name]
        ty=START+.4
        sh=floor+SLACK+2.5
        z0=sh+5.5
        tray=block(tw,stop-.8,2.5,0,ty,bottom).edges('|Y').fillet(1.17)
        cy=140-bd/2
        heights=clear-SLACK-2.5-5.5-1.6-maxh
        if tw<bw or heights<=0 or cy-bd/2 < ty:raise ValueError('Envelope too small '+name)
        for x in (-bw/2+pad,bw/2-pad):
            for y in (cy-bd/2+pad,cy+bd/2-pad):
                tray=tray.union(drill(x,y,sh-.25,3.34,5.75))
                tray=tray.cut(drill(x,y,bottom-.1,1.25,8.5))
        # Recesses accept two fasteners from beneath, inboard of the M3 board posts.
        for x in (-12,12):
            y=77
            tray=tray.union(drill(x,y,sh-.2,3.45,2.7))
            tray=tray.cut(drill(x,y,bottom-.2,1.01,5.4))
        # Manufacturing coordinates for corresponding underside holes are common to all trays.
        emit(code,name+'-sled',tray)
        envelope=block(bw,bd,1.6,0,cy-bd/2,z0)
        for a in (tube,collar,rear):
            if a.val().intersect(tray.val()).Volume()>.0001 or a.val().intersect(envelope.val()).Volume()>.0001:
                raise ValueError('Interference at '+code+' '+name)
        parts=[tube,collar,rear,panels[name],tray,envelope]
        case=cq.Compound.makeCompound([p.val() for p in parts])
        cq.exporters.export(case,str(OUT/code/(name+'-fit.step')))
        report.append(dict(stock=code,board=name,trayWidth=round(tw,3),pcbFront=cy-bd/2,
                           pcbBottom=round(z0,3),pcbRear=140,headroom=round(heights,3),
                           undersideFixingCenters=[[-12,77],[12,77]],
                           pcbSideClearance=round((inner-bw)/2,3)))
    return report

def main():
    global OUT
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=ROOT/'mechanical/fit-study')
    OUT=ap.parse_args().out
    panels={k:plate(k) for k in ('Core','VU','Scope','Spectrum','Player','Amp','Power')}
    results=[]
    for code,stock in D['stock'].items():results.extend(profile(code,stock,panels))
    (OUT/'dimensions.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results))
if __name__=='__main__':main()
