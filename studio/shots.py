import sys,time,os;from rooms import *
import rooms
from kit import _m
HERE=os.path.dirname(os.path.abspath(__file__))
CAM={'airlock':((-1.15,2.0,1.75),(-1.45,9,2.0),25),'reward':((0,1.0,1.65),(0,6,1.2),24),'lab':((0,.2,1.6),(0,6,1.35),24),'desk':((0,.2,1.75),(0,6,1.45),24),'records':((0,.5,1.5),(0,5,1.35),24),'manual':((0,.9,1.75),(0,4.6,1.05),24)}
FAR={'airlock':12,'reward':9,'lab':9,'desk':9,'records':8,'manual':8}
VO=V((0,9.6,0))
def threads(n):
    r=bpy.context.scene.render;r.threads_mode='FIXED';r.threads=n
def cap(d):
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='TEX_NOISE':n.inputs['Detail'].default_value=min(d,n.inputs['Detail'].default_value)
def build(n):
    s=reset();K.cut=False;K.ceil=True;K.o=V((0,0,0))
    if n=='airlock':airlock();K.o=VO;reward();K.o=V((0,0,0))
    else:getattr(rooms,n)()
    camera(*CAM[n]);s.view_settings.exposure={'manual':.75,'airlock':.75,'reward':.8}.get(n,.6);return s
