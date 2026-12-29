"""3D plates for the film posters, portrait 4:5. python poster3d.py <outdir> <width> <spp> <shot ...>   (shots: closed ajar inside wheel gold silver usdt trio)"""
import sys,os,math,time
from shots import *
import rooms
from doorlib import vaultdoor,Z
CO=bpy.context;X=(math.pi/2,0,0)
def look(cam,t,roll=0):
    q=(V(t)-cam.location).to_track_quat('-Z','Y');cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler()
def base(room=False,turn=0,ret=0,red=1.,key=1.,glow=0.,wheel=20):
    s=reset();K.cut=False;K.ceil=False;K.o=V((0,0,0));rooms.holewall(26,9,0);pv,wh,bars=vaultdoor(0);box((30,16,.3),(0,-8,-.15),concrete((.12,.122,.11),0.,1.),b=0)
    if room:K.ceil=True;K.o=V((0,.6,0));rooms.reward();K.o=V((0,0,0));K.ceil=False
    if glow:
        light('AREA',(0,2.2,Z+.9),300*glow,(1,.68,.28),2.4,(0,-4,Z-1));light('SPOT',(0,3.5,Z+.3),1500*glow,(1,.7,.32),.4,(0,-5,Z-.6),spot=70)
    light('AREA',(-4.5,-5.5,Z+4),300*key,(1,.85,.65),1.2,(0,0,Z));light('AREA',(5.5,-3,Z+.5),190*red,(1,.07,.02),1.2,(1,0,Z));light('AREA',(-5.5,-1.6,Z-1.2),130*red,(1,.07,.02),1.,(-1,0,Z));light('AREA',(1,-7,Z+5),90*key,(.8,1,.8),3,(0,0,Z))
    wh.rotation_euler=(0,math.radians(wheel),0);pv.rotation_euler=(0,0,math.radians(turn));pv.location+=V((0,-.12 if turn else 0,0))
    for b in bars:b.location=(-ret,0,0)
    CO.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.02
HR=[]
def hero(kind,loc,rot,s=1.):
    """an oversized engraved bar, or the coin"""
    e=bpy.data.objects.new('h',None);CO.scene.collection.objects.link(e);e.location=loc;e.rotation_euler=[math.radians(a) for a in rot];e.scale=(s,s,s);HR.append(e)
    if kind=='usdt':coin((0,0,0),.15,(math.pi/2,0,0),e);return e
    obj(barm(),(0,0,0),precious(kind),(0,0,0),e);m=flat({'gold':(.42,.17,.015),'silver':(.16,.175,.19)}[kind],.35,1.);text('BUNKER',.062,(0,-.002,.0372),m,rot=(0,0,0),ex=.0012,par=e);return e
def heap(kind,x,y,n=7,rows=6):
    if kind=='usdt':
        for i,(a,b,h) in enumerate(((-.46,.1,7),(-.24,-.1,12),(0,.12,18),(.24,-.08,13),(.46,.12,8),(-.38,-.32,5),(-.13,-.36,8),(.13,-.34,6),(.37,-.3,4),(-.6,-.12,3),(.6,-.14,4),(-.28,.3,14),(.28,.3,12))):coinstack((x+a,y+b,0),h,.105)
        for a,b in((-.62,-.5),(-.2,-.62),(.3,-.6),(.62,-.46)):coin((x+a,y+b,.016),.105,(0,0,a*9))
    else:
        pyramid(kind,(x,y,0),n,rows)
        for a,b,r in((-.62,-.72,.5),(.58,-.78,-.7),(.02,-.98,.12),(-.78,-.2,1.3),(.80,-.15,1.7)):bar(kind,(x+a,y+b,.0385),r)
