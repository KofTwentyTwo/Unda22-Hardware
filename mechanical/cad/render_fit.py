"""Render only the STL exports in their print orientation. No handset or display mockups."""
import argparse
from pathlib import Path
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
ap=argparse.ArgumentParser()
ap.add_argument('--width',type=int,default=2400)
ap.add_argument('--samples',type=int,default=48)
ap.add_argument('--gpu',action='store_true')
ap.add_argument('--output',type=Path,default=root/'out/fit-review')
ap.add_argument('views',nargs='*',default=['core','paired','controls','power','fronts'])
args=ap.parse_args()
args.output=args.output.resolve()
args.output.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=args.samples
s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.014
s.cycles.max_bounces=5
if args.gpu:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for device in pref.devices:
        device.use=device.type=='OPTIX'
    s.cycles.device='GPU'
s.render.resolution_x=args.width
s.render.resolution_y=round(args.width*9/16)
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Diffusion')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[1].default_value=.45
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.75,.82,1)


def material(name,albedo,rough=.57,printed=True):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs["Base Color"].default_value=(*albedo,1)
    bs.inputs["Roughness"].default_value=rough
    def node(t):return tree.nodes.new('ShaderNode'+t)
    wire=tree.links.new
    co=node('TexCoord')
    noise=node('TexNoise')
    noise.inputs['Scale'].default_value=7400
    wire(co.outputs['Object'],noise.inputs[0])
    bump=node('Bump')
    bump.inputs['Strength'].default_value=.32
    bump.inputs['Distance'].default_value=.000045
    wire(noise.outputs[0],bump.inputs['Height'])
    if printed:
        # The physical exports are printed flat. Edges show the 160 micron layer pitch.
        z=node('SeparateXYZ')
        wire(co.outputs['Object'],z.inputs[0])
        rate=node('Math')
        rate.operation='MULTIPLY'
        rate.inputs[1].default_value=39269.9
        wire(z.outputs[2],rate.inputs[0])
        wave=node('Math')
        wave.operation='COSINE'
        wire(rate.outputs[0],wave.inputs[0])
        layers=node('Bump')
        layers.inputs['Distance'].default_value=.000019
        layers.inputs['Strength'].default_value=.4
        wire(wave.outputs[0],layers.inputs['Height'])
        wire(bump.outputs[0],layers.inputs['Normal'])
        bump=layers
    wire(bump.outputs[0],bs.inputs['Normal'])
    return m


graphite=material('Graphite PETG',(.054,.059,.062))
control=material('Carbon PETG',(.021,.022,.023),.48)
orange=material('Gauge PETG',(.79,.153,.025))
board=material('Warm grey cutting surface',(.585,.569,.534),.74,False)
bpy.ops.mesh.primitive_plane_add(size=6)
bpy.context.object.data.materials.append(board)
V=lambda a:Vector(a)*.001


def aim(obj,to):
    obj.rotation_euler=(V(to)-obj.location).to_track_quat('-Z','Y').to_euler()


for i,(xyz,power,wide,tall,col) in enumerate([
        ((-344,0,385),4.2,205,378,(1,.948,.886)),
        ((124,317,245),1.35,378,93,(.864,.928,1)),
        ((274,-243,168),.33,145,266,(.90,.95,1))]):
    bpy.ops.object.light_add(type='AREA',location=V(xyz))
    key=bpy.context.object
    key.data.shape='RECTANGLE'
    key.data.size=wide/1000
    key.data.size_y=tall/1000
    key.data.energy=power
    key.data.color=col
    aim(key,(0,0,0))
bpy.ops.object.camera_add()
cam=bpy.context.object
s.camera=cam
cam.data.clip_start=.002
cam.data.clip_end=5
cam.data.type='ORTHO'
parts=[]


def place(file,x,y,m=graphite):
    bpy.ops.wm.stl_import(filepath=str(root/'manufacturing/u-case'/(file+'.stl')),global_scale=.001)
    ob=bpy.context.object
    ob.data.transform(ob.matrix_world)
    ob.matrix_world.identity()
    ob.scale=(1,1,1)
    bpy.context.view_layer.update()
    center=sum((Vector(v) for v in ob.bound_box),Vector())/8
    ob.location=V((x,y,0))-Vector((center.x,center.y,0))
    ob.data.materials.append(m)
    parts.append(ob)


for scene in args.views:
    for ob in parts:
        bpy.data.objects.remove(ob,do_unlink=True)
    parts.clear()
    camera=(68,-195,410)
    width=305
    if scene=='core':
        place('1-bay/Core-tray',72,0)
        place('1-bay/Core-front',-47,-39)
        place('1-bay/rear-blank',-47,14)
        place('1-bay/rail-gauge-1.6',-47,52,orange)
        place('controls/K01',-122,-35,control)
        place('controls/B01',-121,-6,control)
        width=312
        camera=(26,-234,366)
    elif scene=='paired':
        place('paired/Player-front',0,27)
        place('1-bay/VU-front',-55,-27)
        place('1-bay/Core-front',55,-27)
        camera=(48,-212,452)
        width=269
    elif scene=='fronts':
        for i,(model,col) in enumerate([('paired/Player',0),('1-bay/VU',-55),
                ('1-bay/Scope',55),('1-bay/Spectrum',-55),('1-bay/Core',55),
                ('2-bay/Power',0),('2-bay/Amp',0)]):
            place(model+'-front',col,[96,48,48,0,0,-48,-96][i])
        camera=(0,-15,407)
        width=453
    elif scene=='power':
        place('2-bay/Power-tray',0,32)
        place('2-bay/Power-front',0,-80)
        camera=(52,-278,293)
        width=347
    elif scene=='controls':
        place('1-bay/Core-front',0,13)
        place('controls/K01',32,-29,control)
        place('controls/B01',6,-28,control)
        camera=(60,-240,267)
        width=152
    else:raise ValueError(scene)
    cam.location=V(camera)
    cam.data.ortho_scale=width*.001
    aim(cam,(0,0,2))
    s.render.filepath=str(args.output/(scene+'.png'))
    bpy.ops.render.render(write_still=True)
