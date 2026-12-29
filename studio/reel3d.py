"""3D shots for the reel (reel.py puts them together). python reel3d.py <shot> <outdir> <w> <spp> a:b:step"""
import sys,os,math,random
from shots import *
import rooms,mark
from doorlib import vaultdoor,Z
X=(math.pi/2,0,0);CO=bpy.context
cl=lambda x:max(0.,min(1.,x));ease=lambda x:cl(x)**2*(3-2*cl(x));out=lambda x,p=3:1-(1-cl(x))**p;inn=lambda x,p=3:cl(x)**p
def look(cam,p,t,roll=0):
    cam.location=p;q=(V(t)-V(p)).to_track_quat('-Z','Y');cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def go(w,h,spp,b=4,alpha=False,exp=.6,view='AgX',blur=0):
    s=CO.scene;setup(w,h,spp,b);cap(5);threads(int(os.environ.get('TH','2')));s.view_settings.exposure=exp
    if alpha:s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
    if view!='AgX':s.view_settings.view_transform=view;s.view_settings.look='None'
    if blur:s.render.use_motion_blur=True;s.render.motion_blur_shutter=blur
def world(v,c=(1,1,1)):
    b=CO.scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=v
def softbox(loc,aim,sx,sy,e,c=(1,1,1)):
    o=light('AREA',loc,e,c,sx,aim,sy);return o
# ---- spinning assets, 48 frame loops, transparent -------------------------------------------------
def asset(kind,w,spp):
    s=reset();K.cut=False;K.o=V((0,0,0));e=bpy.data.objects.new('e',None);s.collection.objects.link(e)
    tilt=bpy.data.objects.new('t',None);s.collection.objects.link(tilt);tilt.rotation_euler=(math.radians(24),math.radians(-16),0);e.parent=tilt
    if kind=='usdt':
        o=coin((0,0,0),.15,(math.pi/2,0,0),e)
    else:
        o=obj(barm(),(0,0,-.0),precious(kind),(0,0,0),e)
        m=flat({'gold':(.42,.17,.015),'silver':(.16,.175,.19)}[kind],.35,1.)
        for t,sz,x,z in(('BUNKER',.062,0,-.002),):
            a=text(t,sz,(x,z,.0372),m,rot=(0,0,0),font='SairaStencilOne',ex=.0012,par=e)
        text({'gold':'Au','silver':'Ag'}[kind],.05,(0,0,-.0372),m,rot=(math.pi,0,0),ex=.0012,par=e)
    cam=camera((0,-2.2,0),(0,0,0),36*2.2/.47)
    world(.2,(1,.95,.88))
    softbox((-.9,-1.1,1.2),(0,0,0),.5,1.6,34,(1,.95,.86));softbox((1.3,-.5,.35),(0,0,0),.16,1.6,20,(1,1,1));softbox((-1.2,-.2,-.5),(0,0,0),.25,1.3,14,(1,.75,.45) if kind!='usdt' else (.6,1,.85));softbox((0,.9,1.3),(0,0,0),1.5,.35,30);softbox((.2,-1.9,-.9),(0,0,0),1.3,.35,7)
    go(w,w,spp,5,True,-.25,'Standard')
    def f(i):
        a=2*math.pi*i/48;e.rotation_euler=(0,0,a) if kind=='usdt' else (a,0,.35*math.sin(a))
    return f
