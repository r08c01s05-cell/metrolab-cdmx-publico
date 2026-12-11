# Accesorios del personaje: tenis, botas de trabajo, casco y chaleco reflectante.
# Se exec'a desde mh_extras después de ropa_hombre.py (usa body, bvh, K, prenda, pesos, mat_ropa, tela, SEG, hueso, esbrazo, lin).
import math
from mathutils import Vector

def _plastico(nombre,rgb,rug=.35,spec=.5):
    m=bpy.data.materials.new(nombre);m.use_nodes=True;b_=m.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value=(*lin(rgb),1);b_.inputs['Roughness'].default_value=rug
    for k in ('Specular IOR Level','Specular'):
        if k in b_.inputs:b_.inputs[k].default_value=spec;break
    return m
def _normales(me):
    b2=bmesh.new();b2.from_mesh(me);bmesh.ops.recalc_face_normals(b2,faces=b2.faces[:]);b2.to_mesh(me);b2.free()
def _objeto(nombre,V,F,mats,idx=None,cerrado=True,uv=False,solid=0.0):
    me=bpy.data.meshes.new(nombre);me.from_pydata([tuple(v) for v in V],[],F);me.update()
    for m in mats:me.materials.append(m)
    if idx:
        for p,i in zip(me.polygons,idx):p.material_index=i
    if cerrado:_normales(me)
    if uv:uvplano(me)
    ob=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(ob)
    for o_ in bpy.context.selected_objects:o_.select_set(False)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth()
    if solid:
        so=ob.modifiers.new('g','SOLIDIFY');so.thickness=solid;so.offset=0;bpy.ops.object.modifier_apply(modifier='g')
    pesos(ob);return ob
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
def _hull(pts):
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
def _remuestra(poly,n):
    L=[0];
    for i in range(len(poly)):
        a=poly[i];b=poly[(i+1)%len(poly)];L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    tot=L[-1];out=[];j=0
    for k in range(n):
        s=tot*k/n
        while L[j+1]<s:j+=1
        a=poly[j];b=poly[(j+1)%len(poly)];t=(s-L[j])/max(1e-9,L[j+1]-L[j]);out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return out
def _suela(sg,nombre,alto=.0235,claro=(238,238,232),oscuro=(36,36,40),extra=.0):
    pts=[(v.co.x,v.co.y) for v in body.data.vertices if v.co.z<.03 and v.co.x*sg>.1]
    h=_remuestra(_hull(pts),64)
    for _ in range(5):h=[((h[i-1][0]+h[(i+1)%64][0])*.25+h[i][0]*.5,(h[i-1][1]+h[(i+1)%64][1])*.25+h[i][1]*.5) for i in range(64)]
    cx=sum(p[0] for p in h)/64;cy=sum(p[1] for p in h)/64
    N=[]
    for i in range(64):
        tx=h[(i+1)%64][0]-h[i-1][0];ty=h[(i+1)%64][1]-h[i-1][1];l=math.hypot(tx,ty) or 1;nx,ny=ty/l,-tx/l
        if nx*(h[i][0]-cx)+ny*(h[i][1]-cy)<0:nx,ny=-nx,-ny
        N.append((nx,ny))
    a=alto/.0235
    perfil=[(.008+extra,0.0),(.012+extra,.003*a),(.0135+extra,.012*a),(.0145+extra,.0135*a),(.0145+extra,.0205*a),(.009+extra,alto)]
    V=[];F=[];idx=[]
    for d,z in perfil:
        for i in range(64):
            p=h[i];V.append((p[0]+N[i][0]*d,p[1]+N[i][1]*d,z+max(0,(-.14-p[1]))*.05))
    for r in range(len(perfil)-1):
        for i in range(64):
            j=(i+1)%64;F.append([r*64+i,r*64+j,(r+1)*64+j,(r+1)*64+i]);idx.append(0 if r<3 else 1)
    c0=len(V);V.append((cx,cy,0.0));c1=len(V);V.append((cx,cy,alto))
    for i in range(64):
        j=(i+1)%64;F.append([c0,j,i]);idx.append(0)
    top=(len(perfil)-1)*64
    for i in range(64):
        j=(i+1)%64;F.append([c1,top+i,top+j]);idx.append(1)
    return _objeto(nombre,V,F,[_plastico('ropa_suela_oscura',oscuro,.8,.2),_plastico('ropa_suela_clara',claro,.55,.3)],idx)
