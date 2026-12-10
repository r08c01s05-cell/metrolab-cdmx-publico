import math
V3=Vector
yc=float(EL[1])+.075*K; ezz=float(EL[2]); TOP=V3((0,yc,ezz+.085*K))
def mkmat(n,c,v):
    m=mat(n,tuple(min(255,max(0,x*v)) for x in c),.9)
    for k in ('Specular IOR Level','Specular'):
        if k in m.node_tree.nodes['Principled BSDF'].inputs:m.node_tree.nodes['Principled BSDF'].inputs[k].default_value=.08;break
    return m
def _ss(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def hl(a):
    if a<1.2:return .074+(.02-.074)*_ss(a/1.2)**.85
    if a<1.95:return .02
    return .02+(-.06-.02)*_ss((a-1.95)/.6)
def hair(estilo):
    if estilo=='ninguno':return
    mats=[mkmat('pelo_a',CAB,.8),mkmat('pelo_b',CAB,1.0),mkmat('pelo_c',CAB,1.25)]
    P={'corto':dict(L=.034,g=.2,w=.03,keep=.5),'raya':dict(L=.075,g=.5,w=.032,keep=.5),'largo':dict(L=.30,g=1.0,w=.05,keep=.5),
       'coleta':dict(L=.0,g=1,w=.04,keep=.55),'chongo':dict(L=.0,g=1,w=.04,keep=.55),'rizado':dict(L=.07,g=.15,w=.035,keep=.5),'calvo':None}[estilo]
    longo=estilo in('largo','coleta','chongo')
    bmesh.ops.subdivide_edges(bm0,edges=bm0.edges[:],cuts=1,use_grid_fill=True);bm0.normal_update();bm0.faces.ensure_lookup_table()
    V=[];F=[];MI=[];CAP=[];UVL=[]
    def tira(pts,w,ang=0.0,mi=0):
        o=len(V);n=len(pts)
        for i,q in enumerate(pts):
            d=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized() if n>1 else V3((0,0,-1))
            wd=d.cross(V3((0,-1,0)));
            if wd.length<.2:wd=d.cross(V3((1,0,0)))
            wd=wd.normalized()
            if ang:wd=wd*math.cos(ang)+d.cross(wd)*math.sin(ang)
            wd=wd*w*(1-.85*i/(n-1))/2
            V.extend([q-wd,q+wd]);UVL.extend([(0,1-i/(n-1)),(1,1-i/(n-1))])
        for i in range(n-1):F.append([o+2*i,o+2*i+1,o+2*i+3,o+2*i+2]);MI.append(mi)
    def fuera(p):
        h=bvh.find_nearest(p)
        if h[0] is None:return p
        d=(p-h[0]); 
        if d.dot(h[1])<.0035*K:return h[0]+h[1]*.0035*K
        return p
    for f in bm0.faces:
        c=f.calc_center_median();n=f.normal
        if c.z<ezz-.05*K or c.z>ezz+.2*K:continue
        fr=min(1,max(0,(yc-c.y)/(.085*K)))
        zmin=ezz+(.04+.045*fr)*K
        if c.y>yc+.03*K:zmin=ezz-(.04 if longo else .0)*K
        if estilo not in ('coleta','raya','corto','rizado','chongo') and abs(c.x)>.062*K and abs(c.y-yc)<.045*K and c.z<ezz+.05*K:continue
        if estilo in ('coleta','raya','corto','rizado','chongo'):
            if c.z<ezz+hl(abs(math.atan2(c.x,yc-c.y)))*K-.006*K or c.z<ezz-.09*K:continue
        elif c.z<zmin or c.z<ezz-.05*K:continue
        if estilo=='calvo':continue
        CAP.append(f)
        if rng.random()>P['keep']*(.55 if estilo=='coleta' else .62):continue
        for _ in range(3 if (c.z>ezz+.085*K and estilo=='largo') else (2 if (estilo=='coleta' and c.y>yc+.02*K) else 1)):
            p0=c+V3((rng.normal(0,.002),rng.normal(0,.002),rng.normal(0,.002)))*K
            nn=n.copy()
            if estilo=='coleta':
                T=V3((0,yc+.098*K,ezz+.035*K));jit=V3((rng.normal(0,.003),rng.normal(0,.003),rng.normal(0,.003)))*K
                pts=[p0+nn*.002]
                for sfr in (.25,.5,.75):
                    pp=p0+(T-p0)*sfr;hh=bvh.find_nearest(pp)
                    q=hh[0]+hh[1]*.0045*K if hh[0] is not None else pp
                    if sfr==.25:q=q+V3((math.copysign(1,c.x if abs(c.x)>.002 else 1)*(.004+.008*(1-fr))*K*(1 if c.z>ezz+.06*K else .4),0,0))
                    pts.append(q)
                pts.append(T+jit);tira(pts,P['w']*K*.8,rng.normal(0,.25));continue
            if estilo in('coleta','chongo'):
                T=TOP+V3((0,.075*K,-.005*K)) if estilo=='coleta' else TOP+V3((0,.035*K,.03*K))
                pts=[p0+nn*.002,p0+(T-p0)*.45+nn*.012*K,T+V3((rng.normal(0,.004),rng.normal(0,.004),rng.normal(0,.004)))*K]
                if estilo=='coleta':
                    for k in range(1,6):pts.append(pts[2]+V3((rng.normal(0,.004)*k,.004*k*K+.02*k*K,-.035*k*K+rng.normal(0,.004)))*1.0)
                    pts=[fuera(q) for q in pts]
                    tira(pts,P['w']*K)
                else:
                    pts=[fuera(q) for q in pts];tira(pts,P['w']*K)
                continue
            L=P['L']*K*((0.92+.16*rng.random()) if longo else (0.8+.4*rng.random()));ns=7 if estilo!='rizado' else 10;l=L/ns
            pts=[p0+nn*.0015];d=nn.copy();sw=V3((.4 if c.x>0 else -.4,-.15,0)) if estilo=='raya' else V3((0,0,0))
            if estilo=='raya' and c.x<-.0: sw=V3((.9,-.2,0))
            dn=V3((0,0,-1));tan=(dn-nn*dn.dot(nn))
            if tan.length<.25:tan=V3((c.x,c.y-yc,0));
            tan=tan.normalized();nz=V3((rng.normal(0,.18),rng.normal(0,.18),rng.normal(0,.1)))*(.35 if estilo=='largo' else 1)
            for i in range(ns):
                t=(i+1)/ns
                a=(.5 if not longo else .05)*(1-t)**.8+(.12 if not longo else 0)
                tg=(nn*a+tan*(1-a)*(1.0 if longo else .7)+dn*P['g']*t*(1 if longo else .6)+sw*t*.5+nz*t).normalized()
                if longo:tg=(nn*.04*(1-t)+tan*(1-t)*.8+dn*(.35+1.4*t)+sw*t*.5+nz*t*.6).normalized()
                if estilo=='largo' and fr>.12:
                    sx=math.copysign(1,c.x if abs(c.x)>.004 else (1 if rng.random()<.5 else -1))
                    tg=(V3((sx*(.30+.25*fr),.04,.0))*(1-t)**1.2+dn*(.30+1.5*t)+nz*t*.15).normalized()
                if estilo=='largo' and c.z>ezz+.095*K and fr<.12:
                    tg=(nn*.30*(1-t)+V3((0,1.0,0))*.22*(1-t)+dn*(.35+1.6*t)+nz*t*.2).normalized()
                if longo and estilo=='largo':tg=(tg+V3((-math.copysign(1,c.x)*.05*fr*t,.06*fr*t,0))).normalized()
                if estilo=='largo':tg=(tg+V3((0,.05*t*(1 if c.y>yc else 0),0))).normalized()
                q=pts[-1]+tg*l
                if estilo=='rizado':
                    u=tg.cross(V3((0,1,0))).normalized();v=tg.cross(u).normalized();a=2*math.pi*(2.5*t)+rng.random()*.5
                    q=q+(u*math.cos(a)+v*math.sin(a))*.006*K
                pts.append(fuera(q))
            tira(pts,P['w']*K)
    if estilo=='coleta':
        T=V3((0,yc+.098*K,ezz+.035*K));Lt=.30*K
        def eje(t):return V3((0,.02*K*t+.06*K*math.sin(t*1.7)*(1-.3*t)+.018*K*math.sin(t*5)*t*.5,-Lt*t))
        for k in range(190):
            al=rng.random()*6.283;rr=rng.random()**.6;ph=rng.random()*6.283;L=(.9+.18*rng.random())
            pts=[]
            for i in range(0,9):
                t=i/8*min(1,L);R=.042*K*(1-.5*t)*rr*(.35+.65*math.sin(min(1,t*1.3)*1.57+.2))
                e=eje(t);dx=R*math.cos(al+t*.8);dy=R*math.sin(al+t*.8)*.8
                pts.append(fuera(T+e+V3((dx+.004*K*math.sin(ph+4*t)*t,dy,0))))
            tira(pts,.034*K*(.8+.4*rng.random()),al,0)
        for k in range(120):
            th=rng.uniform(-2.35,2.35);a_=abs(th);hh=ezz+(hl(a_)+rng.uniform(-.012,.004))*K
            h=bvh.ray_cast(V3((0,yc,hh)),V3((math.sin(th),-math.cos(th),0)))
            if h[0] is None:continue
            p0=h[0];nn=h[1];pts=[p0+nn*.0015]
            for sfr in (.2,.4,.7):
                pp=p0+(T-p0)*sfr;hq=bvh.find_nearest(pp);pts.append(hq[0]+hq[1]*.0035*K if hq[0] is not None else pp)
            pts.append(T);tira(pts,.012*K,rng.normal(0,.3),0)
        for k in range(24):
            th=rng.uniform(-1.9,1.9);a_=abs(th);hh=ezz+(hl(a_)+rng.uniform(-.015,.01))*K
            h=bvh.ray_cast(V3((0,yc,hh)),V3((math.sin(th),-math.cos(th),0)))
            if h[0] is None:continue
            p0=h[0];nn=h[1];dirb=(T-p0).normalized();pts=[p0+nn*.0015]
            for i in range(1,6):
                t=i/5;q=pts[-1]+(nn*.55*(1-t)+dirb*.9+V3((0,0,-.25*t))+V3((rng.normal(0,.35),rng.normal(0,.35),rng.normal(0,.35)))*.5).normalized()*.012*K
                pts.append(fuera(q))
            tira(pts,.011*K,rng.normal(0,.5),1)
    if CAP:
        th=(.004 if not longo else (.0085 if estilo=='coleta' else .007))*K;bmc=bmesh.new();mp={}
        for f in CAP:
            vs=[]
            for v in f.verts:
                if v.index not in mp:mp[v.index]=bmc.verts.new(v.co+v.normal*th)
                vs.append(mp[v.index])
            try:bmc.faces.new(vs)
            except Exception:pass
        mc=bpy.data.meshes.new('casquete');bmc.to_mesh(mc);bmc.free();oc=bpy.data.objects.new('casquete',mc);bpy.context.collection.objects.link(oc);_mb=mkmat('pelo_base',CAB,.22);_bs=_mb.node_tree.nodes['Principled BSDF'];_bs.inputs['Roughness'].default_value=.5
        for _k in ('Specular IOR Level','Specular'):
            if _k in _bs.inputs:_bs.inputs[_k].default_value=.25;break
        mc.materials.append(_mb)
        bpy.context.view_layer.objects.active=oc;oc.select_set(True);bpy.ops.object.shade_smooth();vg_head(oc);atar(oc)
    if estilo=='chongo':
        _T=TOP+V3((0,.035*K,.03*K));_R=.06*K
        for k in range(90):
            al=rng.random()*6.283;tw=rng.normal(0,.5);pts=[]
            for i in range(9):
                u=i/8;ph=-0.5+u*2.3
                r=_R*(1.0+.05*math.sin(u*9+k))
                pts.append(_T+V3((r*math.cos(ph)*math.cos(al+tw*u),r*math.cos(ph)*math.sin(al+tw*u),r*math.sin(ph)*.9)))
            tira(pts,.03*K,al,0)
    if estilo=='chongo':
        T=TOP+V3((0,.035*K,.03*K));bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=.058*K)
        for v in bm.verts:v.co+=T
        me=bpy.data.meshes.new('chongo');bm.to_mesh(me);bm.free();ob_=bpy.data.objects.new('chongo',me);bpy.context.collection.objects.link(ob_);me.materials.append(mats[0])
        bpy.context.view_layer.objects.active=ob_;ob_.select_set(True);bpy.ops.object.shade_smooth();vg_head(ob_);atar(ob_)
    if V:
        from PIL import Image as _I
        _t=_I.open('/home/claude/work/n/pelo_mechon.png').convert('RGBA');_a=np.asarray(_t).astype(np.float32)
        _g=_a[...,:3]/255.0;_r=np.array(CAB)/255.0*1.15
        _a[...,:3]=np.clip(_g*_r[None,None,:]*255,0,255);_p='/home/claude/work/n/pelo_tinte_%d.png'%abs(hash(CAB));_I.fromarray(_a.astype(np.uint8),'RGBA').save(_p)
        im=bpy.data.images.load(_p);im.name='mechones_tinte';im.pack()
        _f=_I.open('/home/claude/work/n/pelo_fino.png').convert('RGBA');_b=np.asarray(_f).astype(np.float32);_b[...,:3]=np.clip(_b[...,:3]/255.0*_r[None,None,:]*255,0,255);_p2='/home/claude/work/n/pelo_fino_%d.png'%abs(hash(CAB));_I.fromarray(_b.astype(np.uint8),'RGBA').save(_p2)
        im2=bpy.data.images.load(_p2);im2.name='mechones_fino';im2.pack()
        mt2=bpy.data.materials.new('pelo_fino');mt2.use_nodes=True;n2=mt2.node_tree;b2=n2.nodes['Principled BSDF'];t2=n2.nodes.new('ShaderNodeTexImage');t2.image=im2
        n2.links.new(t2.outputs['Color'],b2.inputs['Base Color']);n2.links.new(t2.outputs['Alpha'],b2.inputs['Alpha']);b2.inputs['Roughness'].default_value=.55
        try:mt2.blend_method='CLIP';mt2.alpha_threshold=.3
        except Exception:pass
        try:mt2.surface_render_method='DITHERED'
        except Exception:pass
        mt2.use_backface_culling=False
        mt=bpy.data.materials.new('pelo_tarjeta');mt.use_nodes=True;nt=mt.node_tree;bsdf=nt.nodes['Principled BSDF']
        tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.interpolation='Linear'
        nt.links.new(tx.outputs['Color'],bsdf.inputs['Base Color']);nt.links.new(tx.outputs['Alpha'],bsdf.inputs['Alpha'])
        bsdf.inputs['Roughness'].default_value=.55
        try:mt.blend_method='CLIP';mt.alpha_threshold=.3
        except Exception:pass
        try:mt.surface_render_method='DITHERED'
        except Exception:pass
        mt.use_backface_culling=False
        me=bpy.data.meshes.new('cabello');me.from_pydata([list(v) for v in V],[],F);me.update();me.materials.append(mt);me.materials.append(mt2)
        for pl,mi_ in zip(me.polygons,MI):pl.material_index=mi_
        uv=me.uv_layers.new(name='UVMap')
        for lp in me.loops:uv.data[lp.index].uv=UVL[lp.vertex_index]
        ob_=bpy.data.objects.new('cabello',me);bpy.context.collection.objects.link(ob_)
        bpy.context.view_layer.objects.active=ob_;ob_.select_set(True);bpy.ops.object.shade_smooth()
        vg_head(ob_);atar(ob_)
hair(ESTILO)
