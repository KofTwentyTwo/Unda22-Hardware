"""Render the proposed passive PCB dock from the same rail parts as the film.

Usage in media/film with UNDA_RENDER_WORK set to the studio cache
    python dock_study.py --set rack --shot open --frames 3101 --width 3200 --samples 64
    python dock_study.py --set rack --shot closed --frames 3615:3750 --width 1920 --folder pcb-motion
All dimensions are in millimeters. Copper and contacts are visual studies only.
"""
from math import pi, cos, sin, radians
import csv
import json

import bpy
import studio as s
from studio import (
    box, panel, rr, circle, cyl, screw, line, link, label, tube, cap, revol,
    matte, brushed, powder, black, gun, brass, nickel, rubber, shadow,
    nylon, collar, spine, ash, ivory, dock, args, H, floor, axis, S
)

rack=args.set=='rack'
assert args.set in ('rack','desk')
assert args.shot in ('open','closed','front','detail','removed')
front=args.shot=='front'
closed=args.shot=='closed'
motion=':' in args.frames
if motion:assert closed or front
cover_groups={}
step=dock['rackStep'] if rack else dock['deskStep']
rows=3 if rack else 5
bottom=24.0 if rack else dock['pad']
base=bottom+(step/2 if rack else H/2)
mid=base+step*(rows-1)/2
top=base+step*(rows-1)
centers=(-110,110) if rack else (0,)
pcb=1.6
back=6.6
surface=back+pcb
gap=8.0
linkface=surface+gap+pcb
bridgeW,bridgeH=250,20
assert abs(22.1-2-linkface-2.3)<1e-6
assert dock['portX']==17 and dock['pitch']==110 and dock['span']==61.6
assert bridgeW/2-centers[-1]>=15
frame=brushed('Rack | black anodizing',(.073,.073,.078),.37,.04,(54,13000,11200),.26)
graphite=powder('Rack | steel paint',(.026,.029,.033),.48)
mask=matte('PCB | deep green solder mask',(.0055,.083,.047),.16,.348)
land=matte('PCB | copper under mask',(.014,.129,.075),.19,.31)
foil=matte('PCB | routed edge',(.27,.255,.124),.0,.5)
gold=matte('PCB | ENIG',(.83,.504,.16),.83,.293)
silk=matte('PCB | screen print',(.73,.754,.661),0,.62)
tin=matte('PCB | solder fillet',(.486,.498,.462),.91,.267)
plastic=matte('PCB | contact shroud',(.017,.019,.019),.05,.352)
socketmat=matte('Board socket | LCP',(.52,.486,.395),.04,.434)

def board(x,y,z,w,h,holes,notches=False):
    # y is the exposed side. Mask on both faces, with a visible FR4 edge.
    def outline(delta):
        points=rr(x,z,w-delta*2,h-delta*2,1.6,9)
        if not notches:return points
        # Relief for the top and bottom cover clips, cut from the outer contour.
        result=[]
        for a,b in zip(points,points[1:]+points[:1]):
            result.append(a)
            if abs(a[0]-b[0])>w/2 and abs(a[1]-b[1])<.001:
                sign=1 if a[1]>z else -1
                result.extend((x+sign*dx,a[1]-sign*d) for dx,d in
                              [(6,0),(5.45,.55),(5.45,4.83),(4.76,5.52),
                               (-4.76,5.52),(-5.45,4.83),(-5.45,.55),(-6,0)])
        return result
    panel('FR4 core',outline(0),y+.047,pcb-.094,foil,holes,.023)
    panel('Solder mask / back',outline(.02),y,.048,mask,holes,.009)
    panel('Solder mask / mating side',outline(.02),y+pcb-.048,.048,mask,holes,.009)

def ring(x,y,z,ro,ri,mat):
    panel('Annular ring',circle(x,z,ro,36),y-.029,.031,mat,[circle(x,z,ri,28)])

def via(x,y,z,r=.228):
    cyl('Via annulus',x,y-.025,z,r,.043,land,0,segments=12)
    cyl('Via drill',x,y-.054,z,r*.53,.018,plastic,0,segments=12)

def ink(x,y,z,txt,size=1.37,angle=0):
    label(txt,x,y-.052,z,size,silk,'consola',1.04,angle)

