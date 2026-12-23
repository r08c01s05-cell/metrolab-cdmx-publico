# Cierra la pose base (brazos y piernas) de un personaje en el json de glTF, sin cambiar sus animaciones:
# la malla se hornea con la pose nueva, los huesos y las matrices inversas se actualizan y los clips,
# que guardan rotaciones locales absolutas, quedan igual. uso: python3 restpose.py dir_json [brazo_grados pierna_grados]
import json,base64,sys,os,math,re
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rigmath import qmul,qconj,qaxis,qrot,rest,byname
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def qmat(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def swing(a,b):
    a=unit(a);b=unit(b);c=np.cross(a,b);s=np.linalg.norm(c);d=float(np.dot(a,b))
    if s<1e-9:return np.array([0,0,0,1.0])
    return qaxis(c/s,math.atan2(s,d))
DT={5126:np.float32,5121:np.uint8,5123:np.uint16,5125:np.uint32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def run(path,A_ARM,A_LEG,A_CLIP=6.0):
    J=json.load(open(path));B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    if J.get('_restpose'):return 'ya'
    nodes=J['nodes'];par,W=rest(J);N=byname(J);jn=J['skins'][0]['joints']
    def acc(i):
        a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];n=NC[a['type']];dt=DT[a['componentType']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0);arr=np.frombuffer(bytes(B[off:off+a['count']*n*np.dtype(dt).itemsize]),dt).reshape(-1,n)
        return arr.copy(),off,dt,n
    # --- nueva pose en el mundo: rota brazos y piernas hacia la vertical, pivotando en su articulación
    delta={}
    def cerrar(hueso,hijo,grados,signo):
        d=W[N[hijo]][0]-W[N[hueso]][0];ang=math.atan2(abs(d[0]),-d[1])
        nuevo=max(math.radians(3),ang-math.radians(grados))
        tgt=np.array([signo*math.sin(nuevo)*(1 if d[0]>=0 else 1),-math.cos(nuevo),d[2]*.6]);tgt[0]=math.copysign(abs(tgt[0]),d[0])
        delta[hueso]=swing(d,tgt)
    for s in 'lr':
        cerrar('upperarm_'+s,'lowerarm_'+s,A_ARM,1)
        cerrar('thigh_'+s,'calf_'+s,A_LEG,1)
    order=[];seen=set()
    def visit(i):
        if i in seen:return
        seen.add(i)
        if i in par:visit(par[i])
        order.append(i)
    for i in range(len(nodes)):visit(i)
    Wn={}
    for i in order:
        n=nodes[i];t=np.array(n.get('translation',[0,0,0]),float);q=np.array(n.get('rotation',[0,0,0,1]),float)
        nm=n.get('name')
        if nm in delta:
            pq=Wn[par[i]][1] if i in par else np.array([0,0,0,1.0])
            q=qmul(qconj(pq),qmul(delta[nm],W[i][1]));n['rotation']=[float(x) for x in q]
        if i in par:Wn[i]=(Wn[par[i]][0]+qrot(Wn[par[i]][1],t),qmul(Wn[par[i]][1],q))
        else:Wn[i]=(t,q)
    # --- matriz de cada hueso: nuevo mundo por viejo mundo inverso
    M={}
    for k,i in enumerate(jn):
        R=qmat(qmul(Wn[i][1],qconj(W[i][1])));p0=W[i][0];p1=Wn[i][0]
        M[k]=(R,p1-R@p0)
    skin_ids=set();CLOTH=[];BODY=None
    for node in nodes:
        if 'mesh' in node and node.get('skin')==0:
            for pr in J['meshes'][node['mesh']]['primitives']:
                at=pr['attributes'];P,offp,dtp,_=acc(at['POSITION']);Nn,offn,dtn,_=acc(at['NORMAL']);Jt,_,_,_=acc(at['JOINTS_0']);Wt,_,_,_=acc(at['WEIGHTS_0'])
                P=P.astype(np.float64);Nn=Nn.astype(np.float64);Wt=Wt.astype(np.float64);Q=np.zeros_like(P);QN=np.zeros_like(Nn)
                for c in range(4):
                    for k in np.unique(Jt[:,c]):
                        m=(Jt[:,c]==k)&(Wt[:,c]>0);
                        if not m.any():continue
                        R,t=M[int(k)];w=Wt[m,c][:,None];Q[m]+=w*(P[m]@R.T+t);QN[m]+=w*(Nn[m]@R.T)
                tot=Wt.sum(1);z=tot<1e-6;Q[z]=P[z];QN[z]=Nn[z];ln=np.linalg.norm(QN,axis=1,keepdims=True);ln[ln<1e-9]=1;QN=QN/ln
                B[offp:offp+Q.size*4]=Q.astype(np.float32).tobytes();B[offn:offn+QN.size*4]=QN.astype(np.float32).tobytes()
                a=J['accessors'][at['POSITION']];a['min']=[float(x) for x in Q.min(0)];a['max']=[float(x) for x in Q.max(0)]
                nm=node.get('name','')
                if nm=='cuerpo_mh':BODY=(Q.copy(),QN.copy())
                elif re.match(r'^(blusa|top|falda|vestido|pantalon|short)(_l|_r)?$',nm):CLOTH.append((nm,offp,Q.copy(),at['POSITION']))
    # --- la ropa nunca queda dentro del cuerpo tras mover los huesos
    if BODY is not None:
        from scipy.spatial import cKDTree
        tr=cKDTree(BODY[0])
        for nm,offp,Q,ia in CLOTH:
            d,i=tr.query(Q);b=BODY[0][i];nb=BODY[1][i];h=((Q-b)*nb).sum(1);c=.005
            m=(d<.03)&(h<c);Q[m]+=nb[m]*(c-h[m])[:,None]
            B[offp:offp+Q.size*4]=Q.astype(np.float32).tobytes();a=J['accessors'][ia];a['min']=[float(x) for x in Q.min(0)];a['max']=[float(x) for x in Q.max(0)]
    # --- matrices inversas de ligadura
    ia=J['skins'][0]['inverseBindMatrices'];a=J['accessors'][ia];bv=J['bufferViews'][a['bufferView']];off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    ibm=np.zeros((len(jn),4,4),np.float32)
    for k,i in enumerate(jn):
        T=np.eye(4);T[:3,:3]=qmat(Wn[i][1]);T[:3,3]=Wn[i][0];ibm[k]=np.linalg.inv(T).T
    B[off:off+ibm.nbytes]=ibm.tobytes()
    # --- los dos clips base de pie dejan las manos separadas de la cadera
    ab=math.radians(A_CLIP)
    for an in J['animations']:
        if an['name'] not in ('parado','caminar'):continue
        for ch in an['channels']:
            nm=nodes[ch['target']['node']].get('name')
            if ch['target']['path']!='rotation' or nm not in ('upperarm_l','upperarm_r'):continue
            sm=an['samplers'][ch['sampler']];a=J['accessors'][sm['output']];bv=J['bufferViews'][a['bufferView']];off=bv.get('byteOffset',0)+a.get('byteOffset',0)
            arr=np.frombuffer(bytes(B[off:off+a['count']*16]),np.float32).reshape(-1,4).astype(float)
            cl=par[N[nm]];ax=qrot(qconj(Wn[cl][1]),np.array([0,0,1.0]));sg=1 if nm.endswith('_l') else -1
            qa=qaxis(ax,sg*ab);out=np.array([qmul(qa,q) for q in arr]);B[off:off+out.size*4]=out.astype(np.float32).tobytes()
    J['_restpose']=True
    J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()
    json.dump(J,open(path,'w'));return 'ok'
if __name__=='__main__':
    d=sys.argv[1];aa=float(sys.argv[2]) if len(sys.argv)>2 else 22;al=float(sys.argv[3]) if len(sys.argv)>3 else 6
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):print(f,run(os.path.join(d,f),aa,al))
