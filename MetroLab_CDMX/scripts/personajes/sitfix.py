# Correccion de la ropa al sentarse: calcula como caeria la tela sobre el cuerpo ya sentado (cuerpo como obstaculo, aristas de la tela
# que conservan su largo, gravedad, cintura fija) y la guarda como una forma intermedia (morph target) de cada prenda que el clip
# `sentado_celular` activa al 100 %. Los pesos de piel por si solos no pueden: al flexionar la cadera el muslo atraviesa la tela.
# uso: python3 sitfix.py carpeta_json [modelo ...]     (modifica los .gltf.json en sitio; correr despues de rigclips.py y antes de prep.py)
import sys,os,json,base64,math,time
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import posar
from scipy.spatial import cKDTree
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CLIP=os.environ.get('SF_CLIP','sentado_celular');TIME=float(os.environ.get('SF_T','0.7'))
MARGEN=float(os.environ.get('SF_MARGEN','.0035'));SMOOTH=int(os.environ.get('SF_SMOOTH','12'));NIT=int(os.environ.get('SF_NIT','160'));GRAV=float(os.environ.get('SF_GRAV','.0005'));LAM=float(os.environ.get('SF_LAM','.12'));SC_IT=int(os.environ.get('SF_SCIT','0'));HEM_IT=int(os.environ.get('SF_HEMIT','8'));HEM_A=float(os.environ.get('SF_HEMA','.5'));SC_PASO=float(os.environ.get('SF_SCPASO','.003'))
GARMENTS={'falda':(.80,.86),'vestido':(.95,1.05),'blusa':(.88,.97),'top':(.88,.97)}   # (y de reposo donde la tela deja de estar fija a la piel y donde esta fija del todo)
ORDEN=['falda','vestido','blusa','top']
for _g in ('blusa','top','vestido','falda'):
    _v=os.environ.get('SF_'+_g.upper())
    if _v:GARMENTS[_g]=tuple(float(x) for x in _v.split(','))
# donde la tela esta fija a la piel (cintura hacia arriba) sigue la piel con los pesos del propio cuerpo, no con los suavizados de la prenda:
# asi no se mete en las nalgas ni se estira al flexionar la cadera. (y de reposo donde deja de valer / donde ya vale lo de la prenda)
HUG={} if os.environ.get('SF_HUG','0')=='0' else {'blusa':(1.0,1.12),'top':(1.0,1.12),'vestido':(1.0,1.12)}
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def bvh_de(Q,F):return BVHTree.FromPolygons([tuple(v) for v in Q],[tuple(f) for f in F])
def unicos(P,decim=5):
    key={};mp=np.zeros(len(P),int)
    for i,p in enumerate(P):mp[i]=key.setdefault(tuple(np.round(p*10**decim).astype(np.int64)),len(key))
    return mp,len(key)
def proyecta(X,k,bvhs,off,tope=.14):
    """Saca el vertice k de cada obstaculo. El cuerpo (el primero de la lista) se aplica al final y se repite: en los pliegues (gluteo contra muslo)
    el punto mas cercano cambia de cara al empujar y una sola pasada deja el vertice todavia adentro."""
    for _ in range(4):
        movido=False
        for bvh in bvhs[::-1]:
            h=bvh.find_nearest(Vector(X[k]))
            if h[0] is None:continue
            dd=(Vector(X[k])-h[0]).dot(h[1])
            dist=(Vector(X[k])-h[0]).length          # distancia real al punto mas cercano (dd solo mide a lo largo de la normal: en un borde puede ser casi cero con el punto lejos)
            if dd<off*.98 and dist<tope:
                X[k]=np.array(h[0])+np.array(h[1])*off;movido=True
        if not movido:break
