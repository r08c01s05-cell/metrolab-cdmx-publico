# Ropa de mujer: blusa, top de tirantes, short, capri, pantalón, falda y vestido.
# Blusa/short/pantalón usan los mismos cortes por piezas del hombre (ropa_hombre.py).
# Falda y vestido se arman por anillos: cada anillo es el contorno del cuerpo a una altura, abierto en cuello y dobladillo.
import math
from mathutils import Vector

_BRAZO=set()
for _v in body.data.vertices:
    if _v.groups:
        _g=max(_v.groups,key=lambda g:g.weight);_nm=body.vertex_groups[_g.group].name
        if _nm.startswith(('upperarm','lowerarm','hand','index','middle','pinky','ring','thumb')):_BRAZO.add(_v.index)
def _sin_brazo(v):return v.index not in _BRAZO
def _tubo_por_anillos(nombre,rgb,zs,expf,M=72,solid=.0045,filtro=_sin_brazo,ancho=.011,escote=(.06,.015)):
    mat=mat_ropa('ropa_'+nombre,rgb,.75)
    ancho=.011
    rings=[]
    for z in zs:
        P=[(v.co.x,v.co.y) for v in body.data.vertices if abs(v.co.z-z)<ancho and filtro(v) and (z>1.0*K or abs(v.co.x)<.235*K)]
        if len(P)<6:rings.append(None);continue
        r_,c=_anillo(P,M,expf(z))
        rings.append((c,[math.hypot(x-c[0],y-c[1]) for (x,y) in r_]))
    # suavizado vertical que solo rellena los valles (nunca entra al cuerpo): quita los escalones y las copas
    for _ in range(5):
        nuevo=[]
        for i,rg in enumerate(rings):
            if rg is None or i==0 or i==len(rings)-1 or rings[i-1] is None or rings[i+1] is None:nuevo.append(rg);continue
            c,R=rg;Ra=rings[i-1][1];Rb=rings[i+1][1]
            nuevo.append((c,[max(R[j],.25*Ra[j]+.5*R[j]+.25*Rb[j]) for j in range(M)]))
        rings=nuevo
    V=[];F=[];filas=[]
    for z,rg in zip(zs,rings):
        if rg is None:filas.append(None);continue
        c,R=rg;fila=[]
        for k in range(M):
            phi=-math.pi+2*math.pi*k/M;fila.append(len(V));V.append((c[0]+R[k]*math.cos(phi),c[1]+R[k]*math.sin(phi),z))
        filas.append(fila)
    # escote: el borde superior baja al frente (y<0) y un poco atrás, con curva suave
    ij=[0]*M
    if filas and filas[0] is not None and escote:
        for j in range(M):
            phi=-math.pi+2*math.pi*j/M;fr=max(0,-math.sin(phi));bk=max(0,math.sin(phi))
            d=escote[0]*K*fr**9+escote[1]*K*bk**9;tg=zs[0]-d
            for i in range(len(zs)-1):
                if filas[i] is None or filas[i+1] is None:break
                if zs[i]>=tg>zs[i+1]:
                    t=(zs[i]-tg)/(zs[i]-zs[i+1]);p=V[filas[i][j]];q=V[filas[i+1][j]]
                    V[filas[i][j]]=tuple(p[m]+(q[m]-p[m])*t for m in range(3));ij[j]=i;break
    for i in range(len(zs)-1):
        a=filas[i];b=filas[i+1]
        if a is None or b is None:continue
        for j in range(M):
            k=(j+1)%M
            if i<max(ij[j],ij[k]):continue
            F.append([a[j],a[k],b[k],b[j]])
    ob=_objeto(nombre,V,F,[mat],cerrado=False,uv=True,solid=solid)
    return ob,V,filas
def _hombro(sg):
    h=bvh.ray_cast(Vector((sg*.105*K,-.01*K,1.7)),Vector((0,0,-1)))
    return h[0]+Vector((0,0,.006)) if h[0] is not None else Vector((sg*.105*K,-.01*K,1.45*K))
