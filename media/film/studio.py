"""Unda22 studio: dimensions in mm, real scale, camera facing +Y."""
from pathlib import Path
import json
import bpy,math,os,time,csv,random,argparse
import numpy as np
from math import pi,cos,sin,radians
from mathutils import Vector
import mapbox_earcut as ec
media=Path(__file__).resolve().parent
project=media.parents[1]
root=Path(os.getenv('UNDA_RENDER_WORK',str(media))).resolve()
assets=media/'assets'
standard=project/'design/industrial/series-a.json'
uc=json.loads((standard.parent/'u-case-1.json').read_text(encoding='utf-8'))
parts=project/'manufacturing/u-case'
H,D=uc['height'],uc['depth']
E=uc['ends']
axis=20.5
floor=axis-H/2
assert H==44.2 and D==160 and E['thickness']==3 and E['recess']==1.8
id22=json.loads(standard.read_text(encoding='utf-8'))
P=id22["panel"];K=id22["dial"];B=id22["button"];J=id22['phones'];G=id22['glass']
centers=P['controlX'];pitch=P['pitch']
btnR=B['diameter']/2;btnhole=B['pocketDiameter']/2;kr=K['gripDiameter']/2
assert K['id']=='K01' and B['id']=='B01' and 2*G['reveal']+G['width']==P['width']
assert G['reveal']*2+G['height']==P['height']==2*P['axis']
os.chdir(root)
parser=argparse.ArgumentParser()
parser.add_argument('--set',default='desk')
parser.add_argument('--frames',default='936')
parser.add_argument('--width',type=int,default=1440)
parser.add_argument('--samples',type=int,default=18)
parser.add_argument('--folder',default='proof')
parser.add_argument('--quality',default='OPTIX')
parser.add_argument('--save',action='store_true')
parser.add_argument('--shot',default='default')
parser.add_argument('--offset',type=int,default=720)
parser.add_argument('--step',type=int,default=1)
args=parser.parse_args()
out=Path(args.folder);out.mkdir(exist_ok=True,parents=True)
t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.unit_settings.system='METRIC'
S.render.engine='CYCLES';S.cycles.device='GPU'
opts=bpy.context.preferences.addons['cycles'].preferences
opts.compute_device_type='OPTIX';opts.refresh_devices()
for d in opts.devices: d.use=d.type=='OPTIX'
S.cycles.samples=args.samples;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2
S.cycles.glossy_bounces=3;S.cycles.transparent_max_bounces=6;S.cycles.transmission_bounces=4
S.cycles.sample_clamp_indirect=3;S.cycles.use_denoising=True;S.cycles.denoiser=args.quality
S.cycles.use_animated_seed=False;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.055 if args.samples<32 else .009
S.render.use_persistent_data=True
S.render.resolution_x=args.width;S.render.resolution_y=round(args.width*9/16);S.render.resolution_percentage=100
S.render.fps=30;S.frame_start=1;S.frame_end=4320
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=10;S.render.image_settings.color_mode='RGB'
S.render.film_transparent=False
if Path(args.folder).name in ('film','revfilm','moving') and args.shot!='vu':S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=99
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=0
S.render.filter_size=1.12
V=lambda p:Vector(p)*.001
def n(tree,typ):
    return tree.nodes.new('ShaderNode'+typ)
def wire(tree,a,b):
    tree.links.new(a,b)
def load(f):
    loc=(root/'long'/f) if f.endswith('.mp4') else (assets/f)
    return bpy.data.images.load(str(loc.resolve()),check_existing=True)
def init_surface(key,color,metal=0,r=.4):
    m=bpy.data.materials.new(key);m.use_nodes=True
    t=m.node_tree
    b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=r
    return m,t,b
def matte(key,c,met=0,r=.4):return init_surface(key,c,met,r)[0]
def lamp(key,c,level=1):
    m,t,b=init_surface(key,(.004,.004,.004),0,.6)
    b.inputs['Emission Color'].default_value=(*c,1)
    b.inputs['Emission Strength'].default_value=level
    b.inputs['Specular IOR Level'].default_value=.07
    m.cycles.emission_sampling='NONE'
    return m