def sacar_cruces(X,F,mp,bvhs,verbose=True):
    """Con la tela estirada un triangulo puede atravesar el cuerpo aunque sus tres vertices esten afuera. Se buscan los triangulos que cruzan
    cualquier obstaculo y se levantan sus vertices unos milimetros sobre la normal, hasta que no quede ninguno."""
    pasos=0;malos=set()
    if SC_IT<=0:return
    for it in range(SC_IT):
        Xf=X[mp];arbol=BVHTree.FromPolygons([tuple(v) for v in Xf],[tuple(f) for f in F]);malos=set()
        for bvh in bvhs:
            for a,b in arbol.overlap(bvh):
                for v in F[a]:malos.add(int(mp[v]))
        if not malos:break
        pasos=it+1
        for k in malos:
            for bvh in bvhs:
                h=bvh.find_nearest(Vector(X[k]))
                if h[0] is None or (Vector(X[k])-h[0]).length>.06:continue
                dd=(Vector(X[k])-h[0]).dot(h[1])
                X[k]=np.array(h[0])+np.array(h[1])*(max(dd,.002)+SC_PASO)
    if verbose:print('  cruces: pasadas',pasos,'quedan',len(malos))

PERF_IT=int(os.environ.get('SF_PERF','8'));PERF_SM=float(os.environ.get('SF_PSM','.35'));PERF_G=float(os.environ.get('SF_PG','1.0'))
def muestras_tri():
    """Puntos baricentricos donde se comprueba cada triangulo (centro, mitades de arista y tres puntos interiores)."""
    return np.array([[1/3,1/3,1/3],[.5,.5,0],[0,.5,.5],[.5,0,.5],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])
BAR=muestras_tri()
def reparar_perforaciones(X,f,L0e,e,act_mask,bvhs,off,nbr,verbose=True):
    """Una arista muy estirada deja un triangulo que cruza el cuerpo o la prenda de abajo aunque sus tres vertices esten fuera.
    Se muestrean puntos dentro de los triangulos estirados y, si alguno queda adentro, se empujan los tres vertices hacia afuera."""
    tope=.06
    for it in range(PERF_IT):
        Ln=np.linalg.norm(X[e[:,1]]-X[e[:,0]],axis=1)/np.maximum(L0e,1e-6)
        est=np.zeros(len(X));np.maximum.at(est,e[:,0],Ln);np.maximum.at(est,e[:,1],Ln)
        Lnn=np.linalg.norm(X[e[:,1]]-X[e[:,0]],axis=1);estr=np.zeros(len(X));np.maximum.at(estr,e[:,0],np.where((Ln>1.35)&(Lnn-L0e>.006),Ln,0));np.maximum.at(estr,e[:,1],np.where((Ln>1.35)&(Lnn-L0e>.006),Ln,0))
        cand=np.where((estr[f].max(1)>0)&(act_mask[f].any(1)))[0]
        acc=np.zeros_like(X);cnt=np.zeros(len(X));malos=0
        for t in cand:
            tri=f[t];V=X[tri]
            for w in BAR:
                p=w@V;pv=Vector(p);hit=False;push=None
                for bvh in bvhs[::-1]:
                    h=bvh.find_nearest(pv)
                    if h[0] is None:continue
                    dist=(pv-h[0]).length
                    if dist>tope:continue
                    dd=(pv-h[0]).dot(h[1])
                    if dd<.0005:
                        push=np.array(h[1])*(.0015-dd);hit=True;break
                if hit:
                    malos+=1;den=(w*w).sum()
                    for j in range(3):
                        if act_mask[tri[j]]:acc[tri[j]]+=w[j]*push/den;cnt[tri[j]]+=1
        if verbose:print('  perforaciones, pasada',it,'triangulos estirados',len(cand),'muestras adentro',malos)
        if malos==0:break
        m_=cnt>0
        X[m_]+=acc[m_]/cnt[m_,None]*PERF_G
        for k in np.where(m_)[0]:proyecta(X,k,bvhs,off,.02)
        if PERF_SM>0:
            tocados=set(np.where(m_)[0].tolist())
            for k in list(tocados):tocados.update(nbr[k])
            tocados=np.array(sorted(q for q in tocados if act_mask[q]),int)
            for _ in range(2):
                nuevo=X.copy()
                for k in tocados:
                    if nbr[k]:nuevo[k]=X[k]*(1-PERF_SM)+X[nbr[k]].mean(0)*PERF_SM
                X=nuevo
            for k in tocados:proyecta(X,k,bvhs,off,.02)
    return X
