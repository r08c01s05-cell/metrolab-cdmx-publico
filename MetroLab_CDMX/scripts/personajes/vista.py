# Render rápido (Workbench) de un GLB: frente, lado, atrás. Uso: python3 vista.py in.glb out.png [accion] [fotograma]
import bpy,sys,math
from mathutils import Vector
src,out=sys.argv[1],sys.argv[2];act=sys.argv[3] if len(sys.argv)>3 else None;fr=int(sys.argv[4]) if len(sys.argv)>4 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
if act and act in bpy.data.actions:
    arm.animation_data_create();arm.animation_data.action=bpy.data.actions[act]
sc=bpy.context.scene;sc.frame_set(fr)
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL'
sc.display.shading.show_cavity=True;sc.render.resolution_x=520;sc.render.resolution_y=800
sc.world=bpy.data.worlds.new('w');sc.world.color=(.62,.65,.69)
cam=bpy.data.cameras.new('c');cam.lens=70;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
from PIL import Image
imgs=[]
for i,(x,y) in enumerate([(0,-1),(1,0),(0,1)]):
    co.location=(x*5.2,y*5.2,.95);d=Vector((0,0,.85))-co.location;co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'/tmp/v{i}.png';bpy.ops.render.render(write_still=True);imgs.append(Image.open(f'/tmp/v{i}.png').convert('RGB'))
s=Image.new('RGB',(520*3,800))
for i,m in enumerate(imgs):s.paste(m,(520*i,0))
s.save(out)
