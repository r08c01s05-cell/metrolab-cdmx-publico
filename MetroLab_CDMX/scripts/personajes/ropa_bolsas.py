# Bolsas, mochila y maleta. Se exec'a desde mh_extras después de ropa_acc.py (usa body, bvh, K, mat_ropa, _plastico, _objeto, _tubo).
import math
from mathutils import Vector

def _sq(V,F,c,ax,e1=.3,e2=.3,nu=28,nv=16):
    """Superelipsoide (caja redondeada): semiejes ax=(a,b,h), exponentes e1 (vertical) y e2 (horizontal)."""
    def sp(w,e):return math.copysign(abs(w)**e,w)
    k=len(V)
    for j in range(nv+1):
        v=-math.pi/2+math.pi*j/nv;cv=sp(math.cos(v),e1);sv=sp(math.sin(v),e1)
        for i in range(nu):
            u=-math.pi+2*math.pi*i/nu
            V.append((c[0]+ax[0]*cv*sp(math.cos(u),e2),c[1]+ax[1]*cv*sp(math.sin(u),e2),c[2]+ax[2]*sv))
    for j in range(nv):
        for i in range(nu):
            a=k+j*nu+i;b=k+j*nu+(i+1)%nu;F.append([a,b,b+nu,a+nu])
_BV=None
def _bvh_ropa():
    """BVH del cuerpo más toda la ropa ya puesta: las correas se apoyan sobre la tela, no sobre la piel."""
    from mathutils.bvhtree import BVHTree
    vs=[];fs=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        if o is not body and not any(m and m.name.startswith('ropa') for m in o.data.materials):continue
        if o.name.startswith(('mochila','bolso','bolsa','maleta')):continue
        b0=len(vs);vs+=[o.matrix_world@v.co for v in o.data.vertices];fs+=[[b0+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,fs)
def _frente(x,z):
    h=(_BV or bvh).ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return h[0].y if h[0] is not None else -.08
def _espalda(x,z):
    h=(_BV or bvh).ray_cast(Vector((x,1,z)),Vector((0,-1,0)));return h[0].y if h[0] is not None else .06
def _mano(sg):
    P=[v.co for v in body.data.vertices if v.groups and body.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name.startswith('hand') and v.co.x*sg>0]
    if not P:return Vector((sg*.32,0,.8))
    return sum(P,Vector())/len(P)
def _cinta(V,F,pts,r,seg=8,off=.008,n=10):
    """Cinta que abraza el cuerpo: cada tramo se subdivide y cada punto se proyecta sobre la tela hacia el eje del torso."""
    dens=[Vector(pts[0])]
    for a,b in zip(pts[:-1],pts[1:]):
        a=Vector(a);b=Vector(b)
        for i in range(1,n+1):dens.append(a+(b-a)*(i/n))
    out=[dens[0]]
    for q in dens[1:-1]:
        if abs(q.x)>.135 or q.z<.7:out.append(q);continue
        c=Vector((0,(_frente(0,q.z)+_espalda(0,q.z))/2,q.z));d=Vector((q.x-c.x,q.y-c.y,0))
        if d.length<1e-4:out.append(q);continue
        d.normalize();h=(_BV or bvh).ray_cast(c+d*.6,-d,.6)
        out.append(Vector((h[0].x,h[0].y,q.z))+d*off if h[0] is not None else q)
    out.append(dens[-1])
    for _ in range(3):  # suaviza la poligonal (mantiene extremos)
        out=[out[0]]+[out[i-1]*.25+out[i]*.5+out[i+1]*.25 for i in range(1,len(out)-1)]+[out[-1]]
    k0=len(V);prev=None;N=len(out)
    for i,q in enumerate(out):
        t=(out[min(i+1,N-1)]-out[max(i-1,0)])
        if t.length<1e-6:t=Vector((0,0,1))
        t.normalize();u=t.cross(Vector((0,1,0)))
        if u.length<.2:u=t.cross(Vector((1,0,0)))
        u.normalize();w=t.cross(u)
        for s in range(seg):
            a_=2*math.pi*s/seg;V.append(q+u*(math.cos(a_)*r*1.35)+w*(math.sin(a_)*r*.55))
    for i in range(N-1):
        for s in range(seg):
            s2=(s+1)%seg;F.append([k0+i*seg+s,k0+i*seg+s2,k0+(i+1)*seg+s2,k0+(i+1)*seg+s])
def _hombro_p(sg):
    h=(_BV or bvh).ray_cast(Vector((sg*.105,-.01,1.8)),Vector((0,0,-1)))
    return h[0] if h[0] is not None else Vector((sg*.105,-.01,1.45))

def mochila(rgb=(40,70,120),nombre='mochila',alto=.44,ancho=.30,fondo=.16):
    global _BV;_BV=_bvh_ropa()
    zc=1.17;yb=_espalda(0,zc)+.02+fondo/2
    tela_=mat_ropa('ropa_'+nombre,rgb,.8);plas=_plastico('ropa_'+nombre+'_correa',(25,25,28),.7,.2)
    V=[];F=[]
    _sq(V,F,(0,yb,zc),(ancho/2,fondo/2,alto/2),.28,.30)
    ob=_objeto(nombre,V,F,[tela_],uv=True)
    V=[];F=[];_sq(V,F,(0,yb-fondo/2-.012,zc-alto*.2),(ancho*.4,.03,alto*.28),.3,.3)
    objs=[ob,_objeto(nombre+'_bolsillo',V,F,[tela_],uv=True)]
    V=[];F=[]
    _tubo(V,F,(-.05,yb,zc+alto/2+.012),(.05,yb,zc+alto/2+.012),.012);_tubo(V,F,(-.05,yb,zc+alto/2),(-.05,yb,zc+alto/2+.012),.012);_tubo(V,F,(.05,yb,zc+alto/2),(.05,yb,zc+alto/2+.012),.012)
    for sg in (1,-1):
        hh=_BV.ray_cast(Vector((sg*.12,-.015,1.8)),Vector((0,0,-1)));hp=hh[0] if hh[0] is not None else Vector((sg*.12,-.015,1.42));zt=zc+alto/2-.03
        pts=[Vector((sg*.085,yb-.01,zt)),Vector((sg*.105,_espalda(sg*.105,hp.z-.03)+.009,hp.z-.03)),Vector((hp.x,hp.y,hp.z+.009)),
             Vector((sg*.11,_frente(sg*.11,hp.z-.04)-.009,hp.z-.04)),Vector((sg*.108,_frente(sg*.108,1.28)-.009,1.28)),Vector((sg*.118,_frente(sg*.118,1.16)-.009,1.16)),
             Vector((sg*.16,(_frente(sg*.12,1.06)+_espalda(sg*.12,1.06))/2,1.07)),Vector((sg*.12,yb-.02,zc-alto/2+.05))]
        _cinta(V,F,pts,.011)
    objs.append(_objeto(nombre+'_correas',V,F,[plas],cerrado=False))
    return objs

def bolso(rgb=(120,60,40),nombre='bolso',ancho=.25,alto=.19,fondo=.085,sg=1):
    """Bolso cruzado: cuelga al frente de la cadera con correa que cruza el torso al hombro contrario."""
    global _BV;_BV=_bvh_ropa()
    cx=sg*.05;zc=.98;yf=_frente(cx,zc)-fondo/2-.02
    piel=_plastico('ropa_'+nombre,rgb,.5,.4);metal=_plastico('ropa_'+nombre+'_metal',(200,170,90),.3,.8)
    V=[];F=[];_sq(V,F,(cx,yf,zc),(ancho/2,fondo/2,alto/2),.22,.28)
    objs=[_objeto(nombre,V,F,[piel])]
    V=[];F=[];_sq(V,F,(cx,yf,zc+alto*.18),(ancho/2+.002,fondo/2+.002,alto*.22),.2,.28)
    objs.append(_objeto(nombre+'_solapa',V,F,[piel]))
    V=[];F=[];_sq(V,F,(cx,yf-fondo/2-.008,zc+alto*.02),(.014,.006,.012),.4,.4)
    objs.append(_objeto(nombre+'_broche',V,F,[metal]))
    hp=_hombro_p(-sg);V=[];F=[]
    pts=[Vector((cx+sg*ancho/2,yf,zc+alto/2)),Vector((sg*.11,_frente(sg*.11,1.1)-.01,1.1)),Vector((sg*.06,_frente(sg*.06,1.24)-.009,1.24)),Vector((-sg*.06,_frente(-sg*.06,1.36)-.009,1.36)),Vector((hp.x,hp.y,hp.z+.009)),
         Vector((-sg*.12,_espalda(-sg*.12,1.2)+.009,1.2)),Vector((sg*.1,_espalda(sg*.1,1.05)+.009,1.05)),Vector((cx-sg*ancho/2,yf,zc+alto/2))]
    _cinta(V,F,pts,.0095)
    objs.append(_objeto(nombre+'_correa',V,F,[piel],cerrado=False))
    return objs

def bolsa(rgb=(190,60,80),nombre='bolsa',sg=1,ancho=.30,alto=.26,fondo=.12):
    """Bolsa de mano tipo tote: cuelga de la mano con dos asas."""
    H=_mano(sg);cx=H.x+sg*.05;cy=H.y;zc=H.z-.17-alto/2
    tela_=mat_ropa('ropa_'+nombre,rgb,.7);asa=_plastico('ropa_'+nombre+'_asa',tuple(int(c*.55) for c in rgb),.5,.3)
    V=[];F=[];_sq(V,F,(cx,cy,zc),(fondo/2,ancho/2,alto/2),.18,.2)
    objs=[_objeto(nombre,V,F,[tela_],uv=True)]
    V=[];F=[];top=zc+alto/2-.01
    for s in (-1,1):
        pts=[Vector((cx,cy+s*ancho*.36,top)),Vector((cx,cy+s*ancho*.28,top+.07)),Vector((H.x,cy+s*.025,H.z+.012)),Vector((H.x,cy-s*.0,H.z+.016))]
        _cinta(V,F,pts[:3],.008)
    _tubo(V,F,Vector((H.x,cy-.03,H.z+.012)),Vector((H.x,cy+.03,H.z+.012)),.008)
    objs.append(_objeto(nombre+'_asas',V,F,[asa],cerrado=False))
    return objs

def maleta(rgb=(160,40,50),nombre='maleta',sg=-1,alto=.56,ancho=.36,fondo=.21):
    """Maleta de cabina con ruedas y asa telescópica; la mano sujeta el asa."""
    H=_mano(sg);cx=H.x+sg*.12;cy=H.y;zb=.055;zc=zb+alto/2
    shell=_plastico('ropa_'+nombre,rgb,.28,.6);neg=_plastico('ropa_'+nombre+'_negro',(28,28,32),.6,.3);met=_plastico('ropa_'+nombre+'_metal',(170,172,178),.35,.9)
    V=[];F=[];_sq(V,F,(cx,cy,zc),(fondo/2,ancho/2,alto/2),.1,.12,nu=32,nv=18)
    objs=[_objeto(nombre,V,F,[shell])]
    V=[];F=[]
    for s in (-1,1):
        for q in (-.12,-.04,.04,.12):_tubo(V,F,(cx+s*fondo/2*1.0,cy+q,zb+.05),(cx+s*fondo/2*1.0,cy+q,zb+alto-.05),.0045)
    objs.append(_objeto(nombre+'_nervios',V,F,[shell],cerrado=False))
    V=[];F=[]
    for sy in (-1,1):
        for sx in (-1,1):
            p=Vector((cx+sx*fondo*.32,cy+sy*ancho*.38,.026));_tubo(V,F,p+Vector((0,-.011,0)),p+Vector((0,.011,0)),.026,10)
            _tubo(V,F,p+Vector((0,0,.0)),p+Vector((0,0,.03)),.012)
    objs.append(_objeto(nombre+'_ruedas',V,F,[neg],cerrado=False))
    V=[];F=[];zt=zb+alto
    for s in (-1,1):
        _tubo(V,F,Vector((cx,cy+s*.08,zt-.02)),Vector((H.x,cy+s*.08,H.z+.012)),.007)
    _tubo(V,F,Vector((H.x,cy-.085,H.z+.012)),Vector((H.x,cy+.085,H.z+.012)),.014,8)
    _tubo(V,F,Vector((cx-sg*.0,cy-.07,zt+.0)),Vector((cx,cy+.07,zt+.0)),.016,8)
    objs.append(_objeto(nombre+'_asa',V,F,[met],cerrado=False))
    return objs
