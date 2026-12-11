# Acorta la cadena de los cuatro dedos largos hacia la muñeca para que sus articulaciones caigan dentro de la malla.
# uso: python3 fingerfit.py carpeta_json [escala]
import json,base64,sys,os,numpy as np
def qm(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def local(n):
    M=np.eye(4)
    if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
    R=qm(n.get('rotation',[0,0,0,1]));S=np.array(n.get('scale',[1,1,1]));M[:3,:3]=R*S;M[:3,3]=n.get('translation',[0,0,0]);return M
def run(path,s):
    J=json.load(open(path));N=J['nodes'];par={}
    for i,n in enumerate(N):
        for c in n.get('children',[]):par[c]=i
    cache={}
    def world(i):
        if i in cache:return cache[i]
        M=local(N[i]);cache[i]=(world(par[i])@M) if i in par else M;return cache[i]
    sk=J['skins'][0];names=[N[j]['name'] for j in sk['joints']];jid={N[j]['name']:j for j in sk['joints']}
    B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    a=J['accessors'][sk['inverseBindMatrices']];bv=J['bufferViews'][a['bufferView']];off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    ibm=np.frombuffer(B,np.float32,a['count']*16,off).reshape(-1,4,4)
    moved=0
    for side in 'lr':
        h=world(jid['hand_'+side])[:3,3].copy()
        new={}
        for f in ('index','middle','ring','pinky'):
            for k in (1,2,3):
                nm='%s_%02d_%s'%(f,k,side);new[nm]=h+(world(jid[nm])[:3,3]-h)*s
        # primero se calculan todos los mundos originales y luego se reescriben las posiciones locales
        W0={nm:world(jid[nm]).copy() for nm in new}
        for nm,p in new.items():
            i=jid[nm];Wn=W0[nm].copy();Wn[:3,3]=p
            P=world(par[i]) if i in par else np.eye(4)
            Pp=P.copy()
            # el padre puede ser otro dedo ya movido: usar su mundo nuevo
            if par[i] in [jid[x] for x in new]:
                pn=N[par[i]]['name'];Pp=W0[pn].copy();Pp[:3,3]=new[pn]
            L=np.linalg.inv(Pp)@Wn;N[i]['translation']=[float(x) for x in L[:3,3]]
            ibm[names.index(nm)]=np.linalg.inv(Wn).astype(np.float32)  # almacenado fila-mayor: se corrige abajo
            moved+=1
    # IBM de glTF es columna-mayor: reescribir con la transpuesta
    for side in 'lr':
        for f in ('index','middle','ring','pinky'):
            for k in (1,2,3):
                nm='%s_%02d_%s'%(f,k,side);i=names.index(nm);ibm[i]=ibm[i].T
    J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()
    json.dump(J,open(path,'w'));return moved
if __name__=='__main__':
    d=sys.argv[1];s=float(sys.argv[2]) if len(sys.argv)>2 else .7
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):print(f,run(os.path.join(d,f),s))
