# Quita los bolsos cruzados y/o rehace la mochila de un personaje ya vestido.
# uso: python3 swap_bolsas.py in.glb out.glb quitar|mochila
import bpy,sys,math,re
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
src,dst,MODO=sys.argv[1:4]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];body=bpy.data.objects['cuerpo_mh'];K=1.0
BAG=re.compile(r'^(bolso|mochila)')
old=[o for o in bpy.data.objects if o.type=='MESH' and BAG.match(o.name)]
matM=None
for o in old:
    for m in o.data.materials:
        if m and m.name.startswith('ropa_mochila') and not m.name.endswith('correa'):matM=m
if MODO=='quitar':
    nm=[o.name for o in old]
    for o in [o for o in old if o.name.startswith('bolso')]:bpy.data.objects.remove(o,do_unlink=True)
    print('QUITADO',nm);bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True);sys.exit()
for o in old:bpy.data.objects.remove(o,do_unlink=True)
def lin(c):return tuple(((x/255)/12.92 if x/255<=.04045 else (((x/255)+.055)/1.055)**2.4) for x in c)
def _plastico(nombre,rgb,rug=.35,spec=.5):
    m=bpy.data.materials.new(nombre);m.use_nodes=True;b_=m.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value=(*lin(rgb),1);b_.inputs['Roughness'].default_value=rug
    for k in ('Specular IOR Level','Specular'):
        if k in b_.inputs:b_.inputs[k].default_value=spec;break
    return m
def _tubo(V,F,p0,p1,r,seg=6):
    p0=Vector(p0);p1=Vector(p1);d=p1-p0
    if d.length<1e-6:return
    z=d.normalized();x=z.cross(Vector((0,0,1)))
    if x.length<1e-4:x=z.cross(Vector((1,0,0)))
    x.normalize();y=z.cross(x);k=len(V)
    for i in range(seg):
        a=2*math.pi*i/seg;o=x*math.cos(a)*r+y*math.sin(a)*r;V.append(p0+o);V.append(p1+o)
    for i in range(seg):
        j=(i+1)%seg;F.append([k+2*i,k+2*i+1,k+2*j+1,k+2*j])
# BVH de cuerpo y ropa
vs=[];fs=[]
for o in bpy.data.objects:
    if o.type!='MESH':continue
    if not (o is body or any(m and m.name.startswith('ropa') for m in o.data.materials)):continue
    b0=len(vs);vs+=[o.matrix_world@v.co for v in o.data.vertices];fs+=[[b0+i for i in p.vertices] for p in o.data.polygons]
bvh=BVHTree.FromPolygons(vs,fs);_BV=bvh
kd=kdtree.KDTree(len(body.data.vertices))
for i,v in enumerate(body.data.vertices):kd.insert(v.co,i)
kd.balance()
exec(open('/home/claude/work/tools/ropa_bolsas.py').read().split('def mochila(')[0])
_BV=bvh
def uvplano(me):
    uv=me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        c=me.vertices[lp.vertex_index].co;uv.data[lp.index].uv=((c.x+c.y)/.028,c.z/.028)
def objeto(nombre,V,F,mats,rigido=None,uv=False):
    me=bpy.data.meshes.new(nombre);me.from_pydata([tuple(v) for v in V],[],F);me.update()
    for m in mats:me.materials.append(m)
    import bmesh
    b2=bmesh.new();b2.from_mesh(me);bmesh.ops.recalc_face_normals(b2,faces=b2.faces[:]);b2.to_mesh(me);b2.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv:uvplano(me)
    ob=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(ob)
    for g in arm.data.bones:ob.vertex_groups.new(name=g.name)
    if rigido:
        vg=ob.vertex_groups[rigido];vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    else:
        bn={g.index:g.name for g in body.vertex_groups}
        for v in me.vertices:
            _,i,_d=kd.find(v.co);bv=body.data.vertices[i]
            for g in bv.groups:
                if g.weight>.01:ob.vertex_groups[bn[g.group]].add([v.index],g.weight,'REPLACE')
    ob.parent=arm;mo=ob.modifiers.new('Armature','ARMATURE');mo.object=arm
    return ob
def prom(m):
    im=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image] if m else []
    if not im:return (60,80,120)
    px=im[0].pixels;n=len(px)//4;st=max(1,n//400);s=[0,0,0];c=0
    for i in range(0,n,st):
        for k in range(3):s[k]+=px[i*4+k]
        c+=1
    f=lambda x:int(255*((x/c)**(1/2.2)))
    return tuple(f(x) for x in s)
col=prom(matM)
tela_=matM or _plastico('ropa_mochila',col,.85,.1)
oscuro=_plastico('ropa_mochila_tapa',tuple(int(c*.55) for c in col),.8,.15)
negro=_plastico('ropa_mochila_correa',(30,30,34),.75,.2)

