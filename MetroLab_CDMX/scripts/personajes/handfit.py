# Ajusta los huesos de la mano y de los cinco dedos a la malla del cuerpo y repinta los pesos de piel de la mano.
# Los huesos de los dedos originales flotan fuera de la malla y casi todos los vértices de los dedos seguían al pulgar,
# así que cualquier curvatura de dedos arrastraba la mano entera. Aquí cada dedo se detecta en la malla (carriles
# paralelos en el plano de la palma), sus articulaciones se colocan dentro y cada vértice sigue la falange que le toca.
# Las rotaciones de los huesos no cambian: los clips (rotaciones locales) siguen valiendo.
# uso: python3 handfit.py carpeta_json [--debug carpeta_png]    (modifica los .gltf.json en su lugar)
import json,base64,sys,os,numpy as np
from scipy.sparse import coo_matrix
FING=('index','middle','ring','pinky')
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def local(n):
    M=np.eye(4)
    if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
    R=qm(n.get('rotation',[0,0,0,1]));S=np.array(n.get('scale',[1,1,1]));M[:3,:3]=R*S;M[:3,3]=n.get('translation',[0,0,0]);return M
def unit(v):return v/np.linalg.norm(v)
def run(path,dbg=None):
    J=json.load(open(path));N=J['nodes'];par={}
    for i,n in enumerate(N):
        for c in n.get('children',[]):par[c]=i
    B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    def A(i):
        a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        dt={5126:np.float32,5121:np.uint8,5120:np.int8,5122:np.int16,5123:np.uint16,5125:np.uint32}[a['componentType']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(B,dt,a['count']*n,off).reshape(-1,n)
    mi=[i for i,m in enumerate(J['meshes']) if m['name']=='cuerpo_mh'][0]
    nb=next(n for n in N if n.get('mesh')==mi);sk=J['skins'][nb.get('skin',0)]
    jn=sk['joints'];names=[N[j]['name'] for j in jn];idx={n:i for i,n in enumerate(names)};jid={N[j]['name']:j for j in jn}
    cache={}
    def world(i,new=None):
        if new is not None and i in new:return new[i]
        M=local(N[i]);return (world(par[i],new)@M) if i in par else M
    msh=[m for m in J['meshes'] if m['name']=='cuerpo_mh'][0]['primitives'][0]
    P=A(msh['attributes']['POSITION']).astype(np.float64);JT=A(msh['attributes']['JOINTS_0']);WT=A(msh['attributes']['WEIGHTS_0'])
    F=A(msh['indices']).reshape(-1,3).astype(np.int64)
    # adyacencia con posiciones fusionadas (el glTF parte vértices en las costuras de UV)
    key={};mp=np.zeros(len(P),int)
    for v in range(len(P)):mp[v]=key.setdefault(tuple(np.round(P[v]*4000).astype(np.int64)),len(key))
    nm=len(key);f=mp[F];e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.unique(np.sort(e,axis=1),axis=0)
    Am=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nm,nm));Am=(Am+Am.T).tocsr()
    nbr=[Am.indices[Am.indptr[i]:Am.indptr[i+1]] for i in range(nm)]
    rep=np.zeros(nm,int)
    for v in range(len(P)-1,-1,-1):rep[mp[v]]=v
    new_world={};new_weights={};diag={}
    Jn=JT.copy();Wn=WT.astype(np.float32).copy()
    for s in 'rl':
        hb=[n for n in names if n.endswith('_'+s) and any(n.startswith(k) for k in ('hand','thumb','index','middle','ring','pinky'))]
        hbi=set(idx[n] for n in hb)
        hs=np.array([sum(float(WT[v,k]) for k in range(4) if JT[v,k] in hbi) for v in range(len(P))])
        H=np.where(hs>.5)[0]
        # muñeca: centro del anillo de los vértices de antebrazo más lejanos del codo
        Epos=world(jid['lowerarm_'+s])[:3,3];ila=idx['lowerarm_'+s]
        lo=np.array([v for v in range(len(P)) if JT[v,int(np.argmax(WT[v]))]==ila])
        ring=lo[np.argsort(-np.linalg.norm(P[lo]-Epos,axis=1))[:40]];Cw=P[ring].mean(0)
        Q=P[H];d=np.linalg.norm(Q-Cw,axis=1);Lh=float(d.max())
        tip=Q[d>.85*Lh].mean(0);D=unit(tip-Cw)
        c=Q.mean(0);_,_,vt=np.linalg.svd(Q-c,full_matrices=False);nrm=vt[2];nrm=unit(nrm-D*(nrm@D));wv=np.cross(nrm,D)
        U=(P-Cw)@D;Wd=(P-Cw)@wv;Nn=(P-Cw)@nrm
        Hu=U[H];Hw=Wd[H]
        # el pulgar queda del lado de la w con mayor extensión
        if abs(Hw.max())<abs(Hw.min()):wv=-wv;Wd=-Wd;Hw=-Hw
        # carriles de los cuatro dedos largos: en una rebanada cerca de las puntas cada dedo es un anillo en el plano (w,n)
        from sklearn.cluster import KMeans
        sl=H[(U[H]>.60*Lh)&(U[H]<.68*Lh)]
        X=np.stack([Wd[sl],Nn[sl]*.5],1);km=KMeans(4,n_init=12,random_state=0).fit(X)
        cen=[];rad=[]
        for k in range(4):
            m=km.labels_==k;c_=np.array([Wd[sl][m].mean(),Nn[sl][m].mean()]);cen.append(c_)
            rad.append(float(np.median(np.linalg.norm(np.stack([Wd[sl][m],Nn[sl][m]],1)-c_,axis=1))))
        order=np.argsort([-c_[0] for c_ in cen]);cen=[cen[i] for i in order]
        r_f=float(np.median(rad))*1.15
        FN=('index','middle','ring','pinky')
        lane_of=np.full(len(P),-1);dmin=np.full(len(P),9.0)
        for v in H:
            if U[v]<.40*Lh:continue
            dd=[np.hypot(Wd[v]-c_[0],Nn[v]-c_[1]) for c_ in cen];k=int(np.argmin(dd))
            if dd[k]<1.9*r_f:lane_of[v]=k
        wi=cen[0][0]
        lane_of[(np.isin(np.arange(len(P)),H))&(Wd>wi+1.6*r_f)&(U>.06*Lh)&(lane_of<0)]=4   # pulgar y eminencia tenar
        uweb=.52*Lh
        joints={}
        for k,name in enumerate(FN):
            pts=H[(lane_of[H]==k)&(U[H]>.58*Lh)]
            ut=float(U[pts].max());um=uweb-.010;L=ut-um
            c_=cen[k];us=[um,um+.45*L,um+.75*L,ut]
            joints[name]={'w':float(c_[0]),'n':float(c_[1]),'u':us}
        # pulgar
        tp=H[(lane_of[H]==4)]
        tc=P[tp].mean(0);_,_,tv=np.linalg.svd(P[tp]-tc,full_matrices=False);ta=tv[0]
        if ta@D<0:ta=-ta
        tt=(P[tp]-tc)@ta
        t0=np.percentile(tt,2);t1=tt.max();Lt=t1-t0
        def center_at(t):
            m=np.abs(tt-t)<.006
            return P[tp][m].mean(0) if m.sum()>3 else tc+ta*t
        tj=[center_at(t0+.16*Lt),center_at(t0+.46*Lt),center_at(t0+.74*Lt),center_at(t1-.004)]
        # muñeca anatómica: la rebanada más delgada del antebrazo justo antes de la palma (los pesos originales cambian de hueso más adelante)
        ax_d=(P-Cw)-np.outer(U,D);lat=np.linalg.norm(ax_d,axis=1)
        best=None
        for uc in np.arange(-.12,-.005,.004):
            mk=(np.abs(U-uc)<.006)&(lat<.06)
            if mk.sum()<8:continue
            cc=P[mk].mean(0);wd=float(np.linalg.norm(P[mk]-cc,axis=1).mean())
            if best is None or wd<best[0]:best=(wd,uc,cc)
        uw=best[1] if best else -.03;Cwr=best[2] if best else Cw
        # ---- posiciones nuevas de los huesos
        newpos={'hand_'+s:Cwr+D*.004}
        for name in FING:
            jj=joints[name]
            for k in range(3):
                newpos['%s_%02d_%s'%(name,k+1,s)]=Cw+D*jj['u'][k]+wv*jj['w']+nrm*jj['n']
        for k in range(3):newpos['thumb_%02d_%s'%(k+1,s)]=tj[k]
        # ---- pesos
        wcnt=0
        Hset=np.unique(np.concatenate([H,lo[U[lo]>uw-.09]]))
        for v in Hset:
            cur={names[JT[v,k]]:float(WT[v,k]) for k in range(4) if WT[v,k]>0}
            keep={n:w for n,w in cur.items() if n not in hb and n!='lowerarm_'+s}
            fam=1.0-sum(keep.values())
            if fam<=0:continue
            w_lo=fam*(1-ss((U[v]-(uw-.075))/.095));tot=fam-w_lo
            if tot<=1e-6:
                new_weights[v]={'lowerarm_'+s:fam};new_weights[v].update(keep);continue
            ws_={}
            ln=lane_of[v]
            if 0<=ln<4:
                nmf=FN[ln];us=joints[nmf]['u'];uv=U[v]
                s1=ss((uv-(us[0]-.007))/.014);s2=ss((uv-(us[1]-.008))/.016);s3=ss((uv-(us[2]-.008))/.016)
                ws_={'hand_'+s:1-s1,'%s_01_%s'%(nmf,s):s1*(1-s2),'%s_02_%s'%(nmf,s):s1*s2*(1-s3),'%s_03_%s'%(nmf,s):s1*s2*s3}
            elif ln==4:
                tv_=(P[v]-tc)@ta
                a1=ss((tv_-(t0+.16*Lt-.008))/.016);a2=ss((tv_-(t0+.46*Lt-.008))/.016);a3=ss((tv_-(t0+.74*Lt-.008))/.016)
                ws_={'hand_'+s:1-a1,'thumb_01_'+s:a1*(1-a2),'thumb_02_'+s:a1*a2*(1-a3),'thumb_03_'+s:a1*a2*a3}
            else:ws_={'hand_'+s:1.0}
            new_weights[v]={n:w*tot for n,w in ws_.items() if w*tot>1e-4};
            if w_lo>0:new_weights[v]['lowerarm_'+s]=w_lo
            for n,w in keep.items():new_weights[v][n]=w
            wcnt+=1
        # suavizado de pesos en la zona de los nudillos y las membranas (mismo vértice fusionado = mismo peso)
        zone=[v for v in H if (U[v]>uweb-.03) and (U[v]<uweb+.03)]
        for it in range(5):
            upd={}
            for v in zone:
                ns=[rep[m] for m in nbr[mp[v]] if rep[m] in new_weights]
                if not ns:continue
                acc={};cnt=1+len(ns)
                for n,w in new_weights[v].items():acc[n]=acc.get(n,0)+w
                for u_ in ns:
                    for n,w in new_weights[u_].items():acc[n]=acc.get(n,0)+w
                tw=sum(acc.values());a=.5
                mix={}
                for n in set(acc)|set(new_weights[v]):mix[n]=(1-a)*new_weights[v].get(n,0)+a*acc.get(n,0)/cnt
                upd[v]=mix
            new_weights.update(upd)
        diag[s]={'Cw':Cw,'D':D,'w':wv,'n':nrm,'Lh':Lh,'uweb':uweb,'cen':cen,'r':r_f,'newpos':newpos,'lane':lane_of,'H':H,'U':U,'Wd':Wd,'tj':tj}
        new_world.update(newpos)
    # ---- reescribir pesos en el buffer
    for v,wd in new_weights.items():
        items=sorted(((n,w) for n,w in wd.items() if w>1e-4),key=lambda x:-x[1])[:4];tw=sum(w for _,w in items)
        for k in range(4):
            if k<len(items):Jn[v,k]=idx[items[k][0]];Wn[v,k]=items[k][1]/tw
            else:Jn[v,k]=0;Wn[v,k]=0
    JT[:]=Jn;WT[:]=Wn
    # ---- reescribir posiciones de huesos e IBM
    W0={}
    for nme in new_world:W0[jid[nme]]=world(jid[nme]).copy()
    newW={}
    for nme,p in new_world.items():
        Wm=W0[jid[nme]].copy();Wm[:3,3]=p;newW[jid[nme]]=Wm
    for nme in new_world:
        i=jid[nme];L=np.linalg.inv(world(par[i],newW))@newW[i];N[i]['translation']=[float(x) for x in L[:3,3]]
    done_acc=set()
    for sj in J['skins']:
        acc=sj['inverseBindMatrices']
        if acc in done_acc:continue
        done_acc.add(acc);ib=A(acc).reshape(-1,4,4);nj=[N[j]['name'] for j in sj['joints']]
        for nme in new_world:
            if nme in nj:ib[nj.index(nme)]=np.linalg.inv(newW[jid[nme]]).T.astype(np.float32)
    J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()
    json.dump(J,open(path,'w'))
    return diag,P
if __name__=='__main__':
    d=sys.argv[1];dbg=sys.argv[sys.argv.index('--debug')+1] if '--debug' in sys.argv else None
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):
            try:
                dg,P=run(os.path.join(d,f));print(f,'ok',{s:(round(dg[s]['Lh'],3),round(dg[s]['uweb'],3)) for s in dg})
            except Exception as ex:print(f,'FALLO',ex)
