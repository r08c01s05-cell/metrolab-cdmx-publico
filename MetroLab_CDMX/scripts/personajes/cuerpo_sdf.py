# Cuerpo nuevo 309: torso, brazos y piernas modelados desde cero como superficie implícita (unión suave de
# cápsulas y elipsoides) sobre el esqueleto existente. Conserva solo cabeza, manos y pies del cuerpo viejo.
# Uso: python3 cuerpo_sdf.py entrada.gltf salida.glb [hombre|mujer]
import bpy,bmesh,sys,math,numpy as np
from mathutils import Vector
from skimage.measure import marching_cubes
src,dst=sys.argv[1],sys.argv[2]
SEX=sys.argv[3] if len(sys.argv)>3 else 'hombre'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
body=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_cuerpo'))
B=arm.data.bones
arm.data.pose_position='REST'
H=lambda n:np.array(B[n].head_local);T=lambda n:np.array(B[n].tail_local)

# --- color de piel desde la textura vieja (manos)
img=next(n.image for n in body.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
W_,H_=img.size;px=np.array(img.pixels[:],dtype=np.float32).reshape(H_,W_,4)[:,:,:3]
names=[g.name for g in body.vertex_groups]
uv=body.data.uv_layers.active.data
vuv={}
for poly in body.data.polygons:
    for li,vi in zip(poly.loop_indices,poly.vertices):vuv[vi]=uv[li].uv
def dom(v):
    return names[max(v.groups,key=lambda x:x.weight).group] if v.groups else ''
cols=[px[int(np.clip(vuv[v.index][1]*H_,0,H_-1)),int(np.clip(vuv[v.index][0]*W_,0,W_-1))] for v in body.data.vertices if dom(v).startswith('hand_') and v.index in vuv]
skin=np.median(np.array(cols),0) if cols else np.array([.55,.38,.3])
print('PIEL',[round(float(c),3) for c in skin])

# --- conservar solo cabeza, manos y pies del cuerpo viejo
KEEP=('head','jaw','brow_','lid_','hand_','index_','middle_','ring_','pinky_','thumb_')
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table()
lay=bm.verts.layers.deform.active
gi={n:i for i,n in enumerate(names)}
drop=[v for v in bm.verts if not (lambda g:g and g.startswith(KEEP))(dom(body.data.vertices[v.index]))]
bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(body.data);bm.free()

# --- superficie implícita
M=SEX=='hombre'
def seg(a,b,ra,rb):return ('c',np.array(a,float),np.array(b,float),ra,rb)
def ell(c,r):return ('e',np.array(c,float),np.array(r,float))
P=[]
for s in(1,-1):
    sx=lambda v:np.array([v[0]*s,v[1],v[2]])
    ua,la,ha=('upperarm_l','lowerarm_l','hand_l')
    P+= [seg(sx(H('clavicle_l')+[-.13,0,.01]),sx(H(ua)),.046,.05),
         seg(sx([.03,.005,1.425]),sx(H(ua)+[-.02,0,.02]),.038,.044),
         ell(sx(H(ua)+[.0,.004,-.014]),[.056,.056,.062]),
         seg(sx(H(ua)),sx(H(la)),.056 if M else .05,.043 if M else .039),
         seg(sx(H(la)),sx(H(ha)),.043 if M else .038,.028),
         seg(sx(H('thigh_l')),sx(H('calf_l')),.098 if M else .105,.06),
         seg(sx(H('calf_l')),sx(H('foot_l')+[0,0,-.012]),.06,.033),
         ell(sx(H('calf_l')+(T('calf_l')-H('calf_l'))*.28+[0,.016,0]),[.05,.055,.085]),
         ell(sx([.19,-.105,.04]),[.043,.145,.034]),ell(sx([.19,.0,.062]),[.04,.046,.05]),ell(sx([.186,-.21,.024]),[.04,.06,.022]),
         ell(sx([.078,.048,.925]),[.096,.098,.1]) ]
hw=.17 if M else .152; hipx=.172 if M else .192; waist=.148 if M else .125
P+=[ell([0,.012,.985],[hipx,.105,.115]),
    ell([0,.018,1.08],[waist+.002,.098 if M else .09,.075]),
    ell([0,.03,1.2],[hw*.98 if M else .148,.112 if M else .105,.12]),
    ell([0,.036,1.31],[hw+.012 if M else .158,.114 if M else .1,.085]),
    seg([0,-.006,1.395],[0,-.014,1.46],.062,.052),
    seg([0,-.014,1.45],[0,-.044,1.535],.049,.045)]
if not M:
    for s in(1,-1):P.append(ell([s*.084,-.058,1.285],[.083,.074,.075]))
K=.04
def smin(a,b,k=K):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
res=.005;X0,X1,Y0,Y1,Z0,Z1=-.5,.5,-.34,.2,.0,1.58
xs=np.arange(X0,X1,res,dtype=np.float32);ys=np.arange(Y0,Y1,res,dtype=np.float32);zs=np.arange(Z0,Z1,res,dtype=np.float32)
G=np.stack(np.meshgrid(xs,ys,zs,indexing='ij'),-1)
D=np.full(G.shape[:3],9.,np.float32)
def prim(p):
    if p[0]=='c':
        _,a,b,ra,rb=p;ab=b-a;t=np.clip(((G-a)@ab)/(ab@ab),0,1);d=np.linalg.norm(G-(a+t[...,None]*ab),axis=-1)-(ra+(rb-ra)*t)
    else:
        _,c,r=p;q=(G-c)/r;k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/r,axis=-1);d=k0*(k0-1)/np.maximum(k1,1e-6)
    return d.astype(np.float32)