def _cx(sg,y):
    xs=[v.co.x for v in body.data.vertices if .02<v.co.z<.09 and abs(v.co.y-y)<.012 and v.co.x*sg>.1]
    return (min(xs)+max(xs))/2 if xs else sg*.19
_bvh_up=None
def _z_top(x,y):
    h=(_bvh_up or bvh).ray_cast(Vector((x,y,.3)),Vector((0,0,-1)));return h[0].z if h[0] is not None else .08
def _cordones(sg,col,nombre):
    V=[];F=[];cy=None
    ys=[-.092+k*.0125 for k in range(7)]
    for k in range(6):
        y0,y1=ys[k],ys[k+1];c0=_cx(sg,y0);c1=_cx(sg,y1);w=.0235
        pa=(c0-w,y0,_z_top(c0-w,y0)+.0036);pb=(c1+w,y1,_z_top(c1+w,y1)+.0036)
        pc=(c0+w,y0,_z_top(c0+w,y0)+.0036);pd=(c1-w,y1,_z_top(c1-w,y1)+.0036)
        _tubo(V,F,pa,pb,.0027);_tubo(V,F,pc,pd,.0027)
        for q in (pa,pc):
            _tubo(V,F,(q[0],q[1],q[2]-.0005),(q[0],q[1],q[2]+.0035),.0034)
    # moño
    y=ys[-1]+.006;c=_cx(sg,y);z=_z_top(c,y)+.0046
    for s in (-1,1):
        _tubo(V,F,(c,y,z),(c+s*.026,y+.004,z+.007),.0021);_tubo(V,F,(c+s*.026,y+.004,z+.007),(c+s*.034,y+.016,z+.001),.0021)
        _tubo(V,F,(c,y,z),(c+s*.018,y+.032,z-.002),.0021)
    return _objeto(nombre,V,F,[_plastico('ropa_cordon',col,.7,.2)],cerrado=False)
def _anillo(pts2,M,exp):
    h=_hull(pts2)
    c=(sum(p[0] for p in h)/len(h),sum(p[1] for p in h)/len(h))
    L=sorted((math.atan2(p[1]-c[1],p[0]-c[0]),math.hypot(p[0]-c[0],p[1]-c[1])) for p in h)
    A=[x[0] for x in L]+[L[0][0]+2*math.pi];R=[x[1] for x in L]+[L[0][1]]
    out=[]
    for k in range(M):
        phi=-math.pi+2*math.pi*k/M
        if phi<A[0]:phi+=2*math.pi
        i=0
        while i<len(A)-2 and A[i+1]<phi:i+=1
        t=(phi-A[i])/max(1e-9,A[i+1]-A[i]);r=R[i]+(R[i+1]-R[i])*t+exp
        out.append((c[0]+r*math.cos(phi),c[1]+r*math.sin(phi)))
    return out,c
def _horma_calzado(sg,nombre,mat,zc,exp=.011,zmin=.022,M=44):
    ys=[-.205+i*.0105 for i in range(25)]
    anillos=[];centros=[]
    for y in ys:
        P=[(v.co.x,v.co.z) for v in body.data.vertices if abs(v.co.y-y)<.009 and v.co.x*sg>.1 and v.co.z>.008 and v.co.z<.118]
        if len(P)<5:anillos.append(None);continue
        r,c=_anillo(P,M,exp);anillos.append(r);centros.append((y,c))
    V=[];F=[];idv=[];ok=[]
    for y,r in zip(ys,anillos):
        if r is None:ok.append(None);continue
        zcut=zc(y);fila=[];
        for (x,z) in r:
            c=z>zcut;z=min(max(z,zmin),zcut);fila.append((len(V),c));V.append((x,y,z))
        ok.append(fila)
    ult=None
    for i in range(len(ys)-1):
        a=ok[i];b=ok[i+1]
        if a is None or b is None:continue
        for j in range(M):
            k=(j+1)%M
            if a[j][1] and a[k][1] and b[j][1] and b[k][1]:continue
            F.append([a[j][0],a[k][0],b[k][0],b[j][0]])
    # tapa de la punta y del talón
    for idx_,rev in ((next(i for i,r in enumerate(ok) if r is not None),True),(max(i for i,r in enumerate(ok) if r is not None),False)):
        fila=ok[idx_];y=ys[idx_];cs=[c for yy,c in centros if abs(yy-y)<1e-6][0]
        k0=len(V);vv=[V[q[0]] for q in fila];V.append((sum(p[0] for p in vv)/len(vv),y+(-.006 if rev else .004),sum(p[2] for p in vv)/len(vv)))
        for j in range(M):
            k=(j+1)%M
            if fila[j][1] and fila[k][1]:continue
            F.append([k0,fila[k][0],fila[j][0]] if rev else [k0,fila[j][0],fila[k][0]])
    return _objeto(nombre,V,F,[mat],cerrado=False,uv=True,solid=.0045)
