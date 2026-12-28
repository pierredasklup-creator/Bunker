from shots import *
from mathutils import Quaternion as Q,Euler
@mat
def hazo():
    n=N('hazo');t=n.t.nodes.new('ShaderNodeSeparateXYZ');n.l(n.tc.outputs['Object'],t.inputs[0])
    d=n.math('FRACT',n.math('MULTIPLY',n.math('ADD',n.math('ADD',t.outputs[0],t.outputs[2]),20.),5.2))
    chip=n.ramp(n.noise(7,9,rough=.72),.53,.58)
    return n.bsdf(c=n.mix(chip,n.mix(n.ramp(d,.49,.51),(.5,.33,.035),(.018,.018,.016)),(.09,.085,.075)),r=.55)
def splitdoor(loc,rz=0,wide=.4,top=.45,lit=True):
    """sliding blast door. local: origin at floor centre, viewer on -y. leaves behind the surround"""
    before=set(bpy.data.objects)
    e=bpy.data.objects.new('DE',None);bpy.context.scene.collection.objects.link(e);e.location=V(loc)+K.o;e.rotation_euler=(0,0,rz)
    g=paint((.055,.085,.045),.55);st=steel((.4,.41,.38),.34,.35);dk=paint((.035,.045,.03),.7);cc=concrete((.21,.215,.195));L=[]
    for sd in(-1,1):
        box((wide,.34,2.6+top),(sd*(1.3+wide/2),.17,(2.6+top)/2),cc,par=e,b=.03)
        box((.1,.1,2.6),(sd*1.32,.02,1.3),hazo(),par=e,b=.01)
        l=bpy.data.objects.new('DL',None);bpy.context.scene.collection.objects.link(l);l.parent=e;L.append(l)
        box((1.34,.14,2.75),(sd*.67,.62,1.36),g,par=l,b=.015)
        box((.13,.05,2.75),(sd*.068,.535,1.36),hazo(),par=l,b=.004)
        for z in(.3,.86,1.94,2.45):box((1.14,.09,.09),(sd*.72,.52,z),dk,par=l,b=.012)
        for x in(.21,.72,1.24):
            box((.09,.1,2.75),(sd*x,.51,1.36),dk,par=l,b=.012)
            for i in range(22):cyl(.014,.014,(sd*x,.456,.1+i*.12),st,'y',12,.004,l)
        for z in(1.13,1.67):cyl(.032,.5,(sd*.47,.5,z),steel((.7,.71,.7),.16,0.),'x',32,.005,l);box((.1,.13,.13),(sd*.27,.5,z),st,par=l,b=.012)
        cyl(.21,.06,(sd*.47,.53,1.4),st,'y',64,.012,l);torus(.16,.015,(sd*.47,.44,1.4),paint((.35,.03,.015),.5),(math.pi/2,0,0),l)
        for a in range(3):
            c,s=.16*math.cos(a*1.047+.3),.16*math.sin(a*1.047+.3);pipe([(sd*.47+c,.44,1.4+s),(sd*.47-c,.44,1.4-s)],.01,st,par=l)
    box((2.6+2*wide,.34,top),(0,.17,2.6+top/2),cc,par=e,b=.03);box((2.6,.1,.1),(0,.02,2.58),hazo(),par=e,b=.01)
    for i,o in enumerate(o for o in bpy.data.objects if o not in before):o.name=f'DOOR{i:04d}'
    if lit:
        M=Matrix.Rotation(rz,3,'Z')
        for p,en,c in(((-.5,-1.1,2.35),22,(1,.86,.62)),((.9,-.9,2.3),8,(.7,1,.78))):
            a=V((.0,.5,1.35));light('AREA',V(loc)+M@V(p),en,c,.35,V(loc)+M@a,g='door')
    return e,L
CAM['surface']=((-1.1,-3.2,1.55),(.1,12,3.1),24)
EX={'reward':1.3,'lab':1.9,'desk':1.9,'records':1.95}
SEG={'surface_out':26,'airlock_in':24,'reward_out':20,'lab_in':24,'lab_out':20,'desk_in':24,'desk_out':20,'records_in':24,'records_out':20,'manual_in':24}
def quat(a,b):return (V(b)-V(a)).to_track_quat('-Z','Y')
def seg(name):
    """returns (scene, pose(f))"""
    room,way=name.split('_');n=SEG[name]
    if room=='surface':surface(None);s=bpy.context.scene
    elif room=='airlock':
        s=reset();K.cut=False;K.ceil=True;K.o=V((0,0,0));airlock();camera(*CAM[room])
    else:
        s=reset();K.cut=False;K.ceil=True;K.o=V((0,0,0));getattr(rooms,room)();camera(*CAM[room])
    s.view_settings.exposure={'manual':.75,'airlock':.75,'reward':.8,'surface':1.25}.get(room,.6)
    al=[o for o in bpy.data.objects if o.name.startswith('L:alarm')]
    for o in al:o.data.energy*=.5
    cam=s.camera;C,A,mm=CAM[room];C=V(C);q0=quat(C,A)
    if way=='in':
        _,L=splitdoor((0,-.75,0),0,3.1,2.2);H=4.8
        box((10,5,.3),(0,-2.8,-.15),concrete((.15,.152,.14),0.,.8),b=0)
        S=V((0,-1.62,1.4));qs=quat(S,(0,5,1.4))
        def pose(f):
            u=f/(n-1);k=sm(0,.52,u);L[0].location.x=-1.36*k;L[1].location.x=1.36*k
            w=sm(.17,1,u);p1=V((0,1.0-.6,1.42));P=S*(1-w)**2+p1*2*w*(1-w)+C*w*w
            cam.location=P;cam.rotation_euler=qs.slerp(q0,sm(.3,1,u)).to_euler();cam.data.lens=24+(mm-24)*w
    else:
        if room=='surface':
            org=V((0,13.75,0));d=V((0,1,0));T=org+V((0,-.87,1.4));qe=quat(T,T+d);p1=V((-.5,4,1.5));p2=V((0,10,1.4))
        else:
            yd=EX[room];org=V((3.3,yd,0));splitdoor(org,-math.pi/2,.4,.3);d=V((1,0,0));T=org+V((-.87,0,1.4));qe=quat(T,T+d)
            p1=C+V((.15,.45,0));p2=T-d*1.1
        def pose(f):
            u=f/(n-1);w=sm(0,1,u) if room!='surface' else sm(-.12,1.0,u)*(1)-sm(-.12,1,0)*(1-u)
            cam.location=C*(1-w)**3+p1*3*w*(1-w)**2+p2*3*w*w*(1-w)+T*w**3
            cam.rotation_euler=q0.slerp(qe,sm(.0,.86,u) if room!='surface' else sm(.05,.8,u)).to_euler();cam.data.lens=24+(mm-24)*(1-w)
    return s,pose
def run(name,frames=None,w=1024,h=576,spp=6,pre='q',th=2):
    s,pose=seg(name);setup(w,h,spp,4);s.cycles.diffuse_bounces=2;cap(4.5);threads(th);s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
    for f in frames if frames is not None else range(SEG[name]):
        out=f'{HERE}/r/{pre}_{name}_{f:03d}.jpg'
        if os.path.exists(out):continue
        open(out,'w').close();pose(f);t=time.time();render(out);print('##',name,f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='t':
        for n in sys.argv[2:]:N0=SEG[n];run(n,[0,N0*2//5,N0*7//10,N0-1],480,270,6,'t')
    else:
        for n in sys.argv[1:]:run(n)
