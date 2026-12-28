"""X profile art: python brand.py logo|banner <scale> <spp>"""
import sys,os
from shots import *
import rooms
from doorlib import vaultdoor,Z
def letters(t,size,loc,m,ex,bev,font='SairaStencilOne',al='CENTER'):
    o=text(t,size,loc,m,font=font,ex=ex,al=al);o.data.bevel_depth=bev;o.data.bevel_resolution=3;return o
def logo(q,spp):
    s=reset();K.cut=False;K.o=V((0,0,0));pv,wh,bars=vaultdoor(0);bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        p=o.matrix_world.translation
        kid=o.parent==wh or o==wh
        if kid or (o.parent==pv and abs(p.x)<.02 and abs(p.z-Z)<.02 and p.y<-.3) or (p.x>1. and abs(abs(p.z-Z)-.518)<.35 and p.x>1.95) or (p.x>1. and abs(abs(p.z-Z)-.518)<.02):bpy.data.objects.remove(o)
    X=(math.pi/2,0,0);dk=paint((.012,.02,.011),.2);gold=flat((1.,.60,.13),.3,1.);br=steel((.62,.42,.17),.25,.05)
    obj(lathe([(0,.5),(1.16,.5),(1.2,.47),(1.22,.3),(1.22,0)],160),(0,0,Z),dk,X)
    obj(lathe([(1.1,.5),(1.12,.56),(1.17,.58),(1.22,.56),(1.25,.48),(1.25,.3)],160),(0,0,Z),br,X)
    b=letters(os.environ.get('G','B'),float(os.environ.get('SZ','3.05')),(0,-.62,Z),gold,.09,.045,os.environ.get('FO','SairaCondensed'));b.data.offset=.055;bpy.context.view_layer.update()
    c=[b.matrix_world@V(v) for v in b.bound_box];b.location.x-=(min(p.x for p in c)+max(p.x for p in c))/2;b.location.z-=(min(p.z for p in c)+max(p.z for p in c))/2-Z
    plane(30,30,(0,.6,Z),flat((.012,.016,.01),.9)).rotation_euler=X
    light('AREA',(-3.2,-4.2,Z+4.4),480,(1,.88,.7),1.1,(0,0,Z));light('AREA',(4.5,-3.,Z-.6),170,(.75,1,.8),1.4,(0,0,Z));light('AREA',(0,-5.2,Z+3.),135,(1,.88,.62),2.6,(0,0,Z));light('AREA',(-4,-1.2,Z-3),150,(1,.25,.08),1.2,(0,0,Z))
    camera((0,-14,Z),(0,0,Z),36*14/3.4);s.view_settings.exposure=.72
    setup(int(1000*q),int(1000*q),spp,6);cap(6);threads(2);render(f'{HERE}/r/logo{os.environ.get("TAG","")}.png')
def banner(q,spp):
    s=reset();K.cut=False;K.ceil=True;K.o=V((0,0,0));D=9.6 if False else 9
    rooms.holewall(26,4.6,D);pv,wh,bars=vaultdoor(D);pv.rotation_euler=(0,0,math.radians(108))
    for b in bars:b.location=(-.26,0,0)
    dm=steel((.26,.27,.25),.4,.45);gm=paint((.05,.08,.04),.5);bm=steel((.62,.42,.17),.28,.1);ch=steel((.7,.71,.7),.16,0.)
    obj(lathe([(0,.10),(.3,.10),(.34,.04),(.62,.04),(.66,.09),(.74,.09),(.78,.03),(1.12,.03),(1.15,.07),(1.27,.07),(1.33,0)],128),(-2.02,.67,0),dm,(-math.pi/2,0,0),pv)
    obj(lathe([(.36,.05),(.6,.05),(.61,.04)],128),(-2.02,.675,0),gm,(-math.pi/2,0,0),pv)
    for i in range(8):
        a=2*math.pi*(i+.5)/8;cyl(.05,.62,(-2.02+.95*math.cos(a),.76,.95*math.sin(a)),ch,par=pv,rot=(0,math.pi/2-a,0),b=.01);cyl(.045,.05,(-2.02+.52*math.cos(a),.74,.52*math.sin(a)),bm,'y',6,.005,pv)
    box((30,14,.3),(0,D-7,-.15),concrete((.15,.152,.14),0.,.8),b=0);box((6,.35,.012),(0,D-1.,.006),hazard(),b=0)
    K.o=VO;reward();K.o=V((0,0,0))
    bone=paint((.62,.57,.42),.32);bone=flat((.88,.82,.62),.45)
    cx=-4.98
    letters('$BUNKER',1.75,(cx,D-.06,3.3),flat((.02,.024,.016),.6),.06,.03);letters('$BUNKER',1.75,(cx,D-.13,3.3),flat((1.,.95,.76),.5),.02,.004)
    tag=emit((1.,.92,.70),.75)
    for i,l in enumerate(('End times are near. Stock your $BUNKER','with essentials; Gold, Silver & USDT.')):letters(l,.47,(cx,D-.03,2.27-i*.46),tag,.008,0,'SairaCondensed')
    light('AREA',(0,D+2.8,1.9),420,(1.,.7,.34),2.6,(0,5,1.7));light('AREA',(0,D+1.5,1.95),130,(1.,.72,.36),2.6,(0,3,1.9))
    for x in(-8.4,-5.2,-2.1):light('SPOT',(x,D-2.2,6.2),290,(1,.86,.64),.1,(x,D,2.3),spot=80,blend=.9)
    light('AREA',(-5,D-7,3.4),75,(1,.93,.82),4,(-5,D,2.4));light('AREA',(5.5,D-5,3),120,(.75,1,.8),2,(2.5,D-1,2))
    for x in(-10.2,2.95):
        beacon((x,D,3.7),e=60)
    c=camera((0,D-12,2.32),(0,D,2.32),36*12/13.2);c.data.shift_x=-3.3/13.2;s.view_settings.exposure=.75
    setup(int(1500*q),int(500*q),spp,4);s.cycles.diffuse_bounces=2;cap(6);threads(2);render(f'{HERE}/r/banner.png')
{'logo':logo,'banner':banner}[sys.argv[1]](float(sys.argv[2]),int(sys.argv[3]))