def brushed(name,c,rough=.34,strength=.085,scale=(50,8700,12500),anis=.36):
    m,t,b=init_surface(name,c,1,rough)
    b.inputs['Anisotropic'].default_value=anis
    tc=n(t,'TexCoord');stretch=n(t,'VectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=scale
    wire(t,tc.outputs['Object'],stretch.inputs[0])
    noise=n(t,'TexNoise');wire(t,stretch.outputs[0],noise.inputs[0]);noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2.0
    rg=n(t,'MapRange');rg.inputs['To Min'].default_value=rough-.115;rg.inputs['To Max'].default_value=rough+.105
    wire(t,noise.outputs['Fac'],rg.inputs['Value']);wire(t,rg.outputs[0],b.inputs['Roughness'])
    bp=n(t,'Bump');bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=.000045
    wire(t,noise.outputs['Fac'],bp.inputs['Height']);wire(t,bp.outputs['Normal'],b.inputs['Normal'])
    return m
def walnut(key,smoked=True):
    name='smoked_walnut_veneer' if smoked else 'black_walnut_veneer_01'
    m,t,b=init_surface(key,(.1,.05,.032),0,.35)
    coord=n(t,'TexCoord');sw=n(t,'Mapping')
    wire(t,coord.outputs['Object'],sw.inputs['Vector'])
    sw.inputs['Scale'].default_value=(1.93,1.93,1.93)
    sw.inputs['Rotation'].default_value=(0,0,0)
    sw.inputs['Location'].default_value=(.385,.523,0)
    def mattex(k):
        tex=n(t,'TexImage');tex.image=load(name+'_'+k+'.jpg')
        if 'diff' not in k:tex.image.colorspace_settings.name='Non-Color'
        wire(t,sw.outputs[0],tex.inputs[0]);return tex.outputs[0]
    al=mattex('diff_4k');mix=n(t,'MixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    wire(t,al,mix.inputs[1]);mix.inputs[2].default_value=(.125,.086,.059,1) if smoked else (.6,.47,.39,1)
    wire(t,mix.outputs[0],b.inputs['Base Color'])
    rough=n(t,'MapRange');rough.inputs['To Min'].default_value=.14;rough.inputs['To Max'].default_value=.45
    wire(t,mattex('rough_2k'),rough.inputs['Value']);wire(t,rough.outputs[0],b.inputs['Roughness'])
    norm=n(t,'NormalMap');norm.space='OBJECT';norm.inputs['Strength'].default_value=.32
    wire(t,mattex('nor_gl_4k'),norm.inputs[1]);wire(t,norm.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.081;b.inputs['Coat Roughness'].default_value=.33
    return m
def display(key,src,lum):
    m,t,b=init_surface(key,(.00033,.00042,.00072),.0,.075)
    tex=n(t,'TexImage');tex.image=load(src)
    tex.image_user.frame_start=1;tex.image_user.frame_duration=4320;tex.image_user.frame_offset=0
    tex.image_user.use_auto_refresh=True;tex.extension='EXTEND'
    wire(t,tex.outputs[0],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=lum;b.inputs['Specular IOR Level'].default_value=.061
    m.cycles.emission_sampling='NONE'
    return m
def coverglass():
    m=bpy.data.materials.new('AR optical glass');m.use_nodes=True;t=m.node_tree
    tr=n(t,'BsdfTransparent');tr.inputs[0].default_value=(.967,.981,.978,1)
    bs=n(t,'BsdfAnisotropic');bs.inputs['Roughness'].default_value=.085
    bs.inputs[0].default_value=(.66,.78,.87,1)
    mix=n(t,'MixShader');mix.inputs[0].default_value=.008
    wire(t,tr.outputs[0],mix.inputs[1]);wire(t,bs.outputs[0],mix.inputs[2])
    wire(t,mix.outputs[0],t.nodes['Material Output'].inputs['Surface'])
    return m
def powder(name,color,rough=.55):
    mat,t,b=init_surface(name,color,0,rough)
    coord=n(t,'TexCoord')
    grain=n(t,'TexNoise')
    grain.inputs['Scale'].default_value=9200
    grain.inputs['Detail'].default_value=2.4
    wire(t,coord.outputs['Object'],grain.inputs['Vector'])
    relief=n(t,'Bump')
    relief.inputs['Distance'].default_value=.000025
    relief.inputs['Strength'].default_value=.245
    wire(t,grain.outputs['Fac'],relief.inputs['Height'])
    wire(t,relief.outputs['Normal'],b.inputs['Normal'])
    gain=n(t,'MapRange')
    gain.inputs['To Min'].default_value=rough-.10
    gain.inputs['To Max'].default_value=rough+.09
    wire(t,grain.outputs['Fac'],gain.inputs[0])
    wire(t,gain.outputs[0],b.inputs['Roughness'])
    return mat

cap_print=powder('K01 and B01 | graphite PA12',(.025,.028,.031),.48)
lid=brushed('Graphite support',(.103,.105,.114),.309,.065,(47,10450,10360),.16)
extrusion=brushed('6063 T6 | satin anodized rail',(.50,.513,.536),.32,.083,(12100,29,11590),.27)
cover=brushed('Cover sheet | satin',(.48,.495,.51),.338,.069,(13500,40,11093),.24)
collar=powder('Printed limestone PA12',(.527,.515,.476),.55)
nylon=powder('Printed graphite PA12',(.057,.059,.062),.59)
black=brushed('Black anodized',(.046,.045,.047),.294,.10,(11240,45,11300),.18)
gun=matte('Black nickel',(.097,.099,.108),1,.223)
brass=matte('Jack gold',(.93,.47,.12),1,.205)
rubber=matte('Isolation rubber',(.009,.009,.0105),0,.66)
shadow=matte('Recess',(.002,.0023,.003),0,.83)
printBlack=matte('Letterpress',(.009,.009,.009),0,.6)
ivory=matte('Button ink',(.7,.733,.742),.2,.41)
glaze=coverglass()
amber=lamp('Amber LED',(1,.34,.049),4.3)
led=lamp('LED',(1,.64,.28),3.7)
ep=display('Player | Blue Hour','eclipse.mp4',2.25)
bars=display('Spectrum | 24 bands','spectrum.mp4',2.1)
trace=display('Scope | Left, right and XY','scope.mp4',2.38)
monitor=display('Display | Blue Hour','stage.mp4',.57)
deskMat=walnut('Smoked walnut')
blackwood=walnut('Furniture walnut',False)
papa=None
def link(key,data,loc=(0,0,0),mat=None):
    o=bpy.data.objects.new(key,data);S.collection.objects.link(o);o.location=V(loc)
    if mat is not None:o.data.materials.append(mat)
    if papa is not None:o.parent=papa
    return o
def mesh(name,vs,faces,m,loc=(0,0,0),smooth=False,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata([(x/1000,y/1000,z/1000) for x,y,z in vs],[],faces);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(faces))
    if uv is not None:
        layer=me.uv_layers.new()
        for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
    return link(name,me,loc,m)
def rr(x,z,w,h,r=0,k=6):
    if r<=0:return [(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)]
    r=min(r,w*.4998,h*.4998)
    return [(cx+r*cos((j+i/k)*pi/2),cz+r*sin((j+i/k)*pi/2)) for j,(cx,cz) in enumerate([(x+w/2-r,z+h/2-r),(x-w/2+r,z+h/2-r),(x-w/2+r,z-h/2+r),(x+w/2-r,z-h/2+r)]) for i in range(k+1)]
def circle(x,z,r,k=96):return [(x+r*cos(2*pi*i/k),z+r*sin(2*pi*i/k)) for i in range(k)]
def cap(name,pts,y,m,loc=(0,0,0)):
    return mesh(name,[(x,y,z) for x,z in pts],[tuple(range(len(pts)))],m,loc)
def chamfer(o,r,segments=3):
    if r:
        mod=o.modifiers.new('Machined edge','BEVEL');mod.width=r*.001;mod.segments=segments;mod.harden_normals=True;mod.use_clamp_overlap=False;mod.limit_method='ANGLE';mod.angle_limit=.345
        wn=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');wn.keep_sharp=True
    return o
def panel(name,outer,y,depth,m,pockets=(),rad=0,loc=(0,0,0)):
    # Faces are cut from a plate so glass, switches and ventilation slots have real walls.
    paths=[outer]+[p[::-1] for p in pockets];pts=sum(paths,[])
    ends=np.cumsum([len(p) for p in paths],dtype='uint32')
    faces=ec.triangulate_float64(np.array(pts,np.float64),ends).reshape(-1,3).tolist()
    N=len(pts);vs=[(x,py,z) for py in (y,y+depth) for x,z in pts]
    faces += [[N+c,N+b,N+a] for a,b,c in faces]
    base=0
    for path in paths:
        for j in range(len(path)):
            i=base+j;k=base+(j+1)%len(path)
            faces.append((i,N+i,N+k,k))
        base+=len(path)
    return chamfer(mesh(name,vs,faces,m,loc),rad)
def box(name,x,y,z,w,d,h,m,r=0,rounding=0):
    return panel(name,rr(0,0,w,h,rounding),-d/2,d,m,(),r,(x,y,z))
def revol(name,x,z,profile,m,facets=96,smooth=True,flute=0):
    # Lathed front controls, positive sweep from the back to the face.
    vs=[];faces=[]
    for y,r in profile:
        for k in range(facets):
            a=k*2*pi/facets;rrr=r-(flute if k%2 else 0)
            vs.append((rrr*cos(a),y,rrr*sin(a)))
    for j in range(len(profile)-1):
        for k in range(facets):
            u=facets*j+k;v=facets*j+(k+1)%facets
            faces.append((u,v,v+facets,u+facets))
    return mesh(name,vs,faces,m,(x,0,z),smooth)
def cyl(name,x,y,z,r,d,m,edge=.035,vertical=False,segments=96):
    verts=[(r*cos(i*2*pi/segments),yp,r*sin(i*2*pi/segments)) for yp in (-d/2,d/2) for i in range(segments)]
    side=[(i,i+segments,segments+(i+1)%segments,(i+1)%segments) for i in range(segments)]
    ob=mesh(name,verts,side+[tuple(range(segments)),tuple(reversed(range(segments,2*segments)))],m,(x,y,z))
    for f in list(ob.data.polygons)[:-2]:f.use_smooth=True
    if vertical:ob.rotation_euler.x=pi/2
    return chamfer(ob,edge)
def plane(name,x,y,z,w,h,r,m):
    pts=rr(0,0,w,h,r,10)
    return mesh(name,[(px,0,pz) for px,pz in pts],[tuple(range(len(pts)))],m,(x,y,z),uv=[(px/w+.5,pz/h+.5) for px,pz in pts])
def tube(name,pts,width,m,poly=False,seal=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=width*.0005;c.bevel_resolution=3;c.resolution_u=18;c.use_fill_caps=True
    s=c.splines.new('POLY' if poly else 'BEZIER')
    points=s.points if poly else s.bezier_points
    points.add(len(pts)-1)
    for a,p in zip(points,pts):
        if poly:a.co=(*V(p),1)
        else:a.co=V(p);a.handle_left_type=a.handle_right_type='AUTO'
    s.use_cyclic_u=seal
    return link(name,c,(0,0,0),m)
def line(x1,z1,x2,z2,y,d,m):
    return tube('Stroke',[(x1,y,z1),(x2,y,z2)],d,m,True)
fonts={}
def label(txt,x,y,z,sz,m=printBlack,face='segoeuib',space=1.04,angle=0):
    if face not in fonts:fonts[face]=bpy.data.fonts.load('C:/Windows/Fonts/'+face+'.ttf')
    c=bpy.data.curves.new('Engraving','FONT');c.dimensions='2D';c.fill_mode='BOTH'
    c.body=txt;c.align_x='CENTER';c.align_y='CENTER';c.size=sz*.00153;c.space_character=space;c.font=fonts[face];c.resolution_u=5
    o=link(txt,c,(x,y,z),m);o.rotation_euler=(pi/2,-angle,0)
    return o

def taper(name,x,z,y,w,h,d,mat=shadow):
    p=[(x-w/2,z),(x+w/2,z),(x+d/2,z+h),(x-d/2,z+h)]
    return mesh(name,[(px-x,0,pz-z) for px,pz in p],[(0,1,2,3)],mat,(x,y,z))
def backlit():
    m,t,b=init_surface('Illuminated ivory scales',(.045,.031,.012),0,.77)
    uv=n(t,'TexCoord')
    ds=n(t,'VectorMath');ds.operation='DISTANCE';ds.inputs[1].default_value=(.5,.57,0)
    wire(t,uv.outputs['UV'],ds.inputs[0]);ramp=n(t,'ValToRGB')
    e=ramp.color_ramp.elements;e[0].position=.11;e[0].color=(1,.626,.238,1)
    e[1].position=.74;e[1].color=(.04,.012,.002,1);e.new(.46).color=(.84,.34,.052,1);e.new(.59).color=(.46,.163,.021,1)
    wire(t,ds.outputs['Value'],ramp.inputs[0]);wire(t,ramp.outputs[0],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=1.64
    if args.set=='assembly':
        b.inputs['Emission Strength'].default_value=.0
        b.inputs['Base Color'].default_value=(.644,.57,.424,1)
    m.cycles.emission_sampling='NONE';return m
ivface=backlit()
red=lamp('VU overload ink',(.42,.004,.003),1)
needles=[];readout=[];barmark=None
def face(x,channel):
    piv=6.3; plane('Warm card '+channel,x,3.86,20.5,46.1,30.2,1,ivface)
    def point(v,r):
        a=1.28*(v-.71)
        return x+sin(a)*r,piv+cos(a)*r
    def arc(a,b,r,weight,mat):
        pts=[point(v,r) for v in np.linspace(a,b,78)]
        tube('Scale',[(px,3.719,pz) for px,pz in pts],weight,mat,True)
    arc(.012,.997,18.5,.235,printBlack);arc(1,1.408,18.5,.8,red);arc(.012,1.408,16.92,.098,printBlack)
    for j in range(29):
        v=j/20
        if v>.95:continue
        line(*point(v,18.49),*point(v,18.02 if j%2 else 17.73),3.72,.11,printBlack)
    for db in [-20,-10,-7,-5,-3,-2,-1,0,1,2,3]:
        v=10**(db/20);a=1.28*(v-.71)
        ink=printBlack if db<=0 else red
        line(*point(v,18.11),*point(v,20.41 if db==0 else 19.93),3.70,.176 if db else .25,ink)
        label(('+' if db>0 else '')+str(db),point(v,21.55)[0],3.68,point(v,21.55)[1],2.02 if abs(db)<10 else 1.94,ink,'segoeuib',.93,-a)
    label("VU",x,3.68,17.47,3.5,printBlack,'segoeuib')
    label(channel,x-18.7,3.68,10.14,2.45,printBlack,'segoeuib')
    nd=taper('Moving needle '+channel,x,piv,2.17,.49,20.1,.131,shadow)
    needles.append((channel,nd))
    panel('Dial inner mask',rr(x,20.5,46.2,30.3,.7),2.39,1.24,gun,[rr(x,20.5,44.6,28.5,.84)],.09)
    cyl('Meter bearing',x,1.875,piv,4.1,.55,gun,.25);cyl('Pivot',x,1.57,piv,3.58,.27,black,.08)
    cyl('Zero setting',x,1.38,piv,1.41,.22,gun,.066)
    line(x-.88,piv-.32,x+.88,piv+.32,1.23,.27,shadow)
def displayRim(x,w,src=None):
    z=20.5
    panel('Black bezel',rr(x,z,w,31,1.2),.10,1.33,gun,[rr(x,z,w-2,29,.58)],.145)
    panel('Window recess',rr(x,z,w-.38,30.56,1),1.38,2.8,shadow,[rr(x,z,w-1.95,28.96,.55)],.085)
    if src:plane('Active picture',x,.89,z,w-1.87,29.13,.6,src)
    if not src:plane('Glass',x,.32,z,w-1.88,29.12,.57,glaze)
def knob(x):
    global barmark
    z=P['axis']
    grip=printed('Printed K01','controls/K01',x,-K['backClearance'],z,cap_print)
    grip.rotation_euler.y=.74
    barmark=tube('Inlaid index',[(0,0,K['markFrom']),(0,0,K['markTo'])],K['indexWidth']*.81,ivory,True);barmark.location=V((x,-12.72,z));barmark.rotation_euler.y=.74
    label("LEVEL",x,-.018,3.49,1.74,space=1.08)
def push(x,icon):
    assert icon in B['legends']
    r=btnR;z=P['axis']
    cyl('Push recess',x,.52,z,btnhole,1.08,shadow,.16)
    printed('Printed B01','controls/B01',x,E['thickness']+B['flangeThickness'],z,cap_print)
    if icon=='PLAY':
        cap('Play triangle',[(x-1.04,z-1.49),(x+1.58,z),(x-1.04,z+1.49)],-2.26,ivory)
    if icon=='STAY':
        for j in [-1,1]:line(x+j*.86,z-1.31,x+j*.86,z+1.31,-2.265,.47,ivory)
    if icon=='MOVE':
        cap('Next triangle',[(x-1.48,z-1.48),(x+.96,z),(x-1.48,z+1.48)],-2.27,ivory)
        line(x+1.37,z-1.42,x+1.37,z+1.42,-2.28,.38,ivory)
    if icon=='MUTE':
        cap('Mute',[(x-2,z-.63),(x-1.32,z-.63),(x-.38,z-1.46),(x-.38,z+1.46),(x-1.32,z+.63),(x-2,z+.63)],-2.27,ivory)
        for j in [-1,1]:line(x+.49,z+j*.75,x+1.99,z-j*.75,-2.277,.38,ivory)
    if icon=='POWER':
        line(x,z,x,z+2.16,-2.29,.41,ivory)
        tube('Power',[(x+1.68*sin(a),-2.29,z+1.68*cos(a)) for a in np.linspace(.54,2*pi-.54,42)],.406,ivory,True)
    label(icon,x,-.025,P['labelFromBottom'],2.25,space=1.065)
nickel=matte('Satin nickel',(.648,.62,.586),1,.215)
nickelB=matte('Broached nickel',(.548,.535,.513),1,.28)
chromed=matte('Chamfer highlight',(.776,.755,.732),1,.155)
def jack(x=13,z=20.5):
    # REAN NYS230. 3/8-32 x 7 threaded barrel, Ø6.4 bore. 3 mm printed panel.
    revol('NYS230 • steel washer',x,z,[(.025,7.61),(-.06,7.75),(-.43,7.75),(-.55,7.63),(-.55,4.95),(-.5,4.86),(.025,4.86)],nickel,168)
    revol('Dished washer edge',x,z,[(-.525,7.70),(-.565,7.55),(-.565,7.39)],chromed,144)
    # Hexagonal locking nut, planar wrench flats, circular threaded bore.
    nut=panel('NYS230 • 12.7 AF',[(7.33235*cos(.142+pi*k/3),7.33235*sin(.142+pi*k/3)) for k in range(6)],-3.038,2.49,nickelB,[circle(0,0,4.78)],.176,(x,0,z))
    revol('Bore chamfer',x,z,[(-3.02,5.50),(-3.055,5.31),(-3.033,5.19),(-2.78,4.75)],chromed,168)
    revol('Sleeve',x,z,[(2.48,4.383),(-4.27,4.383),(-4.46,4.26),(-4.5,4.18),(-4.5,3.58),(-4.45,3.50),(-4.19,3.22),(-4.08,3.2),(10.88,3.2)],nickel,180)
    revol('Inside wall',x,z,[(-2.97,3.211),(7.9,3.2),(10.3,3.29)],gun,120)
    revol('Lip',x,z,[(-4.51,3.59),(-4.23,3.24),(-4.035,3.2)],chromed,180)
    cyl('Spring chamber',x,12,z,4.4,1,shadow,.05)
    for a in range(3):
        p=.63+a*2*pi/3
        line(x+2.54*cos(p),z+2.54*sin(p),x+3.33*cos(p),z+3.33*sin(p),8.25,.51,gun)
    # Helical thread. Crests on exposed length with a runout at the opening.
    vs=[];fs=[];steps=462
    for k in range(steps+1):
        a=k*pi*2/152;y=-4.17+.79375*k/152
        for dy,r in [(-.366,4.35),(-.06,4.7625),(.024,4.7625),(.359,4.35)]:
            vs.append((x+r*cos(a),y+dy,z+r*sin(a)))
        if k:
            for j in range(3):
                q=4*k+j;fs.append((q-4,q,q+1,q-3))
    mesh('3-8 UNF',vs,fs,nickel)
    label('PHONES',x,-.018,9.24,2.22,space=1.08)
def cable(x=13,z=20.5):
    revol('6.35 mm TRS plug',x,z,[(2,3.175),(-4.51,3.175),(-4.55,4.755),(-5.25,4.755),(-5.41,5.12),(-6.58,5.12)],chromed,128)
    revol('Headphone plug',x,z,[(-6.11,4.8),(-6.25,5.45),(-7.1,5.91),(-8.34,5.91),(-8.9,5.64),(-9.8,5.64),(-10,5.9),(-28,5.9),(-29,5.02),(-30,3.95),(-32,3.85),(-32.1,2.1)],black,120)
    cyl('Plug collar',x,-9.19,z,5.82,.9,nickel,.08)
    revol('Plug knurl',x,z,[(-11,5.85),(-11.26,6.23),(-24,6.23),(-24.37,5.78)],gun,240,False,.27)
    for i in range(6):cyl('Strain relief',x,-33-i*1.5,z,3.47-i*.19,1.27,rubber,.19)
    tube('Headphone cable',[(x,-27,z),(x,-51,z-.06),(x-7,-79,11),(x-50,-117,-1.31),(x-164,-140,-1.31),(x-269,-98,-1.31),(x-352,-77,5)],4.19,rubber)
fit_meshes={}
def printed(key,file,x,y,z,m,flat=False):
    # The published STLs sit flat, with minima at (0,0,0). Center in the bed
    # plane, then fold about X. The part's bed side is its mounting datum.
    if file not in fit_meshes:
        bpy.ops.wm.stl_import(filepath=str(parts/(file+'.stl')),global_scale=.001)
        obj=bpy.context.object
        data=obj.data
        data.transform(obj.matrix_world)
        points=np.empty(len(data.vertices)*3,dtype=np.float32)
        data.vertices.foreach_get("co",points)
        dims=points.reshape(-1,3).max(axis=0)*1000
        data.transform(__import__('mathutils').Matrix.Translation(V((-dims[0]/2,-dims[1]/2,0))))
        bpy.data.objects.remove(obj,do_unlink=True)
        data.materials.append(m)
        fit_meshes[file]=data
    obj=link(key,fit_meshes[file],(x,y,z))
    if not flat:obj.rotation_euler.x=pi/2
    return obj

def rails(w,base=0,open_top=False):
    # A visual reconstruction of LB drawing 231. Undimensioned flanks and
    # screw channel details are illustrative. Never machine from this model.
    low=[(0,3.5),(.10,2.68),(.46,1.79),(1.02,1.02),(1.8,.44),(2.72,.10),(3.5,0),
         (5.23,1.35),(6.9,1.35),(8.3,0),(11,0),(11,.85),(8.38,.85),(8.38,3.03),
         (16.5,3.03),(16.5,4.10),(7.85,4.10),(7.1,3.05),(5.6,3.05),(5.6,5.6),
         (3.55,5.6),(3.55,7.45),(5.6,7.45),(5.6,8.45),(3.55,8.45),(3.55,10.45),
         (5.6,10.45),(5.6,11.55),(3.55,11.55),(3.55,14.55)]
    for i in range(3):
        z=14.55+i*3.10
        low.extend([(1.56,z),(1.56,z+2),(3.55,z+2),(3.55,z+3.1)])
    # The middle slot bridges the two symmetrical halves.
    low=low[:-3]
    ext=[(0,3.5),(0,6.4),(.43,6.4),(1.43,5.4),(2,5.4),(2,13.6),(1.43,13.6),(.43,12.6),(0,12.6)]
    path=low+[(x,H-z) for x,z in reversed(low)]+[(x,H-z) for x,z in ext[1:]]+ext[:0:-1]
    for sign,origin in ((1,base),(-1,base+w)):
        def transform(points):
            return [(origin+sign*x,floor+z) for x,z in (points if sign>0 else points[::-1])]
        panel('U-Case 1 | 160 mm side extrusion',transform(path),3,D,extrusion,
            [transform(circle(3.5,z,1.4,40)) for z in (3.5,H-3.5)],.077)
    for z in ((1.94,) if open_top else (1.94,H-1.94)):
        box('Slide-in sheet',base+w/2,3+D/2,floor+z,w-uc['body']['coverReduction'],D,2,cover,.085)

def ends(name,w,rear=False):
    group='paired' if name=='Player' else '2-bay' if w>108 else '1-bay'
    if name=='Vent' and not rear:
        panel('Printed blanking panel',rr(w/2,axis,w-.4,H-.6,2),-1.8,4.8,nylon,
              [rr(8+j*3.95,axis,1.61,19,.79) for j in range(52)],.125)
    else:
        file='rear-blank' if rear else name+'-front'
        obj=printed(name+' | '+file,group+'/'+file,w/2,3+(D if rear else 0),axis,collar)
        if rear:obj.rotation_euler.z=pi
    if rear:return
    d=E['screwOffset']
    cols=[d,w-d]+([108-d,pitch+d] if group=='paired' else [])
    for x in cols:
        for z in [floor+d,floor+H-d]:
            # Low-profile metal screw in a raised 6.4 mm printed pad.
            revol('Black fixing',x,z,[(-1.79,1.65),(-1.83,2.66),(-1.97,2.8),(-2.48,2.76),(-2.83,2.44),(-2.99,1.96),(-3.03,1.15)],gun)
            cyl('Hex drive',x,-2.98,z,1.21,.08,shadow,0,False,6)

def pads(w):
    for x in (19,w-19):
        for y in (21,D-14):
            cyl('Desk pad',x,y,floor-1.25,7.6,4.4,rubber,.35,True,64)
            cyl('Pad retainer',x,y,floor+.1,7.66,.72,gun,.12,True,64)

def enclosure(name,w,Zstack):
    ends(name,w)
    if args.set=='assembly':return
    if name=='Player':
        rails(108)
        rails(108,pitch)
    else:rails(w)
    ends(name,w,True)
    if name in ('Amp','Vent'):
        box('Baffle',w/2,16,axis,w-12,1.2,34,shadow,.21)
    if args.set!='rack':pads(w)
def unit(name,X,Z,plug=False):
    global papa
    if args.set!='rack':
        row=round((Z-3.45)/uc['rackPitch'])
        Z=3.45-floor+row*(H+3.45)
    papa=link(name,None,(X,0,Z));w=218 if name in ('Player','Amp','Power','Vent') else 108
    enclosure(name,w,Z)
    if name=='Player':
        displayRim(54,98,ep)
        for x,key in zip(centers[:3],id22['controls']['player'][:3]):push(pitch+x,key.split()[1])
        knob(pitch+centers[3])
    if name=='Core':
        jack(centers[0]);push(centers[1],'MUTE');knob(centers[3])
        panel('OLED bezel',rr(54.5,20.5,24.98,12.98,1),.05,1,gun,[rr(54.5,20.5,23.9,11.9,.58)],.105)
        plane('OLED',54.5,.9,20.5,24.2,12.4,.6,shadow)
        plane('Lens',54.5,.25,20.5,24.2,12.4,.6,glaze)
        readout.append(label('−18 dB',54.5,.68,20.5,4.55,amber,'consola'))
        if plug:cable()
    if name=='VU':
        for x,ch in zip((28.5,79.5),'LR'):displayRim(x,47);face(x,ch)
    if name=='Scope':displayRim(54,98,trace)
    if name=='Spectrum':displayRim(54,98,bars)
    if name=='Amp':
        label('STEREO POWER AMPLIFIER',37.5,-.05,20.5,4)
        for x,ch in zip((77,90),'LR'):
            label(ch,x,-.03,25.6,3.5);cyl('Signal',x,-.01,axis,1.48,.35,shadow);cyl('Indicator',x,-.19,axis,1.24,.18,led)
    if name=='Power':
        push(centers[0],'POWER')
        label("DC",64,-.01,20.5,4.5)
        for j in range(6):
            x=84+10*j
            cyl('Lamp seat',x,-.03,20.5,1.68,.41,shadow);cyl('DC channel',x,-.265,20.5,1.1,.13,amber);label(str(j+1),x,-.012,13,2.9)
        label('DC DISTRIBUTION',178,-.04,axis,3.3,space=1.08)
    papa=None
def screw(x,y,z,rad=1.4):
    cyl('Cap screw',x,y,z,rad,rad*.46,gun,.12,False,48)
    cyl('Hex recess',x,y-.242*rad,z,rad*.54,.025,shadow,0,False,6)
def speaker(x,ang=0):
    global papa
    papa=link('Monitor',None,(x,-3,0));papa.rotation_euler.z=ang
    front=matte('Textured black baffle',(.026,.0255,.027),.06,.46)
    paper=matte('Pressed cone',(.065,.064,.062),.18,.46)
    silk=matte('Soft dome',(.024,.023,.022),.19,.39)
    box('Walnut',0,108,151,176,210,294,blackwood,3,7)
    box('Baffle',0,3,151,164,10,282,front,2,5)
    for xx in [-62,62]:
        for y in [28,184]:cyl('Pad',xx,y,2,9,4,rubber,.55,True)
    for z,R in ((235,40.4),(103,69.2)):
        cyl('Seat',0,-2,z,R+1.5,1.6,shadow,.54)
        cyl('Flange',0,-3,z,R,3.1,black,.46,segments=196)
        revol('Trim',0,z,[(-4.5,R-.4),(-4.93,R-.7),(-4.98,R-1.12),(-4.5,R-1.28)],gun,196)
        for theta in np.linspace(0,pi*2,7)[:-1]:
            screw((R-5.15)*cos(theta),-4.53,z+(R-5.15)*sin(theta),1.48 if R<50 else 1.85)
    revol('Waveguide',0,235,[(-4.5,32),(-5,31),(-5.61,28),(-5.83,24),(-5.78,17),(-5.46,14),(-5.2,12.7)],front,140)
    revol('Dome ring',0,235,[(-5.2,14.5),(-5.92,14.1),(-6,13),(-5.33,12)],gun,144)
    revol('Silk dome',0,235,[(-5-9.75*sin(a),12.6*cos(a)) for a in np.linspace(0,pi/2,23)],silk,144)
    revol('Driver gasket',0,103,[(-4.4,60.9),(-6.5,60),(-6.9,59),(-6.9,56.6)],shadow,192)
    revol('Rolled rubber suspension',0,103,[(-6.7-7*sin(a),52+6.6*cos(a)) for a in np.linspace(0,pi,26)],rubber,196)
    revol('Cone',0,103,[(-6.63,45.62),(-6.02,44.3),(-5.8,43),(-5.55,39),(-5.26,33),(-5.01,26),(-4.98,16)],paper,196)
    for r in [18.15,20.9,23.78,26.6,29.5,32.3,35.1,37.9,40.7,43.5]:
        y=-4.98-.00105*(r-16)**2
        revol('Cone contour',0,103,[(y+.08,r+.26),(y-.115,r),(y+.06,r-.24)],paper,160)
    revol('Dust cap',0,103,[(-5-9.5*sin(a),18.55*cos(a)) for a in np.linspace(0,pi/2,28)],silk,192)
    label('Unda22',0,-2.06,22,4.65,gun)
    papa=None
def rack():
    global papa
    box('Frame',0,191,76,482.6,48,133.35,black,1.55,2)
    box('Frame shadow',0,166,76,442,1,133.35,shadow,.55)
    for sign in [-1,1]:
        box('19 inch rack ear',sign*230.76,1.8,76,20.86,4.2,132.4,lid,.52,.91)
        for j in range(3):
            for k in (-15.875,15.875):
                z=76+44.45*(j-1)+k
                box('Slot',sign*232.55,-.4,z,11,1,7.16,shadow,.19,2.4)
                screw(sign*232.55,-1.36,z,4.48)
        for y in [21,180]:cyl('Foot',sign*210,y,4.5,11.2,9,rubber,.54,True)
        box('Side cheek',sign*248.3,101,76,14,218,138,blackwood,1.4,1.9)
    for key,x,j in [('Player',-219,2),('VU',1,2),('Scope',111,2),('Vent',-219,1),('Spectrum',1,1),('Core',111,1),('Amp',-219,0),('Power',1,0)]:
        unit(key,x,11.05+j*44.45)

def tower():
    unit('Power',-109,3.45);unit('Amp',-109,47.90)
    unit('Core',1,92.35);unit('Spectrum',-109,92.35);unit('VU',-109,136.8);unit('Scope',1,136.8)
    unit('Player',-109,181.25)
def roomstudio():
    key=args.set;hall=key=='listening';dorm=key=='dorm';seed='engineer' if key=='bench' else key
    # The projected location is carried by a real floor with ray-traced contact and cast shadows.
    m,t,b=init_surface('Location',(.1,.1,.1),0,.66)
    tex=n(t,'TexImage');tex.image=load(seed+'.png')
    co=n(t,'TexCoord');wire(t,co.outputs['Window'],tex.inputs['Vector']);tex.extension='EXTEND'
    ao=n(t,'AmbientOcclusion');ao.samples=4;ao.inputs['Distance'].default_value=.107 if hall else .057
    wire(t,tex.outputs[0],ao.inputs['Color'])
    wire(t,ao.outputs[0],b.inputs['Base Color']);wire(t,ao.outputs[0],b.inputs['Emission Color'])
    sep=n(t,'SeparateXYZ');wire(t,co.outputs['Window'],sep.inputs[0]);ramp=n(t,'MapRange')
    cy=.325 if hall else (.41 if dorm else .5)
    ramp.inputs[1].default_value=cy-.067;ramp.inputs[2].default_value=cy+.016
    wire(t,sep.outputs[1],ramp.inputs[0])
    screen=n(t,'Emission');screen.inputs[1].default_value=1.03;wire(t,tex.outputs[0],screen.inputs[0])
    mix=n(t,'MixShader');wire(t,ramp.outputs[0],mix.inputs[0]);wire(t,b.outputs[0],mix.inputs[1]);wire(t,screen.outputs[0],mix.inputs[2]);wire(t,mix.outputs[0],t.nodes['Material Output'].inputs[0])
    m.cycles.emission_sampling='NONE'
    b.inputs['Emission Strength'].default_value=.31;b.inputs['Specular IOR Level'].default_value=.04
    room=box('Work surface',0,0,-12,4500,4200,24,m)
    bg,t,b=init_surface('Rear projection',(.0,.0,.0))
    co=n(t,'TexCoord');tex=n(t,'TexImage');tex.image=load(seed+'.png')
    wire(t,co.outputs['Window'],tex.inputs[0]);tex.extension='EXTEND'
    emit=n(t,'Emission');emit.inputs[1].default_value=1.03;wire(t,tex.outputs[0],emit.inputs[0])
    wire(t,emit.outputs[0],t.nodes['Material Output'].inputs[0]);bg.cycles.emission_sampling='NONE'
    screen=plane('Background',0,1230,925,5000,2020,1,bg)
    screen.visible_glossy=False;screen.visible_diffuse=False;screen.visible_shadow=False
    if hall:
        light('Window',(-1080,50,965),(0,0,13),780,1140,29,(1,.89,.772))
        light('Room fill',(850,-670,940),(0,0,110),1420,1100,10,(1,.94,.855))
        light('White card',(-168,-935,252),(0,0,115),390,1020,2,(1,.965,.927))
        light('Desk lamp',(911,203,326),(165,23,152),322,711,4.9,(1,.68,.45))
    else:
        side=1 if not dorm else -1
        light('Window',(side*408,-91,290),(0,0,45),328,466,3.25,(.934,.97,1))
        light('White card',(-41,-540,120),(0,0,43),392,300,.656,(1,.975,.92))
        light('Bounce',(-side*227,-107,315),(0,0,23),192,404,1.19,(1,.793,.563))
        light('Rim',(52,191,307),(0,0,49),435,86,1.78,(.912,.947,1))
def workplace():
    if args.set=='dorm':
        unit('Core',-48,3.45,True)
        for j in range(2):
            tube('Supply' if j else 'USB',[(23-43*j,130,18),(-11-31*j,176,13),(-77,129-j*19,2.35),(-119,99+13*j,2.35),(-164,90,2.35),(-209,83,2.35),(-218,96,3),(-263,102,3)],4.6,rubber)
    if args.set=='engineer':
        for key,x,z in [('VU',-109,47.9),('Spectrum',-109,3.45),('Core',1,3.45),('Scope',1,47.9)]:
            if args.shot=='pair' and key in ('Spectrum','Scope'):continue
            unit(key,x if args.shot!='pair' else -54,z,key=='Core')
    if args.set=='listening':
        tower()
        for j in (-1,1):speaker(420*j,-j*.055)
sections={}
anchors=[]
def circuit():
    global papa
    fit={'coreboard':('Core',80,70,4,4),'powerboard':('Power',152,62,5,5)}.get(args.set,('VU',92,99,5,5))
    name,w,dep,mx,my=fit
    before=set(S.objects)
    bpy.ops.import_scene.gltf(filepath=str(assets/(name+'.glb')),import_pack_images=False)
    placed=list(set(S.objects)-before)
    # Convert the KiCad board coordinate origin (rear left) to the module's front center.
    handle=link(name+' Rev A',None,(-w/2,143.0,7.6))
    for o in placed:
        if o.parent is None:o.parent=handle
        if args.shot=='bare' and len(o.name)<8 and o.name[:1] in 'RCUDJFQ' and any(c.isdigit() for c in o.name):o.hide_render=True
    # Satin finish on the actual mask. Board artwork and placements stay as exported.
    for m in set(m for o in placed if o.type=='MESH' for m in o.data.materials if m):
        node=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if not node:continue
        c=node.inputs['Base Color'].default_value
        if c[1]>.1 and .6>c[1]>1.19*c[0] and c[1]>1.15*c[2]:
            node.inputs['Base Color'].default_value=(.006,.074,.046,1)
            node.inputs['Roughness'].default_value=.344
            if node.inputs['Alpha'].default_value<1:node.inputs['Alpha'].default_value=.85
    for xx in (-w/2+mx,w/2-mx):
        for yy in (143-dep+my,143-my):
            cyl('Spacer',xx,yy,6.34,2.8,2.52,brass,.116,True,6)
            if args.shot!='bare':
                cyl('M3 cap',xx,yy,9.87,2.65,1.33,nickel,.17,True,40)
                cyl('Allen',xx,yy,10.54,1.31,.058,shadow,.02,True,6)
    if name=='VU' and args.shot!='bare':
        colors=[(.007,.007,.009),(.122,.043,.018),(.543,.007,.004),(.67,.105,.006),(.91,.58,.011),(.009,.218,.02),(.01,.024,.43),(.209,.009,.346),(.245,.245,.245),(.875,.845,.81)]
        bands=[matte('Band',color,0,.376) for color in colors]
        with (assets/'placement.csv').open() as f:
            for r in csv.DictReader(f):
                if not r['package'].startswith('R_Axial'):continue
                x=float(r['center_x_mm'])-46;y=143-float(r['center_y_mm'])
                v=round(float(r['value'].rstrip('k'))*1000)
                digs=list(map(int,str(v)[:3]))+[len(str(v))-3,1]
                for u,col in zip((-1.82,-1.12,-.42,.28,1.73),digs):
                    b=cyl('Color band',x+u,y,10.45,1.27,.297,bands[col],.019,False,36);b.rotation_euler.z=pi/2
    if name=='Power':
        # The distribution board uses two VH headers and seven NANO2 fuses without library solids.
        for x,nterm in [(21,3),(40,2)]:
            for j in range(nterm):
                a=x-76-j*3.96
                box('Pin',a,133,11.94,1.16,11.6,1.14,nickel,.11)
                box('Tail',a,128.4,10.51,1.15,1.16,3.57,nickel,.11)
            cx=x-76-(nterm-1)*1.98
            box('VH',cx,131.84,14.23,3.96*nterm+1.35,2.73,9.85,ivory,.31,.44)
            box('VH lock',cx,136.3,18.59,3.96*nterm,.0+7.23,1.34,ivory,.15)
        for x in [21,40,60,79,98,117,136]:
            box('Fuse',x-76,118.5,10.62,2.69,6.1,2.68,ivory,.19,.28)
            for j in [-1,1]:box('End cap',x-76,118.5+2.45*j,10.62,2.74,1.29,2.71,nickel,.13,.29)
def boardview():
    global papa
    papa=link('Assembly',None,(0,0,3.45));circuit();papa=None
def make_meter():
    global papa
    unit('VU',-54,3.45)
    sections['front']=bpy.data.objects['VU']
    for name in ('bottom','roof','board','tray','rear'):
        sections[name]=link('Assembly / '+name,None)
    papa=sections['bottom']
    rails(108,open_top=True)
    pads(108)
    papa=sections['rear']
    ends('VU',108,True)
    papa=sections['roof']
    box('Upper cover',54,3+D/2,floor+H-1.94,91,D,2,cover,.085)
    papa=sections['tray']
    printed('Printed tray','1-bay/VU-tray',54,83,floor+8.65,nylon,True)
    papa=sections['board']
    circuit()
    for obj in sections['board'].children:
        if obj.name.startswith('Spacer'):obj.hide_render=True
    papa=sections['front']
    for x in [28.5,79.5]:
        box('Movement housing',x,13,axis,46.6,18,30.69,black,.53,1.62)
        cyl('Movement',x,25.9,axis,13.29,9.4,gun,.33)
        for d in [-1,1]:cyl('Terminal',x+5*d,31.1,axis,1.55,2.43,brass,.1,False,6)
    papa=None

def animate_meter(t,ease):
    # Motion along the guide axis. Board rests on 4 mm bosses over 1.6 mm rails.
    a=ease(29.15,31.55)
    slide=111*(1-a)
    coverSlide=141*(1-ease(31.37,33.8))
    backSlide=169*(1-ease(32.64,34.79))
    frontSlide=-29*(1-ease(29.6,31.7))
    z=3.45-floor
    for key,o in sections.items():
        if key=='board':
            o.location=V((0,3.5+uc['tray']['boardRear']-143+slide,z+floor+8.65+5.6-7.6))
        else:
            delta={'bottom':0,'front':frontSlide,'roof':coverSlide,'tray':slide,'rear':backSlide}[key]
            o.location=V((-54,delta,z))
    v=ease(29.35,34.8)
    position(cam,(345-171*v,-193-99*v,399-274*v),(0,111-71*v,15+3*v),(0,123-111*v,23),43+13*v,21)
    for ch,o in needles:o.rotation_euler.y=-.876
def bookcase():
    # Clothbound books, paper, shelves and open back allow a free-standing amplifier.
    global papa
    unit('Player',-109,47.9);unit('Amp',-109,3.45)
    box('Back',0,237,134,1030,9,360,blackwood,.54)
    for z in [-10,261]:box('Shelf',0,92,z,1230,316,20,blackwood,1.6)
    rng=random.Random(8233)
    paper=matte('Paper',(.62,.503,.314),.0,.62)
    colors=[(.036,.035,.041),(.24,.223,.201),(.077,.085,.076),(.54,.503,.41),(.11,.09,.068),(.26,.211,.10),(.054,.062,.077),(.18,.034,.018)]
    titles=['THE  ART  OF  SOUND','FORMS','Music Theory','METAL','MODERN   DESIGN','THE  ARCHIVE','COMPOSITION','HARMONY','ANALOG','RECORDS','SOUND   IN   SPACE','DESIGN  NOTES']
    for j in (-1,1):
        at=135
        for k in range(8):
            i=(k+(j+1)*3)%len(titles)
            w=rng.uniform(13,29);d=rng.uniform(131,175);h=rng.uniform(155,221);x=j*(at+w/2);at+=w+.66
            m=matte('Cloth',colors[i%len(colors)],0,.69)
            y=rng.uniform(-9,16)
            box('Binding',x,y+d/2,h/2,w,d,h,m,1.31,1.5)
            box('Text block',x,y+(d+7)/2,h/2,w-3.2,d-6,h-4,paper,.55,.52)
            foil=printBlack if i%8 in (1,3,5) else ivory
            label(titles[i],x,y-.047,h*.604,w*.34,foil,'georgia',1.06,-pi/2)
            label(str(i+1).zfill(2),x,y-.047,21,w*.27,foil,'georgia',1.07)
            for z in (8,10,33):line(x-w*.423,z,x+w*.423,z,y-.043,.41,foil)
def tinystudio():
    if args.set=='power':unit('Power',-109,3.45)
    if args.set=='amp':
        unit('Amp',-48,3.45)
        speaker(-157,.02)

dock=json.loads((standard.parent/'dock.json').read_text(encoding='utf-8'))
ports={}
def rear_unit(name,X,Z,*,flipped=None,rack_mount=False):
    global papa
    papa=link('Rear | '+name,None,(X,0,Z))
    w=218 if name in ('Player','Power','Amp') else 108
    if name=='Player':
        rails(108)
        rails(108,pitch)
    else:rails(w)
    model=name if name in dock['panels'] else 'Meter'
    plate=printed(name+' | rear','../dock/'+model+'-rear',w/2,3,axis,collar)
    flip=(w==108 and X>0) if flipped is None else flipped
    if flip:plate.rotation_euler.y=pi
    for cx in dock['panels'][model]:
        socket(108-cx if flip else cx,axis)
    for dx in ([w/2-26,w/2+26] if w>108 else [25 if flip else 83]):
        for shift in (-8.5,8.5):
            cyl('Captive bush',dx,.28,axis+shift,1.3,.6,gun,.08)
            cyl('Thread insert',dx,-.02,axis+shift,.91,.16,shadow,.035)
    if name in ('Scope','VU','Spectrum'):
        label(name.upper(),70 if flip else 38,-.024,axis+(15 if rack_mount and name=='VU' else 0),3.31,space=1.24)
    elif name=='Player':
        label('PLAYER',38,-.03,axis+(15 if rack_mount else 0),3.31,space=1.24)
        label('UNDA22',180,-.03,axis,3.01,space=1.32)
    elif name=='Core':label('CORE',55,-.024,axis,3.31,space=1.24)
    elif name=='Power':label('POWER',58,-.024,axis,3.31,space=1.24)
    if not rack_mount:pads(w)
    group='paired' if name=='Player' else '2-bay' if w>108 else '1-bay'
    far=printed(name+' | front',group+'/'+name+'-front',w/2,3+D,axis,collar)
    far.rotation_euler.z=pi
    d=E['screwOffset']
    for x in ([d,w-d]+([108-d,pitch+d] if name=='Player' else [])):
        for z in (floor+d,floor+H-d):
            screw(x,-2.26,z,2.72)
    for i,(kind,x,key) in enumerate(dock['external'].get(name,[])):
        ports[name+'.'+str(i)]=(x+X,Z+axis,kind)
        z=axis
        label(key,x,-.02,z+11.8,2.9,space=1.025)
        if kind=='usb':
            panel('USB C',rr(x,z,10,4.48,2.0),-.33,3.3,nickel,[rr(x,z,9.1,3.72,1.78)],.067)
            box('USB C black',x,2.6,z,9.16,1.9,3.8,shadow,.04,1.8)
            box('USB C tongue',x,.7,z,6.6,1.52,.61,nylon,.065,.22)
            for k in range(12):box('Contact',x-2.75+k*.5,-.061,z,.19,.06,.3,brass,.02)
        elif kind in ('pos','neg'):
            sign=red if kind=='pos' else black
            cyl('Shoulder washer',x,-1.2,z,6.24,2.5,sign,.21)
            revol('Post',x,z,[(-1.6,4.3),(-5,4.3),(-5.6,3.75),(-6.2,3.75),(-7,4.4),(-8.2,4.4)],brass)
            revol('Speaker terminal',x,z,[(-7.9,4.4),(-8.45,5.45),(-15.2,5.45),(-16.3,4.4),(-16.3,3.52)],sign,96,False,.27)
            revol('4 mm socket',x,z,[(-13.5,3.73),(-16.52,3.64),(-16.7,3.2),(-16.7,2.27),(-16.52,2.01),(-7,2.01)],brass)
            cyl('Socket interior',x,-9,z,2.04,2.5,shadow,.1)
        else:
            bw,bh=13.4,12
            panel('Polarized socket',rr(x,z,bw+1.52,bh+1.34,1.11),-1.12,2.7,black,[rr(x,z,bw-1.35,bh-1.5,.7)],.136)
            box('Insert',x,1.54,z,bw,.91,bh,shadow,.11,.83)
            ncol,nrow=2,2
            for col in range(ncol):
                for row in range(nrow):
                    px=x+(col-(ncol-1)/2)*(2.64 if ncol==4 else 4.68)
                    pz=z+(row-(nrow-1)/2)*(2.64 if ncol==4 else 4.4)
                    sz=2.22 if kind=='link' else 4.13
                    box('Cavity',px,.12,pz,sz,1.9,sz,nylon,.18,.37)
                    box('Window',px,-.87,pz,sz*.77,.25,sz*.77,shadow,.07,.25)
                    box('Crimp',px,-1,pz,sz*.26,.32,sz*.26,nickel,.069)
            box('Latch',x,-.9,z+bh*.5,4.45,1.1,1.2,nylon,.106)
    papa=None

red=matte('Speaker identification',(.315,.024,.014),.08,.38)
cord=powder('Cord',(.016,.019,.022),.56)
spine=powder('Dock | basalt',(.043,.048,.053),.5)
ash=matte('Warm gray legends',(.525,.516,.482),0,.51)
tape=powder('Braid',(.115,.117,.12),.53)
keyline=matte('Signal shield',(.24,.255,.24),.36,.535)
ribbon=powder('Harness retainer',(.082,.078,.075),.49)

def speaker_lead(side):
    a,b=(0,1) if side<0 else (2,3)
    left,z,_=ports['Amp.'+str(a)]
    right=ports['Amp.'+str(b)][0]
    mid=(left+right)/2
    for xx in (left,right):
        cyl('Twin insulated post',xx,-18.5,z,2,6.9,brass,.046)
        cyl('Dual plug shoulder',xx,-21.2,z,4.13,4.7,cord,.35)
    box('Dual banana plug',mid,-27.5,z,29.1,12,12.6,cord,.36,4.3)
    for e in (-1,1):
        cyl('Plug end',mid+e*9.5,-33.55,z,2.32,.15,red if e==side else gun,.07)
    label('L' if side<0 else 'R',mid,-33.59,z,2.95,ash)
    cyl('Outlet',mid,-27.5,z-8.6,3.66,6.92,black,.52,True)
    for j in range(3):cyl('Relief',mid,-27.5,z-13-1.66*j,3.34-j*.16,.9,cord,.14,True)
    tube('Speaker '+str(side),[(mid,-27.5,z-11),(mid,-27.5,36),(mid+4*side,-28,16),
            (mid+23*side,-30,4.4),(mid+80*side,-38,2.68),
            (mid+168*side,-61,2.68),(mid+270*side,-116,3.22),(mid+569*side,-178,3.3)],5.2,cord)
def dc_lead():
    x,z,_=ports['Power.0']
    box('Keyed DC input',x,-9,z,13.6,17.9,12.2,cord,.22,1.8)
    box('Latch',x,-8,z+5.7,5.2,10.5,2.3,nylon,.32)
    cyl('Strain relief',x,-19,z,4.56,8,cord,.6)
    tube('Supply',[(x,-21,z),(x,-29,z),(x-1,-46,18),(x-9,-67,6),(x-21,-102,2.98),
                   (x-46,-225,2.98),(x-54,-332,3.1)],5.78,cord)

def socket(x,z):
    panel('Shrouded dock port',rr(x,z,11.18,21.95,1.01),-.32,3.1,nylon,
          [rr(x,z,8.72,19.22,.94)],.064)
    box('Socket',x,.64,z,8.66,1.13,19.14,black,.11,.75)
    for i in range(8):
        for side in (-1,1):
            box('Contact recess',x+side*1.01,.08,z+(i-3.5)*2,1.44,.58,1.44,shadow,.03,.08)
            box('Contact',x+side*1.01,-.214,z+(i-3.5)*2,.69,.025,.6,brass,.008)
    box('Index',x+3.77,-.15,z+6.83,1.96,1.42,3.12,nylon,.08)

def row_carrier(row,z):
    global papa
    papa=link('Carrier '+str(row),None,(0,0,z))
    p=printed('Printed carrier','../dock/carrier',0,-6.6,0,nylon)
    p.rotation_euler.x=-pi/2
    for x in (-26,26):
        for zz in (-8.5,8.5):screw(x,-7.2,zz,2.2)
    for x in (-17,17):
        if row==1 and x<0:continue
        box('Floating receptacle',x,-4.8,0,10.71,11.8,21.3,black,.33,.84)
        box('Plug lock',x,-11.37,0,11.64,3.88,22.22,nylon,.49,1.45)
        box('Catch',x,-13.6,0,5.3,2.96,7,gun,.21,.49)
        for i in (-1,1):
            box('Grip',x,-13.55,i*7.24,7.8,.7,.98,tape,.14,.28)
        # Captured pigtails between the plug and the two isolated routing lanes.
        direction=-1 if x>0 else 1
        for i in (-1,1):
            tube('Harness',[(x+direction*3,-10,i*4),(x+direction*6.2,-10,i*4),
                  (x+direction*8.4,-10,i*7),(x+direction*9.8,-10,i*13)],
                  2.14,keyline if i<0 else cord)
    papa=None

def bridge(rows,style):
    global papa
    base=3.45+H/2
    total=(rows-1)*dock['deskStep']
    center=base+total/2
    capHeight=dock['height']+total
    if style=='sockets':return
    for row in range(rows):row_carrier(row,base+dock['deskStep']*row)
    for s in (-1,1):
        for j in range(3):
            x=s*(3+j*2.19)
            tube('Signal and power looms',[(x,-10.5,base-11),(x,-10.5,base+total+11)],2.04,
                 cord if s==-1 else keyline,True)
        box('End retainer',0,-9.5,center+s*(capHeight/2-4.35),12.5,5.1,5.56,black,.46,1.2)
    for i in range(rows):
        for h in (-1,1):
            box('Retaining clip',0,-11.9,base+i*dock['deskStep']+h*10.48,17,2.9,3.76,ribbon,.52,1)
    if style=='inside':return
    papa=link('Dock lid',None,(0,-22.1,center))
    sections['dock']=papa
    shell=printed('Spine | printed skin','../dock/desk-'+str(rows),0,0,0,spine)
    shell.rotation_euler.x=-pi/2
    for sign in (-1,1):
        screw(0,.47,sign*(capHeight/2-4.35),2.41)
    # Official Unda22 horizon mark, printed on the central cover.
    def etch(coords):
        tube('Unda22 horizon',[(x*.036,-.09,capHeight/2-25.6-z*.036) for x,z in coords],.795,ash,True)
    etch([(-126*cos(a),126-126*sin(a)-126) for a in np.linspace(0,pi,56)])
    for pts in [[(-147,35),(-63,35),(-42,-21),(28,0),(70,14),(84,35),(147,35)],
                [(-91,84),(-35,84),(-21,42),(84,77)]]:
        path=[]
        for k in range(0,len(pts)-1,3):
            aa,bb,cc,dd=np.array(pts[k:k+4])
            path.extend((1-q)**3*aa+3*(1-q)**2*q*bb+3*(1-q)*q*q*cc+q**3*dd for q in np.linspace(0,1,22))
        etch(path)
    etch([(-35,126),(35,112)])
    label('Unda22',0,-.03,capHeight/2-35,4.2,ash,space=1.01)
    papa=None

def rear_scene():
    if args.shot=='adapter':
        rear_unit('VU',-54,3.45-floor)
        z=3.45+H/2
        adapter=printed('Standalone adapter','../dock/meter-adapter',38,-19.6,z,spine)
        adapter.rotation_euler.x=-pi/2
        for dz,r,inner,key in ((7.7,5.51,2.8,'DC'),(-7.7,4.26,1.8,'IN')):
            panel('Nut',[(r*cos(pi*k/3+.12),r*sin(pi*k/3+.12)) for k in range(6)],-21.16,1.61,
                  nickel if dz<0 else gun,[circle(0,0,inner+.3,36)],.089,(38,0,z+dz))
            revol('Bushing',38,z+dz,[(-19.6,r*.77),(-21.62,r*.77),(-21.75,inner+.36),(-21.55,inner),(-19.4,inner)],chromed if dz<0 else gun)
            cyl('Recess',38,-19.64,z+dz,inner,.1,shadow,0)
            if dz>0:cyl('Positive',38,-20.6,z+dz,1,1.92,nickel,.07)
            label(key,28.4,-19.64,z+dz,2.26,ivory)
        return
    for name,x,row in dock['stack']:
        rear_unit(name,x-109,3.45-floor+row*dock['deskStep'])
    bridge(5,args.shot)
    if args.shot in ('wired','full','live','terminals'):
        speaker_lead(-1)
        speaker_lead(1)
        dc_lead()

def scene_arrangement():
    if args.set=='rear':return rear_scene()
    if args.set in ('dorm','engineer','listening'):workplace()
    elif args.set=='assembly':make_meter()
    elif args.set in ('coreboard','board','powerboard'):boardview()
    elif args.set=='shelf':bookcase()
    elif args.set in ('amp','power'):tinystudio()
    elif args.set=='tower':tower()
    elif args.set in ('desk','front','tactile'):
        unit('Player',-109,92.35);unit('VU',-109,47.90);unit('Scope',1,47.90)
        unit('Core',1,3.45,args.set=='tactile');unit('Spectrum',-109,3.45)
    elif args.set=='core':unit('Core',-54,3.45,args.shot not in ('jack','face','profile'))
    elif args.set=='duo':unit('Core',-54,3.45,True);unit('VU',-54,47.9)
    elif args.set=='solo':unit('Player',-109,3.45)
    elif args.set=='meter':unit('VU',-54,47.9);unit('Core',-54,3.45,True)
    elif args.set=='scope':unit('Scope',-54,3.45)
    elif args.set=='spectrum':unit('Spectrum',-54,3.45)
    elif args.set=='rack':rack()
def aim(obj,to):
    obj.rotation_euler=(V(to)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(key,where,to,sx,sz,energy,col,spread=163):
    obj=link(key,bpy.data.lights.new(key,'AREA'),where)
    obj.data.shape='RECTANGLE';obj.data.size=sx*.001;obj.data.size_y=sz*.001;obj.data.energy=energy;obj.data.color=col
    obj.data.spread=radians(spread)
    if key in ['Tungsten','Desk lamp']:obj.visible_glossy=False
    aim(obj,to);return obj
def studio():
    global papa
    S.world=bpy.data.worlds.new('Studio');S.world.use_nodes=True;t=S.world.node_tree
    tex=n(t,'TexEnvironment');tex.image=load('ferndale_studio_08_2k.hdr')
    wire(t,tex.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=.036
    if args.set in ('dorm','engineer','listening','bench'):
        roomstudio();return
    box('Desk',0,12,-17.5,2200,890,35,deskMat,2.2)
    box('Rear wall',0,645,421,2450,15,1210,matte('Wall',(.006,.008,.012)),2)
    for i in range(25):
        box('Acoustic slat',-740+i*33,601,406,21,18,840,black,1.25)
    if args.set in ('desk','tactile') and args.shot not in ('meter','vu','scope') :
        dx=149
        box('Monitor foot',dx,253,5.2,247,119,10.4,lid,2)
        box('Studio screen riser',dx,274,153,66,38,295,black,2.4)
        box('Desktop monitor',dx,258,233,545,22,314,black,2.3,4)
        plane('Eclipse',dx,246.75,235,532,299.25,1.2,monitor)
    light('Key',(-325,-236,372),(0,0,53),295,290,1.45,(1,.932,.865))
    light('Top rim',(156,241,411),(45,37,47),358,128,3.12,(.66,.782,1))
    light('Edge softbox',(326,-96,147),(0,44,72),107,363,.53,(.67,.8,1))
    light('Tungsten',(-349,215,70),(-66,60,4),201,192,1.07,(1,.345,.089))
    light('Front bounce',(45,-438,123),(-32,34,71),217,276,.121,(1,.971,.928))
    light('Highlight',(-127,-278,160),(-71,22,37),52,246,.13,(1,.95,.906))
    light('Long strip left',(-470,-51,83),(0,0,59),21,224,1.28,(1,.696,.452))
    light('Edge strip right',(282,117,100),(54,15,82),280,24,.57,(.748,.851,1))
    light('Grazing edge',(32,85,482),(0,0,56),570,49,1.9,(1,.93,.86))
    light('Cool softbox',(-183,-69,245),(0,13,46),65,242,.47,(.91,.96,1))
    light('Desk lamp',(-323,374,355),(-424,356,10),86,98,1.012,(1,.385,.123))
def position(cam,loc,look,focus,focal,stop):
    cam.location=V(loc);aim(cam,look);cam.data.lens=focal
    cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-V(focus)).dot(cam.rotation_euler.to_matrix()@Vector((0,0,1)))
    cam.data.dof.aperture_fstop=stop
def camera(i):
    look=(0,10,72)
    t=(i-args.offset)/30
    def ease(a,b):
        u=min(max((t-a)/(b-a),0),1)
        return u*u*u*(10+u*(6*u-15))
    if args.set=='rear':
        if args.shot=='adapter':position(cam,(78,-236,89),(0,5,24),(0,-6,23),55,14)
        elif args.shot in ('wired','inside','full'):
            position(cam,(-167,-782,226),(0,-6,117),(0,-17,112),58,20)
        elif args.shot=='exploded':
            sections['dock'].location.y=-.143
            position(cam,(-498,-712,229),(0,-37,121),(0,-51,123),53,26)
        elif args.shot=='live':
            u=ease(91.5,101.5)
            position(cam,(-568+458*u,-828,209-68*u),(-116,0,119),(0,-12,112),55,24)
            sections['dock'].location.y=-.0221-.145*(1-ease(94.65,98.6))
        elif args.shot=='patch':position(cam,(-83,-308,157),(-38,1,120),(-38,1,119),66,16)
        elif args.shot=='terminals':position(cam,(95,-444,128),(0,-2,50),(0,1,62),66,20)
        else:position(cam,(0,-807,119),(0,0,119),(0,0,119),63,19)
    elif args.set=='assembly':animate_meter(t,ease)
    elif args.shot=='profile':position(cam,(270,-237,194),(0,69,20),(0,43,24),63,18)
    elif args.shot=='stack':position(cam,(365,-443,275),(0,48,72),(31,34,93),50.5,17)
    elif args.set in ('coreboard','board','powerboard'):
        u=ease(17,29)
        if args.set=='coreboard':position(cam,(-21+79*u,-24,199),(0,100,9),(0,101,18),60,8.2)
        elif args.set=='powerboard':
            u=ease(85,93)
            position(cam,(-57+96*u,-33,196),(0,105,12),(0,115,19),45,9)
        elif args.shot=='bare':position(cam,(0,93,252),(0,93.5,12),(0,94,10),44,22)
        else:position(cam,(-73+122*u,7,177),(0,88,13),(0,94,18),54,9)
    elif args.set=='dorm':position(cam,(-48,-624,119),(0,0,53),(0,0,22),51,36)
    elif args.set=='engineer':position(cam,(23,-655,137),(0,0,42),(0,0,45),46,42)
    elif args.set=='listening':position(cam,(0,-1935,247),(0,0,182),(0,0,132),51,44)
    elif args.set=='shelf':
        u=ease(74,83)
        position(cam,(29-65*u,-651-71*u,116),(0,0,51),(0,0,57),50,10)
    elif args.set=='power':position(cam,(-146,-355,79),(0,2,16),(0,2,22),52,11)
    elif args.set=='amp':
        u=ease(99,108)
        position(cam,(61+130*u,-572-64*u,137+56*u),(-31,3,46),(0,0,31),50,11)
    elif args.set=='tower':position(cam,(167,-676,229),(0,4,113),(0,0,106),56,12)
    elif args.shot=='vu':
        u=ease(-.85,4.10)
        position(cam,(-102+30*u,-226-19*u,83.8+8*u),(-56+1.8*u,0,62),(-55,2,68.4),69,10)
    elif args.set=='meter':
        u=ease(34,41.5)
        position(cam,(-41+67*u,-253-16*u,74),(0,0,42),(0,0,55),51,9)
    elif args.set in ('scope','spectrum'):
        u=ease(44,58)
        if args.set=='scope':position(cam,(52-102*u,-251-6*u,36),(0,0,16),(0,0,24),68.5,10.8)
        else:position(cam,(-54+101*u,-245-12*u,48),(0,0,16),(0,0,24),68,10.8)
    elif args.set=='solo':
        u=ease(69,76)
        position(cam,(-141+231*u,-274-178*u,55+41*u),(-38+42*u,0,8),(0,0,23),57,10)
    elif args.shot=='closing':
        u=ease(113,121)
        position(cam,(187-39*u,-692+38*u,180-22*u),(-83,23,58),(0,0,67),55,9)
    elif args.shot=='hero2':
        u=ease(2.5,9.45)
        position(cam,(142+35*u,-591-68*u,180+16*u),(-77,22,67),(0,0,69),55,8.5)
    elif args.shot=='hero':position(cam,(126,-633,184),(-77,30,62),(0,12,69),60,7.4)
    elif args.shot=='jack':
        u=ease(10,14.55)
        position(cam,(-84+41*u,-147,38),(-29,0,18),(-41,-2,24),85,10)
    elif args.shot=='face':
        position(cam,(-91,-302,87),(-1,5,18),(-29,-2,24),77,11)
    elif args.shot=='level':
        u=ease(12.2,19.4)
        position(cam,(84+29*u,-267+8*u,74+3*u),(-5+9*u,-5,14),(-40+70*ease(13.35,15.8),-12,24),70,8.15)
        delta=ease(14.35,16.10)
        barmark.rotation_euler.y=.15+.59*delta
        obj=bpy.data.objects['Printed K01'];obj.rotation_euler.y=.15+.59*delta
        readout[0].data.body='−%02d dB'%(24-round(6*delta))
    elif args.set=='core':position(cam,(117,-260,89),(2,-1,21),(24,-6,23),73,7.5)
    elif args.set=='front':position(cam,(0,-740,71),(0,0,71),(0,0,71),90,14)
    elif args.set=='rack':
        u=ease(105,112)
        position(cam,(115-109*u,-931-49*u,264-110*u),(0,9,56),(0,16,88),56,12)
    else:position(cam,(187,-527,159),look,(0,0,66),65,8.5)
def update(i):
    S.frame_set(i+1)
    for ch,o in needles:o.rotation_euler.y=1.28*(clock[i][int(ch=='R')]-.71)
    camera(i)
def render(i):
    update(i);S.render.filepath=str((out/(f'{args.set}-{i:04d}'+('.jpg' if Path(args.folder).name in ('film','revfilm','moving') and args.shot!='vu' else '.png'))).resolve())
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    print('t',i,round(time.perf_counter()-start,2),'total',round(time.time()-t0,1),flush=True)
def start():
    global cam,clock
    with (root/'long'/'clock.csv').open() as f:clock=[(float(r['x']),float(r['y'])) for r in csv.DictReader(f)]
    scene_arrangement();studio()
    cam=link('Camera',bpy.data.cameras.new('Camera'))
    S.camera=cam;cam.data.clip_start=.003;cam.data.clip_end=20;cam.data.dof.aperture_blades=9
    print(len(S.objects),'objects',round(time.time()-t0,2),flush=True)
    if args.save:
        update(int(args.frames.split(',')[0].split(':')[0]) if args.frames!='skip' else 940);bpy.ops.wm.save_as_mainfile(filepath=str((out/f'{args.set}.blend').resolve()),relative_remap=True)
    if args.frames=='skip':return
    if ':' in args.frames:
        a,b=map(int,args.frames.split(':'))
        frames=range(a,b,args.step)
    else:frames=list(map(int,args.frames.split(',')))
    for i in frames:render(i)
if __name__=='__main__':start()