def studio(k=1.,x=0,tint=(1,.93,.8)):
    """light for the things in front of the door"""
    light('AREA',(x-1.5,-5.3,2.6),46*k,tint,.8,(x,-3.4,.8),1.4);light('AREA',(x+1.9,-4.0,1.7),40*k,(1,1,1),.25,(x,-3.4,.8),1.6);light('AREA',(x-1.9,-2.7,1.1),34*k,(1,.45,.16),.3,(x,-3.4,.8),1.4);light('AREA',(x,-2.0,2.9),50*k,(1,.95,.85),1.6,(x,-3.4,.7),.4);light('AREA',(x+.1,-5.8,.15),9*k,tint,1.4,(x,-3.4,.6),.3)
def cam(loc,aim,mm,roll=0,focus=None,f=2.8):
    c=camera(loc,aim,mm);look(c,aim,roll)
    if focus is not None:c.data.dof.use_dof=True;c.data.dof.focus_distance=(V(focus)-V(loc)).length;c.data.dof.aperture_fstop=f
    return c
def closed():base(red=1.2,key=.5);cam((0,-8.4,1.72),(0,0,2.02),43);heap('gold',-1.3,-1.6,6,5);heap('silver',1.35,-1.6,6,5);heap('usdt',.0,-1.75);light('AREA',(0,-5.5,2.6),70,(1,.9,.72),3,(0,-1.7,.2),.6);return .75
def ajar():base(True,34,.26,red=.9,key=.28,glow=2.1);cam((-1.5,-7.2,1.5),(.1,0,2.15),42,-.03);return .7
def inside():base(True,118,.26,red=.7,key=.28,glow=.6);cam((0,-5.0,1.8),(0,3,1.95),33);return .75
def wheel():base(red=1.7,key=.6,wheel=48);cam((1.05,-2.5,Z-.75),(-.1,-.5,Z+.12),30,.28);return .8
def gold():base(red=.8,key=.16);heap('gold',0,-3.3);hero('gold',(0,-3.75,1.05),(62,-24,14),3.1);studio(1.);cam((0,-6.5,.62),(0,-3.4,.92),47,focus=(0,-4.0,1.),f=.35);return .3
def silver():base(red=.45,key=.16);heap('silver',0,-3.3);hero('silver',(0,-3.75,1.05),(66,22,-16),3.1);studio(.85,tint=(.86,.94,1));cam((0,-6.5,.62),(0,-3.4,.92),47,focus=(0,-4.0,1.),f=.35);return .2
def usdt():base(red=.6,key=.16);heap('usdt',0,-3.5);hero('usdt',(0,-3.75,1.12),(-6,0,24),3.2);studio(1.15,tint=(.86,1,.94));cam((0,-6.5,.62),(0,-3.4,.92),47,focus=(0,-3.9,1.),f=.35);return .45
def trio():
    base(red=1.1,key=.2);heap('gold',-1.0,-3.0,5,4);heap('silver',1.0,-3.0,5,4);heap('usdt',0,-3.1)
    hero('gold',(-.53,-3.7,.93),(64,-40,20),1.9);hero('silver',(.53,-3.7,.93),(64,40,-20),1.9);hero('usdt',(0,-3.75,1.5),(-8,0,24),2.3);studio(1.05);cam((0,-6.8,.7),(0,-3.4,1.05),44,focus=(0,-3.9,1.),f=.5);return .35
def matte(p):
    """alpha of the floating pieces, so type can sit behind them"""
    if not HR:return
    s=CO.scene;keep=set(HR)|{c for h in HR for c in h.children_recursive}
    for ob in s.objects:
        if ob.type not in('CAMERA','LIGHT') and ob not in keep:ob.hide_render=True
    s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.cycles.samples=24;s.cycles.max_bounces=0;render(p)
if __name__=='__main__':
    o,w,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);os.makedirs(o,exist_ok=True)
    for n in sys.argv[4:]:
        t=time.time();HR.clear();e=globals()[n]();setup(w,w*5//4,spp,5);cap(6);threads(int(os.environ.get('TH','4')));CO.scene.view_settings.exposure=e;render(f'{o}/{n}.png');matte(f'{o}/{n}_m.png');print('##',n,round(time.time()-t),'s',flush=True)