def resolver(m,nombre,W,colliders,seat,verbose=True):
    """Devuelve (T,Q,M,P): destino en mundo de cada vertice, posicion con la piel, matriz de piel y reposo."""
    Q,M,P,F=m.posar(nombre,CLIP,TIME,W)
    y0,y1=GARMENTS[nombre]
    mp,nu=unicos(P)
    rep=np.zeros(nu,int)
    for v in range(len(P)-1,-1,-1):rep[mp[v]]=v
    Xq=Q[rep].copy();Pr=P[rep]                      # un vertice por posicion de reposo
    f=mp[F];e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.unique(np.sort(e,axis=1),axis=0);e=e[e[:,0]!=e[:,1]]
    L0=np.linalg.norm(Pr[e[:,0]]-Pr[e[:,1]],axis=1)
    deg=np.bincount(e.ravel(),minlength=nu).astype(float)
    nb=[[] for _ in range(nu)]
    for a,b in e:nb[a].append(b);nb[b].append(a)
    wp=ss((Pr[:,1]-y0)/(y1-y0))                   # fijo a la piel arriba
    # holgura de cada vertice: distancia con signo al cuerpo de reposo, entre 1 y 4 mm
    Xpin=Xq.copy()
    if nombre in HUG:
        Qb_,Mb_,Pb_,_=m.posar('cuerpo_mh',CLIP,TIME,W)
        nn=cKDTree(Pb_).query(Pr)[1]
        Xh=np.einsum('nab,nb->na',Mb_[nn][:,:3,:3],Pr)+Mb_[nn][:,:3,3]
        h0,h1=HUG[nombre];hb=1-ss((Pr[:,1]-h0)/(h1-h0))
        Xpin=Xq+hb[:,None]*(Xh-Xq)
    X=Xpin.copy()
    act=np.where(wp<.999)[0]
    cuerpo_rest=colliders['rest']
    off=np.full(nu,.003)
    for i in act:
        h=cuerpo_rest.find_nearest(Vector(Pr[i]))
        if h[0] is not None:
            d=(Vector(Pr[i])-h[0]).dot(h[1]);off[i]=min(max(d,.001),.004)+MARGEN
    ysit,xz=seat
    t0=time.time()
    for it in range(NIT):
        # largo de aristas
        d=X[e[:,1]]-X[e[:,0]];Ln=np.linalg.norm(d,axis=1)+1e-9
        c=((Ln-L0)/Ln)[:,None]*d*.5
        corr=np.zeros_like(X);np.add.at(corr,e[:,0],c);np.add.at(corr,e[:,1],-c)
        X+=corr/np.maximum(deg,1)[:,None]*1.6*(1-wp)[:,None]
        # suavizado (rigidez a la flexion)
        mean=np.array([X[n].mean(0) if n else X[i] for i,n in enumerate(nb)])
        X+=(mean-X)*LAM*(1-wp)[:,None]
        # gravedad
        X[:,1]-=GRAV*(1-wp)
        # cintura fija a la piel
        X=X*(1-wp)[:,None]+Xpin*wp[:,None]
        # asiento: la tela no baja del asiento bajo las nalgas
        zmin,zmax,xmax=xz
        en=(np.abs(X[:,0])<xmax)&(X[:,2]>zmin)&(X[:,2]<zmax)&(X[:,1]<ysit+.004)
        X[en,1]=ysit+.004
        # el cuerpo (y las prendas de abajo) son obstaculos
        for k in act:proyecta(X,k,colliders['posed'],off[k])
    if verbose:print(nombre,'resuelto',nu,'vertices',len(e),'aristas',round(time.time()-t0,1),'s')
    # la tela es una lamina con grosor (dos capas con normales opuestas): cada vertice se junta con su pareja de la otra capa para que se muevan igual
    Nr=m.A(m.malla(nombre)[1]['attributes']['NORMAL']).astype(float)[rep]
    tree=cKDTree(Pr);par_=np.full(nu,-1)
    for i,cand in enumerate(tree.query_ball_point(Pr,.0075)):
        best=None;bd=9
        for j in cand:
            if j!=i and Nr[i]@Nr[j]<-.5:
                dd=np.linalg.norm(Pr[i]-Pr[j])
                if dd<bd:bd=dd;best=j
        if best is not None:par_[i]=best
    D=X-Xq
    for rnd in range(3):
        for _ in range(SMOOTH):
            mean=np.array([D[n].mean(0) if n else D[i] for i,n in enumerate(nb)])
            D=D+(mean-D)*.5*(1-wp)[:,None]
        tienen=par_>=0;D[tienen]=(D[tienen]+D[par_[tienen]])*.5
        X=Xq+D
        for k in act:proyecta(X,k,colliders['posed'],off[k])
        D=X-Xq
    # los vertices fijos a la piel tambien pueden quedar un poco dentro (los pesos de la prenda no son los del cuerpo): se sacan, con tope corto para que no salten
    for k in np.where(wp>=.999)[0]:proyecta(X,k,colliders['posed'],off[k],.02)
    # borde libre (dobladillo): vertices de la franja libre cuya altura de reposo es casi la mas baja de la columna de tela que tienen debajo
    arb=cKDTree(Pr[:,[0,2]]);bv=[]
    for i_ in np.where(wp<.5)[0]:
        vec=arb.query_ball_point(Pr[i_,[0,2]],.02)
        if Pr[i_,1]-Pr[vec,1].min()<.012:bv.append(i_)
    bv=np.array(bv,int);hemset=set(bv.tolist())
    nbb=[[q for q in nb[i_] if q in hemset] for i_ in range(nu)]
    for _ in range(HEM_IT):
        for k in bv:
            nn_=[q for q in nbb[k] if wp[q]<.5]
            if len(nn_)>=2:X[k]=X[k]*(1-HEM_A)+X[nn_].mean(0)*HEM_A
        for k in bv:proyecta(X,k,colliders['posed'],off[k])
    if verbose:print('  borde libre:',len(bv),'vertices alisados')
    if PERF_IT>0:
        act_mask=np.zeros(nu,bool);act_mask[act]=True
        X=reparar_perforaciones(X,f,L0,e,act_mask,colliders['posed'],.003,nb,verbose)
    sacar_cruces(X,F,mp,colliders['posed'],verbose)
    # de vuelta a todos los vertices (los duplicados por costura de UV comparten destino)
    Xf=X[mp]
    return Xf,Q,M,P,F