def trace(points,y,width=.31):
    # Flat strips give the small rise of a masked conductor on the exterior face.
    for (x0,z0),(x1,z1) in zip(points,points[1:]):
        dx,dz=x1-x0,z1-z0
        scale=width/(2*max(.001,(dx**2+dz**2)**.5))
        nx,nz=-dz*scale,dx*scale
        cap('Track under mask',[(x0-nx,z0-nz),(x1-nx,z1-nz),(x1+nx,z1+nz),(x0+nx,z0+nz)],y-.015,land)

def socket_pair(x,z):
    """Approximate candidate 20 + 4 board interface. Header faces the rear."""
    y=-surface
    box('Stack connector foot',x,y-.48,z,21,.96,9.5,plastic,.075,.36)
    box('Travel gap',x,y-1.06,z,20,.6,8.46,shadow,.05,.39)
    panel('Floating shroud',rr(x,z,19.85,8.32,.72),y-4.77,3.64,socketmat,
          [rr(x,z,17.86,6.49,.42)],.12)
    box('Socket tongue',x,y-2.75,z,11.95,3.49,2.8,plastic,.14,.32)
    for dx in (-7.46,7.46):
        for dz in (-1.71,1.71):
            box('Power blade',x+dx,y-2.75,z+dz,1.55,2.88,.296,gold,.042)
    for sign in (-1,1):
        for k in range(10):
            px=x+(k-4.5)*.5
            box('Signal spring',px,y-3,z+sign*1.45,.236,2.71,.15,gold,.046)
            box('J land',px,y-.15,z+sign*5,.294,.27,1.37,tin,.053)
        for dx in (-6.04,6.04,-8.3,8.3):
            box('Anchor',x+dx,y-.17,z+sign*4.74,1.1,.295,1.44,tin,.12)
    if args.shot!='removed':
        box('Bridge receptacle',x,y-6.38,z,18.7,3.24,8.12,plastic,.14,.51)
        box('Guide',x,y-4.55,z,17.3,1.71,6.14,plastic,.14,.35)

def plated_row(x,z,side,legend):
    # Exposed tails of the two by eight connector on the far side of the PCB.
    y=-surface
    a=x+side*dock['portX']
    box('Keyed module plug',a,-3.35,z,10.32,6.53,20.68,plastic,.093,.85)
    for dx in (-1,1):
        for k in range(8):
            px,pz=a+dx,z+2*(k-3.5)
            cyl('Connector pad',px,y-.05,pz,.705,.1,tin,.035,segments=22)
            revol('Solder',px,pz,[(y-.072,.66),(y-.175,.418),(y-.41,.285)],tin,18)
            box('Tinned lead',px,y-.475,pz,.45,.876,.45,nickel,.052)
    for sign in (-1,1):
        line(a+sign*2.69,z-8.63,a+sign*2.69,z+8.63,y-.051,.14,silk)
        line(a-2.68,z+sign*8.63,a+2.68,z+sign*8.63,y-.051,.14,silk)
    cap('First pin',[(a-2.5,z+9.2),(a-1.32,z+9.2),(a-1.91,z+10.3)],y-.061,silk)
    ink(a+side*4.11,y,z,legend,1.51,-side*pi/2)
    for j in (0,1,3,4,6,7):
        pz=z+(j-3.5)*2
        end=a-side*(5.4+.74*(j%3))
        trace([(a-side,pz),(a-side*3.4,pz),(end,pz+1.64)],y,.305 if j<6 else .68)
        via(end,y,pz+1.64,.285)

