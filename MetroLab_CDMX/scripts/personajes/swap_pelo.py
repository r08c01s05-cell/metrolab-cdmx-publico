# Cambia solo el cabello de un personaje ya vestido por el de otro modelo (mismo cuerpo y mismo esqueleto).
import bpy,sys,re
old,new,out=sys.argv[1:4]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=old);A=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=new);B=set(bpy.data.objects)-A
HAIR=re.compile(r'^(cabello|casquete|mechones)')
armA=[o for o in A if o.type=='ARMATURE'][0]
for o in [o for o in A if o.type=='MESH' and HAIR.match(o.name)]:bpy.data.objects.remove(o,do_unlink=True)
matA={m.name:m for m in bpy.data.materials if not re.search(r'\.\d{3}$',m.name)}
keep=[]
for o in list(B):
    if o.type=='MESH' and HAIR.match(o.name):
        keep.append(o)
        o.name=re.sub(r'\.\d{3}$','',o.name)
        for md in o.modifiers:
            if md.type=='ARMATURE':md.object=armA
        mt=o.matrix_world.copy();o.parent=armA;o.matrix_world=mt
        for sl in o.material_slots:
            base=re.sub(r'\.\d{3}$','',sl.material.name) if sl.material else None
            if base in matA:sl.material=matA[base]
for o in list(B):
    if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
print('PELO',[o.name for o in keep])
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_animations=True)
print('LISTO',out)
