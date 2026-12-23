# Suaviza los pesos de piel del cuerpo en la muneca/base del pulgar y en la axila, donde saltaban de golpe de un hueso a otro
# y al levantar el brazo o cerrar la mano se estiraban los triangulos (mano en garra, axila rota).
# uso: python3 skinfix.py in.glb out.glb
import bpy,bmesh,sys,math,os
from mathutils import Vector
src,dst=sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');body=bpy.data.objects['cuerpo_mh']
vg={g.index:g.name for g in body.vertex_groups};gi={g.name:g.index for g in body.vertex_groups}
me=body.data;n=len(me.vertices)
W=[{g.group:g.weight for g in v.groups} for v in me.vertices]
adj=[[] for _ in range(n)]
for e in me.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
def ss(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def region(centro,R,iters,a0):
    f=[ss(1-(me.vertices[i].co-centro).length/R) for i in range(n)]
    idx=[i for i in range(n) if f[i]>0]
    for _ in range(iters):
        nuevo={}
        for i in idx:
            if not adj[i]:continue
            m={}
            for j in adj[i]:
                for g,w in W[j].items():m[g]=m.get(g,0)+w/len(adj[i])
            al=a0*f[i];out={}
            for g in set(m)|set(W[i]):out[g]=W[i].get(g,0)*(1-al)+m.get(g,0)*al
            nuevo[i]=out
        for i,o in nuevo.items():W[i]=o
def quitar_pelo():
    """El cuerpo traia pesos de hair_a/hair_b en cientos de vertices del torso (hasta la cintura): esos vertices seguian al hueso del cabello y no al brazo ni a la columna, y la ropa heredaba el tiron (aleta en la sisa, pliegues raros). Se reparten entre los demas huesos con los vecinos."""
    H=[gi[k] for k in ('hair_a','hair_b') if k in gi]
    if not H:return 0
    zc=arm.data.bones['head'].head_local.z-.03
    mal=[i for i in range(n) if me.vertices[i].co.z<zc and any(W[i].get(h,0)>0 for h in H)]
    quedan={}
    for i in mal:
        w={g:x for g,x in W[i].items() if g not in H};t=sum(w.values())
        quedan[i]=(w,t)
    pend=set(i for i in mal if quedan[i][1]<.45)
    for i in mal:
        if i not in pend:
            w,t=quedan[i];W[i]={g:x/t for g,x in w.items()}
    for _ in range(60):
        if not pend:break
        hechos=[]
        for i in list(pend):
            m={};k=0
            for j in adj[i]:
                if j in pend:continue
                k+=1
                for g,x in W[j].items():
                    if g not in H:m[g]=m.get(g,0)+x
            if k:
                t=sum(m.values())
                if t>0:hechos.append((i,{g:x/t for g,x in m.items()}))
        for i,w in hechos:W[i]=w;pend.discard(i)
    # un par de pasadas de suavizado solo en lo corregido para que no queden costuras
    cor=set(mal)
    for _ in range(4):
        nuevo={}
        for i in cor:
            if not adj[i]:continue
            m={}
            for j in adj[i]:
                for g,x in W[j].items():m[g]=m.get(g,0)+x/len(adj[i])
            nuevo[i]={g:W[i].get(g,0)*.5+m.get(g,0)*.5 for g in set(m)|set(W[i])}
        for i,o in nuevo.items():W[i]=o
    return len(mal)
print('PELO_QUITADO',quitar_pelo())
for s in ('r','l'):
    h=arm.data.bones['hand_'+s].head_local
    if os.environ.get('WRIST','0')=='1':region(Vector(h)+Vector((0,-.02,.07)),.085,16,.65)   # muneca y base del pulgar (ahora lo hace handfit.py)
    u=arm.data.bones['upperarm_'+s].head_local
    AXR=float(os.environ.get('AXR','.12'));AXI=int(os.environ.get('AXI','14'));AXA=float(os.environ.get('AXA','.6'))
    region(Vector((u.x*.78,u.y-.05,u.z-.14)),AXR,AXI,AXA)            # axila
for i,v in enumerate(me.vertices):
    for g in [g.group for g in v.groups]:body.vertex_groups[g].remove([i])
    w=sorted(W[i].items(),key=lambda t:-t[1])[:4];t=sum(x[1] for x in w)
    if t<=0:continue
    for g,x in w:
        if x/t>.004:body.vertex_groups[g].add([i],x/t,'REPLACE')
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_animations=True)
print('LISTO')