def _tirante(nombre,rgb,V,fila,M,sg,ztop,ancho=.02):
    # punto del anillo superior más cercano a x=sg*.07K adelante y atrás
    ring=[(V[i],i) for i in fila]
    yc=sum(p[0][1] for p in ring)/len(ring)
    fr=min((p for p in ring if p[0][1]<yc),key=lambda p:abs(p[0][0]-sg*.075*K))[0]
    bk=min((p for p in ring if p[0][1]>=yc),key=lambda p:abs(p[0][0]-sg*.075*K))[0]
    s=_hombro(sg);P=[Vector(fr),s+Vector((0,-.008,0)),s+Vector((0,.008,0)),Vector(bk)]
    P2=[];Fq=[];VV=[]
    for p in P:VV+=[p+Vector((-ancho/2,0,0)),p+Vector((ancho/2,0,0))]
    for i in range(len(P)-1):Fq.append([2*i,2*i+1,2*i+3,2*i+2])
    mat=mat_ropa('ropa_'+nombre,rgb,.75)
    return _objeto(nombre,VV,Fq,[mat],cerrado=False,uv=True,solid=.0045)
def _tapa(nombre,V,fila,mat):
    c=[sum(V[i][k] for i in fila)/len(fila) for k in range(3)];k0=len(V);V.append(tuple(c))
    return [[k0,fila[(j+1)%len(fila)],fila[j]] for j in range(len(fila))]
def _pierna_tubos(nombre,rgb,zt,zc,expf,M=56):
    """Un tubo por pierna que sube hasta la cintura; las dos mitades se juntan en la costura central, como un pantalón real."""
    mat=mat_ropa('ropa_'+nombre,rgb,.8);objs=[]
    for sg,n in ((1,'r'),(-1,'l')):
        zs=[zc-i*.02*K for i in range(int((zc-zt)/(.02*K))+1)]
        V=[];F=[];filas=[]
        for z in zs:
            P=[(v.co.x,v.co.y) for v in body.data.vertices if abs(v.co.z-z)<.02 and v.index not in _BRAZO and v.co.x*sg>-.004 and abs(v.co.x)<.24*K]
            if len(P)<4:filas.append(None);continue
            r_,c=_anillo(P,M,expf(z));fila=[]
            for (x,y) in r_:fila.append(len(V));V.append((x,y,z))
            filas.append(fila)
        for i in range(len(zs)-1):
            if filas[i] is None or filas[i+1] is None:continue
            for j in range(M):
                k=(j+1)%M;F.append([filas[i][j],filas[i][k],filas[i+1][k],filas[i+1][j]])
        objs.append(_objeto(nombre+'_'+n,V,F,[mat],cerrado=False,uv=True,solid=.006))
    return objs
def pantalonm(rgb=(60,70,100),nombre='pantalon'):
    return _pierna_tubos(nombre,rgb,.14*K,.93*K,lambda z:.008*K+.015*K*max(0,min(1,(.5*K-z)/(.4*K))))
def short(rgb=(60,90,150),nombre='short'):
    return _pierna_tubos(nombre,rgb,.60*K,.965*K,lambda z:.011*K+.016*K*max(0,min(1,(.9*K-z)/(.3*K))))
def capri(rgb=(60,70,100),nombre='capri'):
    return _pierna_tubos(nombre,rgb,.32*K,.965*K,lambda z:.011*K+.008*K*max(0,min(1,(.8*K-z)/(.4*K))))
def _bvh_busto():
    from mathutils.bvhtree import BVHTree
    b=bmesh.new();b.from_mesh(body.data);yn=SEG['neck_01'][0].y
    mov=[v for v in b.verts if 1.1*K<v.co.z<1.43*K and v.co.y<yn and abs(v.co.x)<.22*K and v.link_edges]
    for _ in range(40):
        nuevo={v:(sum((e.other_vert(v).co for e in v.link_edges),Vector((0,0,0)))/len(v.link_edges))*.6+v.co*.4 for v in mov}
        for v,p in nuevo.items():v.co=p
    t=BVHTree.FromBMesh(b);b.free();return t
def _sobre_busto(fn):
    global bvh
    real=bvh;bvh=_bvh_busto()
    try:objs=fn()
    finally:bvh=real
    for o in objs:
        if o.name.endswith('_b') or '_b.' in o.name:continue
        for v in o.data.vertices:
            h=real.find_nearest(v.co)
            if h[0] is not None and (v.co-h[0]).dot(h[1])<.0085:v.co=h[0]+h[1]*.0085
    return objs
