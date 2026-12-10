# Ropa del hombre armada como prendas de patrón: cada prenda sale de piezas (delantero, espalda, mangas, piernas)
# recortadas sobre el cuerpo con holgura, tela con grosor, bordes con dobladillo/rib/puño y pesos al esqueleto.
import math
SEG={}
for b_ in arm.data.bones:SEG[b_.name]=(b_.head_local.copy(),b_.tail_local.copy())
def _dseg(p,a,b):
    ab=b-a;t=max(0,min(1,(p-a).dot(ab)/max(1e-9,ab.dot(ab))));return (p-(a+ab*t)).length,t
_GN={g.index:g.name for g in body.vertex_groups}
_VW=[]
for v_ in body.data.vertices:
    d_={}
    for g_ in v_.groups:
        n_=_GN[g_.group]
        if n_ in SEG and not n_.startswith(('index','middle','pinky','ring','thumb')) and n_ not in('head','Root'):d_[n_]=d_.get(n_,0)+g_.weight
    _VW.append(d_)
bm0.faces.ensure_lookup_table()
_FD={}
def hueso(p,grupo=None):
    h=bvh.find_nearest(p);fi=h[2]
    if fi not in _FD:
        acc={}
        for v in bm0.faces[fi].verts:
            for n_,w in _VW[v.index].items():acc[n_]=acc.get(n_,0)+w
        _FD[fi]=max(acc,key=acc.get) if acc else 'spine_02'
    n=_FD[fi];a_,b_=SEG[n];d,t=_dseg(p,a_,b_);return n,t
def esbrazo(p):
    n,t=hueso(p)
    if n.startswith(('upperarm','lowerarm')):return n,t
    if n.startswith('hand'):return n,t
    return None
_cache_img={}
def tela(rgb,nombre):
    if nombre in _cache_img:return _cache_img[nombre]
    from PIL import Image as PI
    tipo='sarga' if ('pantalon' in nombre or 'short' in nombre or 'capri' in nombre or 'mochila' in nombre or 'bolsa' in nombre) else ('popelina' if any(k in nombre for k in ('camisa','cuello','tenis','falda','vestido','blusa')) else 'jersey')
    g=np.asarray(PI.open('/home/claude/work/tools/telas/%s.png'%tipo).convert('L'),np.float32)/140.0
    im=np.stack([np.clip(rgb[i]*g,0,255) for i in range(3)],-1).astype(np.uint8)
    import os;os.makedirs('/tmp/tela_%d'%os.getpid(),exist_ok=True);p='/tmp/tela_%d/%s.png'%(os.getpid(),nombre);PI.fromarray(im,'RGB').save(p)
    img=bpy.data.images.load(p);img.name=nombre;img.pack();_cache_img[nombre]=img;return img
def mat_ropa(nombre,rgb,rug=.9):
    m=bpy.data.materials.new(nombre);m.use_nodes=True;nt=m.node_tree;b_=nt.nodes['Principled BSDF'];b_.inputs['Roughness'].default_value=rug
    t=nt.nodes.new('ShaderNodeTexImage');t.image=tela(rgb,'ropa_nueva_'+nombre.replace(' ','_'));nt.links.new(t.outputs['Color'],b_.inputs['Base Color']);return m
def uvplano(me):
    uv=me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        c=me.vertices[lp.vertex_index].co;uv.data[lp.index].uv=((c.x+c.y)/.028,c.z/.028)
