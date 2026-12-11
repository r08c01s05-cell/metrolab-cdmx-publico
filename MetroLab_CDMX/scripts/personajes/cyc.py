import bpy,sys,math
from mathutils import Vector
src,out=sys.argv[1:3];
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.data.pose_position='REST'
zs=[v.co.z for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices];top=max(zs)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.device='CPU';sc.cycles.use_denoising=False
sc.render.resolution_x=900;sc.render.resolution_y=700
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.57,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.0
def luz(loc,e,sz):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc
    d=Vector((0,0,top-.1))-Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
luz((1.2,-1.6,top+.5),110,1.5);luz((-1.5,-1.0,top),50,1.5);luz((0,1.5,top+.4),60,1.5)
cam=bpy.data.cameras.new('c');cam.lens=70;co=bpy.data.objects.new('c',cam);bpy.context.collection.objects.link(co);sc.camera=co
ang=math.radians(float(sys.argv[3]) if len(sys.argv)>3 else 25);tz=top-.1-(float(sys.argv[4]) if len(sys.argv)>4 else 0);R=1.1+(float(sys.argv[4])*3 if len(sys.argv)>4 else 0);co.location=(R*math.sin(ang),-R*math.cos(ang),tz+.03)
co.rotation_euler=(Vector((0,0,tz))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
