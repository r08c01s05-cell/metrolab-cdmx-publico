# Cuerpo 310: anatomía real a partir de la malla base y los "targets" de MakeHuman (CC0), puesta en la postura
# del esqueleto del juego y atada a él. Uso: python3 mh_cuerpo.py ref.glb salida.glb hombre|mujer [json de parámetros]
import bpy,bmesh,sys,math,json,os,numpy as np
from mathutils import Vector,Matrix
MH='/home/claude/work/mh/mh/makehuman/data'
ref_glb,dst=sys.argv[1],sys.argv[2];SEX=sys.argv[3];PAR=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
g_=1.0 if SEX=='hombre' else 0.0
a_=PAR.get('edad',.5);m_=PAR.get('musculo',.5);w_=PAR.get('peso',.5);h_=PAR.get('altura',.5);p_=PAR.get('proporcion',.5)
race=PAR.get('raza',{'african':.0,'asian':.0,'caucasian':1.0});cup_=PAR.get('busto',.5);firm_=PAR.get('firmeza',.6)

# ---------- malla base
V=[];VT=[];F=[]
cur=None
for l in open(MH+'/3dobjs/base.obj'):
    t=l.split()
    if not t:continue
    if t[0]=='v':V.append([float(x) for x in t[1:4]])
    elif t[0]=='vt':VT.append([float(x) for x in t[1:3]])
    elif t[0]=='g':cur=t[1]
    elif t[0]=='f':
        ps=[p.split('/') for p in t[1:]];F.append(([int(p[0])-1 for p in ps],[int(p[1])-1 if len(p)>1 and p[1] else 0 for p in ps],cur))
V=np.array(V)
def target(path):
    fp=MH+'/targets/'+path+'.target'
    if not os.path.exists(fp):return None
    idx=[];off=[]
    for l in open(fp):
        if l.startswith('#') or not l.strip():continue
        q=l.split();idx.append(int(q[0]));off.append([float(x) for x in q[1:4]])
    return np.array(idx,dtype=int),np.array(off,dtype=float).reshape(-1,3)
def apply(path,w):
    if w<1e-4:return False
    t=target(path)
    if t is None or len(t[0])==0:return False
    V[t[0]]+=w*t[1];return True
def tri(x,lo=.5):  # (min,avg,max) a partir de 0..1
    return (max(0,1-2*x),1-abs(2*x-1),max(0,2*x-1))
gen={'female':1-g_,'male':g_}
if a_<.1875:age={'baby':1-a_/.1875,'child':a_/.1875,'young':0,'old':0}
elif a_<.5:age={'baby':0,'child':1-(a_-.1875)/.3125,'young':(a_-.1875)/.3125,'old':0}
else:age={'baby':0,'child':0,'young':1-(a_-.5)/.5,'old':(a_-.5)/.5}
mus=dict(zip(('minmuscle','averagemuscle','maxmuscle'),tri(m_)));wei=dict(zip(('minweight','averageweight','maxweight'),tri(w_)))
hei={'minheight':max(0,1-2*h_),'maxheight':max(0,2*h_-1)}
prop={'uncommonproportions':max(0,1-2*p_),'idealproportions':max(0,2*p_-1)}
for G,gw in gen.items():
    for A,aw in age.items():
        for R,rw in race.items():apply(f'macrodetails/{R}-{G}-{A}',rw*gw*aw)
        for M,mw in mus.items():
            for W,ww in wei.items():
                base=gw*aw*mw*ww
                apply(f'macrodetails/universal-{G}-{A}-{M}-{W}',base)
                for H_,hw in hei.items():apply(f'macrodetails/height/{G}-{A}-{M}-{W}-{H_}',base*hw)
                for P_,pw in prop.items():apply(f'macrodetails/proportions/{G}-{A}-{M}-{W}-{P_}',base*pw)
                if G=='female':
                    for C,cw in zip(('mincup','averagecup','maxcup'),tri(cup_)):
                        for Fm,fw in zip(('minfirmness','averagefirmness','maxfirmness'),tri(firm_)):
                            apply(f'breast/{G}-{A}-{M}-{W}-{C}-{Fm}',base*cw*fw)
for k,v in PAR.get('extra',{}).items():apply(k,v)

# ---------- articulaciones de MakeHuman (después de los targets)
J={}
for fc in F:
    if fc[2] and fc[2].startswith('joint-'):J.setdefault(fc[2],set()).update(fc[0])
J={k:V[list(s)].mean(0) for k,s in J.items()}
# ---------- coordenadas: x, y->z, z->-y (frente = -y) y metros
def conv(P):return np.stack([P[:,0],-P[:,2],P[:,1]],1)*.1
P=conv(V);Jb={k:conv(v[None])[0] for k,v in J.items()}

# ---------- esqueleto del juego
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=ref_glb)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.data.pose_position='REST'
Bn=arm.data.bones;Hh=lambda n:np.array(Bn[n].head_local)
refs=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.endswith('_cuerpo') or o.name=='cuerpo_nuevo')]
ztop=max((o.matrix_world@v.co).z for o in refs if o.name.endswith('_cuerpo') for v in o.data.vertices)
zbody=P[:,2]
body_ids=sorted({i for fc in F if fc[2]=='body' for i in fc[0]})
hb=P[body_ids]
s=(ztop-0.0)/(hb[:,2].max()-hb[:,2].min())
P=(P-np.array([0,0,hb[:,2].min()]))*s;Jb={k:(v-np.array([0,0,hb[:,2].min()]))*s for k,v in Jb.items()}
# eje y: centrar en el esqueleto (el pelvis del juego)
dy=Hh('pelvis')[1]-Jb['joint-pelvis'][1];P[:,1]+=dy
for k in Jb:Jb[k][1]+=dy

