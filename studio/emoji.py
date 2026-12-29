"""Telegram video emoji (100x100, 3 s loop, transparent): python emoji.py <outdir> <px> <spp> <frames: a:b:step>  then  python emoji.py pack <outdir>"""
import sys,os,math,glob,subprocess
RATE,NF=30,87
def ss(t,a,b):
    u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def pose(f):
    """f 0..N-1 -> wheel turn, bolts in, door angle, coin size, coin spin, glow, shake"""
    t=f/RATE
    bolt=ss(t,.38,.6)-ss(t,2.55,2.72);wheel=ss(t,.05,.6)*2*math.pi/5*4-ss(t,2.5,2.9)*2*math.pi/5*4
    u=min(1,max(0,(t-.6)/.5));op=1-(1-u)**3*(1+0*u) if u<1 else 1.;op=op+.05*math.sin(math.pi*min(1,max(0,(t-1.05)/.3)));cl=min(1,max(0,(t-2.12)/.42))**2.2
    door=op*(1-cl);v=min(1,max(0,(t-.78)/.5));c1=1.70158;pop=1+(c1+1)*(v-1)**3+c1*(v-1)**2 if v>0 else 0
    coin=pop*(1-ss(t,1.98,2.24));spin=(1-ss(t,.78,1.62))*-2*math.pi;glow=ss(t,.55,.95)*(1-ss(t,2.2,2.5))
    sh=0
    for t0,a in((.6,.022),(2.54,.05)):
        if t>=t0:sh+=a*math.exp(-(t-t0)/.055)*math.cos((t-t0)*70)
    return wheel,bolt,door,coin,spin,glow,sh
def pack(d):
    import numpy as np,cv2
    fs=sorted(glob.glob(d+'/f*.png'));assert len(fs)==NF,len(fs);O=os.path.dirname(os.path.abspath(__file__))+'/../brand/'
    def size(px):
        q=[]
        for f in fs:
            i=cv2.imread(f,-1).astype(np.float32)/255;a=i[...,3:];p=np.dstack([i[...,:3]*a,a]);p=cv2.resize(p,(px,px),interpolation=cv2.INTER_AREA)
            if px<=128:p=np.clip(p+.45*(p-cv2.GaussianBlur(p,(0,0),.8)),0,1)
            a=p[...,3:];c=np.where(a>.004,p[...,:3]/np.maximum(a,.004),0);q.append((np.dstack([np.clip(c,0,1),a])*255+.5).astype(np.uint8))
        return b''.join(x.tobytes() for x in q)
    raw=size(100)
    for crf in range(18,60,3):
        o=O+'telegram-emoji-100x100.webm';subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','100x100','-r',str(RATE),'-i','-','-an','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf',str(crf),'-b:v','0','-deadline','best','-cpu-used','0','-auto-alt-ref','0','-g','90',o],input=raw,check=True)
        if os.path.getsize(o)<=62*1024:break
    print('crf',crf,os.path.getsize(o),'bytes')