def group(which):
    """base: alarm off. alarm: only alarm."""
    for o in bpy.data.objects:
        if o.name.startswith('L:'):o.hide_render=(o.name.startswith('L:alarm'))!=(which=='alarm')
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        for p in m.node_tree.nodes:
            if p.type=='BSDF_PRINCIPLED':
                i=p.inputs['Emission Strength'];
                if 'es0' not in m:m['es0']=i.default_value
                c=p.inputs['Emission Color'].default_value;al=abs(c[1]-.06)<1e-3 and c[0]>.9
                i.default_value=m['es0'] if al==(which=='alarm') else 0
    b=[n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND'][0];b.inputs[1].default_value=.012 if which=='base' else 0
def still(n,q=1.):
    s=build(n);t=time.time();setup(int(1600*q),int(900*q),int(26 if q==1 else 14));cap(6);threads(2)
    group('base');render(f'{HERE}/r/{"" if q==1 else "t_"}{n}.png')
    if q==1:
        depth(f'{HERE}/r/{n}_d.png',.8,FAR[n])
    if n!='reward' and q==1:
        setup(800,450,16);cap(4);threads(2);group('alarm');render(f'{HERE}/r/{n}_a.png')
    print('##',n,round(time.time()-t),flush=True)
sm=lambda a,b,t:(lambda x:x*x*(3-2*x))(max(0,min(1,(t-a)/(b-a))))
sm5=lambda a,b,t:(lambda x:x*x*x*(x*(x*6-15)+10))(max(0,min(1,(t-a)/(b-a))))
FPS=24;DUR=7.5
def film(frames,w=1024,h=576,spp=6,pre='f',th=2):
    s=build('airlock');cam=s.camera;pv,wh,bars=rooms.door
    glow=[light('AREA',(0,9.6+2.2,1.9),420,(1.,.7,.34),2.6,(0,5,1.7),g='glow'),light('AREA',(0,9.6+.9,1.95),130,(1.,.72,.36),2.6,(0,3,1.9),g='glow')]
    alarms=[o for o in bpy.data.objects if o.name.startswith('L:alarm')]
    setup(w,h,spp,4);s.cycles.use_light_tree=False;s.cycles.diffuse_bounces=2;cap(5);threads(th);s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    A,B=V(CAM['airlock'][0]),V(CAM['airlock'][1]);C,D=V(CAM['reward'][0])+VO,V(CAM['reward'][1])+VO;p0=pv.location.copy()
    for f in frames:
        t=f/FPS
        a=2*math.pi*1.4*sm(.25,1.75,t);wh.rotation_euler=(0,a,0)
        ret=.26*sm(1.1,1.85,t)
        for i,b in enumerate(bars):b.location=(-ret,0,0)
        pull=.1*sm(1.9,2.3,t);pv.location=p0+V((0,-pull,0));pv.rotation_euler=(0,0,math.radians(112)*sm5(2.1,5.0,t))
        # camera bezier
        u=sm(2.7,7.35,t);u=u*.93+.07*sm(0,3.2,t)
        p1,p2=V((-1.0,6.2,1.8)),V((-.1,9.4,1.85));P=A*(1-u)**3+p1*3*u*(1-u)**2+p2*3*u*u*(1-u)+C*u**3
        q=sm(.12,.75,u);T=B*(1-q)+D*q
        cam.location=P;cam.rotation_euler=(T-P).to_track_quat('-Z','Y').to_euler()
        g=1-sm(4.6,6.3,t);glow[0].data.energy=420*g;glow[1].data.energy=130*g*(.5+.5*sm(1.9,3,t))
        for i,o in enumerate(alarms):o.data.energy=10+48*max(0,math.sin(2*math.pi*(t*.9+i*.5)))**2*sm(0,.5,t)
        out=f'{HERE}/r/{pre}_{f:04d}.jpg'
        if os.path.exists(out):continue
        open(out,'w').close()
        t0=time.time();render(out);print('##',f,round(time.time()-t0,1),flush=True)
def plan(q=1.):
    s=reset();K.cut=True;K.ceil=False
    lay=[('airlock',0,1),('reward',1,1),('lab',2,1),('manual',0,0),('records',1,0),('desk',2,0)]
    for n,i,j in lay:
        K.o=V((i*8.75,j*9.6 if j else (.9 if 1 else 0),0))
        getattr(rooms,n)()
        x,y,_=K.o;D={'airlock':9,'reward':8}.get(n,7)
        col={'reward':(1.,.78,.45),'lab':(.75,1.,.9),'desk':(.8,1.,.72),'records':(.65,1.,.72),'manual':(1.,.8,.52),'airlock':(1.,.86,.66)}[n]
        light('AREA',(0,D/2,4.6),420,col,3.5,(0,D/2,0));light('POINT',(-2.2,D*.6,1.9),40,col,.15);light('POINT',(2.2,D*.6,1.9),40,col,.15)
    K.o=V((0,0,0));box((29,.01,.01),(8.75,-50,0),concrete(),b=0)
    # surrounding rock slab
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=160,y_segments=120,size=1)
    from mathutils import noise
    for v in bm.verts:
        v.co=V((8.75+v.co.x*30,9+v.co.y*24,0));ins=-4.9<v.co.x<22.4 and .4<v.co.y<19.4
        v.co.z=-.4 if ins else 1.2+1.0*noise.fractal(v.co*.35,1.,2.,5)+.3*noise.fractal(v.co*2,1.,2.,3)
    obj(fin(bm),(0,0,0),concrete((.05,.055,.042)))
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=30;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o
    a=V((8.75,9.1,.6));o.location=a+V((0,-22,40));o.rotation_euler=(a-o.location).to_track_quat('-Z','Y').to_euler();c.clip_end=200
    for l in bpy.data.objects:
        if l.name.startswith('L:alarm'):l.hide_render=True
    s.view_settings.exposure=.5;setup(int(1800*q),int(1238*q),int(24 if q==1 else 12));threads(2);render(f'{HERE}/r/{"" if q==1 else "t_"}plan.png')
    from bpy_extras.object_utils import world_to_camera_view as wc
    import json;J={}
    bpy.context.view_layer.update()
    for n,i,j in lay:
        D={'airlock':9,'reward':8}.get(n,7);ox,oy=i*8.75,j*9.6 if j else .9
        J[n]=[[round(v.x*100,2),round((1-v.y)*100,2)] for v in [wc(s,o,V((ox+x,oy+y,z))) for x,y,z in((-4.3,-.3,0),(4.3,-.3,0),(4.3,-.3,2.3),(4.3,D+.3,2.3),(-4.3,D+.3,2.3),(-4.3,-.3,2.3))]]
    json.dump(J,open(f'{HERE}/r/plan.json','w'))