def blusa(rgb=(240,200,210),nombre='blusa'):return top(rgb,nombre,zt_=1.33,zh_=.85,ease=.017)
def blusa_larga(rgb=(240,200,210),nombre='blusa'):return top(rgb,nombre,zt_=1.33,zh_=.80,ease=.017)
def top(rgb=(230,90,120),nombre='top',zt_=1.285,zh_=.905,ease=.006):
    """Top de tirantes: tubo por anillos (mismo método que el vestido), ajustado y con el busto suavizado."""
    zt=zt_*K;zh=zh_*K
    zs=[zt-i*.02*K for i in range(int((zt-zh)/(.02*K))+1)]
    def expf(z):
        return ease*K+.004*K*max(0,min(1,(1.25*K-z)/(.1*K)))+.028*K*max(0,min(1,(1.0*K-z)/(.16*K)))**1.5
    ob,V,f=_tubo_por_anillos(nombre,rgb,zs,expf)
    objs=[ob]
    for sg,n in ((1,'a'),(-1,'b')):
        objs.append(_tirante(nombre+'_tirante_'+n,rgb,V,f[0],72,sg,zt))
    return objs
def falda(rgb=(70,70,110),nombre='falda',largo=.62,flare=.09):
    zw=.895*K;zh=largo*K
    zs=[zw-i*.02*K for i in range(int((zw-zh)/(.02*K))+1)]
    def expf(z):return .006*K+max(0,(.90*K-z))*flare
    ob,V,f=_tubo_por_anillos(nombre,rgb,zs,expf,escote=None)
    return [ob]
def falda_larga(rgb=(70,70,110),nombre='falda'):return falda(rgb,nombre,largo=.36,flare=.10)
def vestido(rgb=(190,40,70),nombre='vestido',largo=.58,flare=.09):
    zt=1.285*K;zh=largo*K
    zs=[zt-i*.02*K for i in range(int((zt-zh)/(.02*K))+1)]
    def expf(z):
        if z>1.05*K:return .011*K
        return .011*K+max(0,(1.05*K-z))*flare if z>.93*K else .011*K+(.12*K)*flare+max(0,(.93*K-z))*flare
    ob,V,f=_tubo_por_anillos(nombre,rgb,zs,expf)
    objs=[ob]
    for sg,n in ((1,'a'),(-1,'b')):
        objs.append(_tirante(nombre+'_tirante_'+n,rgb,V,f[0],72,sg,zt))
    return objs
def vestido_largo(rgb=(190,40,70),nombre='vestido'):return vestido(rgb,nombre,largo=.30,flare=.09)

# ---- medias, calcetas y mallas: un tubo ajustado por pierna (mismo método que el pantalón)
def medias(rgb=(30,30,34),nombre='medias',zc_=.52):
    return _pierna_tubos(nombre,rgb,.05*K,zc_*K,lambda z:.0032*K+.003*K*max(0,min(1,(.55*K-z)/(.4*K))))
def calcetas(rgb=(235,235,235),nombre='calcetas'):return medias(rgb,nombre,.27)
def mallas(rgb=(30,30,34),nombre='mallas'):
    return _pierna_tubos(nombre,rgb,.05*K,.955*K,lambda z:.0035*K+.004*K*max(0,min(1,(.6*K-z)/(.4*K))))

# ---- calzado femenino: zapatilla plana (balerina) y sandalia con tiras
def zapatilla(rgb=(40,40,46),nombre='zapatilla',suela=(60,50,44)):
    objs=_upper_y(rgb,nombre,lambda y:.075,exp=.0095)
    for sg,n in ((1,'r'),(-1,'l')):objs.append(_suela(sg,'suela_'+n,alto=.012,claro=suela,oscuro=(30,28,28)))
    return objs
def sandalia(rgb=(150,90,50),nombre='sandalia',suela=(210,200,185)):
    objs=[];mat=_plastico('ropa_'+nombre,rgb,.5,.4)
    for sg,n in ((1,'r'),(-1,'l')):
        objs.append(_suela(sg,'suela_'+n,alto=.014,claro=suela,oscuro=(60,50,44)))
        V=[];F=[]
        for y,w in ((-.13,.038),(-.065,.046),(.012,.036)):
            c=_cx(sg,y);prev=None
            for q in range(9):
                x=c-w+2*w*q/8;p=Vector((x,y,_z_top(x,y)+.004 if 0<q<8 else .016))
                if prev is not None:_tubo(V,F,prev,p,.0042)
                prev=p
        # tira del tobillo: aro que rodea el tobillo y baja al talón
        c=_cx(sg,.02);zt=.128
        P=[Vector((c+.036*math.cos(a),.02+.034*math.sin(a),zt)) for a in [2*math.pi*i/12 for i in range(13)]]
        for a,b in zip(P[:-1],P[1:]):_tubo(V,F,a,b,.0042)
        objs.append(_objeto(nombre+'_tiras_'+n,V,F,[mat],cerrado=False))
    return objs
