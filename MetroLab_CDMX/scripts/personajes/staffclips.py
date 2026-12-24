# Clips de trabajo para el personal del P.C.C.: teclear_sentado, explicar, revisar, apretar (+ contestar y telefono como copias de celular).
# Parten de las poses de los clips existentes (sentado, Idle) y reponen brazos, dedos, cabeza y columna. uso: python3 staffclips.py json_dir
import json,base64,sys,os,math
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rigmath import qmul,qconj,qaxis,qrot,rest,byname
D=math.radians
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def swing(a,b):
    a=unit(a);b=unit(b);c=np.cross(a,b);s=np.linalg.norm(c);d=float(np.dot(a,b))
    if s<1e-9:
        if d>0:return np.array([0,0,0,1.0])
        ax=unit(np.cross(a,[1,0,0]) if abs(a[0])<.9 else np.cross(a,[0,1,0]));return qaxis(ax,math.pi)
    return qaxis(c/s,math.atan2(s,d))
def run(path):
    J=json.load(open(path));B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    nodes=J['nodes'];par,W=rest(J);N=byname(J)
    if any(a['name']=='teclear_sentado' for a in J.get('animations',[])):return 'ya'
    P=lambda nm:W[N[nm]][0];R=lambda nm:W[N[nm]][1]
    def acc(vals,typ,minmax=False):
        a=np.asarray(vals,np.float32);pad=(-len(B))%4;B.extend(b'\0'*pad)
        bv=len(J['bufferViews']);J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes});B.extend(a.tobytes())
        ac={'bufferView':bv,'componentType':5126,'count':len(a),'type':typ}
        if minmax:ac['min']=[float(a.min())];ac['max']=[float(a.max())]
        J['accessors'].append(ac);return len(J['accessors'])-1
    def read_pose(clipname):
        alias={'Idle':['parado'],'sentado':['sentado_celular']};a=[x for x in J['animations'] if x['name']==clipname] or [x for al in alias.get(clipname,[]) for x in J['animations'] if x['name']==al];a=a[0];out={}
        for c in a['channels']:
            if c['target']['path']=='weights':continue          # el morph de la ropa sentada (sitfix.py) no es pose de hueso
            sm=a['samplers'][c['sampler']];ac=J['accessors'][sm['output']];bv=J['bufferViews'][ac['bufferView']]
            n={'VEC3':3,'VEC4':4}[ac['type']];arr=np.frombuffer(bytes(B),np.float32,ac['count']*n,bv.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(-1,n)
            out[(nodes[c['target']['node']]['name'],c['target']['path'])]=arr[0].astype(float)
        return out
    def emit(name,tracks):
        ch=[];sm=[]
        for (nm,pth),keys in tracks.items():
            ts=[k[0] for k in keys];vs=[list(map(float,k[1])) for k in keys]
            si=len(sm);sm.append({'input':acc(ts,'SCALAR',True),'output':acc(vs,'VEC4' if pth=='rotation' else 'VEC3'),'interpolation':'LINEAR'})
            ch.append({'sampler':si,'target':{'node':N[nm],'path':pth}})
        J.setdefault('animations',[]).append({'name':name,'samplers':sm,'channels':ch})
    def tracks_from(base,T):
        base=read_pose(base);return {k:[(0.0,v),(T,v)] for k,v in base.items()}
    def set_rot(tr,nm,keys):tr[(nm,'rotation')]=keys
    # --- brazo: direcciones deseadas en el marco del personaje (+X = su izquierda, +Z = frente); la derecha se refleja en X
    def rdir(nm,child):return unit(P(child)-P(nm))
    def palm_normal(s):
        h=P('hand_'+s);i1=P('index_01_'+s);p1=P('pinky_01_'+s);m1=P('middle_01_'+s)
        n=unit(np.cross(i1-p1,m1-h));inward=np.array([-1.0 if s=='l' else 1.0,0,0])
        return -n if np.dot(n,inward)<0 else n
    def arm(s,up,lo,hd,palm=None,P0=None):
        m=-1.0 if s=='r' else 1.0
        f=lambda v:unit([v[0]*m,v[1],v[2]])
        up,lo,hd=f(up),f(lo),f(hd)
        Wc=R('clavicle_'+s)
        sw_u=swing(rdir('upperarm_'+s,'lowerarm_'+s),up);Wu=qmul(sw_u,R('upperarm_'+s))
        nloc=qrot(qconj(R('hand_'+s)),palm_normal(s))
        def hand_world(Pn):
            return qmul(qaxis(hd,Pn),qmul(swing(rdir('hand_'+s,'middle_01_'+s),hd),R('hand_'+s)))
        Pb=0.0
        if palm is not None:
            tgt=unit([palm[0]*m,palm[1],palm[2]]);best=-9
            for deg in range(-150,151,5):
                sc=float(np.dot(qrot(hand_world(D(deg)),nloc),tgt))
                if sc>best:best=sc;Pb=D(deg)
        if P0 is not None:Pb=D(P0)
        Wl=qmul(qaxis(lo,.5*Pb),qmul(swing(rdir('lowerarm_'+s,'hand_'+s),lo),R('lowerarm_'+s)))
        Wh=hand_world(Pb)
        return {'upperarm_'+s:qmul(qconj(Wc),Wu),'lowerarm_'+s:qmul(qconj(Wu),Wl),'hand_'+s:qmul(qconj(Wl),Wh)}
    # --- dedos
    def curl_n(s):return palm_normal(s)
    def fingers(tr,s,pose,keys=None):
        n=curl_n(s)
        for dedo,ang in pose.items():
            for k,a in enumerate(ang,1):
                nm='%s_0%d_%s'%(dedo,k,s)
                if nm not in N:continue
                ch=[c for c in nodes[N[nm]].get('children',[]) if nodes[c]['name'].startswith(dedo)]
                d=(P(nodes[ch[0]]['name'])-P(nm)) if ch else (P(nm)-P(nodes[par[N[nm]]]['name']))
                d=unit(d);ax=unit(np.cross(d,n));loc=np.array(nodes[N[nm]].get('rotation',[0,0,0,1]),float)
                Pn=R(nodes[par[N[nm]]]['name']);axl=qrot(qconj(Pn),ax)
                tr[(nm,'rotation')]=[(t,qmul(qaxis(axl,D(a*f)),loc)) for t,f in (keys or [(0.0,1.0),(1.0,1.0)])]
    REL={'index':(12,18,10),'middle':(15,22,12),'ring':(20,26,14),'pinky':(25,30,16),'thumb':(6,10,6)}
    def rot_head(nm,axis_w,deg):
        Pn=R(nodes[par[N[nm]]]['name']);return qmul(qaxis(qrot(qconj(Pn),np.array(axis_w,float)),D(deg)),np.array(nodes[N[nm]].get('rotation',[0,0,0,1]),float))
    X=[1,0,0];Y=[0,1,0]
    # ============ teclear_sentado
    T=2.4;tr=tracks_from('sentado',T)
    for s in 'lr':
        tr.update({(k,'rotation'):[(0.0,v),(T,v)] for k,v in arm(s,(.10,-.90,.42),(-.22,-.16,.96),(-.16,-.30,.94),palm=(0,-1,0)).items()})
        fases={'index':0,'middle':1.1,'ring':2.3,'pinky':3.4,'thumb':4.5}
        ks=[(T*i/12,0) for i in range(13)]
        for dedo,ph in fases.items():
            ph+=(0 if s=='l' else 1.7)
            keys=[(T*i/12,1.0+.55*math.sin(2*math.pi*i/12*2+ph)) for i in range(13)]
            base={dedo:{'index':(24,32,18),'middle':(28,36,20),'ring':(30,38,20),'pinky':(32,40,22),'thumb':(8,14,8)}[dedo]}
            fingers(tr,s,base,keys)
    tr[('head','rotation')]=[(T*i/8,rot_head('head',X,9+2.5*math.sin(2*math.pi*i/8))) for i in range(9)]
    tr[('spine_03','rotation')]=[(0.0,rot_head('spine_03',X,5)),(T,rot_head('spine_03',X,5))]
    emit('teclear_sentado',tr)
    # la ropa sentada (sitfix.py) es un morph target 'sentado': el clip sentado del personal lo activa igual que sentado_celular
    morfs=[i for i,n in enumerate(J['nodes']) if 'mesh' in n and J['meshes'][n['mesh']]['primitives'][0].get('targets')]
    if morfs:
        an=J['animations'][-1];tin=acc([0.0,T],'SCALAR',True)
        for i in morfs:
            k=len(J['meshes'][J['nodes'][i]['mesh']]['primitives'][0]['targets'])
            an['samplers'].append({'input':tin,'output':acc([1.0]*k*2,'SCALAR'),'interpolation':'LINEAR'})
            an['channels'].append({'sampler':len(an['samplers'])-1,'target':{'node':i,'path':'weights'}})
    # ============ explicar (de pie): brazo derecho gesticula entre dos posturas, izquierdo relajado a un lado
    T=4.0;tr=tracks_from('Idle',T)
    a1=arm('r',(.52,-.50,.55),(.25,.45,.85),(.2,.35,.9),palm=(0,.4,.9))   # abierto
    a2=arm('r',(.38,-.60,.50),(.05,.20,.97),(.0,.10,1.0),palm=(0,.7,.7))  # recogido
    for nm in a1:tr[(nm,'rotation')]=[(0,a1[nm]),(1.0,a2[nm]),(2.0,a1[nm]),(2.7,a2[nm]),(T,a1[nm])]
    for s in 'r':
        keys=[(0,1.0),(1.0,.6),(2.0,1.0),(2.7,.6),(T,1.0)]
        fingers(tr,s,REL,keys)
    tr[('head','rotation')]=[(0,rot_head('head',Y,0)),(1.3,rot_head('head',Y,-14)),(2.7,rot_head('head',Y,12)),(T,rot_head('head',Y,0))]
    emit('explicar',tr)
    # ============ revisar: se inclina hacia el tablero, la cabeza barre de izquierda a derecha, mano derecha cerca del panel
    T=5.0;tr=tracks_from('Idle',T)
    ar=arm('r',(.28,-.62,.62),(.05,.12,.99),(.0,.05,1.0),palm=(.9,0,.2))
    for nm,q in ar.items():tr[(nm,'rotation')]=[(0,q),(T,q)]
    fingers(tr,'r',{'index':(6,8,4),'middle':(30,40,24),'ring':(40,50,30),'pinky':(45,55,30),'thumb':(10,18,10)})
    tr[('spine_02','rotation')]=[(0,rot_head('spine_02',X,7)),(T,rot_head('spine_02',X,7))]
    tr[('head','rotation')]=[(0,rot_head('head',Y,-24)),(T*.25,rot_head('head',Y,0)),(T*.5,rot_head('head',Y,24)),(T*.75,rot_head('head',Y,0)),(T,rot_head('head',Y,-24))]
    emit('revisar',tr)
    # ============ apretar: brazo derecho adelante, la muñeca gira como con un desarmador; la izquierda apoya
    T=2.0;tr=tracks_from('Idle',T)
    ar=arm('r',(.30,-.55,.78),(.02,.05,1.0),(.0,.02,1.0),palm=(.9,0,0))
    ar2=arm('r',(.30,-.55,.78),(.02,.05,1.0),(.0,.02,1.0),palm=(.9,0,0))
    for nm in ar:
        if nm=='hand_r':
            q0=qmul(qaxis(qrot(qconj(R('lowerarm_r')),np.array([0,0,1.0])),D(-35)),ar[nm]);q1=qmul(qaxis(qrot(qconj(R('lowerarm_r')),np.array([0,0,1.0])),D(35)),ar[nm])
            tr[(nm,'rotation')]=[(0,q0),(T*.25,q1),(T*.5,q0),(T*.75,q1),(T,q0)]
        else:tr[(nm,'rotation')]=[(0,ar[nm]),(T,ar[nm])]
    al=arm('l',(.25,-.60,.60),(.05,.10,.99),(.0,.0,1.0),palm=(-.9,0,0))
    for nm,q in al.items():tr[(nm,'rotation')]=[(0,q),(T,q)]
    fingers(tr,'r',{'index':(35,45,30),'middle':(40,50,34),'ring':(45,55,36),'pinky':(48,58,38),'thumb':(20,30,20)})
    fingers(tr,'l',REL)
    tr[('spine_02','rotation')]=[(0,rot_head('spine_02',X,8)),(T,rot_head('spine_02',X,8))]
    tr[('head','rotation')]=[(0,rot_head('head',X,12)),(T,rot_head('head',X,12))]
    emit('apretar',tr)
    # contestar / telefono: mismo movimiento que celular (teléfono en la mano)
    cel=[a for a in J['animations'] if a['name']=='celular'][0]
    for nm in ('contestar','telefono'):J['animations'].append({'name':nm,'samplers':cel['samplers'],'channels':cel['channels']})
    J['buffers'][0]['byteLength']=len(B);J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()
    json.dump(J,open(path,'w'));return 'ok'
if __name__=='__main__':
    d=sys.argv[1]
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):print(f,run(os.path.join(d,f)))