def asset(kind,frames,px=520,spp=24,pre='a'):
    s=reset();K.o=V((0,0,0));piv=bpy.data.objects.new('p',None);s.collection.objects.link(piv)
    if kind=='usdt':
        coin((0,0,.02),.2,(math.pi/2,0,0),piv)
    else:
        dk=flat({'gold':(.3,.13,.015),'silver':(.16,.17,.18)}[kind],.5,.6);sy={'gold':'Au','silver':'Ag'}[kind]
        for x,y,z,r in((0,-.072,-.075,.03),(0,.072,-.075,-.02),(0,0,.0015,math.pi/2-.45)):
            o=obj(barm(1.),(x,y,z),precious(kind),(0,0,r),piv)
            text(kind.upper(),.05,(-.035,0,.0345),dk,(0,0,0),par=o,ex=.001);text(sy,.055,(.108,0,.0345),dk,(0,0,0),par=o,ex=.001)
    warm=(1,.93,.8) if kind=='gold' else (.95,.98,1.)
    m=emit(warm,2.6);m2=emit(warm,1.1)
    # softboxes the metal can reflect
    for sz,loc,rot,mm in(((1.6,.9),(-1.3,-.7,1.3),None,m),((.35,1.8),(1.6,-.5,.5),None,m),((1.4,.5),(0,1.5,1.1),None,m),((2.6,.5),(0,-2.2,.9),None,m2),((2.,2.),(0,0,2.3),None,m2)):
        o=plane(*sz,loc,mm);o.rotation_euler=(V((0,0,0))-V(loc)).to_track_quat('Z','Y').to_euler();o.visible_camera=False
    b=[n for n in s.world.node_tree.nodes if n.type=='BACKGROUND'][0];b.inputs[1].default_value=.16
    if kind=='usdt':camera((0,-1.2,.12),(0,0,.02),82)
    else:camera((0,-1.12,.62),(0,0,-.035),86)
    s.render.film_transparent=True;s.view_settings.exposure=.75 if kind!='usdt' else .5
    setup(px,px,spp);threads(2);s.render.image_settings.color_mode='RGBA'
    for f in frames:piv.rotation_euler=(0,0,2*math.pi*f/32);render(f'{HERE}/r/{pre}_{kind}_{f:02d}.png')
    print('##',kind)
def blast(q=1.):
    s=reset();K.o=V((0,0,0));g=paint((.055,.085,.045),.6);st=steel((.33,.34,.32),.38,.5);dk=paint((.035,.045,.03),.8)
    for sd in(-1,1):
        box((4.76,.3,5.6),(sd*2.4,0,0),g,b=.03)
        for z in(-1.9,-.62,.62,1.9):box((4.1,.16,.16),(sd*2.55,-.2,z),dk,b=.02)
        for x in(.95,2.6,4.3):box((.18,.2,5.6),(sd*x,-.2,0),dk,b=.02)
        for x in(.95,2.6,4.3):
            for i in range(14):cyl(.03,.03,(sd*x,-.31,-2.5+i*.385),st,'y',12,.008)
        box((.34,.05,5.6),(sd*.21,-.17,0),hazard(),b=.004)
        for z in(-1.25,1.25):cyl(.09,1.5,(sd*1.75,-.26,z),steel((.7,.71,.7),.16,0.),'x',32);box((.3,.26,.34),(sd*1.05,-.24,z),st,b=.03)
        cyl(.42,.14,(sd*1.78,-.24,0),st,'y',64,.02);torus(.33,.03,(sd*1.78,-.42,0),paint((.35,.03,.015),.6),(math.pi/2,0,0))
        for a in range(3):pipe([(sd*1.78+.33*math.cos(a*1.047+.3),-.42,.33*math.sin(a*1.047+.3)),(sd*1.78-.33*math.cos(a*1.047+.3),-.42,-.33*math.sin(a*1.047+.3))],.02,steel())
    light('AREA',(-3,-4,4.5),420,(1,.86,.66),1.2,(0,0,0));light('AREA',(4,-3,3.2),160,(.75,1,.8),1.5,(1,0,-1));light('AREA',(0,-2,-3.6),40,(1,.2,.05),4,(0,0,-2),.3)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=9.3;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);s.camera=o;o.location=(0,-10,0);o.rotation_euler=(math.pi/2,0,0)
    s.view_settings.exposure=.3;setup(int(1920*q),int(1080*q),int(32 if q==1 else 12));threads(2);render(f'{HERE}/r/{"" if q==1 else "t_"}blast.png')