ARMS=[p for p in P if (abs(p[1][0])>.17 and p[1][2]>.9 and p[1][2]<1.4) or (p[0]=='c' and abs(p[1][0])>.1 and p[1][2]>.9 and abs(p[2][0])>.17 and p[1][2]>1.0)]
isarm=lambda p:any(p is q for q in ARMS)
Dt=np.full(G.shape[:3],9.,np.float32);Da=np.full(G.shape[:3],9.,np.float32)
for p in P:
    if isarm(p):Da=smin(Da,prim(p),.02)
    else:Dt=smin(Dt,prim(p),K)
D=smin(Dt,Da,.012)
v,f,_,_=marching_cubes(D,0,spacing=(res,res,res));v+=np.array([X0,Y0,Z0])
print('SDF',len(v),len(f))
me=bpy.data.meshes.new('cuerpo_nuevo');me.from_pydata(v.tolist(),[],f.tolist());me.update()
ob=bpy.data.objects.new('cuerpo_nuevo',me);bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
for i in range(2):bpy.ops.object.shade_smooth() if i==0 else None
dm=ob.modifiers.new('d','DECIMATE');dm.ratio=15000/len(f);bpy.ops.object.modifier_apply(modifier='d')
sm=ob.modifiers.new('s','SMOOTH');sm.factor=.7;sm.iterations=10;bpy.ops.object.modifier_apply(modifier='s')
print('MALLA',len(me.vertices),len(me.polygons))

# --- pesos automáticos (calor del hueso) con Blender
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('GRUPOS',len(ob.vertex_groups))
mat=bpy.data.materials.new('piel_cuerpo_nuevo');mat.use_nodes=True
bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*(skin*np.array([.9,.84,.8])),1);bs.inputs['Roughness'].default_value=.55
me.materials.append(mat)


