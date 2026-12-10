# Repinta los pesos de piel de los cuatro dedos largos del cuerpo: cada vértice del dedo sigue la falange que le toca.
# uso: python3 fingerskin.py carpeta_json   (modifica los .gltf.json en su lugar)
import json,base64,sys,os,numpy as np
def ss(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def run(path):
    J=json.load(open(path));B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    def A(i,write=None):
        a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        dt={5126:np.float32,5121:np.uint8,5123:np.uint16,5125:np.uint32}[a['componentType']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0)
        arr=np.frombuffer(B,dt,a['count']*n,off).reshape(-1,n)
        return arr
    sk=J['skins'][0];names=[J['nodes'][j]['name'] for j in sk['joints']];idx={n:i for i,n in enumerate(names)}
    ibm=A(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    pos=np.array([np.linalg.inv(m)[:3,3] for m in ibm])
    done=0
    for m in J['meshes']:
        if m['name']!='cuerpo_mh':continue
        p=m['primitives'][0];P=A(p['attributes']['POSITION']).astype(np.float64);Jt=A(p['attributes']['JOINTS_0']);W=A(p['attributes']['WEIGHTS_0'])
        # espacio: alinear con el centro de los vértices de la mano
        hl=idx['hand_l'];sel=[v for v in range(len(P)) if any(Jt[v,k]==hl and W[v,k]>.9 for k in range(4))]
        off=np.zeros(3)
        if np.linalg.norm(off)>.08:print(' aviso: desfase',off.round(3))
        Jn=Jt.copy();Wn=W.astype(np.float32).copy()
        for s in 'lr':
            hp=pos[idx['hand_'+s]]+off
            near=np.where(np.linalg.norm(P-hp,axis=1)<.17)[0]
            for f,rad in (('index',.0115),('middle',.0115),('ring',.0105),('pinky',.0095)):
                j1,j2,j3=[idx['%s_%02d_%s'%(f,i,s)] for i in (1,2,3)]
                p1,p2,p3=pos[j1]+off,pos[j2]+off,pos[j3]+off;p4=p3+(p3-p2)*.85
                segs=[(p1,p2,j1),(p2,p3,j2),(p3,p4,j3)]
                L=[np.linalg.norm(b-a) for a,b,_ in segs];cum=np.cumsum([0]+L)
                best=np.full(len(near),9.0);u=np.zeros(len(near))
                for (a,b,_),c0,l in zip(segs,cum[:-1],L):
                    d=b-a;t=np.clip(((P[near]-a)@d)/(d@d),0,1);q=a+t[:,None]*d;dist=np.linalg.norm(P[near]-q,axis=1)
                    mk=dist<best;best[mk]=dist[mk];u[mk]=c0+t[mk]*l
                # antes del nudillo: proyección sobre la dirección del primer segmento
                d0=(p2-p1)/L[0];u0=(P[near]-p1)@d0;u=np.where(u0<0,u0,u)
                mine=(best<rad*1.35)&(u>-.012)&(u<cum[-1]+.01)
                b=.010
                for vi in near[mine]:
                    k=np.where(near==vi)[0][0];uu=u[k]
                    w1=ss((uu+.012)/(.024))              # mano -> falange 1
                    w2=ss((uu-(L[0]-b))/(2*b));w3=ss((uu-(L[0]+L[1]-b))/(2*b))
                    wb={hand:0 for hand in()}
                    ws={'hand_'+s:1-w1,'%s_01_%s'%(f,s):w1*(1-w2),'%s_02_%s'%(f,s):w1*w2*(1-w3),'%s_03_%s'%(f,s):w1*w2*w3}
                    # conserva lo que ya tenía hacia el pulgar y el resto (otros huesos que no son de estos dedos)
                    keep={};tot_keep=0
                    for kk in range(4):
                        nm=names[Jt[vi,kk]]
                        if not any(nm.startswith(x) for x in ('hand','index','middle','ring','pinky')) or not nm.endswith('_'+s):
                            keep[nm]=keep.get(nm,0)+float(W[vi,kk]);tot_keep+=float(W[vi,kk])
                    ws={n:w*(1-tot_keep) for n,w in ws.items()};ws.update(keep)
                    items=sorted(ws.items(),key=lambda x:-x[1])[:4];tw=sum(w for _,w in items) or 1
                    for kk in range(4):
                        if kk<len(items):Jn[vi,kk]=idx[items[kk][0]];Wn[vi,kk]=items[kk][1]/tw
                        else:Jn[vi,kk]=0;Wn[vi,kk]=0
        ja=J['accessors'][p['attributes']['JOINTS_0']];wa=J['accessors'][p['attributes']['WEIGHTS_0']]
        Jt[:]=Jn;W[:]=Wn;done+=1
    J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()
    json.dump(J,open(path,'w'));return done
if __name__=='__main__':
    d=sys.argv[1]
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):print(f,run(os.path.join(d,f)))
