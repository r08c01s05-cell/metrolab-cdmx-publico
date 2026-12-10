# Ojos, cejas, pestañas, ropa interior y peinados sobre el cuerpo de mh_cuerpo.py.
# Uso: python3 mh_extras.py in.glb out.glb hombre|mujer peinado [r,g,b pelo] [r,g,b iris]
import bpy,bmesh,sys,math,json,random,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src,dst,SEX,ESTILO=sys.argv[1:5]
CAB=tuple(float(x) for x in (sys.argv[5] if len(sys.argv)>5 else '40,28,22').split(','))
IRIS=tuple(float(x) for x in (sys.argv[6] if len(sys.argv)>6 else '78,48,28').split(','))
SEED=int(sys.argv[7]) if len(sys.argv)>7 else 1
random.seed(SEED);rng=np.random.default_rng(SEED)
info=json.load(open(src+'.json'));ALT=info['altura'];K=ALT/1.70
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.data.pose_position='REST'
body=bpy.data.objects['cuerpo_mh']
for o in [o for o in bpy.data.objects if o.type=='MESH' and o is not body]:bpy.data.objects.remove(o,do_unlink=True)
lin=lambda c:tuple((x/255)**2.2 for x in c)
def mat(nombre,color,rug=.6,alpha=None):
    m=bpy.data.materials.new(nombre);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*lin(color),1);b.inputs['Roughness'].default_value=rug;return m
def vg_head(o,idx=None,bone='head'):
    for g in arm.data.bones:o.vertex_groups.new(name=g.name)
    o.vertex_groups[bone].add(list(range(len(o.data.vertices))) if idx is None else idx,1.0,'REPLACE')
def atar(o):
    o.parent=arm;mo=o.modifiers.new('Armature','ARMATURE');mo.object=arm
def objeto(nombre,verts,faces,mats,matidx=None):
    me=bpy.data.meshes.new(nombre);me.from_pydata([list(v) for v in verts],[],faces);me.update()
    for m in mats:me.materials.append(m)
    if matidx:
        for p,i in zip(me.polygons,matidx):p.material_index=i
    o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o);return o
bm0=bmesh.new();bm0.from_mesh(body.data);bm0.verts.ensure_lookup_table();bm0.faces.ensure_lookup_table()
bvh=BVHTree.FromBMesh(bm0)
EL=np.array(info['ojo_l']);ER=np.array(info['ojo_r'])
# ---------------- ojos: esfera con esclera, iris y pupila
def ojo(c,lado):
    r=.0117*K;n_u,n_v=24,16;verts=[];faces=[];mi=[]
    for j in range(n_v+1):
        th=math.pi*j/n_v
        for i in range(n_u):
            ph=2*math.pi*i/n_u;verts.append((c[0]+r*math.sin(th)*math.cos(ph),c[1]-r*math.cos(th),c[2]+r*math.sin(th)*math.sin(ph)))
    for j in range(n_v):
        for i in range(n_u):
            a=j*n_u+i;b=j*n_u+(i+1)%n_u;faces.append([a,b,b+n_u,a+n_u])
            ang=math.pi*(j+.5)/n_v;mi.append(2 if ang<.27 else 1 if ang<.62 else 0)
    o=objeto('ojo_'+lado,verts,faces,[mat('ojos_esclera',(235,230,224),.25),mat('ojos_iris',IRIS,.3),mat('ojos_pupila',(6,5,5),.2)],mi)
    # el eje 'frente' de la esfera es -y: el polo j=0 queda en -y
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth();vg_head(o);atar(o)
ojo(EL,'l');ojo(ER,'r')
# ---------------- cejas y pestañas: trazos de vello sobre la piel
def sobre_piel(x,z,y0=-.5):
    h=bvh.ray_cast(Vector((x,y0,z)),Vector((0,1,0)));return (h[0],h[1]) if h[0] else (None,None)