def vertical(x,assign):
    nrows=len(assign)
    zlist=[base+i*step for i in range(nrows)]
    zc=(zlist[-1]+zlist[0])/2
    h=(nrows-1)*step+34.8
    y=-surface
    fasteners=[(x+dx,z+dz) for z in zlist for dx in (-26,26) for dz in (-8.5,8.5)]
    board(x,y,zc,56.6,h,[circle(xx,zz,1.37,32) for xx,zz in fasteners],True)
    for xx,zz in fasteners:
        ring(xx,y,zz,2.23,1.32,gold)
        screw(xx,y-.441,zz,1.94)
    for j,(z,ports) in enumerate(zip(zlist,assign)):
        cr=s.printed('Printed row support','../dock/carrier',x,-back,z,nylon)
        cr.rotation_euler.x=-pi/2
        for side,name in zip((-1,1),ports):
            if name:plated_row(x,z,side,name)
        for sign in (-1,1):
            for dz in (-13.41,-.1,13.41):
                via(x+sign*23.5,y,z+dz,.282)
        if j<nrows-1:
            iz=z+step/2
            line(x-25,iz,x-12,iz,y-.065,.15,silk)
            line(x+12,iz,x+25,iz,y-.065,.15,silk)
            if j==nrows-2:
                label('Unda22',x,y-.066,iz+.72,3.26,silk,space=1.0)
                ink(x,y,iz-2.32,'DOCK   /   '+('A' if x<0 else 'B' if x>0 else '05'),1.25)
            else:
                for k in range(6):
                    px=x+(k-2.5)*3.32
                    cyl('Fixture pad',px,y-.054,iz,.79,.085,gold,.021,segments=24)
                ink(x,y,iz-2.49,'T P    0'+str(j+1),1.04)
    for side in (-1,1):
        for j in range(6):
            px=x+side*(3.46+j*.93)
            px0=px+side*2.12
            z0,z1=base-2+j*.85,top-5+j*.87
            trace([(px0,z0),(px0,z0+6),(px,z0+8.12),(px,z1-6),
                   (px0,z1-3.88),(px0,z1)],y,.41 if j<4 else .66)
            for pz in (z0,z1):via(px0,y,pz)
        for j in range(7):
            for dz in (-1,1):
                via(x+side*(6.86+j*2.73),y,zc+dz*(h/2-1.98),.228)
    if rack:socket_pair(x,top)
    else:
        ink(x,y,base+1,'PWR',1.65)
        ink(x,y,top+1,'LINK',1.65)

def crosspiece():
    y=-linkface
    board(0,y,top,bridgeW,bridgeH,[])
    # The mating contacts and pads face the two vertical boards.
    for sx in (-110,110):
        for dz in (-6.2,6.2):
            for k in range(10):via(sx+(k-4.5)*.91,y,top+dz,.219)
        for j in (-1,1):
            px=sx+j*10.1
            for dz in (-6.18,6.18):cyl('Fiducial',px,y-.041,top+dz,.66,.068,gold,.02,segments=18)
        ink(sx,y,top+.84,'J1' if sx<0 else 'J2',1.86)
        ink(sx,y,top-1.86,'20 + 4',1.05)
    for j in range(4):
        for side in (-1,1):
            z=top+side*(3.58+1.17*j)
            z1=top+side*(.82+j*1.08)
            ex=87+2.6*j
            trace([(-101,z1),(-ex-2.8,z1),(-ex,z),(ex,z),(ex+2.8,z1),(101,z1)],y,.66 if side>0 else .981)
            for px in (-101,101):via(px,y,z1,.285)
    for j in range(20):
        for dz in (-8.22,8.22):via((j-9.5)*10.8,y,top+dz,.266)
    label('Unda22',0,y-.08,top,3.95,silk,space=1.01)
    ink(-67,y,top,'A    /    DOCK',1.62)
    ink(67,y,top,'B    /    DOCK',1.62)
    ink(-28,y,top,'BRIDGE',1.59)
    ink(28,y,top,'R1    220',1.59)

def badge(x,y,z,scale=1):
    """Horizon mark shared with the production film."""
    def stroke(points,seal=False):
        tube('Horizon | pad print',[(x+a*.036*scale,y,z-b*.036*scale) for a,b in points],.715*scale,ash,True,seal)
    stroke([(-126*cos(a),126-126*sin(a)-126) for a in s.np.linspace(0,pi,56)])
    for pts in [[(-147,35),(-63,35),(-42,-21),(28,0),(70,14),(84,35),(147,35)],
                [(-91,84),(-35,84),(-21,42),(84,77)]]:
        path=[]
        for k in range(0,len(pts)-1,3):
            aa,bb,cc,dd=s.np.array(pts[k:k+4])
            path.extend((1-q)**3*aa+3*(1-q)**2*q*bb+3*(1-q)*q*q*cc+q**3*dd for q in s.np.linspace(0,1,22))
        stroke(path)
    stroke([(-35,126),(35,112)])

