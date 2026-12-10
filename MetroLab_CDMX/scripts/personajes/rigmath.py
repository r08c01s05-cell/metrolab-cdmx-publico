import json,struct,gzip,math
import numpy as np
def load(path):
    raw=gzip.open(path).read() if path.endswith('.gz') else open(path,'rb').read()
    l=struct.unpack('<I',raw[12:16])[0];j=json.loads(raw[20:20+l]);o=20+l;bl=struct.unpack('<I',raw[o:o+4])[0]
    return raw,j,raw[o+8:o+8+bl]
def qmul(a,b):
    x1,y1,z1,w1=a;x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2])
def qconj(a):return np.array([-a[0],-a[1],-a[2],a[3]])
def qaxis(ax,ang):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);s=math.sin(ang/2);return np.array([ax[0]*s,ax[1]*s,ax[2]*s,math.cos(ang/2)])
def qrot(q,v):
    qv=np.array([v[0],v[1],v[2],0.0]);return qmul(qmul(q,qv),qconj(q))[:3]
def rest(j):
    nodes=j['nodes'];par={}
    for i,n in enumerate(nodes):
        for c in n.get('children',[]):par[c]=i
    W={}
    def wt(i):
        if i in W:return W[i]
        n=nodes[i];t=np.array(n.get('translation',[0,0,0]),float);q=np.array(n.get('rotation',[0,0,0,1]),float);s=np.array(n.get('scale',[1,1,1]),float)
        if i in par:
            pt,pq,ps=wt(par[i]);W[i]=(pt+qrot(pq,t*ps),qmul(pq,q),ps*s)
        else:W[i]=(t,q,s)
        return W[i]
    for i in range(len(nodes)):wt(i)
    return par,W
def byname(j):return {n['name']:i for i,n in enumerate(j['nodes']) if 'name' in n}