STV=[];STF=[];BKV=[];BKF=[]
def cinta2(V,F,pts,r,seg=12,off=.0105,n=14):
    """Correa suave: puntos de control -> curva densa -> se apoya sobre la superficie más cercana (cuerpo+ropa) -> alisado -> cinta plana."""
    dens=[Vector(pts[0])]
    for a,b in zip(pts[:-1],pts[1:]):
        a=Vector(a);b=Vector(b)
        for i in range(1,n+1):dens.append(a+(b-a)*(i/n))
    def apoya(q):
        if abs(q.x)>.19 or q.z<.75:return q
        c=Vector((0,(_frente(0,q.z)+_espalda(0,q.z))/2,q.z));d=Vector((q.x-c.x,q.y-c.y,0))
        if d.length<1e-4:return q
        d.normalize();h=_BV.ray_cast(c+d*.55,-d,.55)
        if h[0] is None:return q
        p=Vector((h[0].x,h[0].y,q.z))+d*off
        return p if (p-q).length<.05 else q
    out=[dens[0]]+[apoya(q) for q in dens[1:-1]]+[dens[-1]]
    for _ in range(10):
        out=[out[0]]+[out[i-1]*.25+out[i]*.5+out[i+1]*.25 for i in range(1,len(out)-1)]+[out[-1]]
        out=[out[0]]+[apoya(q) for q in out[1:-1]]+[out[-1]]
    for _ in range(40):
        out=[out[0]]+[out[i-1]*.25+out[i]*.5+out[i+1]*.25 for i in range(1,len(out)-1)]+[out[-1]]
    def fuera(q):
        if abs(q.x)>.22 or q.z<.75:return q
        c=Vector((0,(_frente(0,q.z)+_espalda(0,q.z))/2,q.z));d=Vector((q.x-c.x,q.y-c.y,0))
        if d.length<1e-4:return q
        L=d.length;d.normalize();h=_BV.ray_cast(c+d*.6,-d,.6)
        if h[0] is None:return q
        R=(Vector((h[0].x,h[0].y,0))-Vector((c.x,c.y,0))).length+.011
        return Vector((c.x+d.x*R,c.y+d.y*R,q.z)) if (L<R and R-L<.03) else q
    for _ in range(3):
        out=[out[0]]+[fuera(q) for q in out[1:-1]]+[out[-1]]
        for _ in range(12):out=[out[0]]+[out[i-1]*.25+out[i]*.5+out[i+1]*.25 for i in range(1,len(out)-1)]+[out[-1]]
    out=[out[0]]+[fuera(q) for q in out[1:-1]]+[out[-1]]
    k0=len(V);N=len(out);fr=[]
    for i,q in enumerate(out):
        t=(out[min(i+1,N-1)]-out[max(i-1,0)])
        if t.length<1e-6:t=Vector((0,0,1))
        t.normalize()
        c_=Vector((0,(_frente(0,q.z)+_espalda(0,q.z))/2,q.z)) if q.z>.75 else Vector((0,q.y-1,q.z))
        w=Vector((q.x-c_.x,q.y-c_.y,0))
        if w.length<1e-4:w=Vector((0,-1,0))
        w.normalize();w=(w-t*w.dot(t));w.normalize();u=t.cross(w);u.normalize()
        s_=i/(N-1);hw=.022 if s_<.22 else (.022-(.022-.0165)*min(1,(s_-.22)/.12) if s_<.34 else .0165-(.0165-.0135)*min(1,(s_-.34)/.4))
        th=.0075 if s_<.22 else .0055
        fr.append((q,t,u,w,hw,th))
        for j in range(seg):
            a_=2*math.pi*j/seg;ca=math.cos(a_);sa=math.sin(a_)
            V.append(q+u*(hw*math.copysign(abs(ca)**.55,ca))+w*(th*math.copysign(abs(sa)**.8,sa)))
    for i in range(N-1):
        for j in range(seg):
            j2=(j+1)%seg;F.append([k0+i*seg+j,k0+i*seg+j2,k0+(i+1)*seg+j2,k0+(i+1)*seg+j])
    for q,t,u,w,hw,th in fr[1:-1]:
        pass
    for sd in (1,-1):
        k1=len(STV)
        for q,t,u,w,hw,th in fr[2:-2]:
            for j in range(4):
                a_=math.pi/2*j;STV.append(q+u*(sd*(hw-.0035))+w*(th+.0006)+(u*math.cos(a_)+w*math.sin(a_))*.0010)
        for i in range(len(fr)-5):
            for j in range(4):
                j2=(j+1)%4;STF.append([k1+i*4+j,k1+i*4+j2,k1+(i+1)*4+j2,k1+(i+1)*4+j])
    q,t,u,w,hw,th=fr[int(N*.60)]
    for sx,sy,sz in ((hw+.006,th+.004,.0075),):
        for dx in (-1,1):
            pass
        c0=len(BKV)
        for dx in (-1,1):
            for dy in (-1,1):
                for dz in (-1,1):BKV.append(q+u*(dx*sx)+w*(dy*sy)+t*(dz*sz))
        for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):BKF.append([c0+k for k in f])
