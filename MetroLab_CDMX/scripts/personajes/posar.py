# Evalua en numpy un clip del glTF JSON del simulador (esqueleto, piel por pesos) y devuelve las mallas ya posadas.
# Sirve para calcular la correccion de la ropa al sentarse (sitfix.py). uso como libreria: import posar
import json,base64,numpy as np
TYPES={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
DT={5126:np.float32,5121:np.uint8,5120:np.int8,5122:np.int16,5123:np.uint16,5125:np.uint32}
def qm(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def slerp(a,b,t):
    d=float(np.dot(a,b))
    if d<0:b=-b;d=-d
    if d>.9995:
        r=a+(b-a)*t;return r/np.linalg.norm(r)
    th=np.arccos(d);return (np.sin((1-t)*th)*a+np.sin(t*th)*b)/np.sin(th)
class Modelo:
    def __init__(s,path):
        s.path=path;s.J=json.load(open(path));J=s.J
        s.B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
        s.N=J['nodes'];s.par={}
        for i,n in enumerate(s.N):
            for c in n.get('children',[]):s.par[c]=i
    def A(s,i):
        a=s.J['accessors'][i];bv=s.J['bufferViews'][a['bufferView']];n=TYPES[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(bytes(s.B),DT[a['componentType']],a['count']*n,off).reshape(-1,n)
    def clip(s,nombre):
        return next(a for a in s.J['animations'] if a['name']==nombre)
    def locales(s,clipname,t):
        """TRS local de cada nodo en el instante t del clip (los nodos sin canal quedan en reposo)."""
        tr={};ro={};sc={}
        for i,n in enumerate(s.N):
            tr[i]=np.array(n.get('translation',[0,0,0]),float);ro[i]=np.array(n.get('rotation',[0,0,0,1]),float);sc[i]=np.array(n.get('scale',[1,1,1]),float)
        if clipname:
            an=s.clip(clipname)
            for c in an['channels']:
                path=c['target']['path']
                if path=='weights':continue
                sm=an['samplers'][c['sampler']];ts=s.A(sm['input']).ravel();vs=s.A(sm['output'])
                tt=min(max(t,ts[0]),ts[-1]);k=int(np.searchsorted(ts,tt,side='right')-1);k=min(max(k,0),len(ts)-2) if len(ts)>1 else 0
                if len(ts)==1:v=vs[0].astype(float)
                else:
                    f=(tt-ts[k])/max(1e-9,ts[k+1]-ts[k])
                    v=slerp(vs[k].astype(float),vs[k+1].astype(float),f) if path=='rotation' else vs[k].astype(float)*(1-f)+vs[k+1].astype(float)*f
                nd=c['target']['node']
                if path=='translation':tr[nd]=v
                elif path=='rotation':ro[nd]=v
                else:sc[nd]=v
        return tr,ro,sc
    def mundo(s,clipname=None,t=0.0):
        tr,ro,sc=s.locales(clipname,t);W={}
        def w(i):
            if i in W:return W[i]
            M=np.eye(4);M[:3,:3]=qm(ro[i])*sc[i];M[:3,3]=tr[i]
            W[i]=(w(s.par[i])@M) if i in s.par else M;return W[i]
        for i in range(len(s.N)):w(i)
        return W
    def malla(s,nodo_o_nombre):
        """(nodo, primitiva) de una malla por nombre de nodo."""
        for i,n in enumerate(s.N):
            if 'mesh' in n and n['name']==nodo_o_nombre:return i,s.J['meshes'][n['mesh']]['primitives'][0]
        raise KeyError(nodo_o_nombre)
    def skin_de(s,nodo):
        return s.J['skins'][s.N[nodo]['skin']]
    def datos(s,nombre):
        i,p=s.malla(nombre);P=s.A(p['attributes']['POSITION']).astype(float);JT=s.A(p['attributes']['JOINTS_0']).astype(int);WT=s.A(p['attributes']['WEIGHTS_0']).astype(float)
        F=s.A(p['indices']).reshape(-1,3).astype(int);return i,P,JT,WT,F
    def posar(s,nombre,clipname,t,W=None):
        """Posiciones en mundo de la malla `nombre` en el clip, y la matriz de piel (4x4) de cada vertice."""
        i,P,JT,WT,F=s.datos(nombre)
        if W is None:W=s.mundo(clipname,t)
        sk=s.skin_de(i);jn=sk['joints'];IBM=s.A(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        S=np.stack([W[j]@IBM[k] for k,j in enumerate(jn)])
        M=np.einsum('nk,nkab->nab',WT,S[JT])
        ph=np.concatenate([P,np.ones((len(P),1))],1)
        Q=np.einsum('nab,nb->na',M,ph)[:,:3]
        return Q,M,P,F