def trazo(p,n,d,largo,ancho,curva=.0):
    # cinta fina: arranca en p, se apoya en la piel y se levanta un poco
    d=(d-n*d.dot(n)).normalized();w=n.cross(d).normalized()
    pts=[p+n*.0008,p+d*largo*.5+n*(.0012+curva),p+d*largo+n*(.0016+curva*2)]
    v=[];f=[]
    for i,q in enumerate(pts):
        t=i/2;a=ancho*(1-.8*t)/2;v+= [q-w*a,q+w*a]
    for i in range(2):f.append([2*i,2*i+1,2*i+3,2*i+2])
    return v,f
def vello(nombre,trazos,color,rug=.7):
    V=[];F=[]
    for v,f in trazos:
        o=len(V);V+=v;F+=[[a+o for a in q] for q in f]
    ob_=objeto(nombre,V,F,[mat('pelo_'+nombre,color,rug)]);bpy.context.view_layer.objects.active=ob_;ob_.select_set(True);bpy.ops.object.shade_smooth();vg_head(ob_);atar(ob_)
tz=[];tp=[]
for c,sg,lado in((EL,1,'l'),(ER,-1,'r')):
    ex,ey,ez=c
    for i in range(80):
        t=rng.random();x=ex+sg*(-.021+.058*t)*K*(-1 if False else 1)
        x=ex+(-.016+.048*t)*K*(1 if sg>0 else -1)
        z=ez+(.0175+.0065*math.sin(math.pi*min(1,t*.9+.05))-.004*t)*K+rng.normal(0,.0012)
        p,n=sobre_piel(x,z)
        if p is None:continue
        d=Vector(((1 if sg>0 else -1)*1,0,.35*(1-t*1.1)+(.5 if t<.2 else 0)*0)).normalized()
        d=Vector(((1 if sg>0 else -1)*(.9),0,.35-.9*t+.1)).normalized()
        tz.append(trazo(p,n,d,.0075*K*(1.3-.5*t),.0017*K))
    # pestañas superiores
    for i in range(22):
        ang=math.radians(-55+110*i/21);r=.0118*K
        q=Vector((ex+math.sin(ang)*r*0.95*sg*-1*-1,ey-r*.93,ez+math.cos(ang)*r*.82+.0016))
        d=Vector((.2*math.sin(ang)*sg,-.55,.9)).normalized()
        tp.append(trazo(q,Vector((0,-1,0)),d,.0068*K,.0007*K,.0016))
vello('cejas',tz,tuple(c*.85 for c in CAB));vello('pestanas',tp,tuple(c*.7 for c in CAB))
# ---------------- ropa interior moldeada sobre el cuerpo
Z0=np.array([v.co.z for v in body.data.vertices])
def prenda(nombre,zlo,zhi,xmax,color,grosor=.0016,ease=.0022,pend=0):
    bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    drop=[f for f in bm.faces if not(zlo-.03<f.calc_center_median().z<zhi+.03 and abs(f.calc_center_median().x)<xmax)]
    bmesh.ops.delete(bm,geom=drop,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for v in bm.verts:v.co+=v.normal*ease
    cuts=[((0,0,zhi),(0,0,1)),((0,0,zlo),(0,0,-1))]
    if pend:
        cz=zlo-.03*pend;nn_=math.hypot(pend,1);cuts+=[((0,0,cz),(pend/nn_,0,-1/nn_)),((0,0,cz),(-pend/nn_,0,-1/nn_))]
        cuts[1]=((0,0,zlo-.06),(0,0,-1))
    for co,no in cuts:
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    me=bpy.data.meshes.new(nombre);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o)
    o.data.materials.append(mat('ropa_'+nombre,color,.85))
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth()
    for g in arm.data.bones:o.vertex_groups.new(name=g.name)
    dt=o.modifiers.new('t','DATA_TRANSFER');dt.object=body;dt.use_vert_data=True;dt.data_types_verts={'VGROUP_WEIGHTS'};dt.vert_mapping='NEAREST'
    bpy.ops.object.modifier_apply(modifier='t')
    so=o.modifiers.new('g','SOLIDIFY');so.thickness=-grosor;so.offset=1;bpy.ops.object.modifier_apply(modifier='g');atar(o)
