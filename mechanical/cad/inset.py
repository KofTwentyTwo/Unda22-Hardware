"""Rev B. Model the actual cut sleeve, inset printed ends and load-carrying sled."""
from pathlib import Path
import json
import cadquery as cq
import trimesh

ROOT=Path(__file__).resolve().parents[2]
spec=json.loads((ROOT/'design/industrial/series-b.json').read_text())
p,g,h=spec['panel'],spec['glass'],spec['housing']
OUT=ROOT/'mechanical/inset'
PRINT=ROOT/'manufacturing/inset'
length=p['depth']
t=p['thickness']
gap=p['slideGap']
z=p['axis']
cut=p['setback']
flange=spec['button']['flangeThickness']


def block(w,d,ht,x,y,bottom):
    return cq.Workplane('XY').box(w,d,ht).translate((x,y+d/2,bottom+ht/2))


def post(x,y,z,r,d):
    return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(d)


def hole(x,z,r):
    return cq.Workplane('XZ',origin=(x,-1,z)).circle(r).extrude(-8)


def export(group,name,part,orientation=None):
    dest=OUT/group
    dest.mkdir(parents=True,exist_ok=True)
    if len(part.solids().vals())!=1 or not part.val().isValid():
        raise ValueError(name)
    f=dest/(name+'.step')
    cq.exporters.export(part,str(f))
    f.write_text('\n'.join(line.rstrip() for line in f.read_text().splitlines())+'\n')
    stl=dest/(name+'.stl')
    cq.exporters.export(part,str(stl),tolerance=.018,angularTolerance=.08)
    mesh=trimesh.load_mesh(stl)
    if not mesh.is_volume or len(mesh.split())!=1 or not mesh.is_watertight:
        raise ValueError(stl)
    if orientation is not None:
        d=PRINT/group
        d.mkdir(parents=True,exist_ok=True)
        if orientation:mesh.apply_transform(trimesh.transformations.rotation_matrix(orientation*3.141592653589793/180,[1,0,0]))
        mesh.apply_translation(-mesh.bounds[0])
        mesh.export(d/stl.name)
    print(group,name,mesh.extents.round(3),flush=True)
    return part


