# Agrega un hueso de torsión a mitad del antebrazo (twist_l / twist_r) y reparte los pesos entre codo y muñeca.
# uso: python3 twistbone.py carpeta_json
import json,base64,sys,os,numpy as np
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z+y*w)*0+2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def run(path):
    J=json.load(open(path));N=J['nodes']
    if any(n.get('name')=='twist_l' for n in N):return 'ya'
    B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    def A(i):
        a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        dt={5126:np.float32,5121:np.uint8,5123:np.uint16}[a['componentType']]
        return np.frombuffer(B,dt,a['count']*n,bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    sk=J['skins'][0];names=[N[j]['name'] for j in sk['joints']];idx={n:i for i,n in enumerate(names)};jid={N[j]['name']:j for j in sk['joints']}
    ibm=A(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).copy()
    pos=np.array([np.linalg.inv(m)[:3,3] for m in ibm])
    mesh=[m for m in J['meshes'] if m['name']=='cuerpo_mh'][0];pr=mesh['primitives'][0]
    P=A(pr['attributes']['POSITION']).astype(float);Jt=A(pr['attributes']['JOINTS_0']);W=A(pr['attributes']['WEIGHTS_0'])
    newibm=[ibm[i] for i in range(len(ibm))]
    for side in 'lr':
        E=pos[idx['lowerarm_'+side]];Wr=pos[idx['hand_'+side]];L=np.linalg.norm(Wr-E);a=(Wr-E)/L
        # nodo nuevo: hijo de lowerarm, mismo giro de mundo, a 55 % del camino
        la=jid['lowerarm_'+side];ha=jid['hand_'+side]
        t_h=np.array(N[ha].get('translation',[0,0,0]))
        N.append({'name':'twist_'+side,'translation':[float(x) for x in t_h*.55]})
        ti=len(N)-1;N[la].setdefault('children',[]).append(ti)
        sk['joints'].append(ti)
        wpos=E+(Wr-E)*.55;M=np.linalg.inv(ibm[idx['lowerarm_'+side]]);M[:3,3]=wpos   # mismo giro que el antebrazo
        newibm.append(np.linalg.inv(M));jnew=len(newibm)-1
        d=P-E;u=(d@a)/L;rad=np.linalg.norm(d-np.outer(d@a,a),axis=1)
        for v in np.where((u>.3)&(u<1.0)&(rad<.07))[0]:
            tot=0;keep={}
            for k in range(4):
                nm=names[Jt[v,k]]
                if nm in('lowerarm_'+side,'hand_'+side):tot+=float(W[v,k])
                else:keep[int(Jt[v,k])]=keep.get(int(Jt[v,k]),0)+float(W[v,k])
            if tot<.5:continue
            aa=float(ss((u[v]-.3)/.35));bb=float(ss((u[v]-.65)/.35))
            ws={idx['lowerarm_'+side]:tot*(1-aa),jnew:tot*(aa-bb),idx['hand_'+side]:tot*bb};ws.update({k:w for k,w in keep.items()})
            items=sorted([(k,w) for k,w in ws.items() if w>1e-5],key=lambda x:-x[1])[:4];tw=sum(w for _,w in items)
            for k in range(4):
                if k<len(items):Jt[v,k]=items[k][0];W[v,k]=items[k][1]/tw
                else:Jt[v,k]=0;W[v,k]=0
    # IBM ampliada en una vista nueva al final del buffer (columna-mayor)
    arr=np.array([m.T for m in newibm],np.float32);B=bytearray(bytes(B));pad=(-len(B))%4;B.extend(b'\0'*pad);start=len(B);B.extend(arr.tobytes())
    J['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':arr.nbytes})
    J['accessors'].append({'bufferView':len(J['bufferViews'])-1,'componentType':5126,'count':len(arr),'type':'MAT4'})
    sk['inverseBindMatrices']=len(J['accessors'])-1
    J['buffers'][0]['byteLength']=len(B);J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()
    json.dump(J,open(path,'w'));return 'ok'
if __name__=='__main__':
    d=sys.argv[1]
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):print(f,run(os.path.join(d,f)))