# --- prendas: superficie del cuerpo inflada, cortada con planos limpios y engrosada
CAM=tuple(float(x)/255 for x in (sys.argv[4] if len(sys.argv)>4 else '118,140,170').split(','))
PAN=tuple(float(x)/255 for x in (sys.argv[5] if len(sys.argv)>5 else '48,50,58').split(','))
MANGA=float(sys.argv[6]) if len(sys.argv)>6 else .95
DOBL=float(sys.argv[7]) if len(sys.argv)>7 else .035
def lin(c):return tuple(x**2.2 for x in c)
def extraer(ease,cortes,nombre,color,grosor,rug,tris,holgura=None,quitar_brazos=False,cuello=None):
    vv,ff,nn,_=marching_cubes(D,ease,spacing=(res,res,res));vv=vv+np.array([X0,Y0,Z0])
    if holgura is not None:vv=vv+nn*holgura(vv)[:,None]*-1
    m0=bpy.data.meshes.new(nombre+'_pre');m0.from_pydata(vv.tolist(),[],ff.tolist());m0.update()
    o0=bpy.data.objects.new(nombre+'_pre',m0);bpy.context.collection.objects.link(o0)
    bpy.ops.object.select_all(action='DESELECT');o0.select_set(True);bpy.context.view_layer.objects.active=o0
    d0=o0.modifiers.new('d','DECIMATE');d0.ratio=min(1,tris*1.5/max(len(ff),1));bpy.ops.object.modifier_apply(modifier='d')
    sm0=o0.modifiers.new('s','SMOOTH');sm0.factor=.6;sm0.iterations=8;bpy.ops.object.modifier_apply(modifier='s')
    bm=bmesh.new();bm.from_mesh(o0.data);bpy.data.objects.remove(o0,do_unlink=True)
    for co,no in cortes:
        g=bm.verts[:]+bm.edges[:]+bm.faces[:]
        r=bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no,clear_outer=True)
        bm.verts.ensure_lookup_table()
    if cuello:
        rx,ry,cy,zc,alto=cuello;bm.faces.ensure_lookup_table()
        dentro=[f for f in bm.faces if (lambda c:(c.x/rx)**2+((c.y-cy)/ry)**2<1 and c.z>zc)(f.calc_center_median())]
        bmesh.ops.delete(bm,geom=dentro,context='FACES_ONLY')
        bd=[e for e in bm.edges if e.is_boundary and e.verts[0].co.z>zc-.02 and (e.verts[0].co.x/(rx*1.5))**2+((e.verts[0].co.y-cy)/(ry*1.5))**2<1]
        r=bmesh.ops.extrude_edge_only(bm,edges=bd)
        for v in [g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]:v.co+=Vector((0,0,alto))
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0007)
    bmesh.ops.dissolve_degenerate(bm,dist=.0007,edges=bm.edges[:])
    # quitar piezas sueltas
    bm.faces.ensure_lookup_table();seen=set();comp=[]
    for f0 in bm.faces:
        if f0.index in seen:continue
        st=[f0];part=[];seen.add(f0.index)
        while st:
            f=st.pop();part.append(f)
            for e in f.edges:
                for g2 in e.link_faces:
                    if g2.index not in seen:seen.add(g2.index);st.append(g2)
        comp.append(part)
    for part in comp:
        zmin=min(v.co.z for f in part for v in f.verts)
        if len(part)<200 or (quitar_brazos and abs(np.mean([v.co.x for f in part for v in f.verts]))>.28):bmesh.ops.delete(bm,geom=part,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    me2=bpy.data.meshes.new(nombre);bm.to_mesh(me2);bm.free()
    o=bpy.data.objects.new(nombre,me2);bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.shade_smooth()
    for g in ob.vertex_groups:o.vertex_groups.new(name=g.name)
    dt=o.modifiers.new('t','DATA_TRANSFER');dt.object=ob;dt.use_vert_data=True;dt.data_types_verts={'VGROUP_WEIGHTS'};dt.vert_mapping='NEAREST'
    bpy.ops.object.modifier_apply(modifier='t')
    so=o.modifiers.new('g','SOLIDIFY');so.thickness=-grosor;so.offset=1;bpy.ops.object.modifier_apply(modifier='g')
    mt=bpy.data.materials.new('ropa_'+nombre);mt.use_nodes=True;b2=mt.node_tree.nodes['Principled BSDF']
    b2.inputs['Base Color'].default_value=(*lin(color),1);b2.inputs['Roughness'].default_value=rug;o.data.materials.append(mt)
    o.parent=arm;mo=o.modifiers.new('Armature','ARMATURE');mo.object=arm
    return o
SH=H('upperarm_l');EL=H('lowerarm_l');WR=H('hand_l')
def punto_brazo(f,sx):
    L1=np.linalg.norm(EL-SH);L2=np.linalg.norm(WR-EL);s_=f*(L1+L2)
    if s_<=L1:d=(EL-SH)/L1;p=SH+d*s_
    else:d=(WR-EL)/L2;p=EL+d*(s_-L1)
    return np.array([p[0]*sx,p[1],p[2]]),np.array([d[0]*sx,d[1],d[2]])
cam_cortes=[((0,0,.87),(0,0,-1)),((0,0,1.50),(0,0,1))]
for sx in(1,-1):
    p,d=punto_brazo(MANGA,sx);cam_cortes.append((tuple(p),tuple(d)))
# escote: plano inclinado que baja al frente

def hol_pant(p):
    z=p[:,2];return np.clip((.9-z)/.9,0,1)*.012+.004
def hol_cam(p):
    z=p[:,2];return .008*np.exp(-((z-1.02)/.14)**2)+.004
# Ropa interior solamente (la ropa se modela después, prenda por prenda, sobre este cuerpo)
INT=(.93,.93,.92) if SEX=='hombre' else (.9,.88,.9)
if M:
    boxer=extraer(.004,[((0,0,.975),(0,0,1)),((0,0,.80),(0,0,-1))],'calzoncillo',(.16,.17,.22),.0016,.9,9000,lambda p:np.full(len(p),.003),True)
else:
    slip=extraer(.004,[((0,0,.985),(0,0,1)),((0,0,.855),(0,0,-1))],'calzon',(.82,.80,.84),.0014,.85,9000,lambda p:np.full(len(p),.002),True)
    brasier=extraer(.004,[((0,0,1.22),(0,0,-1)),((0,0,1.345),(0,0,1)),((0,.02,0),(0,1,0))],'brasier',(.82,.80,.84),.0014,.85,6000,lambda p:np.full(len(p),.002),False)



# --- la camisa no sigue a las piernas: sus pesos de muslo pasan a la pelvis
def fusionar(o,origen,destino):
    gd=o.vertex_groups.get(destino)
    for n in origen:
        g=o.vertex_groups.get(n)
        if not g:continue
        for v in o.data.vertices:
            for ge in v.groups:
                if ge.group==g.index:
                    w=ge.weight;g.remove([v.index]);gd.add([v.index],w,'ADD')

# --- zapatos
def zapato(sx):
    gx=np.arange(.08,.32,.004,dtype=np.float32);gy=np.arange(-.34,.1,.004,dtype=np.float32);gz=np.arange(0,.13,.004,dtype=np.float32)
    g=np.stack(np.meshgrid(gx,gy,gz,indexing='ij'),-1)
    def e(c,r):
        q=(g-np.array(c))/np.array(r);k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/np.array(r),axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
    d=e([.19,-.105,.047],[.052,.172,.05]);d=smin(d,e([.19,.0,.07],[.05,.06,.06]),.03);d=smin(d,e([.19,-.2,.04],[.044,.075,.038]),.03)
    d=np.maximum(d,-(g[...,2]-0.004)*-1*0-(g[...,2]-.0)*0)  # base plana
    d=np.maximum(d,(.004-g[...,2]))
    vv,ff,_,_=marching_cubes(d,0,spacing=(.004,.004,.004));vv=vv+np.array([.08,-.34,0])
    vv[:,0]*=sx
    if sx<0:ff=ff[:,::-1]
    bm=bmesh.new();vs=[bm.verts.new(x) for x in vv.tolist()]
    for t in ff.tolist():
        try:bm.faces.new([vs[t[0]],vs[t[1]],vs[t[2]]])
        except ValueError:pass
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.088),plane_no=(0,0,1),clear_outer=True)
    nm='zapato_l' if sx>0 else 'zapato_r'
    me3=bpy.data.meshes.new(nm);bm.to_mesh(me3);bm.free()
    o=bpy.data.objects.new(nm,me3);bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.shade_smooth()
    dd=o.modifiers.new('d','DECIMATE');dd.ratio=min(1,2500/max(len(me3.polygons),1));bpy.ops.object.modifier_apply(modifier='d')
    sm4=o.modifiers.new('s','SMOOTH');sm4.factor=.7;sm4.iterations=14;bpy.ops.object.modifier_apply(modifier='s')
    for gg in ob.vertex_groups:o.vertex_groups.new(name=gg.name)
    o.vertex_groups['foot_l' if sx>0 else 'foot_r'].add(list(range(len(o.data.vertices))),1.0,'REPLACE')
    so=o.modifiers.new('g','SOLIDIFY');so.thickness=-.003;so.offset=1;bpy.ops.object.modifier_apply(modifier='g')
    mt=bpy.data.materials.new('ropa_zapato');mt.use_nodes=True;b2=mt.node_tree.nodes['Principled BSDF']
    b2.inputs['Base Color'].default_value=(.02,.018,.017,1);b2.inputs['Roughness'].default_value=.55;o.data.materials.append(mt)
    o.parent=arm;mo=o.modifiers.new('Armature','ARMATURE');mo.object=arm