def _upper_y(rgb,nombre,zc,exp=.011):
    mat=mat_ropa('ropa_'+nombre,rgb,.8)
    return [_horma_calzado(sg,nombre+'_'+n,mat,zc,exp) for sg,n in ((1,'r'),(-1,'l'))]
def tenis(rgb=(200,40,40),nombre='tenis',suela=(238,238,232)):
    objs=_upper_y(rgb,nombre,lambda y:.105+max(0,-.012-y)*1.3)
    global _bvh_up
    from mathutils.bvhtree import BVHTree
    vs=[];fs=[]
    for o in objs:
        b0=len(vs);vs+=[v.co.copy() for v in o.data.vertices];fs+=[[b0+i for i in p.vertices] for p in o.data.polygons]
    _bvh_up=BVHTree.FromPolygons(vs,fs)
    for sg,n in ((1,'r'),(-1,'l')):
        objs.append(_suela(sg,'suela_'+n,claro=suela));objs.append(_cordones(sg,(245,245,240),'cordon_'+n))
    return objs
def _cana(sg,nombre,mat,alto,exp=.012,M=40):
    zs=[.085+i*.0115 for i in range(int((alto-.085)/.0115)+1)]
    V=[];F=[];filas=[]
    for z in zs:
        P=[(v.co.x,v.co.y) for v in body.data.vertices if abs(v.co.z-z)<.007 and v.co.x*sg>.1]
        if len(P)<5:filas.append(None);continue
        r,c=_anillo(P,M,exp);fila=[]
        for (x,y) in r:fila.append(len(V));V.append((x,y,z))
        filas.append(fila)
    for i in range(len(zs)-1):
        a=filas[i];b=filas[i+1]
        if a is None or b is None:continue
        for j in range(M):
            k=(j+1)%M;F.append([a[j],a[k],b[k],b[j]])
    return _objeto(nombre,V,F,[mat],cerrado=False,uv=True,solid=.005)
def botas(rgb=(110,70,38),nombre='bota',alto=.2):
    cuero=_plastico('ropa_cuero',rgb,.55,.35)
    objs=[_horma_calzado(sg,nombre+'_'+n,cuero,lambda y:.1+max(0,-.012-y)*1.3,.012) for sg,n in ((1,'r'),(-1,'l'))]
    objs+=[_cana(sg,nombre+'_cana_'+n,cuero,alto) for sg,n in ((1,'r'),(-1,'l'))]
    for sg,n in ((1,'r'),(-1,'l')):
        objs.append(_suela(sg,'suela_b_'+n,alto=.032,claro=(70,60,52),oscuro=(24,24,26),extra=.002))
    return objs