def a_reposo(T,Q,M):
    """Desplazamiento en el espacio de reposo que, ya con la piel, lleva el vertice de Q a T: M3^-1 (T-Q)."""
    M3=M[:,:3,:3]
    return np.einsum('nab,nb->na',np.linalg.inv(M3),T-Q)
def agrega_morph(m,nombre,delta,nombre_target='sentado'):
    J=m.J;B=m.B
    i,p=m.malla(nombre)
    a=np.asarray(delta,np.float32);pad=(-len(B))%4;B.extend(b'\0'*pad)
    bv=len(J['bufferViews']);J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes});B.extend(a.tobytes())
    J['accessors'].append({'bufferView':bv,'componentType':5126,'count':len(a),'type':'VEC3','min':[float(x) for x in a.min(0)],'max':[float(x) for x in a.max(0)]})
    p.setdefault('targets',[]).append({'POSITION':len(J['accessors'])-1})
    me=J['meshes'][m.N[i]['mesh']];me['weights']=[0.0]*len(p['targets']);me.setdefault('extras',{}).setdefault('targetNames',[]).append(nombre_target)
    return len(p['targets'])-1
def canal_pesos(m,mesh_names,clipname,n_targets_por_malla):
    J=m.J;B=m.B
    an=m.clip(clipname);tin=None
    # tiempos del clip (los de la pelvis)
    sm=an['samplers'][an['channels'][0]['sampler']];ts=m.A(sm['input']).ravel()
    def acc(vals,typ,minmax=False):
        a=np.asarray(vals,np.float32);pad=(-len(B))%4;B.extend(b'\0'*pad)
        bv=len(J['bufferViews']);J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes});B.extend(a.tobytes())
        ac={'bufferView':bv,'componentType':5126,'count':len(a),'type':typ}
        if minmax:ac['min']=[float(a.min())];ac['max']=[float(a.max())]
        J['accessors'].append(ac);return len(J['accessors'])-1
    tin=acc([float(ts[0]),float(ts[-1])],'SCALAR',True)
    for nm in mesh_names:
        i,p=m.malla(nm);k=len(p['targets'])
        out=acc([1.0]*k*2,'SCALAR')
        an['samplers'].append({'input':tin,'output':out,'interpolation':'LINEAR'})
        an['channels'].append({'sampler':len(an['samplers'])-1,'target':{'node':i,'path':'weights'}})