# --- pelo y cejas modelados sobre la cabeza
from mathutils.bvhtree import BVHTree
CAB=tuple(float(x)/255 for x in (sys.argv[8] if len(sys.argv)>8 else '32,24,20').split(','))
bmh=bmesh.new();bmh.from_mesh(body.data);bmh.verts.ensure_lookup_table();bmh.faces.ensure_lookup_table()
bvh=BVHTree.FromBMesh(bmh)
def corona(c):
    cx=Vector((0,-.04,1.60));d=c-cx;r=d.length
    if r<1e-6:return False
    el=d.z/r;f=max(-1,min(1,(c.y+.04)/.09))
    return el>.1-.62*f and c.z>1.50
sel=[f for f in bmh.faces if corona(f.calc_center_median()) and all(v.co.z>1.50 for v in f.verts)]
nf=bmesh.new();mp={};nacc={}
key=lambda v:(round(v.co.x,4),round(v.co.y,4),round(v.co.z,4))
for f in sel:
    for v in f.verts:nacc[key(v)]=nacc.get(key(v),Vector((0,0,0)))+v.normal
for f in sel:
    vs=[]
    for v in f.verts:
        k=key(v)
        if k not in mp:mp[k]=nf.verts.new(v.co+nacc[k].normalized()*.009)
        vs.append(mp[k])
    try:nf.faces.new(vs)
    except ValueError:pass