def prenda(nombre,rgb,coarse,keep,ease,th=.0035,sm=10,bw=lambda p,n:.012,cuts=2,pouch=None,rug=.9,fin=6,clr=.7):
    """ease(p,hueso)->holgura en metros; bw(p,hueso)->ancho del borde (dobladillo/puño/rib)."""
    bm=bmesh.new();bm.from_mesh(body.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0008);bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not coarse(f.calc_center_median())],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    if cuts:bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    E_={}
    for v in bm.verts:
        h=bvh.find_nearest(v.co)
        hn,tt=hueso(v.co);e=ease(v.co,hn,tt);E_[v]=e
        v.co=h[0]+h[1]*e
    # los pantalones no deben cruzarse entre las piernas
    if pouch:
        for v in bm.verts:v.co=pouch(v.co)
    inter=[v for v in bm.verts if not v.is_boundary]
    for _ in range(sm):
        nuevo={v:(sum((w.co for w in [e.other_vert(v) for e in v.link_edges]),Vector((0,0,0)))/len(v.link_edges))*.55+v.co*.45 for v in inter if v.link_edges}
        for v,p in nuevo.items():v.co=p
    for v in bm.verts:
        h=bvh.find_nearest(v.co);e=E_[v]
        if h[0] is not None and (v.co-h[0]).dot(h[1])<e*.8:v.co=h[0]+h[1]*e*.8
        if pouch:v.co=pouch(v.co)
    for _ in range(fin):
        nuevo={v:(sum((w.co for w in [e.other_vert(v) for e in v.link_edges]),Vector((0,0,0)))/len(v.link_edges))*.5+v.co*.5 for v in inter if v.link_edges}
        for v,p in nuevo.items():v.co=p
    for v in bm.verts:
        h=bvh.find_nearest(v.co);e=E_[v]
        if h[0] is not None and (v.co-h[0]).dot(h[1])<e*clr:v.co=h[0]+h[1]*e*clr
    for _ in range(16):
        nuevo={v:(sum((w.co for w in [e.other_vert(v) for e in v.link_edges]),Vector((0,0,0)))/len(v.link_edges))*.6+v.co*.4 for v in inter if v.link_edges}
        for v,p in nuevo.items():v.co=p
    for v in (bm.verts if nombre.startswith('pantalon') else []):
        h=bvh.find_nearest(v.co);e=E_[v]
        if h[0] is not None and (v.co-h[0]).dot(h[1])<e*clr*.9:v.co=h[0]+h[1]*e*clr*.9
    try:bmesh.ops.dissolve_degenerate(bm,dist=2e-5,edges=bm.edges[:])
    except Exception:pass
    inter=[v for v in inter if v.is_valid]
    ls=lazos(bm);chicos=[l for l in ls if len(l)<24];ls=[l for l in ls if len(l)>=24] or ls
    if chicos:
        ev=set(v for l in chicos for v in l);resto=[e for e in bm.edges if len(e.link_faces)==1 and e.verts[0] in ev and e.verts[1] in ev]
        try:bmesh.ops.holes_fill(bm,edges=resto,sides=24)
        except Exception:pass
    objs=[]
    for lo in ls:
        n_=len(lo);P=[v.co.copy() for v in lo];OUT=[v.co-v.link_faces[0].calc_center_median() for v in lo]
        for _ in range(40):P=[P[i]*.5+(P[i-1]+P[(i+1)%n_])*.25 for i in range(n_)]
        for i,v in enumerate(lo):v.co=P[i]
        N_=[];Q=[]
        for p in P:
            h=bvh.find_nearest(p);N_.append(h[1] if h[0] is not None else Vector((0,-1,0)));Q.append(p)
        SD=[(Q[(i+1)%n_]-Q[i-1]).cross(N_[i]).normalized() for i in range(n_)]
        for i in range(1,n_):
            if SD[i].dot(SD[i-1])<0:SD[i]=-SD[i]
        if sum(SD[i].dot(OUT[i]) for i in range(n_))<0:SD=[-x for x in SD]
        V=[];F=[]
        for i in range(n_):
            hn,tt=hueso(Q[i]);w=bw(Q[i],hn);V+=[Q[i]-SD[i]*.85*w+N_[i]*.0008,Q[i]+SD[i]*.15*w+N_[i]*.0008]
        for i in range(n_):
            j=(i+1)%n_;F.append([2*i,2*i+1,2*j+1,2*j])
        me=bpy.data.meshes.new(nombre+'_b');me.from_pydata([list(v) for v in V],[],F);me.update();ob=bpy.data.objects.new(nombre+'_b',me);bpy.context.collection.objects.link(ob)
        me.materials.append(mat_ropa('ropa_'+nombre+'_borde',tuple(x*.85 for x in rgb),.85))
        if me.polygons and me.polygons[0].normal.dot(N_[0])<0:
            b2=bmesh.new();b2.from_mesh(me);bmesh.ops.reverse_faces(b2,faces=b2.faces[:]);b2.to_mesh(me);b2.free()
        uvplano(me);bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth()
        so=ob.modifiers.new('g','SOLIDIFY');so.thickness=th*.9;so.offset=1;bpy.ops.object.modifier_apply(modifier='g');pesos(ob);objs.append(ob)
    me=bpy.data.meshes.new(nombre);bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(ob)
    me.materials.append(mat_ropa('ropa_'+nombre,rgb,rug));uvplano(me)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth()
    so=ob.modifiers.new('g','SOLIDIFY');so.thickness=th;so.offset=-1;bpy.ops.object.modifier_apply(modifier='g');pesos(ob);objs.append(ob);return objs
