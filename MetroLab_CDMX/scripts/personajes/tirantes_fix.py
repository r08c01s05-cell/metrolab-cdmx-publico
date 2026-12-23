# Rehace los tirantes de blusa/top/vestido: cinta que sigue la superficie del hombro en vez de aletas rectas.
# uso: python3 tirantes_fix.py in.glb out.glb
import bpy,sys,re,math
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
src,dst=sys.argv[1:3];QUITAR=len(sys.argv)>3 and sys.argv[3]=='quitar'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];body=bpy.data.objects['cuerpo_mh']
BV=BVHTree.FromPolygons([body.matrix_world@v.co for v in body.data.vertices],[p.vertices[:] for p in body.data.polygons])   # malla cruda, igual que la usa la prenda
kd=kdtree.KDTree(len(body.data.vertices));[kd.insert(body.matrix_world@v.co,i) for i,v in enumerate(body.data.vertices)];kd.balance()
bn={g.index:g.name for g in body.vertex_groups}
N=0
for o in [o for o in bpy.data.objects if o.type=='MESH' and re.search(r'_tirante_[ab]',o.name)]:
    V=[o.matrix_world@v.co for v in o.data.vertices]
    if len(V)<8:continue
    if QUITAR:
        bpy.data.objects.remove(o);N+=1;continue
    Vs=sorted(V,key=lambda v:v.y);m=len(Vs)//4
    P0=sum(Vs[:m],Vector())/m;P3=sum(Vs[-m:],Vector())/m;S=sum(Vs[m:-m],Vector())/(len(Vs)-2*m)
    P0=P0+Vector((0,0,-.012));P3=P3+Vector((0,0,-.012))
    zmax=max(P0.z,S.z,P3.z)+.04
    def golpe(p):
        # rayo vertical; si cae muy por debajo del punto (cuerpo con pecho retrasado) usa el punto mas cercano de la superficie
        h=BV.ray_cast(Vector((p.x,p.y,zmax)),Vector((0,0,-1)),.25)
        if h[0] is not None and h[0].z>p.z-.15:return h[0],h[1]
        n=BV.find_nearest(p)
        if n[0] is not None and (h[0] is None or n[0].z>h[0].z):return n[0],n[1]
        return (h[0],h[1]) if h[0] is not None else (None,None)
    CHAL=o.name.startswith('chaleco');LIFT=.007 if CHAL else 0
    def sup(p):
        h=golpe(p)
        return (min(h[0].z,max(P0.z,S.z,P3.z)) if h[0] is not None else p.z)+LIFT
    n=10;path=[]
    for a,b in ((P0,S),(S,P3)):
        for i in range(0,n):path.append(a+(b-a)*(i/n))
    path.append(P3)
    pts=[]
    for k,p in enumerate(path):
        if k==0 or k==len(path)-1:pts.append(p.copy());continue
        q=p.copy();q.z=max(sup(p)+.0075,min(p.z,sup(p)+.03));pts.append(q)
    for _ in range(4):
        pts=[pts[0]]+[pts[i-1]*.25+pts[i]*.5+pts[i+1]*.25 for i in range(1,len(pts)-1)]+[pts[-1]]
        pts=[pts[0]]+[Vector((q.x,q.y,max(q.z,sup(q)+.0065))) for q in pts[1:-1]]+[pts[-1]]
    hw=.031 if CHAL else .0165;th=.0026;VV=[];FF=[]
    for i,q in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        h=golpe(q);nrm=h[1].copy() if h[1] is not None else Vector((0,0,1))
        if nrm.z<.2:nrm=Vector((nrm.x*.5,nrm.y*.5,1)).normalized()
        u=t.cross(nrm).normalized()
        for s in (-1,1):VV+=[q+u*(s*hw)+nrm*th,q+u*(s*hw)-nrm*th]
    for i in range(len(pts)-1):
        a=i*4;b=(i+1)*4
        FF+=[[a,a+2,b+2,b],[a+1,b+1,b+3,a+3],[a,b,b+1,a+1],[a+2,a+3,b+3,b+2]]
    FF+=[[0,1,3,2],[len(VV)-4,len(VV)-2,len(VV)-1,len(VV)-3]]
    mat=o.data.materials[0] if o.data.materials else None
    me=bpy.data.meshes.new(o.name+'_n');me.from_pydata([tuple(v) for v in VV],[],FF);me.update()
    if mat:me.materials.append(mat)
    import bmesh
    b2=bmesh.new();b2.from_mesh(me);bmesh.ops.recalc_face_normals(b2,faces=b2.faces[:]);b2.to_mesh(me);b2.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    nm=o.name;bpy.data.objects.remove(o)
    ob=bpy.data.objects.new(nm,me);bpy.context.collection.objects.link(ob)
    for g in arm.data.bones:ob.vertex_groups.new(name=g.name)
    for v in me.vertices:
        _,i,_d=kd.find(v.co)
        for g in body.data.vertices[i].groups:
            if g.weight>.01:ob.vertex_groups[bn[g.group]].add([v.index],g.weight,'REPLACE')
    ob.parent=arm;mo=ob.modifiers.new('Armature','ARMATURE');mo.object=arm;N+=1
print('TIRANTES',N)
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
print('LISTO')
