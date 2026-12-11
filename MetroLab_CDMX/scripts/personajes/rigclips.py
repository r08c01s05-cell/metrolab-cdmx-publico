# Agrega a cada personaje clips de dedos (agarres), cara (expresiones) y cuello, calculados desde la pose de reposo del esqueleto.
# uso: python3 rigclips.py json_dir   (modifica los .gltf.json en sitio; correr antes de prep.py)
import json,base64,sys,os,math,struct
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rigmath import qmul,qconj,qaxis,qrot,rest,byname
D=math.radians
def run(path):
    J=json.load(open(path));B=bytearray(base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1]))
    nodes=J['nodes'];par,W=rest(J);N=byname(J)
    names=set(a['name'] for a in J.get('animations',[]))
    def loc(nm):return np.array(nodes[N[nm]].get('rotation',[0,0,0,1]),float)
    def ptq(nm):return W[par[N[nm]]][1]            # rotación global del padre en reposo
    def rot_world(nm,axis_w,ang):
        P=ptq(nm);ax=qrot(qconj(P),np.array(axis_w,float))   # eje expresado en el marco del padre
        return qmul(qaxis(ax,ang),loc(nm))
    anims=[]
    def acc(vals,typ,minmax=False):
        a=np.asarray(vals,np.float32);pad=(-len(B))%4;B.extend(b'\0'*pad)
        bv=len(J['bufferViews']);J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes});B.extend(a.tobytes())
        ac={'bufferView':bv,'componentType':5126,'count':len(a),'type':typ}
        if minmax:ac['min']=[float(a.min())];ac['max']=[float(a.max())]
        J['accessors'].append(ac);return len(J['accessors'])-1
    def clip(name,tracks,dur=1.0):
        ch=[];sm=[]
        for (nm,path_),keys in tracks.items():
            ts=[k[0] for k in keys];vs=[k[1] for k in keys]
            si=len(sm);sm.append({'input':acc(ts,'SCALAR',True),'output':acc(vs,'VEC4' if path_=='rotation' else 'VEC3'),'interpolation':'LINEAR'})
            ch.append({'sampler':si,'target':{'node':N[nm],'path':path_}})
        J.setdefault('animations',[]).append({'name':name,'samplers':sm,'channels':ch})
    def hold(tr,key,val,dur=1.0):tr[key]=[(0.0,val),(dur,val)]
    # ---- ejes de curvatura de cada mano (perpendicular a la dirección del dedo y a la normal de la palma)
    pos=lambda nm:W[N[nm]][0]
    def eje_mano(s):
        h=pos('hand_'+s);i1=pos('index_01_'+s);p1=pos('pinky_01_'+s);m1=pos('middle_01_'+s)
        n=np.cross(i1-p1,m1-h);n/=np.linalg.norm(n)
        inward=np.array([-1.0 if s=='l' else 1.0,0,0])   # la palma mira hacia el cuerpo en la A-pose
        if np.dot(n,inward)<0:n=-n
        return n
    def curl(tr,s,pose):
        n=eje_mano(s)
        for dedo,ang in pose.items():
            for k,a in enumerate(ang,1):
                nm='%s_0%d_%s'%(dedo,k,s)
                if nm not in N:continue
                nxt='%s_0%d_%s'%(dedo,k+1,s);ch=[c for c in nodes[N[nm]].get('children',[]) if nodes[c]['name'].startswith(dedo)]
                d=(pos(nodes[ch[0]]['name'])-pos(nm)) if ch else (pos(nm)-pos(nodes[par[N[nm]]]['name']))
                d=d/np.linalg.norm(d);ax=np.cross(d,n);ax/=np.linalg.norm(ax)
                hold(tr,(nm,'rotation'),rot_world(nm,ax,D(a)))
    POS={'poste':{'index':(58,82,52),'middle':(62,86,56),'ring':(66,86,56),'pinky':(70,86,56),'thumb':(18,34,24)},
         'maleta':{'index':(46,66,40),'middle':(50,70,44),'ring':(54,72,46),'pinky':(58,74,46),'thumb':(14,24,18)},
         'relajados':{'index':(12,18,10),'middle':(15,22,12),'ring':(20,26,14),'pinky':(25,30,16),'thumb':(6,10,6)}}
    for s in ('r','l'):
        for k in ('poste','maleta'):
            tr={};curl(tr,s,POS[k]);clip('dedos_%s_%s'%(k,s),tr)
    tr={}
    for s in ('r','l'):curl(tr,s,POS['relajados'])
    clip('dedos_relajados',tr)
    # ---- cara y cuello
    # parpadeo: el eje y el ángulo del cierre salen del clip Idle original del propio personaje
    def parp(nm):
        r0=loc(nm);best=r0;bd=0
        for a in J['animations']:
            if a['name']!='Idle':continue
            for c in a['channels']:
                if c['target']['node']==N[nm] and c['target']['path']=='rotation':
                    sm=a['samplers'][c['sampler']];ac=J['accessors'][sm['output']];bv=J['bufferViews'][ac['bufferView']]
                    arr=np.frombuffer(bytes(B),np.float32,count=ac['count']*4,offset=bv.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(-1,4)
                    for q in arr:
                        dq=qmul(qconj(r0),q);ang=2*math.acos(min(1,abs(dq[3])))
                        if ang>bd:bd=ang;best=q
        if bd<.05:   # este personaje no trae parpadeo en su Idle: eje horizontal del mundo y 40°
            return r0,qrot(qconj(W[N[nm]][1]),np.array([1.0,0,0])),D(40)
        dq=qmul(qconj(r0),best);sgn=1 if dq[3]>=0 else -1;dq=dq*sgn;ang=2*math.acos(min(1,dq[3]))
        ax=dq[:3]/max(1e-9,np.linalg.norm(dq[:3]));return r0,ax,ang
    LID={s:parp('lid_'+s) for s in ('l','r')}
    def lid(f,tr,key=None):   # f: 0 abierto normal, 1 cerrado, <0 muy abiertos
        for s in ('l','r'):
            r0,ax,ang=LID[s];hold(tr,('lid_'+s,'rotation'),qmul(r0,qaxis(ax,ang*f)))
    def brow(tr,dy,dx_in=0.0):
        for s in ('l','r'):
            t0=np.array(nodes[N['brow_'+s]].get('translation',[0,0,0]),float);inw=np.array([1.0 if s=='r' else -1.0,0,0])
            w=np.array([0,dy,0.0])+inw*dx_in;P=ptq('brow_'+s);hold(tr,('brow_'+s,'translation'),t0+qrot(qconj(P),w))
    def jaw(tr,deg):hold(tr,('jaw','rotation'),rot_world('jaw',(1,0,0),D(deg)))
    def cabeza(tr,pitch=0,yaw=0,roll=0,parte=.65):
        for nm,f in (('head',parte),('neck_01',1-parte)):
            q=loc(nm)
            for ax,a in (((1,0,0),pitch),((0,1,0),yaw),((0,0,1),roll)):
                if a:
                    P=ptq(nm);q=qmul(qaxis(qrot(qconj(P),np.array(ax,float)),D(a*f)),q) if False else qmul(qaxis(qrot(qconj(P),np.array(ax,float)),D(a*f)),q)
            hold(tr,(nm,'rotation'),q)
    def expr(nombre,f_lid=0,dy=0,dx=0,mand=0,pitch=0,yaw=0,roll=0):
        tr={};lid(f_lid,tr);brow(tr,dy,dx);jaw(tr,mand);cabeza(tr,pitch,yaw,roll);clip(nombre,tr)
    expr('cara_sorpresa',f_lid=-.7,dy=.014,mand=18,pitch=-5)
    expr('cara_serio',f_lid=.3,dy=-.008,dx=.007,mand=0)
    expr('cara_cansado',f_lid=.7,dy=-.006,mand=4,pitch=11)
    expr('cara_feliz',f_lid=.25,dy=.006,mand=6,pitch=-4,roll=4)
    expr('cara_triste',f_lid=.4,dy=.004,dx=-.006,mand=2,pitch=9,roll=-4)
    # hablar: la mandíbula oscila en bucle
    tr={};ks=[]
    for i,(t,g) in enumerate(((0,0),(.15,9),(.3,2),(.45,8),(.6,1),(.8,10),(1.0,0))):
        ks.append((t,rot_world('jaw',(1,0,0),D(g))))
    tr[('jaw','rotation')]=ks;clip('cara_hablar',tr)
    for nom,kw in (('cuello_izq',dict(yaw=38)),('cuello_der',dict(yaw=-38)),('cuello_arriba',dict(pitch=-18)),('cuello_abajo',dict(pitch=20)),('cuello_inclina',dict(roll=14))):
        tr={};cabeza(tr,**kw);clip(nom,tr)
    J['buffers'][0]={'byteLength':len(B),'uri':'data:application/octet-stream;base64,'+base64.b64encode(bytes(B)).decode()}
    json.dump(J,open(path,'w'))
if __name__=='__main__':
    for f in sorted(os.listdir(sys.argv[1])):
        if f.endswith('.gltf.json'):run(os.path.join(sys.argv[1],f));print('clips',f)
