# Rehace el top/blusa de una mujer ya vestida: mismo tubo por anillos, pero con contorno redondeado (sin picos en el busto)
# y suavizado vertical fuerte (sin arrugas en la cintura). uso: python3 swap_top.py in.glb out.glb
import bpy,bmesh,sys,math,re
from mathutils import Vector,kdtree
from mathutils.bvhtree import BVHTree
src,dst=sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');body=bpy.data.objects['cuerpo_mh']
K=body.dimensions.z/1.70

BUSTO=.9
ZN=arm.data.bones['neck_01'].head_local.z
def _ss(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def BW(z):return _ss((z-(ZN-.34))/.05)*_ss(((ZN-.06)-z)/.05)
def reduce_busto():
    b=bmesh.new();b.from_mesh(body.data);b.verts.ensure_lookup_table()
    yn=arm.data.bones['neck_01'].head_local.y
    reg=[v for v in b.verts if ZN-.34<v.co.z<ZN-.03 and v.co.y<yn and abs(v.co.x)<.22*K and v.link_edges]
    orig={v.index:v.co.copy() for v in reg}
    for _ in range(140):
        nuevo={v:(sum((e.other_vert(v).co for e in v.link_edges),Vector((0,0,0)))/len(v.link_edges))*.6+v.co*.4 for v in reg}
        for v,p in nuevo.items():v.co=p
    sm={v.index:v.co.copy() for v in reg}
    def ss(t):
        t=max(0,min(1,t));return t*t*(3-2*t)
    for v in reg:
        o=orig[v.index];w=BW(o.z)*ss((.22-abs(o.x)/K)/.04)
        v.co=o+(sm[v.index]-o)*(1-BUSTO)*w
    for _ in range(4):
        nuevo={v:(sum((e.other_vert(v).co for e in v.link_edges),Vector((0,0,0)))/len(v.link_edges)) for v in reg}
        for v,p in nuevo.items():
            o=v.co;w=BW(o.z)*ss((.20-abs(o.x)/K)/.04);v.co=o+(p-o)*.6*w
    b.to_mesh(body.data);b.free();body.data.update()
reduce_busto()
vs=[];fs=[]
for v in body.data.vertices:vs.append(v.co.copy())
for p in body.data.polygons:fs.append(list(p.vertices))
REAL=BVHTree.FromPolygons(vs,fs)
kd=kdtree.KDTree(len(body.data.vertices))
for i,v in enumerate(body.data.vertices):kd.insert(v.co,i)
kd.balance()
BR=set()
for v in body.data.vertices:
    if v.groups:
        g=max(v.groups,key=lambda g:g.weight);nm=body.vertex_groups[g.group].name
        if nm.startswith(('upperarm','lowerarm','hand','index','middle','pinky','ring','thumb')):BR.add(v.index)
def hull(pts):
    pts=sorted(set(pts))
    def cr(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]
    for p in pts:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(pts):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0:up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def anillo(P,M,exp):
    h=hull(P);c=(sum(p[0] for p in h)/len(h),sum(p[1] for p in h)/len(h))
    L=sorted((math.atan2(p[1]-c[1],p[0]-c[0]),math.hypot(p[0]-c[0],p[1]-c[1])) for p in h)
    A=[x[0] for x in L]+[L[0][0]+2*math.pi];R=[x[1] for x in L]+[L[0][1]]
    out=[]
    for k in range(M):
        phi=-math.pi+2*math.pi*k/M
        if phi<A[0]:phi+=2*math.pi
        i=0
        while i<len(A)-2 and A[i+1]<phi:i+=1
        t=(phi-A[i])/max(1e-9,A[i+1]-A[i]);out.append(R[i]+(R[i+1]-R[i])*t+exp)
    return out,c
def expf(z):
    return EASE*K+.004*K*max(0,min(1,(1.25*K-z)/(.1*K)))+.028*K*max(0,min(1,(1.0*K-z)/(.16*K)))**1.5

import numpy as _np
def tela_nueva(mat0,NOM):
    """Misma tela con mas contraste (jersey en blusa/top/vestido, popelina en falda) y mapa de relieve para que la luz marque el tejido."""
    from PIL import Image as PI
    im0=[n.image for n in mat0.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
    px=_np.array(im0[0].pixels[:]).reshape(-1,4)[:,:3] if im0 else _np.array([[.5,.5,.5]])
    col=px.mean(0)            # lineal
    tipo='jersey' if NOM in('blusa','top','vestido') else 'popelina'
    g=_np.asarray(PI.open('/home/claude/work/tools/telas/%s.png'%tipo).convert('L'),_np.float32)/255.0
    gm=g.mean();gc=(g-gm)/max(g.std(),1e-3)
    k=.30 if tipo=='jersey' else .13
    lum=_np.clip(1+k*gc,.45,1.6)
    col8=_np.clip(col,0,1)
    h,w=g.shape
    rgba=_np.ones((h,w,4),_np.float32);
    for i in range(3):rgba[...,i]=_np.clip((col8[i]*lum),0,1)
    # relieve desde la misma trama
    from numpy.fft import fft2,ifft2
    gy,gx=_np.gradient(gc);nx=-gx*.9;ny=gy*.9;nz=_np.ones_like(gc);ln=_np.sqrt(nx*nx+ny*ny+nz*nz)
    nrm=_np.stack([nx/ln*.5+.5,ny/ln*.5+.5,nz/ln*.5+.5,_np.ones_like(nz)],-1).astype(_np.float32)
    m=bpy.data.materials.new('ropa_'+NOM+'_t');m.use_nodes=True;nt=m.node_tree;b_=nt.nodes['Principled BSDF'];b_.inputs['Roughness'].default_value=.8
    img=bpy.data.images.new('tela_'+NOM,w,h,alpha=False);img.pixels.foreach_set(rgba.ravel());img.pack()
    t=nt.nodes.new('ShaderNodeTexImage');t.image=img;nt.links.new(t.outputs['Color'],b_.inputs['Base Color'])
    return m

def hacer(NOM):
    PRE=re.compile(r'^'+NOM+r'(_tirante_[ab])?$')
    old=[o for o in bpy.data.objects if o.type=='MESH' and PRE.match(o.name)]
    if not old:return
    main=[o for o in old if '_tirante' not in o.name][0]
    zs_=[v.co.z for v in main.data.vertices];ZT=max(zs_);ZH=min(zs_)
    if NOM!='falda':ZT=ZT+.035*K
    mat=main.data.materials[0]
    mat=tela_nueva(mat,NOM)
    for o in old:bpy.data.objects.remove(o,do_unlink=True)
    EASE={'top':.003,'blusa':.004,'falda':.004,'vestido':.005}[NOM]
    LARGA=ZH<.5*K
    def expf(z):
        if NOM=='falda':
            fl=.06 if LARGA else .05;return .004*K+max(0,(.90*K-z))*fl
        if NOM=='vestido':
            fl=.05
            if z>1.05*K:return .005*K
            return .005*K+max(0,(1.05*K-z))*fl if z>.93*K else .005*K+(.12*K)*fl+max(0,(.93*K-z))*fl
        g=.004 if NOM=='blusa' else .008
        hem=.011*K*max(0,min(1,(.97*K-z)/(.10*K)))
        return EASE*K+.004*K*max(0,min(1,(1.25*K-z)/(.1*K)))+g*K*max(0,min(1,(1.0*K-z)/(.16*K)))**1.5+hem
    M=96;ancho=.011
    def capx(z):
        if z<=1.0*K:return .30*K
        t=max(0,min(1,(z-1.04*K)/(.14*K)));t=t*t*(3-2*t);return (.205-.05*t)*K
    zs=[ZT-i*.007*K for i in range(int((ZT-ZH)/(.007*K))+1)]
    rings=[]
    for z in zs:
        P=[(v.co.x,v.co.y) for v in body.data.vertices if abs(v.co.z-z)<ancho and v.index not in BR and (abs(v.co.x)<capx(z))]
        if len(P)<6:rings.append(None);continue
        R,c=anillo(P,M,expf(z));rings.append((c,R))
    def suave_ang(R,it):
        for _ in range(it):R=[max(R[j],.25*R[j-1]+.5*R[j]+.25*R[(j+1)%M]) for j in range(M)]
        return R
    rings=[None if r is None else (r[0],suave_ang(r[1],3)) for r in rings]      # contorno redondeado, solo hacia afuera
    for _ in range(18):                                                           # rellena valles verticales: sin escalones ni arrugas
        nuevo=[]
        for i,rg in enumerate(rings):
            if rg is None or i==0 or i==len(rings)-1 or rings[i-1] is None or rings[i+1] is None:nuevo.append(rg);continue
            c,R=rg;Ra=rings[i-1][1];Rb=rings[i+1][1]
            nuevo.append((c,[max(R[j],.25*Ra[j]+.5*R[j]+.25*Rb[j]) for j in range(M)]))
        rings=nuevo
    for _ in range(10):                                                            # y un alisado pareo al final (sin entrar al cuerpo, que ya cubre el valle)
        nuevo=[]
        for i,rg in enumerate(rings):
            if rg is None or i==0 or i==len(rings)-1 or rings[i-1] is None or rings[i+1] is None:nuevo.append(rg);continue
            c,R=rg;Ra=rings[i-1][1];Rb=rings[i+1][1]
            nuevo.append((c,[.2*Ra[j]+.6*R[j]+.2*Rb[j] if (.2*Ra[j]+.6*R[j]+.2*Rb[j])>=R[j]*.985 else R[j] for j in range(M)]))
        rings=nuevo
    def cap_ring(z,rg):
        if rg is None or z<=1.0*K:return rg
        c,R=rg;lim=capx(z)+.010*K;R=list(R)
        for j in range(M):
            cs=math.cos(-math.pi+2*math.pi*j/M)
            if abs(cs)>.45:
                mx=(lim-abs(c[0]))/abs(cs)
                if R[j]*abs(cs)+abs(c[0])*(1 if cs*c[0]>=0 else -1)>lim and R[j]>mx>0:R[j]=mx
        return (c,R)
    rings=[cap_ring(z,r) for z,r in zip(zs,rings)]
    V=[];F=[];filas=[]
    for z,rg in zip(zs,rings):
        if rg is None:filas.append(None);continue
        c,R=rg;fila=[]
        for k in range(M):
            phi=-math.pi+2*math.pi*k/M;fila.append(len(V));V.append((c[0]+R[k]*math.cos(phi),c[1]+R[k]*math.sin(phi),z))
        filas.append(fila)
    escote=None if NOM=='falda' else (.07 if NOM=='vestido' else .08)
    ij=[0]*M
    if escote:
        DJ=[]
        for j in range(M):
            phi=-math.pi+2*math.pi*j/M;fr=max(0,-math.sin(phi));bk=max(0,math.sin(phi))
            xx=abs(V[filas[0][j]][0])/K
            gE=max(0,1-(xx/.07)**2)**.7                       # abertura redonda entre tirantes
            sm=lambda t:(lambda u:u*u*(3-2*u))(max(0,min(1,t)))
            dd=escote*K*gE*sm(fr/.45)+.032*K*gE*sm(bk/.45)
            ta=sm((xx-.105)/.065)                              # sisa: el costado baja hasta la axila
            DJ.append(dd+.155*K*ta)
        for _ in range(4):DJ=[.25*DJ[j-1]+.5*DJ[j]+.25*DJ[(j+1)%M] for j in range(M)]
        for j in range(M):
            d=DJ[j]
            if d<=0:continue
            for fl in filas:
                if fl is None:continue
                p=V[fl[j]];V[fl[j]]=(p[0],p[1],p[2]-d*(p[2]-ZH)/(ZT-ZH))
    CL=.003
    P3={}
    for i,fl in enumerate(filas):
        if fl is None:continue
        for j,vi in enumerate(fl):P3[(i,j)]=Vector(V[vi])
    for _ in range(36):
        nu={}
        for (i,j),p in P3.items():
            vec=[P3.get((i,(j-1)%M)),P3.get((i,(j+1)%M)),P3.get((i-1,j)),P3.get((i+1,j))]
            vec=[q for q in vec if q is not None]
            if i==0 or len(vec)<4:nu[(i,j)]=p;continue
            q=sum(vec,Vector())/len(vec)*.5+p*.5
            h=REAL.find_nearest(q)
            cl=CL+.009*BW(q.z)*(1 if q.y<-.02 else 0)
            if h[0] is not None and (q-h[0]).dot(h[1])<cl:q=h[0]+h[1]*cl
            nu[(i,j)]=q
        P3=nu
    # borde superior elastico: las primeras filas se acercan al cuerpo (sin alas ni faldones que sobresalgan)
    if NOM!='falda':
        for _ in range(4):
            nu={}
            for (i,j),p in P3.items():
                if i>12:nu[(i,j)]=p;continue
                h=REAL.find_nearest(p)
                if h[0] is None:nu[(i,j)]=p;continue
                v=p-h[0];dd=v.length;lim=.007+.003*i
                if dd>lim:p=h[0]+v/dd*(lim+(dd-lim)*.4)
                nu[(i,j)]=p
            for (i,j),p in list(nu.items()):
                if i<=12:
                    a=nu.get((i,(j-1)%M));b=nu.get((i,(j+1)%M))
                    if a is not None and b is not None:nu[(i,j)]=p*.5+(a+b)*.25
            P3=nu
    for (i,j),p in P3.items():V[filas[i][j]]=tuple(p)
    for i in range(len(zs)-1):
        a=filas[i];b=filas[i+1]
        if a is None or b is None:continue
        for j in range(M):
            k=(j+1)%M
            if i<max(ij[j],ij[k]):continue
            F.append([a[j],a[k],b[k],b[j]])
    def objeto(nombre,V,F,mats,solid=0.0,uv=True):
        me=bpy.data.meshes.new(nombre);me.from_pydata([tuple(v) for v in V],[],F);me.update()
        for m in mats:me.materials.append(m)
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        if uv:
            u=me.uv_layers.new(name='UVMap')
            for poly in me.polygons:
                us=[]
                for li in poly.loop_indices:
                    c=me.vertices[me.loops[li].vertex_index].co;us.append(math.atan2(c.x,-c.y)*.135/.07)
                per=2*math.pi*.135/.07
                ref=us[0];us=[x+per*round((ref-x)/per) for x in us]
                for li,uu in zip(poly.loop_indices,us):
                    c=me.vertices[me.loops[li].vertex_index].co;u.data[li].uv=(uu,c.z/.07)
        ob=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(ob)
        if solid:
            for o_ in bpy.context.selected_objects:o_.select_set(False)
            bpy.context.view_layer.objects.active=ob;ob.select_set(True)
            so=ob.modifiers.new('g','SOLIDIFY');so.thickness=solid;so.offset=0;bpy.ops.object.modifier_apply(modifier='g')
        bn={g.index:g.name for g in body.vertex_groups}
        for g in arm.data.bones:ob.vertex_groups.new(name=g.name)
        for v in ob.data.vertices:
            _,i,_d=kd.find(v.co)
            for g in body.data.vertices[i].groups:
                if g.weight>.01:ob.vertex_groups[bn[g.group]].add([v.index],g.weight,'REPLACE')
        ob.parent=arm;mo=ob.modifiers.new('Armature','ARMATURE');mo.object=arm
        return ob
    ob=objeto(NOM,V,F,[mat],solid=.0045)
    # la tela nunca entra al cuerpo
    for v in ob.data.vertices:
        h=REAL.find_nearest(v.co)
        if h[0] is not None and (v.co-h[0]).dot(h[1])<(.005+.005*BW(v.co.z)*(1 if v.co.y<-.02 else 0)):v.co=h[0]+h[1]*(.005+.005*BW(v.co.z)*(1 if v.co.y<-.02 else 0))
    # ribete: tubito en el borde del escote y en el dobladillo (remata los bordes que se veian cortados en seco)
    def ribete(nombre,idx,r=.0034,out=.0012):
        P=[Vector(V[i]) for i in idx];n=len(P)
        if n<8:return
        cc=sum(P,Vector())/n;VV=[];FF=[];seg=6
        for i,p in enumerate(P):
            t=(P[(i+1)%n]-P[(i-1)%n]).normalized();rad=Vector((p.x-cc.x,p.y-cc.y,0))
            if rad.length<1e-6:rad=Vector((0,-1,0))
            rad.normalize();b=t.cross(rad).normalized();rad=b.cross(t).normalized()
            for k in range(seg):
                a=2*math.pi*k/seg;VV.append(p+rad*(out+r*math.cos(a))+b*(r*math.sin(a)))
        for i in range(n):
            j=(i+1)%n
            for k in range(seg):
                k2=(k+1)%seg;FF.append([i*seg+k,i*seg+k2,j*seg+k2,j*seg+k])
        o=objeto(nombre,VV,FF,[mat],solid=0.0)
        for v in o.data.vertices:
            h=REAL.find_nearest(v.co)
            if h[0] is not None and (v.co-h[0]).dot(h[1])<.0045:v.co=h[0]+h[1]*.0045
    if NOM!='falda' and filas[0] is not None:ribete(NOM+'_ribete_escote',filas[0])
    ult=[f for f in filas if f is not None][-1]
    ribete(NOM+'_ribete_dobladillo',ult)
    def hombro(sg):
        h=REAL.ray_cast(Vector((sg*.105*K,-.01*K,1.7)),Vector((0,0,-1)))
        return h[0]+Vector((0,0,.006)) if h[0] is not None else Vector((sg*.105*K,-.01*K,1.45*K))
    f0=filas[0];ring=[(V[i],i) for i in f0];yc=sum(p[0][1] for p in ring)/len(ring)
    for sg,n in (((1,'a'),(-1,'b')) if NOM!='falda' else ()):
        fr=min((p for p in ring if p[0][1]<yc),key=lambda p:abs(p[0][0]-sg*.09*K))[0]
        bk=min((p for p in ring if p[0][1]>=yc),key=lambda p:abs(p[0][0]-sg*.09*K))[0]
        s=hombro(sg);P=[Vector(fr),s+Vector((0,-.008,0)),s+Vector((0,.008,0)),Vector(bk)];VV=[];Fq=[]
        for p in P:VV+=[p+Vector((-.01,0,0)),p+Vector((.01,0,0))]
        for i in range(3):Fq.append([2*i,2*i+1,2*i+3,2*i+2])
        objeto(NOM+'_tirante_'+n,VV,Fq,[mat],solid=.0045)
    print('PRENDA',NOM,round(ZH,3),round(ZT,3))

for _n in ('top','blusa','falda','vestido'):hacer(_n)
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True);print('LISTO',dst)