def covers():
    h=dock['height']+(rows-1)*step
    cover_groups['sleeve']=s.papa=link('Cover | vertical',None)
    for x in centers:
        file=str(s.root/'pcb-parts'/('left' if x<0 else 'right')) if rack else '../dock/desk-5'
        capbody=s.printed('Dock in PA12',file,x,-22.1,mid,spine)
        capbody.rotation_euler.x=-pi/2
        for sign in (-1,1):
            screw(x,-21.63,mid+sign*(h/2-4.35),2.41)
        if not rack:
            badge(x,-22.185,top-6.4,1.42)
            label('Unda22',x,-22.16,top-19.1,7.4,ash,space=1.01)
    s.papa=None
    if rack:
        cover_groups['bridge']=s.papa=link('Cover | horizontal',None)
        # A cap covers both service openings. Side returns sit in the gap between covers.
        part=s.printed('Crossbar cap',str(s.root/'pcb-parts/bridge'),0,-24.5,top,spine)
        part.rotation_euler.x=-pi/2
        badge(-14.4,-24.59,top,1.42)
        label('Unda22',9.6,-24.55,top,7.4,ash,space=1.01)
        s.papa=None

def solid(name,x,y,z,w,d,h,mat,bevel):
    corners=[(u*w/2,v*d/2,t*h/2) for t in (-1,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
    return s.chamfer(s.mesh(name,corners,faces,mat,(x,y,z)),bevel,6)

def timber(name):
    # Run the actual veneer grain along the length of each cabinet panel.
    mat,t,b=s.init_surface(name,(.15,.077,.029),0,.41)
    tc=s.n(t,'TexCoord')
    coord=s.n(t,'Mapping')
    s.wire(t,tc.outputs['Object'],coord.inputs['Vector'])
    coord.inputs['Scale'].default_value=(2.2,2.2,2.2)
    coord.inputs['Location'].default_value=(.25,.32,.57)
    tex=s.n(t,'TexImage')
    tex.image=s.load('black_walnut_veneer_01_diff_4k.jpg')
    tex.projection='BOX'
    tex.projection_blend=.13
    s.wire(t,coord.outputs[0],tex.inputs[0])
    mix=s.n(t,'MixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.inputs[2].default_value=(.218,.136,.083,1)
    grade=s.n(t,'Gamma')
    grade.inputs[1].default_value=1.64
    s.wire(t,tex.outputs[0],grade.inputs[0])
    s.wire(t,grade.outputs[0],mix.inputs[1])
    s.wire(t,mix.outputs[0],b.inputs['Base Color'])
    bump=s.n(t,'Bump')
    bump.inputs['Strength'].default_value=.24
    bump.inputs['Distance'].default_value=.00023
    s.wire(t,tex.outputs[0],bump.inputs['Height'])
    rough=s.n(t,'MapRange')
    rough.inputs['To Min'].default_value=.58
    rough.inputs['To Max'].default_value=.27
    s.wire(t,tex.outputs[0],rough.inputs['Value'])
    s.wire(t,rough.outputs[0],b.inputs['Roughness'])
    s.wire(t,bump.outputs[0],b.inputs['Normal'])
    return mat

def frame_parts():
    veneer=timber('Rack | oiled walnut')
    # Side cheeks cradle the metal frame. The middle bay is vented front and rear.
    rackheight=step*3
    for sign in (-1,1):
        x=sign*230.65
        solid('Wood cheek',sign*250.12,83,mid,17.42,203,rackheight+27.5,veneer,1.94)
        box('Extruded depth rail',x,81,mid,17.6,163,rackheight-1.9,graphite,1.08,1.12)
        slots=[rr(x,base+step*i+offset,11,7.12,3.38) for i in range(3) for offset in (-15.875,15.875)]
        panel('19 inch mounting ear',rr(x,mid,20.81,rackheight-.75,1),-2.88,4.24,frame,slots,.24)
        for i in range(3):
            for offset in (-15.875,15.875):
                z=base+step*i+offset
                cyl('Rack washer',x,-3.39,z,5.04,.94,rubber,.15)
                screw(x,-4.58,z,4.28)
        for y in [14,149]:
            cyl('Rubber bumper',sign*220,y,5.12,11.66,10.24,rubber,.66,True)
            cyl('Foot cap',sign*220,y,9.53,11.84,1.44,gun,.21,True)
    # Side-to-side members behind a setback timber edge.
    for sign in (-1,1):
        z=mid+sign*(rackheight/2+7)
        solid('Case apron',0,83,z,482.68,197,13.47,veneer,1.25)
        box('Reveal',0,-1,z-sign*6.17,482.23,7,.97,shadow,.19)
    if front:return
    # A pierced frame gives the dock support behind the unoccupied pair.
    z=mid
    holes=[rr(9+j*4.04,z,1.76,22.7,.83) for j in range(51) if abs(9+j*4.04-110)>30]
    panel('Vent carrier',rr(110,z,217.65,H-.6,2),-1.8,4.8,graphite,holes,.16)
    box('Vent interior',110,15,z,215,1.2,35,shadow,.18)
    for x in (4.5,215.5):
        for zz in (z-18.6,z+18.6):screw(x,-2.33,zz,2.72)

def rear_assembly():
    groups=[]
    if rack:
        design=json.loads((s.project/'hardware/system.json').read_text())
        for j,row in enumerate(reversed(design['layouts']['rack'])):
            edge=-220
            for name in reversed(row):
                width=220 if name in ('Player','Power','Amp','Vent') else 110
                if name!='Vent':groups.append((name,edge+1,j,width==110 and edge%220==110))
                edge+=width
            assert edge==220
    else:
        groups=[(name,x-109,j,x>0) for name,x,j in dock['stack']]
    for name,x,j,flip in groups:
        s.rear_unit(name,x,base-axis+j*step,flipped=flip,rack_mount=rack)
    if closed:
        covers()
        for side in (-1,1):s.speaker_lead(side)
        s.dc_lead()
        if rack:
            # Separate the supply and two speaker leads as they leave the chassis.
            paths={
              'Supply':[(-65,-21,base),(-65,-30,base),(-72,-51,22),(-86,-60,7),
                        (-126,-65,2.97),(-225,-71,2.97),(-382,-97,3.18)],
              'Speaker -1':[(38.5,-27.5,base-11),(38.5,-27.5,24),(38.5,-31,14),
                           (36,-44,5.2),(27,-78,2.68),(18,-161,2.68),
                           (5,-340,2.71),(-20,-531,2.68)]
            }
            for name,points in paths.items():
                path=bpy.data.objects[name].data.splines[0].bezier_points
                assert len(path)==len(points)
                for vertex,coords in zip(path,points):vertex.co=s.V(coords)
    if closed and not motion:return
    if rack:
        vertical(-110,[('DC 1-5','AMP DC'),('CORE','SPECTRUM'),('SCOPE','VU')])
        vertical(110,[(None,'AMP'),(None,None),('PANEL','PLAYER')])
        if args.shot!='removed':crosspiece()
    else:
        vertical(0,[('DC 1-5','AMP DC'),(None,'AMP'),('CORE','SPECTRUM'),
                    ('SCOPE','VU'),('PANEL','PLAYER')])

def populate():
    if rack:frame_parts()
    if front:
        if rack:
            layout=json.loads((s.project/'hardware/system.json').read_text())['layouts']['rack']
            for j,row in enumerate(reversed(layout)):
                x=-219
                for name in row:
                    s.unit(name,x,base-axis+j*step)
                    x+=220 if name in ('Player','Amp','Power','Vent') else 110
        else:
            s.tower()
    else:rear_assembly()

def room():
    actual=args.set
    args.set='backplane'
    s.studio()
    args.set=actual
    for j in range(25,59):
        box('Acoustic slat',-740+j*33,601,406,21,18,840,black,1.25)
    if rack:
        s.light('Back wall wash',(230,359,319),(564,599,214),352,233,1.66,(.98,.679,.442))
    if not rack:
        dx=170
        solid('Monitor shoe',dx,267,4.2,249,133,8.4,s.lid,2.15)
        solid('Stand',dx,300,136,64,37,259,black,2.12)
        solid('Display',dx,265,182,554,22,311,black,2.24)
        s.plane('Eclipse',dx,253.56,182,541,304.31,1.65,s.monitor)
        s.speaker(-382,.12)
        sp=bpy.data.objects['Monitor']
        sp.location.y=.141
        for ob in sp.children:
            if ob.name.startswith(('Baffle','Walnut')):
                for mod in ob.modifiers:
                    if mod.type=='BEVEL':mod.use_clamp_overlap=True
            if ob.name=='Walnut':
                ob.data.materials[0]=timber('Monitor | oiled walnut')
        # Low-profile keyboard on the open part of the desk.
        keyboard=link('Keys',None,(301,66,0))
        keyboard.rotation_euler.z=-.105
        s.papa=keyboard
        solid('Keyboard base',0,0,5.52,313,118,10,s.lid,2.84)
        for j in range(6):
            for i in range(16):
                if j==0 and i in range(5,10):continue
                wide=6 if j==0 and i==4 else 1
                cx=(i-7.5)*18.64+(wide-1)*9.32
                cy=(j-2.5)*18.64
                solid('Keycap',cx,cy,12.21,17.11+18.64*(wide-1),17.11,5.3,nylon,1.49)
                if wide==1:
                    char=['    ',' ZXCVBNM,./     ',' ASDFGHJKL;     ',' QWERTYUIOP[]   ',' 1234567890-=   ','                '][j][i:i+1]
                    if i==0:char=['Ctrl','Shift','Caps','Tab','~','Esc'][j]
                    if j==5 and 0<i<=12:char='F'+str(i)
                    if j==0 and i in (1,2,3):char=('Fn','Alt','Opt')[i-1]
                    if char.strip():
                        txt=label(char,cx,cy,14.91,2.23 if len(char)>1 else 2.9,ash)
                        txt.rotation_euler.x=0
        s.papa=None
        s.light('Side lamp',(400,179,290),(224,201,55),229,245,.43,(.46,.615,1))
    s.light('Window',(72,-466,398),(0,14,91),391,303,.62,(1,.954,.874))
    s.light('Shelf spill',(451,499,211),(183,615,179),280,312,.52,(.92,.712,.50))

def view():
    camera=link('View',bpy.data.cameras.new('View'))
    S.camera=camera
    camera.data.clip_start=.002
    camera.data.clip_end=20
    camera.data.dof.aperture_blades=9
    if motion:return
    set_frame(int(args.frames))
    if rack:
        if args.shot=='detail':
            s.position(camera,(-239,-364,229),(-47,-9,top-10),(-90,-14,top),62,19)
        else:
            s.position(camera,(-308,-955,305),(0,20,mid+3),(0,-7,mid),56,22)
    else:
        if args.shot=='detail':
            s.position(camera,(109,-319,214),(0,-12,148),(0,-9,145),68,20)
        else:
            s.position(camera,(314,-832,308),(0,10,mid-1),(0,-8,mid+8),57,10)

def set_frame(i):
    S.frame_set(i+1)
    for ch,o in s.needles:o.rotation_euler.y=1.28*(s.clock[i][int(ch=='R')]-.71)

def movement():
    """Same boards and external leads throughout. Seat the covers along Y."""
    a,b=map(int,args.frames.split(':'))
    S.render.image_settings.file_format='JPEG'
    S.render.image_settings.quality=99
    def ease(v):
        u=min(1,max(0,v))
        return u*u*u*(10+u*(6*u-15))
    for i in range(a,b,args.step):
        set_frame(i)
        t=(i-a)/(b-a-1)
        u=ease(.13+.74*t)
        if rack:
            if front:
                s.position(S.camera,(-214+236*u,-969+37*u,245-78*u),(0,12,mid-34),(0,-7,mid),56,17)
            else:
                s.position(S.camera,(-326+165*u,-920+6*u,254-70*u),(0,12,mid-31),(0,-7,mid),56,21)
        else:
            s.position(S.camera,(162-93*u,-868+41*u,286-49*u),(-131,8,mid+2),(0,-15,mid),57,11)
        if closed:
            # Approach from above, clear of the board stack, then push home.
            z=(281 if rack else 393)*(1-ease((t-.19)/(.29 if rack else .38)))
            y=-52*(1-ease((t-(.48 if rack else .57))/.16))
            cover_groups['sleeve'].location=s.V((0,y,z))
            if rack:
                z=205*(1-ease((t-.47)/.22))
                y=-67*(1-ease((t-.69)/.14))
                cover_groups['bridge'].location=s.V((0,y,z))
        S.render.filepath=str((s.out/f'{args.set}-{i:04d}.jpg').resolve())
        bpy.ops.render.render(write_still=True)
        print('Frame',i,flush=True)

def main():
    with (s.root/'long/clock.csv').open() as f:
        s.clock=[(float(r['x']),float(r['y'])) for r in csv.DictReader(f)]
    populate()
    room()
    view()
    if motion:return movement()
    filename=s.out/(args.set+'-'+args.shot)
    if args.save:bpy.ops.wm.save_as_mainfile(filepath=str(filename.resolve())+'.blend',relative_remap=True)
    S.render.image_settings.compression=62
    S.render.filepath=str(filename.resolve())+'.png'
    bpy.ops.render.render(write_still=True)
    if args.width>=1800:
        S.render.image_settings.file_format='JPEG'
        S.render.image_settings.quality=95
        bpy.data.images['Render Result'].save_render(str(filename.resolve())+'.jpg',scene=S)
    print('Saved',S.render.filepath,flush=True)

if __name__=='__main__':main()