CONGELAR=('pelvis','spine_01','thigh_l','thigh_r','calf_l','calf_r','foot_l','foot_r','ball_l','ball_r')
def congelar(m,t):
    """El clip sentado_celular trae el balanceo de una persona real: la pelvis se desliza hasta 8 cm y la cadera se abre y cierra 20 grados.
    Sentada en un asiento no se desliza, y con esa variacion ninguna correccion de la tela vale para todo el bucle. Pelvis, piernas y la base
    de la columna quedan fijas en la pose del instante t; el resto (columna alta, brazos, cabeza) sigue moviendose."""
    an=m.clip(CLIP);idx={n['name']:i for i,n in enumerate(m.N)};cong={idx[k] for k in CONGELAR if k in idx};hechos=0
    tr,ro,sc=m.locales(CLIP,t)
    for c in an['channels']:
        nd=c['target']['node'];path=c['target']['path']
        if nd not in cong or path=='weights':continue
        sm=an['samplers'][c['sampler']];a=m.J['accessors'][sm['output']];bv=m.J['bufferViews'][a['bufferView']];off=bv.get('byteOffset',0)+a.get('byteOffset',0)
        n=posar.TYPES[a['type']];arr=np.frombuffer(m.B,posar.DT[a['componentType']],a['count']*n,off).reshape(-1,n)
        v=ro[nd] if path=='rotation' else (tr[nd] if path=='translation' else sc[nd]);arr[:]=np.asarray(v,np.float32);hechos+=1
    return hechos
PRENDAS_MASCARA=('blusa','top','falda','vestido','short_l','short_r','pantalon_l','pantalon_r')
HUESOS_MASCARA=('pelvis','spine_01','spine_02','spine_03','thigh_l','thigh_r')
def tapar_cuerpo(m,verbose=True):
    """Bajo la ropa el cuerpo no se ve nunca, pero al sentarse la tela estirada deja pasar trozos de piel por el hueco que abre en la cadera.
    Se quitan del cuerpo los triangulos de tronco, cadera y muslo que estan cubiertos por una prenda en reposo (un rayo desde cada vertice, hacia afuera,
    pega en la prenda a menos de 3.5 cm). Lo que queda a la vista por un hueco es el reverso de la prenda, del color de la prenda, no piel."""
    nombres={n['name'] for n in m.N if 'mesh' in n}
    arboles=[]
    for g in PRENDAS_MASCARA:
        if g in nombres:
            i,P,JT,WT,F=m.datos(g);arboles.append(BVHTree.FromPolygons([tuple(v) for v in P],[tuple(f) for f in F]))
    if not arboles:return 0
    ib,Pb,JTb,WTb,Fb=m.datos('cuerpo_mh');p=m.malla('cuerpo_mh')[1]
    Nb=m.A(p['attributes']['NORMAL']).astype(float)
    sk=m.skin_de(ib);jn=[m.N[j]['name'] for j in sk['joints']]
    dom=np.array([jn[JTb[v,int(np.argmax(WTb[v]))]] for v in range(len(Pb))])
    ok=np.isin(dom,HUESOS_MASCARA)
    cub=np.zeros(len(Pb),bool)
    for v in np.where(ok)[0]:
        o=Vector(Pb[v]+Nb[v]*.0005);d=Vector(Nb[v])
        for t in arboles:
            h=t.ray_cast(o,d,.035)
            if h[0] is not None:cub[v]=True;break
    quitar=cub[Fb].all(1)&ok[Fb].all(1)
    keep=Fb[~quitar]
    acc=m.J['accessors'][p['indices']];bv=m.J['bufferViews'][acc['bufferView']];off=bv.get('byteOffset',0)+acc.get('byteOffset',0)
    dt=posar.DT[acc['componentType']];dat=keep.ravel().astype(dt)
    m.B[off:off+dat.nbytes]=dat.tobytes();acc['count']=int(len(dat))
    for k in ('min','max'):acc.pop(k,None)
    if verbose:print('cuerpo: triangulos tapados por la ropa',int(quitar.sum()),'de',len(Fb))
    return int(quitar.sum())
