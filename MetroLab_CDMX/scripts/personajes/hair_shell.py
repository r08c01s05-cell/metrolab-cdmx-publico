# Volumen de pelo detras de las tarjetas (para que no se vea la piel entre mechones) + brillo del pelo.
# uso: python3 hair_shell.py in.glb out.glb [shell|nada] ; en la adulta mayor aclara el casquete a gris.
import bpy,sys,math
import numpy as np
from mathutils import Vector,kdtree
src,dst=sys.argv[1:3];MODO=sys.argv[3] if len(sys.argv)>3 else 'shell'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
cab=bpy.data.objects['cabello'];cas=bpy.data.objects['casquete']
# brillo: tarjetas mas lisas
for m in cab.data.materials:
    if m and m.use_nodes:
        b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b:
            b.inputs['Roughness'].default_value=.36
            if 'Specular IOR Level' in b.inputs:b.inputs['Specular IOR Level'].default_value=.7
if 'chongo' in bpy.data.objects:
    for m in cas.data.materials:
        if m and m.use_nodes:
            b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if b:b.inputs['Base Color'].default_value=(.16,.16,.165,1);b.inputs['Roughness'].default_value=.45
P=np.array([tuple(cab.matrix_world@v.co) for v in cab.data.vertices])
if MODO=='shell' and (P[:,0].max()-P[:,0].min())>.2:
    CP=np.array([tuple(cas.matrix_world@v.co) for v in cas.data.vertices]);cx,cy=0.0,CP[:,1].mean()
    th=np.arctan2(P[:,0]-cx,P[:,1]-cy);rr=np.hypot(P[:,0]-cx,P[:,1]-cy)
    TH=np.linspace(-2.0,2.0,41);ZR=np.arange(1.55,P[:,2].min()+.035,-.008);nz,nt=len(ZR),len(TH)
    R=np.full((nz,nt),np.nan)
    for i,z in enumerate(ZR):
        mz=np.abs(P[:,2]-z)<.014
        for j,t in enumerate(TH):
            d=np.abs((th[mz]-t+math.pi)%(2*math.pi)-math.pi)<.06
            if d.sum()>=3:R[i,j]=np.percentile(rr[mz][d],20)-.012
    # rellena huecos pequenos en cada fila
    for i in range(nz):
        v=R[i];ok=~np.isnan(v)
        if ok.sum()>=3:
            idx=np.arange(nt);fill=np.interp(idx,idx[ok],v[ok]);gap=np.zeros(nt,bool)
            for j in range(nt):
                lo=max(0,j-4);hi=min(nt,j+5)
                gap[j]=ok[lo:j].any() and ok[j+1:hi].any()
            R[i]=np.where(ok,v,np.where(gap,fill,np.nan))
    val=~np.isnan(R)
    for _ in range(10):
        Rf=np.where(val,R,0.0);S=np.zeros_like(R);C=np.zeros_like(R)
        for di in (-1,0,1):
            for dj in (-1,0,1):
                a=np.roll(np.roll(Rf,di,0),dj,1);c=np.roll(np.roll(val,di,0),dj,1).astype(float);S+=a;C+=c
        R=np.where(val,S/np.maximum(C,1),np.nan)
    V=[];idm={}
    for i in range(nz):
        for j in range(nt):
            if val[i,j]:
                idm[(i,j)]=len(V);t=TH[j];V.append((cx+R[i,j]*math.sin(t),cy+R[i,j]*math.cos(t),ZR[i]))
    F=[]
    for i in range(nz-1):
        for j in range(nt-1):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            if all(k in idm for k in q):F.append([idm[k] for k in q])
    if F:
        mt=bpy.data.materials.new('pelo_volumen');mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF']
        base=(.02,.016,.014,1)
        for m in cas.data.materials:
            if m and m.use_nodes:
                bb=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
                if bb:base=tuple(bb.inputs['Base Color'].default_value)
        for m in cab.data.materials:
            im=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m and m.use_nodes else []
            if im and m.name=='pelo_tarjeta':
                px=np.array(im[0].pixels[:]).reshape(-1,4);px=px[px[:,3]>.6]
                if len(px)>50:
                    a=px[:,:3].mean(0)*.75;base=(float(a[0]),float(a[1]),float(a[2]),1.0)
        b.inputs['Base Color'].default_value=base;b.inputs['Roughness'].default_value=.4;b.inputs['Metallic'].default_value=0
        mt.use_backface_culling=False
        me=bpy.data.meshes.new('pelo_volumen');me.from_pydata(V,[],F);me.update();me.materials.append(mt)
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        ob=bpy.data.objects.new('pelo_volumen',me);bpy.context.collection.objects.link(ob)
        for g in arm.data.bones:ob.vertex_groups.new(name=g.name)
        kd=kdtree.KDTree(len(P));[kd.insert(Vector(p),k) for k,p in enumerate(P)];kd.balance()
        bn={g.index:g.name for g in cab.vertex_groups}
        for v in me.vertices:
            _,k,_d=kd.find(v.co)
            for g in cab.data.vertices[k].groups:
                if g.weight>.01:ob.vertex_groups[bn[g.group]].add([v.index],g.weight,'REPLACE')
        ob.parent=arm;mo=ob.modifiers.new('Armature','ARMATURE');mo.object=arm
        print('SHELL',len(V),len(F))
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
print('LISTO',dst)
