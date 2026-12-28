import bpy,bmesh,math,random
from mathutils import Vector as V,Matrix
R=random.Random(7)
class K: o=V((0,0,0)); H=3.4; ceil=True; group=None; cut=False
import os
ROOT=os.path.dirname(os.path.abspath(__file__))+'/'
F=ROOT+'fonts/'
_m={};_me={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);_m.clear();_me.clear();R.seed(7)
    s=bpy.context.scene
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True
    bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'] or [w.node_tree.nodes.new('ShaderNodeBackground')]
    out=[n for n in w.node_tree.nodes if n.type=='OUTPUT_WORLD'] or [w.node_tree.nodes.new('ShaderNodeOutputWorld')]
    w.node_tree.links.new(bg[0].outputs[0],out[0].inputs[0])
    bg[0].inputs[0].default_value=(.35,.45,.38,1);bg[0].inputs[1].default_value=.012
    return s
class N:
    """tiny node builder"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear()
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial');s.tc=s.t.nodes.new('ShaderNodeTexCoord')
        s.oi=s.t.nodes.new('ShaderNodeObjectInfo');s.geo=s.t.nodes.new('ShaderNodeNewGeometry')
        a=s.t.nodes.new('ShaderNodeVectorMath');a.operation='SCALE';s.l(s.oi.outputs['Random'],a.inputs[0]);a.inputs['Scale'].default_value=37
        b=s.t.nodes.new('ShaderNodeVectorMath');s.l(s.tc.outputs['Object'],b.inputs[0]);s.l(a.outputs[0],b.inputs[1]);s.co=b.outputs[0]
    def l(s,a,b):s.t.links.new(a,b)
    def set(s,i,v):
        if hasattr(v,'is_output'): s.l(v,i)
        elif isinstance(v,tuple) and len(v)==3 and i.type=='RGBA': i.default_value=(*v,1)
        else: i.default_value=v
    def noise(s,scale,detail=6,stretch=(1,1,1),rough=.6,w=False):
        m=s.t.nodes.new('ShaderNodeMapping');s.l(s.geo.outputs['Position'] if w else s.co,m.inputs[0]);m.inputs['Scale'].default_value=stretch
        n=s.t.nodes.new('ShaderNodeTexNoise');s.l(m.outputs[0],n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
        return n.outputs[0]
    def ramp(s,f,a,b,lo=0.,hi=1.):
        n=s.t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';s.set(n.inputs[0],f)
        for i,v in zip((1,2,3,4),(a,b,lo,hi)):s.set(n.inputs[i],v)
        return n.outputs[0]
    def math(s,op,a,b=0.):
        n=s.t.nodes.new('ShaderNodeMath');n.operation=op;s.set(n.inputs[0],a);s.set(n.inputs[1],b);return n.outputs[0]
    def mix(s,f,a,b):
        n=s.t.nodes.new('ShaderNodeMix');n.data_type='RGBA';s.set(n.inputs[0],f);s.set(n.inputs[6],a);s.set(n.inputs[7],b);return n.outputs[2]
    def bump(s,h,st=.3,d=.02):
        n=s.t.nodes.new('ShaderNodeBump');s.set(n.inputs['Height'],h);n.inputs['Strength'].default_value=st;n.inputs['Distance'].default_value=d;return n.outputs[0]
    def edge(s,r=.012):
        b=s.t.nodes.new('ShaderNodeBevel');b.samples=4;b.inputs[0].default_value=r
        d=s.t.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';s.l(b.outputs[0],d.inputs[0]);s.l(s.geo.outputs['Normal'],d.inputs[1])
        return s.ramp(d.outputs['Value'],.985,.86)
    def z(s):
        n=s.t.nodes.new('ShaderNodeSeparateXYZ');s.l(s.geo.outputs['Position'],n.inputs[0]);return n.outputs[2]
    def bsdf(s,**k):
        p=s.t.nodes.new('ShaderNodeBsdfPrincipled')
        for a,v in k.items():s.set(p.inputs[{'c':'Base Color','m':'Metallic','r':'Roughness','n':'Normal','t':'Transmission Weight','coat':'Coat Weight','e':'Emission Color','es':'Emission Strength','a':'Alpha','ior':'IOR'}[a]],v)
        s.l(p.outputs[0],s.out.inputs[0]);return s.m
def mat(fn):
    def g(*a):
        k=(fn.__name__,a)
        if k not in _m:_m[k]=fn(*a)
        return _m[k]
    return g
@mat
def concrete(c=(.23,.235,.215),wains=0.,wet=0.):
    n=N('conc');big=n.noise(.7,5,w=True);fine=n.noise(9,8,w=True);streak=n.noise(2.2,6,(1.6,1.6,.13),w=True)
    c1=n.mix(n.ramp(big,.3,.7),tuple(x*.62 for x in c),tuple(x*1.25 for x in c))
    c1=n.mix(n.ramp(fine,.35,.75,0,.45),c1,tuple(x*.45 for x in c))
    c1=n.mix(n.ramp(streak,.54,.72,0,.8),c1,(.045,.042,.032))
    pores=n.ramp(n.noise(42,2,w=True),.66,.72)
    r=n.ramp(big,.3,.75,.62,.95);h=n.math('SUBTRACT',n.math('MULTIPLY',fine,.5),pores)
    if wains:
        zz=n.math('ADD',n.z(),n.math('MULTIPLY',n.math('SUBTRACT',fine,.5),.05))
        f=n.ramp(zz,wains+.006,wains-.006)
        chip=n.ramp(n.noise(5.5,9,w=True,rough=.72),.56,.6)
        f=n.math('MULTIPLY',f,n.math('SUBTRACT',1.,chip))
        green=n.mix(n.ramp(big,.3,.7),(.045,.075,.04),(.085,.125,.07));green=n.mix(n.ramp(streak,.5,.7,0,.75),green,(.02,.022,.014))
        c1=n.mix(f,c1,green);r=n.math('SUBTRACT',r,n.math('MULTIPLY',f,.38))
    if wet:
        pud=n.ramp(n.noise(.55,4,w=True),.5,.6);c1=n.mix(n.math('MULTIPLY',pud,.65),c1,(.03,.032,.027));r=n.math('SUBTRACT',r,n.math('MULTIPLY',pud,.72*wet));r=n.math('MAXIMUM',r,.05)
        h=n.math('MULTIPLY',h,n.math('SUBTRACT',1.,n.math('MULTIPLY',pud,.9)))
    return n.bsdf(c=c1,r=r,n=n.bump(h,.55,.012))
@mat
def paint(c=(.06,.095,.05),wear=.5):
    n=N('paint');a=n.noise(3.2,9,rough=.7);b=n.noise(1.1,4);st=n.noise(3,6,(1.5,1.5,.2))
    chip=n.math('MAXIMUM',n.ramp(a,.69-.12*wear,.71-.12*wear),n.math('MULTIPLY',n.edge(),n.ramp(n.noise(7,6),.38,.55)))
    rust=n.mix(n.ramp(n.noise(11,5),.4,.65),(.055,.05,.045),(.17,.06,.02))
    col=n.mix(n.ramp(b,.3,.7),tuple(x*.65 for x in c),tuple(x*1.25 for x in c));col=n.mix(n.ramp(st,.55,.72,0,.7),col,(.02,.018,.012))
    return n.bsdf(c=n.mix(chip,col,rust),m=n.math('MULTIPLY',chip,.75),r=n.ramp(n.noise(6,6),.3,.7,.34,.62),n=n.bump(n.math('SUBTRACT',n.math('MULTIPLY',a,.15),chip),.35,.006))
@mat
def steel(c=(.42,.43,.41),r=.34,rust=.35):
    n=N('steel');a=n.noise(4,8,rough=.7);g=n.noise(30,4,(1,1,.06))
    ru=n.ramp(a,.72-.2*rust,.8-.12*rust)
    col=n.mix(n.ramp(n.noise(1.5,5),.3,.7),tuple(x*.55 for x in c),c);col=n.mix(ru,col,(.11,.045,.018))
    rr=n.math('ADD',n.ramp(a,.3,.7,r-.1,r+.14),n.math('MULTIPLY',ru,.35))
    return n.bsdf(c=col,m=n.math('SUBTRACT',1.,n.math('MULTIPLY',ru,.8)),r=rr,n=n.bump(n.math('ADD',n.math('MULTIPLY',g,.3),n.math('MULTIPLY',a,.4)),.12,.004))
@mat
def precious(kind):
    c={'gold':(1.,.62,.19),'silver':(.86,.88,.9)}[kind];n=N(kind)
    a=n.noise(9,6);s=n.noise(5,5,(1,14,8))
    return n.bsdf(c=n.mix(n.ramp(a,.3,.7),tuple(x*.82 for x in c),c),m=1.,r=n.ramp(n.noise(5,6),.3,.7,.13,.3),n=n.bump(n.math('ADD',a,n.math('MULTIPLY',s,.4)),.1,.006))
@mat
def teal(dark=0):
    n=N('teal');c=(.012,.36,.23) if not dark else (.006,.17,.11)
    return n.bsdf(c=c,m=.55,r=n.ramp(n.noise(7,5),.3,.7,.2,.36),coat=.5)
@mat
def flat(c,r=.6,m=0.):return N('flat').bsdf(c=c,r=r,m=m)
@mat
def emit(c,s):return N('emit').bsdf(c=(0,0,0),e=c,es=s,r=.4)
@mat
def glass():return N('glass').bsdf(c=(.9,1,.95),t=1.,r=.02,ior=1.3)
@mat
def hazard():
    n=N('haz');t=n.t.nodes.new('ShaderNodeSeparateXYZ');n.l(n.geo.outputs['Position'],t.inputs[0])
    d=n.math('FRACT',n.math('MULTIPLY',n.math('ADD',n.math('ADD',t.outputs[0],t.outputs[1]),t.outputs[2]),2.8))
    chip=n.ramp(n.noise(5,9,w=True,rough=.72),.52,.57)
    return n.bsdf(c=n.mix(chip,n.mix(n.ramp(d,.49,.51),(.5,.33,.035),(.018,.018,.016)),(.09,.085,.075)),r=.6)
def screen(img,s=2.2):
    n=N('scr');t=n.t.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);n.l(n.tc.outputs['UV'],t.inputs[0])
    return n.bsdf(c=(.01,.012,.01),r=.12,e=t.outputs[0],es=s)
def obj(me,loc=(0,0,0),m=None,rot=(0,0,0),par=None,name='o'):
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if m and not me.materials:me.materials.append(m)
    elif m and me.materials[0]!=m:
        o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
    o.rotation_euler=rot
    if par:o.parent=par;o.location=loc
    else:o.location=V(loc)+K.o
    return o
def fin(bm,smooth=True):
    me=bpy.data.meshes.new('m');bm.to_mesh(me);bm.free()
    if smooth:
        me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(35))
    return me
def boxm(sx,sy,sz,b=.01,seg=2,top=1.):
    k=('b',round(sx,4),round(sy,4),round(sz,4),b,seg,top)
    if k in _me:return _me[k]
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        t=top if v.co.z>0 else 1
        v.co=V((v.co.x*(sx if t==1 else sx-(1-t)*sy),v.co.y*sy*t,v.co.z*sz))
    if b:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(b,min(sx,sy,sz)*.45),segments=seg,affect='EDGES',profile=.5)
    _me[k]=fin(bm);return _me[k]
def box(s,loc,m,rot=(0,0,0),b=.01,par=None,**k):return obj(boxm(*s,b,**k),loc,m,rot,par)
def cylm(r,h,seg=48,b=.006,r2=None):
    k=('c',r,h,seg,b,r2)
    if k in _me:return _me[k]
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if b:
        e=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)]
        bmesh.ops.bevel(bm,geom=e,offset=min(b,h*.4,r*.4),segments=2,affect='EDGES',profile=.5)
    _me[k]=fin(bm);return _me[k]
AX={'z':(0,0,0),'y':(math.pi/2,0,0),'x':(0,math.pi/2,0)}
def cyl(r,h,loc,m,ax='z',seg=48,b=.006,par=None,r2=None,rot=None):return obj(cylm(r,h,seg,b,r2),loc,m,rot or AX[ax],par)
def lathe(prof,seg=96):
    """profile [(r,z)...], axis z"""
    bm=bmesh.new();rings=[]
    for r,z in prof:
        rings.append([bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] if r>1e-5 else [bm.verts.new((0,0,z))])
    for a,b in zip(rings,rings[1:]):
        for i in range(seg):
            j=(i+1)%seg;q=[a[i%len(a)],a[j%len(a)],b[j%len(b)],b[i%len(b)]];u=[]
            for v in q:
                if v not in u:u.append(v)
            if len(u)>2:bm.faces.new(u)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return fin(bm)
def torus(R0,r,loc,m,rot=(0,0,0),par=None,sx=1.,sy=1.,seg=64,rs=16):
    bm=bmesh.new();vs=[[bm.verts.new(((R0+r*math.cos(b))*math.cos(a)*sx,(R0+r*math.cos(b))*math.sin(a)*sy,r*math.sin(b))) for b in [2*math.pi*j/rs for j in range(rs)]] for a in [2*math.pi*i/seg for i in range(seg)]]
    for i in range(seg):
        for j in range(rs):bm.faces.new((vs[i][j],vs[(i+1)%seg][j],vs[(i+1)%seg][(j+1)%rs],vs[i][(j+1)%rs]))
    return obj(fin(bm),loc,m,rot,par)
def pipe(pts,r,m,res=8,par=None):
    c=bpy.data.curves.new('p','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;c.use_fill_caps=True;s=c.splines.new('POLY')
    P=[V(p) for p in pts];out=[P[0]]
    for i in range(1,len(P)-1):
        a=(P[i-1]-P[i]);b=(P[i+1]-P[i]);d=min(r*3.2,a.length*.45,b.length*.45);A=P[i]+a.normalized()*d;B=P[i]+b.normalized()*d
        out+=[A*(1-t)**2+P[i]*2*t*(1-t)+B*t*t for t in [j/res for j in range(res+1)]]
    out.append(P[-1]);s.points.add(len(out)-1)
    for q,p in zip(s.points,out):q.co=(*p,1)
    c.materials.append(m);o=bpy.data.objects.new('p',c);bpy.context.scene.collection.objects.link(o);o.location=(0,0,0) if par else K.o;o.parent=par;return o
_f={}
def text(t,size,loc,m,rot=(math.pi/2,0,0),font='SairaStencilOne',ex=.002,al='CENTER',par=None):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.size=size;c.extrude=ex;c.align_x=al;c.align_y='CENTER'
    p=F+font+'.ttf';c.font=next((f for f in bpy.data.fonts if f.filepath==p),None) or bpy.data.fonts.load(p)
    c.materials.append(m);o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);o.rotation_euler=rot;o.location=V(loc) if par else V(loc)+K.o;o.parent=par;return o
@mat
def stencil(c=(.5,.5,.42)):
    n=N('sten');f=n.ramp(n.noise(6,9,w=True,rough=.75),.55,.6);return n.bsdf(c=c,r=.7,a=n.math('SUBTRACT',1.,f))
def light(kind,loc,e,c=(1,1,1),size=.3,aim=None,sy=None,spot=60,blend=.6,g='base'):
    l=bpy.data.lights.new(g,kind);l.energy=e;l.color=c
    if kind=='AREA':
        l.size=size
        if sy:l.shape='RECTANGLE';l.size_y=sy
    else:l.shadow_soft_size=size
    if kind=='SPOT':l.spot_size=math.radians(spot);l.spot_blend=blend
    o=bpy.data.objects.new('L:'+g,l);bpy.context.scene.collection.objects.link(o);o.location=V(loc)+K.o
    if aim is not None:o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False
    return o
def camera(loc,aim,mm=26):
    c=bpy.data.cameras.new('c');c.lens=mm;c.sensor_width=36;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o
    o.location=V(loc)+K.o;o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def setup(w,h,spp,bounces=6):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.use_light_tree=False;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.02
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=bounces;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=8
    c.sample_clamp_indirect=4;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.5
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    for l in ('AgX - Medium High Contrast','Medium High Contrast'):
        try:s.view_settings.look=l;break
        except Exception:pass
    s.render.image_settings.file_format='PNG'
def render(p):
    s=bpy.context.scene;s.render.filepath=p;bpy.ops.render.render(write_still=True)
def depth(p,near,far):
    s=bpy.context.scene;m=bpy.data.materials.new('D');m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');c=t.nodes.new('ShaderNodeCameraData');r=t.nodes.new('ShaderNodeMapRange')
    r.inputs[1].default_value=near;r.inputs[2].default_value=far;r.inputs[3].default_value=1;r.inputs[4].default_value=0
    t.links.new(c.outputs['View Z Depth'],r.inputs[0]);t.links.new(r.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    vl=s.view_layers[0];vl.material_override=m;a=(s.cycles.samples,s.cycles.use_denoising,s.view_settings.view_transform,s.view_settings.look)
    s.cycles.samples=4;s.cycles.use_denoising=False;s.view_settings.look='None';s.view_settings.view_transform='Raw';st=s.world.node_tree.nodes
    bg=[n for n in st if n.type=='BACKGROUND'][0].inputs[1];q=bg.default_value;bg.default_value=0
    render(p);bg.default_value=q;vl.material_override=None;s.cycles.samples,s.cycles.use_denoising=a[:2];s.view_settings.view_transform=a[2];s.view_settings.look=a[3]
# ---------- shared props
def shell(W,D,H,floor=None,wains=1.25,front=False,back=True,seams=True):
    c=concrete((.23,.235,.215),wains if not K.cut else 1.1);f=floor or concrete((.15,.152,.14),0.,.8)
    H=min(H,2.3) if K.cut else H
    box((W+.6,D+.6,.3),(0,D/2,-.15),f,b=0)
    def wall(L,cx,cy,ax):
        n=max(1,round(L/2.0));w=L/n
        rows=[(0,H)] if K.cut else [(0,H*.5),(H*.5,H)]
        for i in range(n):
            for a,b in rows:
                t=-L/2+w*(i+.5);p=(cx+t,cy,(a+b)/2) if ax=='x' else (cx,cy+t,(a+b)/2)
                box((w-.012,.3,b-a-.012) if ax=='x' else (.3,w-.012,b-a-.012),p,c,b=.012)
                if not K.cut:
                    for sx in(-.3,.3):
                        for sz in(-.28,.28):
                            q=t+sx*w;dz=(a+b)/2+sz*(b-a)
                            if ax=='x':cyl(.022,.01,(cx+q,cy-.15,dz),flat((.03,.03,.027),.9),'y',12,0)
                            else:cyl(.022,.01,(cx-(.15 if cx>0 else -.15),cy+q,dz),flat((.03,.03,.027),.9),'x',12,0)
    if back:wall(W,0,D+.15,'x')
    wall(D,-W/2-.15,D/2,'y');wall(D,W/2+.15,D/2,'y')
    if K.ceil:
        box((W+.6,D+.6,.3),(0,D/2,H+.15),concrete((.17,.175,.16)),b=0)
        for y in [D*(i+.5)/4 for i in range(4)]:box((W,.22,.28),(0,y,H-.14),concrete((.19,.195,.18)),b=.015)
def striplight(loc,L=1.3,c=(.78,1.,.8),e=22,ax='x',g='base'):
    if K.cut:return
    r=0 if ax=='x' else math.pi/2;box((L+.12,.16,.06),loc,paint((.16,.17,.14),.5),(0,0,r));x,y,z=loc
    o=cyl(.022,L,(x,y,z-.05),emit(c,9.),'x' if ax=='x' else 'y',16)
    for i in range(6):
        t=-L/2+L*i/5;torus(.055,.004,(x+(t if ax=='x' else 0),y+(0 if ax=='x' else t),z-.055),steel(),(0,math.pi/2,r),seg=20,rs=6)
    light('AREA',(x,y,z-.12),e,c,L if ax=='x' else .1,(x,y,0),.1 if ax=='x' else L,g=g)
def beacon(loc,ax='y',e=26,g='alarm'):
    x,y,z=loc;cyl(.1,.05,(x,y-.025,z),paint((.04,.045,.035),.5),'y');cyl(.065,.13,(x,y-.11,z),emit((1.,.06,.02),3.),'y',24,.02)
    for a in range(4):pipe([(x+.09*math.cos(a*math.pi/2+.8),y-.03,z+.09*math.sin(a*math.pi/2+.8)),(x+.09*math.cos(a*math.pi/2+.8),y-.2,z+.09*math.sin(a*math.pi/2+.8)),(x,y-.215,z)],.006,steel())
    light('POINT',(x,y-.32,z),e,(1,.07,.02),.07,g=g)
def bar(kind,loc,rz=0,m=None):return obj(barm(),loc,precious(kind),(0,0,rz))
def barm(s=1.):
    k=('bar',s)
    if k in _me:return _me[k]
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);L,Wd,Hh=.36*s,.125*s,.075*s
    for v in bm.verts:
        t=.035*s if v.co.z>0 else 0;v.co=V((v.co.x*(L-t),v.co.y*(Wd-t),v.co.z*Hh))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.009*s,segments=4,affect='EDGES',profile=.55)
    top=max(bm.faces,key=lambda f:f.calc_center_median().z);r=bmesh.ops.inset_region(bm,faces=[top],thickness=.012*s,depth=0);bmesh.ops.inset_region(bm,faces=[top],thickness=.004*s,depth=-.004*s)
    _me[k]=fin(bm);return _me[k]
def stack(kind,loc,nx=3,ny=5,nz=4,jit=.012):
    x0,y0,z0=loc
    for k in range(nz):
        flip=k%2
        a,b=(nx,ny)
        for i in range(a):
            for j in range(b):
                if k==nz-1 and R.random()<.3:continue
                u,v=(i-(a-1)/2)*.375,(j-(b-1)/2)*.137
                bar(kind,(x0+u+R.uniform(-jit,jit),y0+v+R.uniform(-jit/3,jit/3),z0+.0385+k*.0765),R.uniform(-.02,.02))
def pyramid(kind,loc,n=6,rows=6,rz=0):
    x0,y0,z0=loc
    for k in range(rows):
        for d in range(max(1,4-k//2)):
            for i in range(n-k):
                u=(i-(n-k-1)/2)*.137;w=(d-(max(1,4-k//2)-1)/2)*.375
                bar(kind,(x0+u+R.uniform(-.004,.004),y0+w+R.uniform(-.012,.012),z0+.0385+k*.0765),math.pi/2+R.uniform(-.02,.02))
def coin(loc,r=.09,rot=(0,0,0),par=None,detail=True):
    k=('coin',r)
    if k not in _me:
        h=r*.17;_me[k]=lathe([(0,-h/2),(r*.82,-h/2),(r*.86,-h*.72),(r*.96,-h*.72),(r,-h*.6),(r,h*.6),(r*.96,h*.72),(r*.86,h*.72),(r*.82,h/2),(0,h/2)],72 if detail else 40)
    o=obj(_me[k],loc,teal(),rot,par)
    if detail:
        h=r*.17
        for s in(1,-1):
            q=dict(par=o);m=flat((.82,.86,.82),.25,.6);z=s*(h/2)
            box((r*.92,r*.2,h*.36),(0,r*.42*1,z),m,b=r*.02,**q);box((r*.2,r*1.03,h*.3),(0,-r*.13,z),m,b=r*.02,**q)
            torus(r*.5,r*.045,(0,r*.12,z),m,sx=1.12,sy=.3,**q)
    return o
def coinstack(loc,n=12,r=.09):
    for i in range(n):coin((loc[0]+R.uniform(-.004,.004),loc[1]+R.uniform(-.004,.004),loc[2]+r*.13+i*r*.25),r,(0,0,R.uniform(-.4,.4)),detail=i>=n-1)
def crate(loc,s=(.8,.5,.42),rz=0,label='',c=(.055,.08,.04)):
    e=obj(boxm(*s,.012),(loc[0],loc[1],loc[2]+s[2]/2),paint(c,.6),(0,0,rz))
    for q in(-.36,.36):box((.05,s[1]+.025,s[2]+.02),(q*s[0],0,0),paint((.035,.045,.03),.8),par=e,b=.006)
    for q in(-.5,.5):torus(.05,.009,(q*s[0]*1.02,0,.05),steel(),(math.pi/2,0,math.pi/2),e,sx=1.5,seg=24,rs=8)
    box((.09,.02,.09),(0,-s[1]/2-.008,s[2]*.28),steel(),par=e)
    if label:text(label,.095,(0,-s[1]/2-.004,-.05),stencil(),par=e)
    return e
def shelf(loc,rz=0,W=1.8,D=.5,H=2.,n=4):
    m=paint((.05,.06,.042),.7);e=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(e);e.location=V(loc)+K.o;e.rotation_euler=(0,0,rz)
    for x in(-W/2,W/2):
        for y in(-D/2,D/2):box((.05,.05,H),(x,y,H/2),m,par=e,b=.004)
    for i in range(n):box((W+.05,D+.05,.035),(0,0,.12+i*(H-.16)/(n-1)),m,par=e,b=.004)
    return e
def local(e,p):
    c,s=math.cos(e.rotation_euler.z),math.sin(e.rotation_euler.z);return (e.location.x-K.o.x+p[0]*c-p[1]*s,e.location.y-K.o.y+p[0]*s+p[1]*c,p[2])