def build(group,stock):
    w,ht,wall=stock['outerWidth'],stock['outerHeight'],stock['wall']
    two=stock['bays']==2
    iw,ih=w-2*wall,ht-2*wall
    tw,th=iw-2*gap,ih-2*gap
    assert tw==p['wideFrontWidth' if two else 'frontWidth']
    shell=block(w,length,ht,0,0,0).edges('|Y').fillet(wall+p['insideRadius'])
    shell=shell.cut(block(iw,length+2,ih,0,-1,wall).edges('|Y').fillet(p['insideRadius']))
    xfix=iw/2-16
    for x in (-xfix,xfix):
        for y in (12,length-12):shell=shell.cut(post(x,y,-1,1.41,wall+2))
    for x in (-12,12):shell=shell.cut(post(x,80,-1,1.41,wall+2))
    export(group,'sleeve',shell)
    gauge=block(tw,12,th,0,0,0).edges('|Y').fillet(p['corner'])
    gauge=gauge.cut(block(tw-7,14,th-7,0,-1,3.5).edges('|Y').fillet(1.8))
    export(group,'gauge-12mm',gauge,90)
    # Print the whole front flat on the bed. Two short lugs key into the bottom.
    face=block(tw,t,th,0,cut,wall+gap).edges('|Y').fillet(p['corner'])
    face=face.faces('<Y').edges().fillet(.36)
    for x in (-xfix,xfix):
        tab=block(11,13,5.2,x,cut+t-.35,wall+gap).edges('|Z').fillet(.7)
        face=face.union(tab).cut(post(x,12,wall-.2,1.02,6.8))
    back=export(group,'rear-blank',face.mirror('XZ',(0,length/2,0)),-90)
    if back.val().intersect(shell.val()).Volume()>.00001:raise ValueError('back')
    first=(-p['pitch']/2 if two else 0)
    fronts={}
    for name in (('Player','Power','Amp') if two else ('Core','VU','Scope','Spectrum')):
        a=face
        def window(x,width,height,radius):
            return block(width,9,height,x,-1,z-height/2).edges('|Y').fillet(radius)
        if name in ['Player','VU','Scope','Spectrum']:
            n=2 if name=='VU' else 1
            glass=(g['width']-(n-1)*g['bridge'])/n
            for j in range(n):
                x=first-g['width']/2+glass/2+j*(glass+g['bridge'])
                a=a.cut(window(x,glass,g['height'],g['radius']))
        origin=(p['pitch']/2 if name=='Player' else first)-p['width']/2
        for col,item in zip(p['controlX'],spec['controls'].get(name.lower(),[])):
            x=origin+col
            if item=='J01':a=a.cut(hole(x,z,spec['phones']['bore']/2))
            if item and item.startswith('B01'):a=a.cut(hole(x,z,spec['button']['pocketDiameter']/2))
            if item=='K01':a=a.cut(hole(x,z,4.1))
            if item=='readout':a=a.cut(window(x,22,10.5,1))
        if name=='Power':
            for j in range(6):a=a.cut(hole(-33+j*9,z,1.5))
        if name=='Amp':
            for x in (-52,-38):a=a.cut(hole(x,z,1.5))
            for j in range(21):a=a.cut(window(6+3.65*j,1.8,16,.85))
        fronts[name]=export(group,name+'-front',a,90)
        if a.val().intersect(shell.val()).Volume()>.00001:raise ValueError(name+' interferes with sleeve')
    results=[]
    for name in stock['boards']:
        bw,bd,inset,tall=h['boards'][name]
        top=wall+2.5
        pcbz=top+5.5
        start=128.8-bd
        # The sleeve floor supports the sled. No hanging span or unsupported offset.
        sled=block(tw,100.6,2.5,0,29,wall).edges('|Y').fillet(1.22)
        for x in (-bw/2+inset,bw/2-inset):
            for y in (start+inset,start+bd-inset):
                sled=sled.union(post(x,y,top-.2,3.34,5.7)).cut(post(x,y,wall-.5,1.25,9))
        for x in (-12,12):
            sled=sled.union(post(x,80,top-.2,3.5,2.7)).cut(post(x,80,wall-.25,1.02,5.6))
        export(group,name+'-sled',sled,0)
        board=block(bw,bd,1.6+tall,0,start,pcbz)
        parts=[shell,fronts[name],back,sled,board]
        for i,a in enumerate(parts):
            for b in parts[:i]:
                if a.val().intersect(b.val()).Volume()>.00001:raise ValueError(name+' overlap')
        assembly=cq.Compound.makeCompound([a.val() for a in parts])
        f=OUT/group/(name+'-fit.step')
        cq.exporters.export(assembly,str(f))
        f.write_text('\n'.join(line.rstrip() for line in f.read_text().splitlines())+'\n')
        results.append(dict(name=name,stock=group,boardY=round(start,3),boardZ=pcbz,
                            topSpace=round(ht-wall-pcbz-1.6-tall,3),boardSideGap=(iw-bw)/2,
                            endHoleX=xfix))
    return results


if __name__=='__main__':
    rows=[]
    for key,stock in h['stock'].items():rows.extend(build(key,stock))
    # Same K01 and B01 on all fronts. The thinner B face shortens the button stem.
    k=spec['dial']
    button=spec['button']
    body=cq.Workplane('XZ',origin=(0,-button['depth'],0)).circle(button['diameter']/2).extrude(-(button['depth']+t+.1))
    body=body.edges('<Y').fillet(button['faceInset'])
    lip=cq.Workplane('XZ',origin=(0,t,0)).circle(button['flangeDiameter']/2).extrude(-flange)
    export('controls','B01',body.union(lip),-90)
    for item in ['K01','fit-strip']:
        part=cq.importers.importStep(str(ROOT/'mechanical/fit-study/controls'/(item+'.step')))
        export('controls',item,part,90 if item=='fit-strip' else -90)
    (OUT/'dimensions.json').write_text(json.dumps(rows,indent=2)+'\n')