# ---------- pesos de MakeHuman para posar brazos y piernas
mhw=json.load(open(MH+'/rigs/default_weights.mhw'))['weights']
def wmh(names,side):
    w=np.zeros(len(V))
    for n,lst in mhw.items():
        if not n.endswith('.'+side):continue
        b=n[:-2]
        if any(b.startswith(x) for x in names):
            for i,v in lst:w[i]+=v
    return np.clip(w,0,1)
def rot(p,pv,R,k):  # rotación parcial k∈[0,1] alrededor de pv
    return pv+(p-pv)@(R.T) if k is None else pv+(p-pv)
def rodrigues(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;n=np.linalg.norm(v)
    if n<1e-9:return np.eye(3),np.array([0,0,1.]),0.
    ax=v/n;ang=math.atan2(n,c);return ax,ang
def Rm(ax,ang):
    K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(ang)*K+(1-math.cos(ang))*K@K
def swing(P,w,pv,ax,ang):
    out=P.copy()
    for i in np.where(w>1e-4)[0]:out[i]=pv+Rm(ax,ang*w[i])@(P[i]-pv)
    return out
for side,sg in(('L',1),('R',-1)):
    sh,el,wr=[Jb[f'joint-{side.lower()}-{n}'] for n in('shoulder','elbow','hand')]
    rs,re_,rw=[np.array([sg*Hh(f'{n}_l')[0],Hh(f'{n}_l')[1],Hh(f'{n}_l')[2]]) for n in('upperarm','lowerarm','hand')]
    # brazo completo hacia la postura del juego
    w1=wmh(('upperarm','lowerarm','wrist','metacarpal','finger'),side)
    ax,ang=rodrigues(el-sh,re_-rs);P=swing(P,w1,sh,ax,ang)
    el2=sh+Rm(ax,ang)@(el-sh);wr2=sh+Rm(ax,ang)@(wr-sh)
    w2=wmh(('lowerarm','wrist','metacarpal','finger'),side)
    ax2,ang2=rodrigues(wr2-el2,rw-re_);P=swing(P,w2,el2,ax2,ang2)
    # pierna
    hp,kn,an=[Jb[f'joint-{side.lower()}-{n}'] for n in('upper-leg','knee','ankle')]
    rh,rk,ra=[np.array([sg*Hh(f'{n}_l')[0],Hh(f'{n}_l')[1],Hh(f'{n}_l')[2]]) for n in('thigh','calf','foot')]
    wl=wmh(('upperleg','lowerleg','foot','toe'),side)
    ax,ang=rodrigues(kn-hp,rk-rh);P=swing(P,wl,hp,ax,ang)
    kn2=hp+Rm(ax,ang)@(kn-hp);an2=hp+Rm(ax,ang)@(an-hp)
    wl2=wmh(('lowerleg','foot','toe'),side)
    ax2,ang2=rodrigues(an2-kn2,ra-rk);P=swing(P,wl2,kn2,ax2,ang2)
    # el pie vuelve a quedar plano
    an3=kn2+Rm(ax2,ang2)@(an2-kn2);wf=wmh(('foot','toe'),side)
    Rt=Rm(ax2,ang2)@Rm(ax,ang)
    for i in np.where(wf>1e-4)[0]:
        q=P[i]-an3;P[i]=an3+((1-wf[i])*q+wf[i]*(Rt.T@q))

# ---------- malla en Blender (solo el cuerpo)
used=sorted({i for fc in F if fc[2]=='body' for i in fc[0]});rm={v:i for i,v in enumerate(used)}
me=bpy.data.meshes.new('cuerpo_mh');me.from_pydata(P[used].tolist(),[],[[rm[i] for i in fc[0]] for fc in F if fc[2]=='body']);me.update()
uvl=me.uv_layers.new(name='UVMap');k=0
for fc in [f for f in F if f[2]=='body']:
    for t in fc[1]:uvl.data[k].uv=VT[t];k+=1
ob=bpy.data.objects.new('cuerpo_mh',me);bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.shade_smooth()
mt=next((m for m in bpy.data.materials if m.name.startswith('piel_')),None)
if mt:me.materials.append(mt)
print('MH',len(me.vertices),len(me.polygons),'altura',round(float(P[used][:,2].max()),3))

# ---------- pesos: se copian del cuerpo de referencia (mismo esqueleto)
bpy.ops.object.select_all(action='DESELECT')
for o in refs:o.select_set(True)
bpy.context.view_layer.objects.active=refs[0]
bpy.ops.object.duplicate();bpy.ops.object.join();refj=bpy.context.view_layer.objects.active;refj.name='ref_tmp'
for gg in arm.data.bones:ob.vertex_groups.new(name=gg.name)
dt=ob.modifiers.new('t','DATA_TRANSFER');dt.object=refj;dt.use_vert_data=True;dt.data_types_verts={'VGROUP_WEIGHTS'};dt.vert_mapping='POLYINTERP_NEAREST'
bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier='t')
# suavizar pesos y limitar a 4 influencias
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL',factor=.5,repeat=3) if False else None
ob.parent=arm;mo=ob.modifiers.new('Armature','ARMATURE');mo.object=arm
print('PESOS ok')

# ---------- limpiar referencias y exportar
for o in list(bpy.data.objects):
    if o is ob or o is arm:continue
    if o.type=='MESH' and True:bpy.data.objects.remove(o,do_unlink=True)
arm.data.pose_position='POSE'
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
json.dump({'ojo_l':Jb['joint-l-eye'].tolist(),'ojo_r':Jb['joint-r-eye'].tolist(),'altura':float(P[used][:,2].max())},open(dst+'.json','w'))
print('LISTO',dst)