def run(path,verbose=True):
    m=posar.Modelo(path);J=m.J
    nc=congelar(m,TIME)
    if verbose:print('congeladas',nc,'pistas de pelvis y piernas')
    nombres={n['name'] for n in m.N if 'mesh' in n}
    W=m.mundo(CLIP,TIME)
    Qb,Mb,Pb,Fb=m.posar('cuerpo_mh',CLIP,TIME,W)
    Wr=m.mundo(None,0.0)
    Qr,_,_,_=m.posar('cuerpo_mh',None,0.0,Wr)
    i,_,JT,WT,_=m.datos('cuerpo_mh');sk=m.skin_de(i);jn=[m.N[j]['name'] for j in sk['joints']]
    dom=np.array([jn[JT[v,int(np.argmax(WT[v]))]] for v in range(len(Qb))])
    # brazos y manos no empujan la tela (una mano apoyada en la falda la haria saltar al otro lado): obstaculo = torso, pelvis y piernas
    brazo=np.array([d.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')) for d in dom])
    Fc=Fb[~brazo[Fb].any(1)]
    colliders={'rest':bvh_de(Qr,Fc),'posed':[bvh_de(Qb,Fc)]}
    # asiento: parte baja de pelvis y muslos
    asi=np.isin(dom,['pelvis','thigh_l','thigh_r'])
    ysit=float(Qb[asi][:,1].min());pv=W[next(k for k,n in enumerate(m.N) if n['name']=='pelvis')][:3,3]
    seat=(ysit,(float(pv[2])-.34,float(pv[2])+.10,.30))
    if verbose:print('asiento y',round(ysit,3),'pelvis',np.round(pv,3))
    for g in ('pantalon_l','pantalon_r','short_l','short_r'):                 # prendas de pierna: no se resuelven, pero la blusa cae sobre ellas
        if g in nombres and os.environ.get('SF_PANTS','0')!='0':
            Qg,Mg,Pg,Fg=m.posar(g,CLIP,TIME,W);colliders['posed'].append(bvh_de(Qg,Fg))
    hechos=[];meshes=[]
    for g in ORDEN:
        if g not in nombres:continue
        T,Q,M,P,F=resolver(m,g,W,colliders,seat,verbose)
        d=a_reposo(T,Q,M)
        if verbose:print(g,'desplazamiento maximo',round(float(np.linalg.norm(T-Q,axis=1).max()),3),'m, en reposo',round(float(np.linalg.norm(d,axis=1).max()),3))
        agrega_morph(m,g,d);meshes.append(g);hechos.append(g)
        colliders['posed'].append(bvh_de(T,F))          # las capas de abajo son obstaculo de las de arriba
        # adornos de la prenda (ribete del borde de abajo): siguen al vertice mas cercano de la prenda
        tree=cKDTree(P)
        for suf in ('_ribete_dobladillo',):
            if g+suf in nombres:
                Qt,Mt,Pt,Ft=m.posar(g+suf,CLIP,TIME,W)
                _,nn=tree.query(Pt)
                Tt=Qt+(T-Q)[nn]
                agrega_morph(m,g+suf,a_reposo(Tt,Qt,Mt));meshes.append(g+suf)
    if meshes and os.environ.get('SF_MASCARA','1')!='0':tapar_cuerpo(m,verbose)
    if meshes:canal_pesos(m,meshes,CLIP,None)
    J['buffers'][0]={'byteLength':len(m.B),'uri':'data:application/octet-stream;base64,'+base64.b64encode(bytes(m.B)).decode()}
    json.dump(J,open(path,'w'))
    return meshes
if __name__=='__main__':
    d=sys.argv[1];sel=set(sys.argv[2:])
    for f in sorted(os.listdir(d)):
        if f.endswith('.gltf.json') and (not sel or f[:-10] in sel):
            print('sitfix',f,run(os.path.join(d,f)))