mh=bpy.data.meshes.new('pelo_cabello');nf.to_mesh(mh);nf.free()
oh=bpy.data.objects.new('pelo_cabello',mh);bpy.context.collection.objects.link(oh)
bpy.ops.object.select_all(action='DESELECT');oh.select_set(True);bpy.context.view_layer.objects.active=oh;bpy.ops.object.shade_smooth()
sm5=oh.modifiers.new('s','SMOOTH');sm5.factor=.5;sm5.iterations=4;bpy.ops.object.modifier_apply(modifier='s')
so=oh.modifiers.new('g','SOLIDIFY');so.thickness=-.007;so.offset=1;bpy.ops.object.modifier_apply(modifier='g')
for gg in ob.vertex_groups:oh.vertex_groups.new(name=gg.name)
oh.vertex_groups['head'].add(list(range(len(oh.data.vertices))),1.0,'REPLACE')
mt=bpy.data.materials.new('pelo_cabello');mt.use_nodes=True;b2=mt.node_tree.nodes['Principled BSDF']
b2.inputs['Base Color'].default_value=(*lin(CAB),1);b2.inputs['Roughness'].default_value=.6;oh.data.materials.append(mt)
oh.parent=arm;mo=oh.modifiers.new('Armature','ARMATURE');mo.object=arm
# cejas: cintas afinadas apoyadas en la piel
def ceja(sx):
    pts=[]
    for i in range(9):
        t=i/8;x=sx*(.012+.042*t);z=1.612+.014*math.sin(math.pi*min(1,t*.85+.05))-.004*t
        hit=bvh.ray_cast(Vector((x,-.4,z)),Vector((0,1,0)))
        if hit[0] is None:continue
        pts.append((hit[0]+hit[1]*.0012,hit[1],t))
    bmb=bmesh.new();rows=[]
    for p,n,t in pts:
        w=.0042*(1-.55*t)+.0012;pos=p;neg=p
        rows.append((bmb.verts.new(p+Vector((0,0,w))),bmb.verts.new(p+Vector((0,0,-w)))))
    for i in range(len(rows)-1):
        try:bmb.faces.new([rows[i][0],rows[i+1][0],rows[i+1][1],rows[i][1]])
        except ValueError:pass
    nm='pelo_ceja_'+('l' if sx>0 else 'r')
    mc=bpy.data.meshes.new(nm);bmb.to_mesh(mc);bmb.free();oc=bpy.data.objects.new(nm,mc);bpy.context.collection.objects.link(oc)
    for gg in ob.vertex_groups:oc.vertex_groups.new(name=gg.name)
    oc.vertex_groups['head'].add(list(range(len(mc.vertices))),1.0,'REPLACE')
    mm=bpy.data.materials.new('pelo_ceja');mm.use_nodes=True;mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(tuple(c*.8 for c in CAB)),1);mc.materials.append(mm)
    oc.parent=arm;mo=oc.modifiers.new('Armature','ARMATURE');mo.object=arm
ceja(1);ceja(-1)
bmh.free()
# --- quitar ropa y pelo viejos; dejar cuerpo, ojos, armadura
for o in list(bpy.data.objects):
    if o.type=='MESH' and (o.name.endswith('_ropa') or o.name.endswith('_pelo') or o.name=='Icosphere'):bpy.data.objects.remove(o,do_unlink=True)
arm.data.pose_position='POSE'
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True,export_apply=False)
print('LISTO',dst)