def surface(q=1.):
    from mathutils import noise
    s=reset();K.o=V((0,0,0));rr=random.Random(5)
    nt=s.world.node_tree;bg=[n for n in nt.nodes if n.type=='BACKGROUND'][0];bg.inputs[1].default_value=.7
    tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(tc.outputs['Generated'],sp.inputs[0])
    ns=nt.nodes.new('ShaderNodeTexNoise');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,5);nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],ns.inputs['Vector']);ns.inputs['Scale'].default_value=2.2;ns.inputs['Detail'].default_value=9
    ma=nt.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';nt.links.new(ns.outputs[0],ma.inputs[0]);ma.inputs[1].default_value=.55;nt.links.new(sp.outputs[2],ma.inputs[2]);nt.links.new(ma.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements;e[0].position=.2;e[0].color=(.75,.42,.16,1);e[1].position=.85;e[1].color=(.018,.026,.018,1);x=e.new(.33);x.color=(.36,.27,.13,1);x=e.new(.5);x.color=(.1,.115,.07,1)
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=300,y_segments=300,size=60)
    for v in bm.verts:
        d=math.hypot(v.co.x,(v.co.y-12)*.8);v.co.z=.9*noise.fractal(v.co*.12,1.,2.,6)+.12*noise.fractal(v.co*1.6,1.,2.,3)+4.6*math.exp(-((v.co.x)**2/60+(v.co.y-16)**2/38))
        if abs(v.co.x)<3.4 and v.co.y<14.9:
            k=max(0,1-max(0,abs(v.co.x)-2.2)/1.2);v.co.z=v.co.z*(1-k)+.03*noise.fractal(v.co*2,1.,2.,3)*k
    obj(fin(bm),(0,0,0),concrete((.085,.08,.055),0.,.9))
    cc=concrete((.2,.2,.17));
    for sd in(-1,1):
        box((1.2,5,4.6),(sd*2.9,12.5,2.1),cc,b=.05);box((.5,7,2.2),(sd*3.3,7.5,.8),cc,(math.radians(-7),0,0),b=.05);box((.25,.1,3.4),(sd*2.18,9.97,1.7),hazard(),b=0)
    box((7.2,5.2,1.1),(0,12.4,4.2),cc,b=.06);text('BUNKER 01',.62,(0,9.78,4.2),stencil((.6,.58,.45)))
    box((1.1,.3,3.6),(1.75,10.7,1.8),paint((.055,.085,.045),.7),b=.03);box((1.1,.3,3.6),(-1.75,10.7,1.8),paint((.055,.085,.045),.7),b=.03)
    box((5,.2,4),(0,14.8,1.8),concrete());__import__('seq').splitdoor((0,13.75,0),0,1.0,1.1,False);light('AREA',(0,11.4,3.5),190,(1,.72,.4),1.4,(0,14.6,1.2));light('AREA',(0,13.8,2.6),260,(1,.68,.34),2.2,(0,6,.2));light('POINT',(0,9.4,3.45),30,(1,.7,.36),.08);beacon((-2.75,9.98,3.0),e=60);beacon((2.75,9.98,3.0),e=60)
    # ruins
    rc=concrete((.075,.075,.06))
    for i in range(46):
        x=rr.uniform(-75,75);y=rr.uniform(42,105);w=rr.uniform(4,9);h=rr.uniform(7,32)*(1.15-abs(x)/130)
        if abs(x)<7 and y<60:continue
        nx,nz=int(w/1.3),int(h/1.6);tilt=(rr.uniform(-.04,.04),rr.uniform(-.09,.09),rr.uniform(-.4,.4));e=box((w*.96,w*.75,h*.72),(x,y+.6,h*.36-1),rc,tilt,b=0)
        jag=[h*(.62+.38*abs(noise.noise(V((a*.6,i*3.1,0)))*1.8)) for a in range(nx+1)]
        for a in range(nx+1):box((.32,.4,jag[a]),((a/nx-.5)*w,-w*.42,jag[a]/2-h*.36),rc,par=e,b=0)
        for b in range(nz):
            z=b*1.6
            for a in range(nx):
                if z<min(jag[a],jag[a+1]) and rr.random()<.86:box((w/nx,.35,.4),((a+.5-nx/2)*w/nx,-w*.42,z-h*.36),rc,(0,rr.uniform(-.05,.05),0),par=e,b=0)
    # foreground wreckage
    for i in range(70):
        x=rr.choice((-1,1))*rr.uniform(3.4,16);y=rr.uniform(0,18);k=rr.uniform(.15,1.1);p=V((x,y,0));z=.9*noise.fractal(p*.12,1.,2.,6)+4.6*math.exp(-((x)**2/60+(y-16)**2/38));box((k,k*rr.uniform(.4,1),k*rr.uniform(.3,.8)),(x,y,z+.05),rc if rr.random()<.7 else paint((.16,.05,.02),.9),(rr.uniform(-.6,.6),rr.uniform(-.6,.6),rr.uniform(0,3)),b=.03)
    for x,y,h,t in((-7.5,9,9,.1),(8.6,14,10,-.16),(-13,24,11,-.05)):
        e=cyl(.13,h,(x,y,h/2),rc,seg=12,rot=(0,t,0),r2=.09);box((2.6,.12,.14),(0,0,h*.4),rc,par=e,b=0);box((1.8,.12,.12),(0,0,h*.32),rc,par=e,b=0)
    for x in(-5.2,5.2):
        for i in range(7):box((.08,.08,1.5),(x+rr.uniform(-.1,.1),1+i*1.5,.8),paint((.16,.05,.02),.9),(rr.uniform(-.1,.1),rr.uniform(-.1,.1),0),b=0)
        for z in(.7,1.1,1.45):pipe([(x+rr.uniform(-.06,.06),1+i*1.5,z+rr.uniform(-.06,.06)) for i in range(7)],.012,steel())
    sun=bpy.data.lights.new('sun','SUN');sun.energy=4;sun.color=(1,.6,.3);sun.angle=.06;o=bpy.data.objects.new('sun',sun);s.collection.objects.link(o);o.rotation_euler=(math.radians(-76),0,math.radians(28))
    camera((-1.1,-3.2,1.55),(.1,12,3.1),24);s.view_settings.exposure=1.25
    if q is None:return s
    setup(int(1600*q),int(900*q),int(30 if q==1 else 14));threads(2);render(f'{HERE}/r/{"" if q==1 else "t_"}surface.png')
    if q==1:depth(f'{HERE}/r/surface_d.png',3,110)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='still':[still(n,float(a[1])) for n in a[2:]]
    elif a[0]=='film':film([int(x) for x in a[2:]] if a[1]=='t' else (range(int(a[2]),int(FPS*DUR)+1,int(a[1])) if int(a[1])>0 else range(int(FPS*DUR),74,int(a[1]))),**({'w':800,'h':450,'spp':10,'pre':'tf'} if a[1]=='t' else {}))
    elif a[0] in('plan','blast','surface'):globals()[a[0]](float(a[1]))
    elif a[0]=='asset':[asset(k,range(int(a[1]),int(a[2]))) for k in a[3:]]
    elif a[0]=='at':[asset(k,(0,3),300,14,'at') for k in a[1:]]