TORSO=('spine_01','spine_02','spine_03','clavicle_l','clavicle_r','neck_01')
def playera(rgb=(70,96,140),larga=False,nombre='playera',busto=0):
    zhem=.86*K;zcuello=1.43*K
    def coarse(c):return c.z>zhem-.03*K
    def keep(c):
        if c.z<zhem:return False
        q=esbrazo(c)
        if q:
            hn,t=q
            if hn.startswith('upperarm'):return t<(.99 if larga else .62)
            if hn.startswith('hand'):return False
            return larga and t<.92
        if abs(c.x)>.27*K:return False
        if abs(c.x)<.095*K:
            fr=c.y<SEG['neck_01'][0].y-.0
            zn=1.468*K-(.072*K if fr else .018*K)*math.sqrt(max(0,1-(c.x/(.095*K))**2))
            if c.z>zn:return False
        return c.z<1.50*K
    def ease(p,hn,t):
        if hn.startswith('upperarm') or hn.startswith('lowerarm'):return (.012+.01*t)*K if not larga else (.0145+.004*t)*K
        b_=busto*K*max(0,min(1,(p.z/K-1.12)/.06))*max(0,min(1,(1.4-p.z/K)/.06)) if (busto and p.y<SEG['neck_01'][0].y and abs(p.x)<.17*K) else 0
        return .027*K+.012*K*max(0,min(1,(1.2*K-p.z)/(.35*K)))+b_
    def bw(p,hn):
        if hn.startswith('upperarm') or hn.startswith('lowerarm'):return .016*K if not larga else .02*K
        if p.z>1.35*K:return .016*K
        return .02*K
    return prenda(nombre,rgb,coarse,keep,ease,th=.0055,sm=26,bw=bw,fin=30,clr=.85)
def camisa(rgb=(205,214,226),nombre='camisa'):
    objs=playera(rgb,larga=True,nombre=nombre)
    # cuello de camisa: banda alrededor del cuello con dos puntas al frente
    cuerpo_col=tuple(min(255,x*1.02) for x in rgb);mc=mat_ropa('ropa_cuello',cuerpo_col,.85)
    anillos=[]
    for zz in (1.418*K,1.462*K):
        R=anillo(zz,8,178,18,1);L=anillo(zz,8,178,18,-1);ring=list(reversed(L))+R;fila=[]
        for p in ring:
            h=bvh.find_nearest(p);fila.append(h[0]+h[1]*.0135*K if h[0] is not None else p)
        anillos.append(fila)
    n_=min(len(anillos[0]),len(anillos[1]));V=[list(q) for q in anillos[0][:n_]]+[list(q) for q in anillos[1][:n_]];F=[[i,i+1,n_+i+1,n_+i] for i in range(n_-1)]
    for lado,idx in ((1,n_-1),(-1,0)):
        A=Vector(V[n_+idx]);B=Vector(V[idx]);T0=B+Vector((lado*.03*K,-.01*K,-.06*K));h=bvh.find_nearest(T0);T=h[0]+h[1]*.02*K
        k=len(V);V+= [list(A),list(B),list(T)];F.append([k,k+1,k+2] if lado==1 else [k,k+2,k+1])
    me=bpy.data.meshes.new('cuello');me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new('cuello',me);bpy.context.collection.objects.link(ob);me.materials.append(mc);uvplano(me)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth()
    so=ob.modifiers.new('g','SOLIDIFY');so.thickness=.004;so.offset=0;bpy.ops.object.modifier_apply(modifier='g');pesos(ob);objs.append(ob)
    # tapeta y botones al frente
    for i in range(7):
        z=(1.40-i*.075)*K
        ys=[v.co.y for v in body.data.vertices if abs(v.co.z-z)<.01*K and abs(v.co.x)<.02*K];yf=min(ys)
        h=bvh.find_nearest(Vector((0,yf-.01*K,z)));p=h[0]+h[1]*(.028+.012*(1.3-z/K))*K+Vector((0,-.004*K,0))
        bmb=bmesh.new();bmesh.ops.create_uvsphere(bmb,u_segments=10,v_segments=6,radius=.0075*K)
        for v in bmb.verts:v.co+=p;v.co.y-=0
        me=bpy.data.meshes.new('boton%d'%i);bmb.to_mesh(me);bmb.free();me.materials.append(mat_ropa('ropa_boton',(235,235,230),.5))
        ob=bpy.data.objects.new('boton%d'%i,me);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True);pesos(ob);objs.append(ob)
    return objs
def pantalon(rgb=(44,52,74),nombre='pantalon',zt=.08*K,zc=.955*K,mujer=False):
    def coarse(c):return zt-.03*K<c.z<zc+.03*K
    def keep(c):
        if mujer:return zt<c.z<zc and abs(c.x)<(.235*K if c.z>.78*K else .3*K)
        if not (zt<c.z<zc) or esbrazo(c):return False
        hn,t=hueso(c)
        return hn=='pelvis' or hn.startswith(('thigh','calf')) or (hn=='spine_01' and c.z<zc)
    def ease(p,hn,t):
        return (.016+.022*max(0,min(1,1-p.z/(.95*K))))*K
    def pouch(p):
        # entrepierna: la tela no cruza la línea central
        if abs(p.x)<.006*K:return Vector((math.copysign(.006*K,p.x if p.x!=0 else 1),p.y,p.z))
        return p
    def bw(p,hn):
        return (.02*K if zt>.2*K else .022*K) if p.z<zt+.12*K else (.04*K if p.z>zc-.02*K else .01*K)
    return prenda(nombre,rgb,coarse,keep,ease,th=.006,sm=20,bw=bw,pouch=pouch,rug=.85,cuts=1,fin=24,clr=.5)