NEGRO=(24,24,27)
import numpy as _np
from PIL import Image as _PI
def tejido_img(col,path):
    n=128;y,x=_np.mgrid[0:n,0:n].astype(_np.float32)
    pt=(_np.sin(x*2*math.pi/8)*.5+.5)*(.75+.25*_np.sin((y+(x//8)*3)*2*math.pi/8))
    r=_np.random.default_rng(3).normal(0,.03,(n,n)).astype(_np.float32)
    k=_np.clip(.82+.3*pt+r,0,1.3)
    im=_np.stack([_np.clip(col[i]*k,0,255) for i in range(3)],-1).astype(_np.uint8);_PI.fromarray(im,'RGB').save(path)
_tp='/home/claude/work/n/ropa_nueva_tejido.png';tejido_img((34,34,38),_tp)
_ti=bpy.data.images.load(_tp);_ti.name='ropa_nueva_tejido';_ti.pack()
def mat_tej(nombre,rug=.88):
    m=bpy.data.materials.new(nombre);m.use_nodes=True;nt=m.node_tree;b_=nt.nodes['Principled BSDF'];b_.inputs['Roughness'].default_value=rug
    t=nt.nodes.new('ShaderNodeTexImage');t.image=_ti;nt.links.new(t.outputs['Color'],b_.inputs['Base Color']);return m
def yc_en(z):
    ys=[v.co.y for v in body.data.vertices if abs(v.co.z-z)<.01*K and abs(v.co.x)<.12*K];return sum(ys)/len(ys)
def anillo(z,a0,a1,n=18,lado=1):
    yc0=yc_en(z);pts=[]
    for i in range(n):
        th=math.radians(a0+(a1-a0)*i/(n-1));h=bvh.ray_cast(Vector((0,yc0,z)),Vector((lado*math.sin(th),-math.cos(th),0)))
        if h[0] is not None:pts.append(h[0])
    return pts
def hug(p0,p1,n=10):
    out=[]
    for i in range(n):
        p=p0+(p1-p0)*(i/(n-1));h=bvh.find_nearest(p);out.append(h[0] if h[0] is not None else p)
    return out
def pesos(o):
    for g in arm.data.bones:o.vertex_groups.new(name=g.name)
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    dt=o.modifiers.new('t','DATA_TRANSFER');dt.object=body;dt.use_vert_data=True;dt.data_types_verts={'VGROUP_WEIGHTS'};dt.vert_mapping='NEAREST';bpy.ops.object.modifier_apply(modifier='t');atar(o)
def lazos(bm):
    be=[e for e in bm.edges if len(e.link_faces)==1];ady={}
    for e in be:
        for v in e.verts:ady.setdefault(v,[]).append(e.other_vert(v))
    vis=set();res=[]
    for v0 in ady:
        if v0 in vis:continue
        lo=[v0];vis.add(v0);cur=v0
        while True:
            nx=[w for w in ady[cur] if w not in vis]
            if not nx:break
            cur=nx[0];vis.add(cur);lo.append(cur)
        if len(lo)>6:res.append(lo)
    return res
def pieza(nombre,coarse,keep,ease=.0035,th=.0016,cuts=3,bw=lambda p:.006,pouch=None,sm=6):
    bm=bmesh.new();bm.from_mesh(body.data);bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not coarse(f.calc_center_median())],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    if pouch:
        for v in bm.verts:v.co=pouch(v.co)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    # fieltro de la tela: sobre la piel con holgura; posición y normal suaves
    ease=max(ease,.0065);th=max(th,.0036)
    if sm>6:ease=max(ease,.0115);th=max(th,.0026)
    for v in bm.verts:
        h=bvh.find_nearest(v.co)
        if h[0] is not None:v.co=h[0]+h[1]*ease
    # la tela se tensa entre puntos de apoyo: se suaviza la capa y luego se garantiza la holgura
    inter=[v for v in bm.verts if not v.is_boundary]
    for _ in range(sm):
        nuevo={v:(sum((w.co for w in [e.other_vert(v) for e in v.link_edges]),Vector((0,0,0)))/len(v.link_edges))*.6+v.co*.4 for v in inter if v.link_edges}
        for v,p in nuevo.items():v.co=p
    for v in bm.verts:
        h=bvh.find_nearest(v.co)
        if h[0] is not None and (v.co-h[0]).dot(h[1])<ease*(1.2 if sm>6 else .85):v.co=h[0]+h[1]*ease*(1.2 if sm>6 else .85)
    if sm>6:
        for _ in range(8):
            nuevo={v:(sum((w.co for w in [e.other_vert(v) for e in v.link_edges]),Vector((0,0,0)))/len(v.link_edges))*.5+v.co*.5 for v in inter if v.link_edges}
            for v,p in nuevo.items():v.co=p
    ls=lazos(bm);bandas=[]
    chicos=[l for l in ls if len(l)<30];ls=[l for l in ls if len(l)>=30] or ls
    if chicos:
        ev=set(v for l in chicos for v in l);resto=[e for e in bm.edges if len(e.link_faces)==1 and e.verts[0] in ev and e.verts[1] in ev]
        try:bmesh.ops.holes_fill(bm,edges=resto,sides=30)
        except Exception:pass
    for lo in ls:
        n_=len(lo);P=[v.co.copy() for v in lo];OUT=[]
        for v in lo:
            fc=v.link_faces[0].calc_center_median();OUT.append((v.co-fc))
        for _ in range(30):P=[P[i]*.5+(P[i-1]+P[(i+1)%n_])*.25 for i in range(n_)]
        for i,v in enumerate(lo):
            h=bvh.find_nearest(P[i])
            if h[0] is not None:v.co=h[0]+h[1]*ease
        N_=[];Q=[]
        for p in P:
            h=bvh.find_nearest(p);Q.append(h[0]+h[1]*(ease+.0008) if h[0] is not None else p);N_.append(h[1] if h[0] is not None else Vector((0,-1,0)))
        V=[];F=[];SD=[]
        for i in range(n_):
            t=Q[(i+1)%n_]-Q[i-1];SD.append(t.cross(N_[i]).normalized())
        for i in range(1,n_):
            if SD[i].dot(SD[i-1])<0:SD[i]=-SD[i]
        if sum(SD[i].dot(OUT[i]) for i in range(n_))<0:SD=[-x for x in SD]
        for i in range(n_):
            sd=SD[i];w=bw(Q[i]);V+=[Q[i]-sd*.62*w,Q[i]+sd*.38*w]
        for i in range(n_):
            j=(i+1)%n_;F.append([2*i,2*i+1,2*j+1,2*j])
        me=bpy.data.meshes.new(nombre+'_b');me.from_pydata([list(v) for v in V],[],F);me.update()
        o=bpy.data.objects.new(nombre+'_b',me);bpy.context.collection.objects.link(o);me.materials.append(mat_tej('ropa_'+nombre+'_elastico',.8))
        # que la normal mire hacia afuera del cuerpo
        if me.polygons and me.polygons[0].normal.dot(N_[0])<0:
            bm2=bmesh.new();bm2.from_mesh(me);bmesh.ops.reverse_faces(bm2,faces=bm2.faces[:]);bm2.to_mesh(me);bm2.free()
        uv=me.uv_layers.new(name='UVMap')
        for lp in me.loops:
            c=me.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(c.x/.04+c.y/.04,c.z/.04)
        bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth()
        so=o.modifiers.new('g','SOLIDIFY');so.thickness=.0034;so.offset=1;bpy.ops.object.modifier_apply(modifier='g')
        pesos(o)
    me=bpy.data.meshes.new(nombre);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(o)
    me.materials.append(mat_tej('ropa_'+nombre,.9));uv=me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        c=me.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(c.x/.04+c.y/.04,c.z/.04)
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth()
    so=o.modifiers.new('g','SOLIDIFY');so.thickness=th;so.offset=-1;bpy.ops.object.modifier_apply(modifier='g');pesos(o);return o
def cordon(nombre,pts,r=.0016,cola=0.0):
    P=[];N_=[]
    for p in pts:
        h=bvh.find_nearest(p);P.append(h[0] if h[0] is not None else p);N_.append(h[1] if h[0] is not None else Vector((0,-1,0)))
    if cola>0:
        for i in range(1,5):
            P.append(P[-1]+Vector((0,.004*K,-cola*K/4)));N_.append(N_[-1])
    V=[];F=[];m=6
    for i in range(len(P)):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();n=N_[i];sd=t.cross(n).normalized()
        c=P[i]+n*(r+.0006)
        for k in range(m):
            a_=2*math.pi*k/m;V.append(c+(sd*math.cos(a_)+n*math.sin(a_))*r)
    for i in range(len(P)-1):
        for k in range(m):
            k2=(k+1)%m;F.append([i*m+k,i*m+k2,(i+1)*m+k2,(i+1)*m+k])
    o=objeto(nombre,V,F,[mat_tej('ropa_'+nombre,.7)]);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.shade_smooth()
    uv=o.data.uv_layers.new(name='UVMap')
    for lp in o.data.loops:uv.data[lp.index].uv=(0.1,0.1)
    pesos(o)
Y0=yc_en(.80*K)
if SEX=='hombre' and not __import__('os').environ.get('ROPA'):
    zt=.945*K
    def zb(ax,atras):return (.815*K-(.02*K if atras else 0))+(min(ax,.155*K)/(.155*K))**1.05*.13*K
    coarse=lambda c:.74*K<c.z<.99*K and abs(c.x)<.20*K
    def keep(c):
        return c.z<zt and c.z>zb(abs(c.x),c.y>Y0) and abs(c.x)<.155*K
    def pouch(p):
        if p.y<Y0-.01*K and abs(p.x)<.06*K and .79*K<p.z<.90*K:
            g=math.exp(-(p.x/(.032*K))**2)*math.sin(math.pi*min(1,max(0,(p.z-.79*K)/(.11*K))))
            return Vector((p.x,p.y-.016*K*g,p.z))
        return p
    pieza('slip',coarse,keep,ease=.0042,th=.0018,bw=lambda p:(.016*K if p.z>zt-.014*K else .0085*K),pouch=pouch)
elif SEX=="mujer" and not __import__("os").environ.get("ROPA"):
    # Parte de abajo tipo bikini de triángulos con tiras: frente, tira central (entrepierna) y espalda angosta
    zt=.92*K;za=.81*K
    def tri(c,anch):return abs(c.x)<anch*(c.z-za)/(zt-za)
    coarse=lambda c:.76*K<c.z<.96*K and abs(c.x)<.16*K
    def keep(c):
        if c.z>zt:return False
        if abs(c.x)<.012*K and c.z>.775*K:return True
        if c.y<Y0:return tri(c,.128*K)
        return tri(c,.058*K)
    pieza('bikini_abajo',coarse,keep,ease=.0036,th=.0014,bw=lambda p:(.009*K if p.z>zt-.008*K else .0065*K))
    ext_cad=[]
    for lado in (1,-1):
        pts=anillo(zt-.004*K,lado*52,lado*158,22,1)
        if pts:
            esq=Vector((lado*.126*K,Y0-.14*K,zt-.003*K));pts=hug(esq,pts[0],5)+pts
            cordon('tira_cadera_%d'%lado,pts,.0026,.0)
            ext_cad.append(pts[-1])
    if len(ext_cad)==2:cordon('tira_espalda',hug(ext_cad[0],ext_cad[1],10),.0026,.0)
    caras=[v.co.copy() for v in body.data.vertices if 1.0*K<v.co.z<1.26*K and .03*K<abs(v.co.x)<.16*K]
    zn=1.40*K;sel=[v.co.y for v in body.data.vertices if abs(v.co.z-zn)<.012*K and abs(v.co.x)<.05*K];yn=sum(sel)/max(1,len(sel))
    centros=[];ext_ban=[];ext_nuca=[]
    for lado in (1,-1):
        cs=[c for c in caras if c.x*lado>0];N=min(cs,key=lambda c:c.y);cx,cz=N.x*.68,N.z;centros.append((cx,cz))
        def dentro(c,lado=lado,cx=cx,cz=cz,N=N):
            u=(c.x-cx)/(.11*K);v=(c.z-(cz+.002*K))/(.088*K)
            return c.x*lado>0 and c.y<N.y+.065*K and -1.0<v<1.0 and abs(u)<(1.0-.92*(v+1)/2)
        pieza('copa_%d'%lado,lambda c,lado=lado:1.0*K<c.z<1.27*K and c.x*lado>0.01*K and abs(c.x)<.2*K,dentro,ease=.0042,th=.0015,bw=lambda p:.0075*K,sm=45)
        A=Vector((cx*.82,N.y,cz+.062*K));B=Vector((lado*.04*K,yn+.03*K,zn+.05*K))
        nuca=anillo(zn+.05*K,lado*70,lado*175,12,1)
        cordon('halter_%d'%lado,hug(A,B,14)+nuca,.0026,.0)
        if nuca:ext_nuca.append(nuca[-1])
        pts=anillo(cz-.052*K,lado*48,lado*170,22,1)
        if pts:
            esq=Vector((cx+lado*.10*K,N.y,cz-.086*K));pts=hug(esq,pts[0],5)+pts
            cordon('banda_%d'%lado,pts,.0026,.0);ext_ban.append(pts[-1])
    if len(ext_nuca)==2:cordon('nudo_nuca',hug(ext_nuca[0],ext_nuca[1],6),.0026,.0)
    if len(ext_ban)==2:cordon('banda_espalda',hug(ext_ban[0],ext_ban[1],10),.0026,.0)
    # cordón corto que une las dos copas al centro
    (c1,z1),(c2,z2)=centros
    cordon('union_copas',hug(Vector((c1*.6,-.19*K,z1-.04*K)),Vector((c2*.6,-.19*K,z2-.04*K)),6),.0024)
# ---------------- ropa del hombre (env ROPA='playera,pantalon' | 'camisa,pantalon')
import os as _os2
if _os2.environ.get('ROPA'):
    exec(open('/home/claude/work/tools/ropa_hombre.py').read())
    exec(open('/home/claude/work/tools/ropa_acc.py').read())
    exec(open('/home/claude/work/tools/ropa_mujer.py').read())
    exec(open('/home/claude/work/tools/ropa_bolsas.py').read())
    for _it in _os2.environ['ROPA'].split(';'):
        _n,_,_c=_it.partition(':');_kw={'rgb':tuple(float(x) for x in _c.split(','))} if _c else {}
        if _n=='playera':playera(**_kw)
        elif _n=='pantalon':pantalon(**_kw)
        elif _n=='camisa':camisa(**_kw)
        elif _n in ('tenis','botas','casco','chaleco','blusa','top','short','falda','vestido','pantalonm','capri','falda_larga','vestido_largo','blusa_larga','mochila','bolso','bolsa','maleta','medias','calcetas','mallas','zapatilla','sandalia'):globals()[_n](**_kw)
# ---------------- tono de piel opcional (env PIEL='r,g,b' en sRGB 0-255)
import os as _os
if _os.environ.get('PIEL'):
    _c=[float(x) for x in _os.environ['PIEL'].split(',')]
    for _m in bpy.data.materials:
        if _m.name.startswith('piel_') and _m.use_nodes:
            _m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(_c),1)
# ---------------- peinados
exec(open('/home/claude/work/tools/peinados.py').read())
arm.data.pose_position='POSE'
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
print('LISTO',dst)