# ---- the vault: 96 frames. 0-47 macro wheel and bolts, 48-95 the door opens and the camera dives in ---------------
def vault(w,spp):
    s=reset();K.cut=False;K.ceil=False;K.o=V((0,0,0));rooms.holewall(26,8,0);pv,wh,bars=vaultdoor(0)
    box((30,14,.3),(0,-7,-.15),concrete((.12,.122,.11),0.,1.),b=0)
    g=[light('AREA',(0,2.2,Z+.9),1,(1,.68,.28),2.4,(0,-4,Z-1)),light('SPOT',(0,3.5,Z+.3),1,(1,.7,.32),.4,(0,-5,Z-.6),spot=70)]
    K.ceil=True;K.o=V((0,.6,0));rooms.reward();K.o=V((0,0,0));K.ceil=False
    light('AREA',(-4.5,-5.5,Z+4),300,(1,.85,.65),1.2,(0,0,Z));light('AREA',(5.5,-3,Z+.5),190,(1,.07,.02),1.2,(1,0,Z));light('AREA',(-5.5,-1.6,Z-1.2),130,(1,.07,.02),1.,(-1,0,Z));light('AREA',(1,-7,Z+5),90,(.8,1,.8),3,(0,0,Z))
    cam=camera((0,-6,Z),(0,0,Z),28);world(.02);go(w,w*9//16,spp,4,exp=.7,blur=.5)
    p0=pv.location.copy()
    def pose(i):
        t=i/48
        wh.rotation_euler=(0,-6.5*out(min(t,1)/1.,2.2),0)
        ret=sum((.26/3)*out((i-k)/4,3) for k in(24,30,36));
        for b in bars:b.location=(-ret,0,0)
        o=out((i-48)/30,3) if i>48 else 0;pv.rotation_euler=(0,0,math.radians(118)*o);pv.location=p0+V((0,-.12*out((i-44)/5),0))
        k=cl((i-46)/18);g[0].data.energy=1+300*k;g[1].data.energy=1+1500*k
        if i<24:u=i/24;look(cam,V((.9-.7*ease(u),-1.55-.55*u,Z-.55+.5*u)),V((-.05,-.6,Z)),.5-.45*ease(u));cam.data.lens=24
        elif i<48:u=(i-24)/24;look(cam,V((-1.5+.25*u,-2.0-.35*u,Z+1.25)),V((-.55,-.2,Z+.55)),-.35+.1*u);cam.data.lens=26
        else:
            u=(i-48)/48;y=-6.2+.3*out(u*3)+9.4*inn((u-.22)/.78,2.6);look(cam,V((-.75*(1-ease(u*1.4)),y,Z-.55*(1-ease(u*1.4)))),V((0,max(3,y+3),Z)) if u>.6 else V((0,3*ease(u/.6),Z)),.06*(1-u));cam.data.lens=24
    def f(i):
        pose(i)
        if s.render.use_motion_blur:                              # keyed so that the blur sees the movement
            for j in(i-1,i,i+1):
                if (j<24)!=(i<24) or (j<48)!=(i<48):continue
                pose(j);s.frame_set(i) if 0 else None
                for o in[cam,pv,wh]:o.keyframe_insert('location',frame=j);o.keyframe_insert('rotation_euler',frame=j)
            s.frame_set(i)
            pose(i) if 0 else None
    return f
# ---- the plate logo: 96 frames. plates land at 0,12,24,36; rivets 48..; then rest --------------------------------
def logo(w,spp):
    s=reset();K.cut=False;K.ceil=False;K.o=V((0,0,0));u=3.4/502;P=lambda x,y:((x-248)*u,(263-y)*u)
    wall=plane(26,14,(0,0,0),concrete((.13,.135,.118),0.,.35));plate=paint((.070,.092,.050),.62);rv=steel((.55,.55,.5),.28,.25)
    parts=[]
    for k,(o,hs) in enumerate(mark.PARTS):
        c=bpy.data.curves.new('m','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=.075;c.bevel_depth=.016;c.bevel_resolution=2;c.offset=-.012
        for p in[o]+hs:
            q=c.splines.new('POLY');q.points.add(len(p)-1);q.use_cyclic_u=True
            for pt,(x,y) in zip(q.points,p):pt.co=(*P(x,y),0,1)
        c.materials.append(plate);m=bpy.data.objects.new('m',c);s.collection.objects.link(m);m.rotation_euler=X;m.location=(0,-.13,0);parts.append(m)
    riv=[]
    for x,y in sorted(mark.RIVETS,key=lambda p:p[0]+p[1]*.35):
        a,b=P(x,y);riv.append(cyl(.058,.07,(a,-.25,b),rv,'y',24,.026))
    key=light('AREA',(-4.2,-4.6,4.6),520,(1,.9,.72),.8,(0,0,0));light('AREA',(5,-3,-1.2),120,(1,.10,.03),1.2,(0,0,0));light('AREA',(-5.5,-1.1,-2.2),90,(1,.10,.03),.9,(0,0,-.4));light('AREA',(3.5,-5.5,4),80,(.75,1,.8),2.4,(0,0,0));light('AREA',(0,-1.6,4.4),110,(1,.8,.5),3.,(0,0,0),.4)
    cam=camera((0,-9,0),(0,0,0),40);world(.03);go(w,w*9//16,spp,4,exp=.75,blur=.5)
    order=[1,2,3,0];dirs=[(2.6,-5.5,1.2),(-2.2,-5.5,1.6),(0,-6,-2.4),(-4.5,-4.5,0)]
    def pose(i):
        for n,k in enumerate(order):
            t=cl((i-(n*12-7))/7);v=1-t**2.4;d=dirs[n];hit=i-n*12;j=.03*math.exp(-hit/2.5)*math.cos(hit*2.2) if hit>=0 else 0
            parts[k].location=V((d[0]*v,-.13+d[1]*v-abs(j),d[2]*v));parts[k].rotation_euler=(math.pi/2+1.3*v*(-1)**n,.9*v,1.1*v*(-1)**k);parts[k].hide_render=t<=0
        for n,r in enumerate(riv):
            t=cl((i-(44+n*1.0-4))/4);r.location.y=-.25-3.2*(1-t**2);r.hide_render=t<=0
        a=ease(i/84);sh=sum(.05*math.exp(-(i-h)/3)*math.sin((i-h)*2.6+h) for h in(0,12,24,36) if i>=h)
        look(cam,V((-4.6*(1-a)+sh,-5.6-3.6*a,-2.2*(1-a)+sh*.6)),V((-.6*(1-a),0,.1*(1-a))),.16*(1-a));cam.data.lens=34+6*a
    if w>2000:cam.data.lens=40/1.5;wide=1
    def f(i):
        if w>2000:
            pose(i);cam.data.lens=40/1.5;s.render.use_motion_blur=False;return
        for j in(i-1,i,i+1):
            pose(j)
            for o in[cam]+parts+riv:o.keyframe_insert('location',frame=j);o.keyframe_insert('rotation_euler',frame=j)
        pose(i);h=[(o,o.hide_render) for o in parts+riv];s.frame_set(i)
        for o,q in h:o.hide_render=q
    return f
n,d,w,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);a,b,c=map(int,sys.argv[5].split(':'));os.makedirs(d,exist_ok=True)
f={'vault':vault,'logo':logo}.get(n);f=f(w,spp) if f else asset(n,w,spp)
import time
for i in range(a,b,c):
    p=f'{d}/{n}{i:03d}.png'
    if os.path.exists(p) and os.path.getsize(p)>999:continue
    t=time.time();f(i);render(p);print('##',n,i,round(time.time()-t,1),flush=True)