def casco(rgb=(240,200,20),nombre='casco'):
    C=Vector((0,-.057,1.578));ax,ay,az=.108,.135,.185
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=28,radius=1.0)
    for v in bm.verts:v.co=Vector((C.x+v.co.x*ax,C.y+v.co.y*ay,C.z+v.co.z*az))
    def zcorte(p):
        t=max(0,min(1,(p.y-(-.075))/.13));t=t*t*(3-2*t);return 1.645-.05*t
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<C.z-.02],context='VERTS')
    for v in bm.verts:
        zc=zcorte(v.co)
        if v.co.z<zc:v.co.z=zc
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0006)
    bm.verts.ensure_lookup_table()
    # visera al frente
    borde=[e for e in bm.edges if len(e.link_faces)==1]
    nuevos=[]
    for e in borde:
        a_,b_=e.verts
        if (a_.co.y+b_.co.y)/2<-.1:
            oa=Vector((C.x+(a_.co.x-C.x)*1.0,C.y+(a_.co.y-C.y)*1.5,a_.co.z-.014));ob_=Vector((C.x+(b_.co.x-C.x)*1.0,C.y+(b_.co.y-C.y)*1.5,b_.co.z-.014))
            va=bm.verts.new(oa);vb=bm.verts.new(ob_)
            try:bm.faces.new([a_,b_,vb,va])
            except Exception:pass
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(nombre);bm.to_mesh(me);bm.free()
    me.materials.append(_plastico('ropa_casco',rgb,.32,.55))
    ob=bpy.data.objects.new(nombre,me);bpy.context.collection.objects.link(ob)
    for o_ in bpy.context.selected_objects:o_.select_set(False)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth()
    so=ob.modifiers.new('g','SOLIDIFY');so.thickness=.005;so.offset=-1;bpy.ops.object.modifier_apply(modifier='g');pesos(ob)
    # cresta superior
    V=[];F=[];prev=None
    for i in range(-14,15):
        th=i/14*1.15;p=Vector((0,C.y+ay*math.sin(th)*1.0,C.z+az*math.cos(th)*1.0))
        n=Vector((0,math.sin(th)/ay,math.cos(th)/az)).normalized();p=p+n*.006
        if prev is not None:_tubo(V,F,prev,p,.0085,8)
        prev=p
    cr=_objeto('casco_cresta',V,F,[_plastico('ropa_casco_cresta',tuple(max(0,x*.9) for x in rgb),.32,.5)],cerrado=False)
    return [ob,cr]
def chaleco(rgb=(255,110,0),nombre='chaleco',banda=(205,210,214)):
    zhem=.90*K
    def coarse(c):return c.z>zhem-.03*K
    def keep(c):
        if c.z<zhem or esbrazo(c) or abs(c.x)>.19*K:return False
        if abs(c.x)<.095*K:
            fr=c.y<SEG['neck_01'][0].y
            if c.z>1.468*K-(.13*K if fr else .018*K)*math.sqrt(max(0,1-(c.x/(.095*K))**2)):return False
        return c.z<1.50*K
    def ease(p,hn,t):return .03*K+.012*K*max(0,min(1,(1.2*K-p.z)/(.35*K)))
    def bw(p,hn):return .016*K if p.z>1.3*K else .02*K
    objs=prenda(nombre,rgb,coarse,keep,ease,th=.0052,sm=24,bw=bw,fin=24,clr=.88,rug=.7)
    # tela con bandas reflejantes (UV por altura: v=(z-.88K)/(.62K), u=(x+.2K)/(.4K))
    from PIL import Image as PI
    n=512;g=np.asarray(PI.open('/home/claude/work/tools/telas/sarga.png').convert('L').resize((128,128)),np.float32)/140.0
    g=np.tile(g,(4,4));img=np.zeros((n,n,3),np.float32)
    for i in range(3):img[...,i]=rgb[i]*g
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32);u=xx/n;v=1-yy/n
    z=(.88+.62*v)
    mask=((z>1.0)&(z<1.045))|((z>1.2)&(z<1.245))|((np.abs(u-.5)>.095)&(np.abs(u-.5)<.16)&(z>1.045))
    for i in range(3):img[...,i]=np.where(mask,banda[i]*(.92+.08*g),img[...,i])
    nm='ropa_nueva_chaleco';p='/home/claude/work/n/%s.png'%nm;PI.fromarray(np.clip(img,0,255).astype(np.uint8),'RGB').save(p)
    im=bpy.data.images.load(p);im.name=nm;im.pack()
    mt=bpy.data.materials.new('ropa_chaleco');mt.use_nodes=True;nt=mt.node_tree;b_=nt.nodes['Principled BSDF'];b_.inputs['Roughness'].default_value=.6
    t=nt.nodes.new('ShaderNodeTexImage');t.image=im;nt.links.new(t.outputs['Color'],b_.inputs['Base Color'])
    main=objs[-1];main.data.materials.clear();main.data.materials.append(mt)
    uv=main.data.uv_layers.active
    for lp in main.data.loops:
        c=main.data.vertices[lp.vertex_index].co;uv.data[lp.index].uv=((c.x+.2*K)/(.4*K),(c.z-.88*K)/(.62*K))
    return objs