if sys.argv[1]=='pack':pack(sys.argv[2]);sys.exit()
from shots import *
import rooms
from doorlib import vaultdoor,Z
def scene(px,spp):
    s=reset();K.cut=False;K.o=V((0,0,0));pv,wh,bars=vaultdoor(0);X=(math.pi/2,0,0);wh.scale=(1.5,1.2,1.5)
    gold=flat((1.,.60,.13),.28,1.);dk=paint((.012,.02,.011),.15);green=paint((.022,.062,.014),.12)
    for o in bpy.data.objects:                                           # small picture: simpler, brighter parts
        if o.parent==wh:o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(gold)
    dark=steel((.13,.135,.125),.4,.1)
    torus(.5,.062,(0,0,0),gold,X,wh,seg=96);cyl(.17,.16,(0,0,0),gold,'y',48,.03,wh)
    for i in range(5):
        a=2*math.pi*i/5+.3;cyl(.043,.5,(.25*math.cos(a),0,.25*math.sin(a)),gold,par=wh,rot=(0,math.pi/2-a,0),b=.005)
    for z in(-.1,):obj(lathe([(0,.0),(.98,.0),(.98,-.02),(0,-.02)],96),(0-2.02,-.05,0),dark,X,pv)
    obj(lathe([(1.58,.13),(1.63,.19),(1.80,.19),(1.84,.13),(2.11,.13),(2.17,.06),(2.17,-.1),(1.58,-.1),(1.58,.13)],128),(0,0,Z),green,X)
    for i in range(16):
        a=2*math.pi*(i+.5)/16;cyl(.075,.09,(1.98*math.cos(a),-.17,Z+1.98*math.sin(a)),gold,'y',24,.02)
    obj(lathe([(1.56,.1),(1.56,-1.5),(0,-1.5)],96),(0,0,Z),flat((.10,.07,.02),.5,.6),X)
    em=N('glow');co=em.t.nodes.new('ShaderNodeTexCoord');vm=em.t.nodes.new('ShaderNodeVectorMath');vm.operation='LENGTH';em.l(co.outputs['Object'],vm.inputs[0])
    glow=em.bsdf(c=(0,0,0),e=em.mix(em.ramp(vm.outputs['Value'],0.,1.6),(1.,.70,.22),(.75,.22,.015)),es=1.,r=.5)
    disc=cyl(1.55,.02,(0,1.3,0),glow,'y',96,0);disc.location=(0,1.3,Z)
    root=bpy.data.objects.new('coin',None);s.collection.objects.link(root);root.location=(0,-.9,Z)
    import mark
    u=3.05/502;plate=paint((.040,.072,.022),.12);rv=steel((.62,.62,.56),.25,0.);P=lambda x,y:((x-248)*u,(263-y)*u)
    for o,hs in mark.PARTS:
        c=bpy.data.curves.new('m','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=.1;c.bevel_depth=.018;c.bevel_resolution=1;c.offset=-.014
        for p in[o]+hs:
            q=c.splines.new('POLY');q.points.add(len(p)-1);q.use_cyclic_u=True
            for pt,(x,y) in zip(q.points,p):pt.co=(*P(x,y),0,1)
        c.materials.append(plate);m=bpy.data.objects.new('m',c);s.collection.objects.link(m);m.rotation_euler=X;m.parent=root
    for x,y in mark.RIVETS:
        a,b=P(x,y);cyl(.062,.32,(a,0,b),rv,'y',20,.03,root)
    light('AREA',(-3.5,-6,Z+5),700,(1,.93,.82),2.2,(0,0,Z));light('AREA',(5,-5,Z+1),200,(.85,1,.85),2.5,(0,0,Z));light('AREA',(0,-8,Z-2),90,(1,.9,.75),4,(0,0,Z))
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
    pl=light('AREA',(0,1.1,Z),1,(1,.66,.25),2.4,(0,-3,Z));cam=camera((.17,-26,Z),(.17,0,Z),36*26/4.95)
    s.view_settings.exposure=.55;s.render.film_transparent=True;setup(px,px,spp,5);s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.image_settings.color_mode='RGBA';cap(5);threads(2)
    return pv,wh,bars,root,pl,glow,cam
d,px,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);a,b,c=map(int,sys.argv[4].split(':'));os.makedirs(d,exist_ok=True)
pv,wh,bars,root,pl,glow,cam=scene(px,spp);bs=[n for n in glow.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength']
for f in range(a,min(b,NF),c):
    if os.path.exists(f'{d}/f{f:03d}.png') and os.path.getsize(f'{d}/f{f:03d}.png')>999:continue
    w,bo,do,co,sp,gl,sh=pose(f);wh.rotation_euler=(0,w,0);pv.rotation_euler=(0,0,math.radians(100)*do)
    for q in bars:q.location=(-.3*bo,0,0)
    root.scale=[max(co,.001)]*3;root.rotation_euler=(0,0,sp);root.location=(0,1.0-1.9*min(1,co),Z);root.hide_render=co<.02
    for ch in root.children_recursive:ch.hide_render=co<.02
    bs.default_value=.05+1.5*gl;pl.data.energy=1+330*gl;k=min(1,do);cam.location.x=.17+.33*k+sh;cam.data.lens=36*26/(4.95+.9*k);cam.location.z=Z+sh*.6;render(f'{d}/f{f:03d}.png')