def esp(x,z):return _espalda(x,z)
alto,ancho,fondo=.40,.27,.14;zc=1.11
yback=max(esp(0,z) for z in (zc-.19,zc-.1,zc,zc+.1,zc+.19))
yb=yback+.02+fondo/2
V=[];F=[];_sq(V,F,(0,yb,zc-.012),(ancho/2,fondo/2,alto/2*.92),.55,.6,nu=36,nv=20);V[:]=[(x*(1-.10*(z-zc)/(alto/2)),y,z) for x,y,z in V];objs=[objeto('mochila',V,F,[tela_],'spine_03',uv=True)]
V=[];F=[];_sq(V,F,(0,yb-.004,zc+alto/2-.075),(ancho/2*.93,fondo/2+.009,.085),.7,.6,nu=36,nv=14);objs.append(objeto('mochila_tapa',V,F,[oscuro],'spine_03'))
V=[];F=[];_sq(V,F,(0,yb,zc-alto/2+.028),(ancho/2+.004,fondo/2+.005,.042),.55,.55,nu=36,nv=12);objs.append(objeto('mochila_base',V,F,[negro],'spine_03'))
V=[];F=[];_sq(V,F,(0,yb-fondo/2+.008,zc),(ancho/2*.82,.011,alto/2*.8),.5,.5,nu=28,nv=12);objs.append(objeto('mochila_espaldar',V,F,[negro],'spine_03'))
V=[];F=[];_sq(V,F,(0,yb+fondo/2+.002,zc-.07),(ancho/2*.78,.034,alto*.25),.65,.6,nu=28,nv=14);objs.append(objeto('mochila_bolsillo',V,F,[tela_],'spine_03',uv=True))
V=[];F=[]
zf=zc-.07+alto*.25
for a_,b_ in ((-.06,-.02),(-.02,.02),(.02,.06)):_tubo(V,F,(a_,yb+fondo/2+.026,zf-.02),(b_,yb+fondo/2+.026,zf-.02),.0032)
zl=zc+alto/2-.158
for i in range(4):
    w_=ancho*.62;x0=-w_/2+i*w_/4;_tubo(V,F,(x0,yb+fondo/2-.006,zl),(x0+w_/4,yb+fondo/2-.006,zl),.0032)
for p0,p1 in (((-.045,yb,zc+alto/2+.003),(-.04,yb,zc+alto/2+.038)),((-.04,yb,zc+alto/2+.038),(.04,yb,zc+alto/2+.038)),((.04,yb,zc+alto/2+.038),(.045,yb,zc+alto/2+.003))):_tubo(V,F,p0,p1,.0065)
objs.append(objeto('mochila_detalles',V,F,[negro],'spine_03'))
for sg in (1,-1):
    V=[];F=[];_sq(V,F,(sg*(ancho/2+.004),yb+.012,zc-.12),(.024,.048,.092),.7,.7,nu=20,nv=12);objs.append(objeto('mochila_lateral_'+('l' if sg>0 else 'r'),V,F,[tela_],'spine_03',uv=True))
V=[];F=[]
yp=yb-fondo/2+.012
for sg in (1,-1):
    hh=_BV.ray_cast(Vector((sg*.105,-.015,1.8)),Vector((0,0,-1)));hp=hh[0] if hh[0] is not None else Vector((sg*.105,-.015,1.42));zs=hp.z-.04
    fr=lambda x,z:_frente(x,z)-.012
    hw_=_BV.ray_cast(Vector((.6,-.015,1.08)),Vector((-1,0,0)),1.0);w1=min(max(hw_[0].x,.12),.2) if hw_[0] is not None else .185
    if w1>.17:w1=.185
    pts=[Vector((sg*.07,yp,zc+alto/2-.045)),Vector((sg*.09,esp(sg*.09,zs)+.014,zs)),Vector((hp.x,hp.y,hp.z+.013)),
         Vector((sg*.112,fr(sg*.112,hp.z-.06),hp.z-.06)),Vector((sg*.122,fr(sg*.122,1.27),1.27)),Vector((sg*.135,fr(sg*.135,1.17),1.17)),
         Vector((sg*.81*w1,(_frente(sg*.81*w1,1.08)+esp(sg*.81*w1,1.08))/2,1.08)),Vector((sg*.76*w1,yp+.02,zc-alto/2+.12)),Vector((sg*.12,yp,zc-alto/2+.07))]
    cinta2(V,F,pts,.0125)
objs.append(objeto('mochila_correas',V,F,[negro]))
gris=_plastico('ropa_mochila_costura',(150,150,155),.7,.2);metal=_plastico('ropa_mochila_hebilla',(120,120,126),.35,.6)
objs.append(objeto('mochila_hebillas',BKV,BKF,[metal]))
V=[];F=[]
for sg in (1,-1):
    for (x_,y_,z_,a_,b_,c_) in ((sg*.07,yp+.004,zc+alto/2-.05,.026,.010,.022),(sg*.125,yp+.004,zc-alto/2+.07,.022,.010,.026)):
        _sq(V,F,(x_,y_,z_),(a_,b_,c_),.3,.3,nu=10,nv=8)
objs.append(objeto('mochila_anclajes',V,F,[negro],'spine_03'))
print('MOCHILA',col,[o.name for o in objs])
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
print('LISTO',dst)
