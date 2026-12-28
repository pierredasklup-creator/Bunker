from kit import *
from kit import _m,_me
from doorlib import *
SC=ROOT+'scr/'
W8=(.85,1.,.86);WARM=(1.,.66,.33)
def holewall(W,H,y,hole=2.1,th=.6):
    c=concrete((.23,.235,.215),1.25)
    n=12
    bm=bmesh.new();seg=64
    outer=[];inner=[]
    for i in range(seg):
        a=2*math.pi*i/seg;d=V((math.cos(a),math.sin(a)));t=min((W/2)/abs(d.x) if abs(d.x)>1e-6 else 1e9,((H-Z) if d.y>0 else Z)/abs(d.y) if abs(d.y)>1e-6 else 1e9)
        outer.append((d.x*t,d.y*t));inner.append((d.x*hole,d.y*min(hole,1e9)))
    # corners snapped
    for cx,cz in((W/2,H-Z),(-W/2,H-Z),(-W/2,-Z),(W/2,-Z)):
        j=min(range(seg),key=lambda i:(outer[i][0]-cx)**2+(outer[i][1]-cz)**2);outer[j]=(cx,cz)
    inner=[(x,max(z,-Z+.002)) for x,z in inner]
    vs=[[bm.verts.new((x,yy,z+Z)) for x,z in L] for yy in(y,y+th) for L in(outer,inner)]
    for i in range(seg):
        j=(i+1)%seg
        for q in((vs[0][i],vs[0][j],vs[1][j],vs[1][i]),(vs[2][i],vs[3][i],vs[3][j],vs[2][j]),(vs[1][i],vs[1][j],vs[3][j],vs[3][i])):
            try:bm.faces.new(q)
            except Exception:pass
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);obj(fin(bm),(0,0,0),c)
def airlock(D=9,full=True):
    """vault wall at y=D"""
    H=4.6;shell(8,D,H,back=False,wains=1.3)
    global door
    if K.cut:
        box((8,.3,2.3),(0,D+.15,1.15),concrete((.23,.235,.215),1.1))
    else:holewall(8.6,H,D)
    door=vaultdoor(D)
    ye=stencil((.62,.6,.5))
    if not K.cut:
        text('REWARD VAULT',.36,(0,D-.012,Z+2.36),ye);text('01',1.0,(-3.2,D-.012,2.9),ye)
        text('AUTHORISED\nHOLDERS ONLY',.17,(-3.2,D-.012,2.2),ye)
    # floor hazard + rails
    box((4.6,.35,.012),(0,D-1.0,.006),hazard(),b=0)
    for x in(-3.95,3.95):box((.12,D,.1),(x,D/2,.05),paint((.05,.06,.04),.6))
    # floor grate channel
    for x in(-1.25,1.25):box((.07,D,.03),(x,D/2,.012),steel((.3,.3,.28),.4,.7),b=.004)
    # pipes
    pm=paint((.05,.075,.042),.6);ru=paint((.16,.05,.02),.9);sm=steel((.33,.34,.32),.4,.6)
    top=2.2 if K.cut else 3.9
    for x,z,r,m in((-3.75,top,.11,pm),(-3.72,top-.3,.06,ru),(-3.75,top-.5,.045,sm),(3.75,top,.13,sm),(3.72,top-.32,.055,pm)):
        pipe([(x,-.5,z),(x,D-.35,z),(x,D-.35,.0 if r<.1 else z*.55),(x,D-.35,0)],r,m)
        for y in range(1,int(D),2):torus(r+.012,.018,(x,y,z),sm,(math.pi/2,0,0),seg=24,rs=8)
    # wheel valve + electrical box
    for y in(D-2.6,D-4.6):
        torus(.17,.018,(-3.55,y,1.55),paint((.35,.03,.015),.6),(0,math.pi/2,0));pipe([(-3.9,y,1.55),(-3.53,y,1.55)],.025,sm);pipe([(-3.55,y-.17,1.55),(-3.55,y+.17,1.55)],.012,sm);pipe([(-3.55,y,1.38),(-3.55,y,1.72)],.012,sm)
    box((.22,.8,1.1),(3.85,D-1.7,1.6),paint((.09,.1,.075),.6),b=.02);box((.02,.24,.18),(3.73,D-1.7,1.85),flat((.02,.02,.02),.2));cyl(.03,.03,(3.73,D-1.9,1.5),emit((.1,1,.25),6),'x',16);cyl(.03,.03,(3.73,D-1.55,1.5),emit((1,.25,.03),5),'x',16)
    # clutter
    crate((3.2,D-3.6,0),(.95,.6,.5),.12+math.pi/2,'');crate((3.25,D-3.6,.5),(.8,.5,.4),math.pi/2-.1,'');crate((3.05,D-4.9,0),(.8,.55,.45),math.pi/2+.2)
    for i,(x,y) in enumerate(((-3.35,D-1.05),(-3.3,D-1.75),(-2.72,D-.75))):
        cyl(.29,.88,(x,y,.44),paint([(.05,.075,.04),(.2,.07,.02),(.05,.075,.04)][i],.8),seg=64,b=.02)
        for z in(.02,.3,.6,.87):torus(.292,.014,(x,y,z),paint((.05,.06,.04),.8),seg=48,rs=8)
    # lights
    if not K.cut:
        for y in(D-6.3,D-2.6):striplight((0,y,H-.36),1.8,W8,70)
        for x in(-2.5,2.5):
            cyl(.13,.2,(x,D-.35,4.1),paint((.05,.06,.04),.6),r2=.06);cyl(.1,.01,(x,D-.35,3.995),emit(WARM,25),b=0);pipe([(x,D,4.3),(x,D-.35,4.3),(x,D-.35,4.15)],.02,sm)
            light('SPOT',(x,D-1.0,4.3),260,WARM,.06,(x*.25,D,1.6),spot=95,blend=.7)
        for x in(-2.55,2.55):beacon((x,D,3.45),e=55)
def reward(full=True,D=8,plinth=True):
    """entrance y=0"""
    H=3.6;shell(8,D,H,wains=0,back=True)
    # deposit boxes on back wall
    bm=steel((.36,.37,.34),.3,.2);bd=steel((.5,.38,.18),.3,.1)
    hh=2 if K.cut else 3.2;rows=5 if K.cut else 8;cols=14
    for i in range(cols):
        for j in range(rows):
            x=(i-(cols-1)/2)*.5;z=.25+j*.4
            box((.485,.06,.385),(x,D-.04,z),bm,b=.012)
            cyl(.028,.02,(x+.13,D-.08,z),bd,'y',20,.004);box((.12,.008,.05),(x-.08,D-.073,z+.07),bd,b=.002)
    g=[('gold',-3.55,math.pi/2),('silver',3.55,-math.pi/2)]
    for kind,x,rz in g:
        for y in(1.6,3.7,5.8):
            if kind=='silver' and y==1.6 and not K.cut:continue
            if kind=='silver' and y==3.7 and not K.cut:y=3.88
            e=shelf((x,y,0),rz,1.9,.6,1.9 if K.cut else 2.45,4)
            HH=1.9 if K.cut else 2.45
            for lv in range(4):
                z=.14+lv*(HH-.16)/3
                if lv==3 and not K.cut and R.random()<.4:continue
                for q in(-.6,0,.6):
                    p=local(e,(q,0,0));nz=R.choice((2,3,4,4))
                    for k in range(nz):
                        for j in range(4):
                            if k==nz-1 and R.random()<.35:continue
                            px=local(e,(q+(j-1.5)*.137,R.uniform(-.015,.015),0));bar(kind,(px[0],px[1],z+.0385+k*.0765),rz+math.pi/2+R.uniform(-.02,.02))
                if not K.cut and lv<3:
                    zz=z+(HH-.16)/3-.06;p=local(e,(0,-.25,0));light('AREA',(p[0],p[1],zz),11,WARM if kind=='gold' else (.85,.95,1.),1.8,(p[0]+(-.15 if x<0 else .15),p[1],0),.04) .rotation_euler=(0,0,math.pi/2)
    if plinth:
        cm=concrete((.2,.205,.19));ed=steel((.5,.38,.18),.3,.1)
        for x,w in((-1.35,1.15),(0,1.05),(1.35,1.15)):
            box((w,1.7,.42),(x,D-2.4,.21),cm,b=.02);box((w+.03,1.73,.03),(x,D-2.4,.41),ed if x<0 else teal(1) if x==0 else steel((.7,.71,.7),.16,0.),b=.005)
        pyramid('gold',(-1.35,D-2.4,.425),7,6);pyramid('silver',(1.35,D-2.4,.425),7,6)
        for i,(x,y,n) in enumerate(((-.36,0,9),(-.12,-.12,14),(.14,-.05,11),(.37,.05,7),(-.25,.25,16),(.02,.2,19),(.28,.28,13),(-.38,-.36,4),(-.1,-.42,6),(.16,-.38,3),(.4,-.3,5))):coinstack((x,D-2.6+y,.425),n,.105)
        coin((0,D-1.75,1.17),.5,(math.pi/2,0,0))
        for x in(-.3,.3):box((.05,.3,.5),(x,D-1.75,.65),steel(),b=.01)
    if not K.cut:
        for x in(-1.35,0,1.35):
            cyl(.09,.16,(x,D-3.4,H-.4),paint((.04,.045,.035),.4),r2=.07);cyl(.075,.01,(x,D-3.4,H-.485),emit((1,.85,.6),30),b=0)
            light('SPOT',(x,D-3.5,H-.5),190,(1.,.8,.52) if x<0 else (.8,1.,.92) if x==0 else (.93,.96,1.),.05,(x,D-2.3,.6),spot=62,blend=.8)
        light('AREA',(0,1.6,H-.4),45,(1.,.8,.5),2.5,(0,3,0),.4)
        light('AREA',(0,D-.6,H-.35),35,(1.,.82,.55),6,(0,D,1.5),.2)
def bench(x,y,W=2.6,D=.8,H=.88,m=None):
    m=m or steel((.38,.39,.37),.32,.35);box((W,D,.05),(x,y,H-.025),m,b=.008)
    p=paint((.05,.07,.042),.6)
    for a in(-1,1):
        for b in(-1,1):box((.06,.06,H-.05),(x+a*(W/2-.08),y+b*(D/2-.08),(H-.05)/2),p,b=.005)
    box((W-.2,D-.1,.025),(x,y,.25),p,b=.005)
def crt(loc,img,rz=0,s=.5,e=3.,tilt=0,body=(.12,.125,.1)):
    k=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(k);k.location=V(loc)+K.o;k.rotation_euler=(tilt,0,rz);h=s*.78
    box((s,.1,h),(0,.05,h/2),paint(body,.25),par=k,b=.03,seg=3);box((s*.8,s*.62,h*.8),(0,.1+s*.3,h/2),paint(body,.25),par=k,b=.05)
    bm=bmesh.new();n=12;gv=[]
    uv=None
    for j in range(n+1):
        for i in range(n+1):
            u,v=i/n*2-1,j/n*2-1;gv.append(bm.verts.new((u*s*.41,-.012-.028*(1-(u*u+v*v)/2)*1,h*.54+v*h*.38)))
    l=bm.loops.layers.uv.new('UVMap')
    for j in range(n):
        for i in range(n):
            f=bm.faces.new((gv[j*(n+1)+i],gv[j*(n+1)+i+1],gv[(j+1)*(n+1)+i+1],gv[(j+1)*(n+1)+i]))
            for lp,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):lp[l].uv=(a/n,b/n)
    key=('scr',img,e)
    if key not in _m:_m[key]=screen(SC+img+'.png',e)
    obj(fin(bm),(0,0,0),_m[key],par=k)
    for i in range(3):cyl(.011,.02,(s*(.25+i*.07),-.005,h*.07),flat((.03,.03,.03),.4),'y',12,.002,k)
    return k
def lab(D=7):
    H=3.4;shell(8,D,H)
    pts=[(-1.55,'gold'),(0,'coin'),(1.55,'silver')]
    for x,k in pts:
        y=4.1
        cyl(.52,.16,(x,y,.08),paint((.05,.06,.04),.6),b=.02);cyl(.42,.72,(x,y,.5),paint((.06,.09,.05),.5),b=.02);cyl(.47,.08,(x,y,.9),steel((.5,.5,.47),.25,.1),b=.015)
        torus(.4,.012,(x,y,.945),emit({'gold':(1,.6,.15),'coin':(.1,1,.6),'silver':(.8,.92,1)}[k],10))
        if not K.cut:
            bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=False,segments=96,radius1=.4,radius2=.4,depth=1.15);g=obj(fin(bm),(x,y,1.52),thin())
        cyl(.45,.1,(x,y,2.14),steel((.5,.5,.47),.25,.1),b=.015);cyl(.3,.12,(x,y,2.24),paint((.06,.09,.05),.5),b=.015)
        pipe([(x,y,2.3),(x,y,H-.2 if not K.cut else 2.4)],.07,steel((.3,.31,.29),.4,.5));pipe([(x+.2,y,2.28),(x+.2,y,H if not K.cut else 2.4)],.025,flat((.02,.02,.02),.5))
        if k=='coin':coin((x,y,1.5),.27,(math.pi/2,0,.25))
        else:
            o=obj(barm(1.5),(x,y,1.5),precious(k),(.5,.35,.5))
        light('AREA',(x,y,.97),9,{'gold':(1,.75,.4),'coin':(.5,1,.8),'silver':(.88,.95,1)}[k],.55,(x,y,3));light('SPOT',(x,y,2.07),26,{'gold':(1,.8,.5),'coin':(.6,1,.85),'silver':(.92,.96,1)}[k],.1,(x,y,0),spot=70)
    # connecting cables on floor
    for x,_ in pts:pipe([(x,4.6,.03),(x+.2,5.3,.03),(x*.5,5.9,.03),(x*.5,6.4,.03)],.03,flat((.02,.02,.018),.5))
    bench(-2.75,6.4,2.1);bench(2.75,6.4,2.1);bench(0,6.4,2.4)
    crt((-3.2,6.35,.88),'chart',.1,.55);crt((-2.4,6.4,.88),'wave',-.1,.45);crt((2.6,6.35,.88),'chart',-.12,.55);crt((0,6.35,.88),'eye',0,.6)
    for i in range(9):
        x=R.choice((3.2,3.35,3.5,1.95,2.05));cyl(R.uniform(.03,.06),R.uniform(.12,.3),(x+R.uniform(-.1,.2),6.2+R.uniform(-.15,.2),.98),glass(),b=.005,seg=24)
    # blueprint board
    if not K.cut:
        box((4.4,.05,1.25),(0,6.96,2.3),paint((.05,.06,.045),.5));
        n=('bp',)
        _m[n]=_m.get(n) or imgmat(SC+'blueprint.png');plane(4.2,1.12,(0,6.925,2.3),_m[n]);light('AREA',(0,6.55,3.05),14,W8,3.6,(0,7,2.2),.1)
    for x,z in((-3.8,2.9),(-3.8,2.6),(3.8,2.8)):
        if not K.cut:pipe([(x,0,z),(x,6.7,z),(x,6.7,0)],.07,steel((.3,.31,.29),.4,.6))
    crate((-3.3,3.6,0),rz=1.4);crate((3.3,3.2,0),rz=1.7);crate((3.3,3.25,.42),(.6,.4,.3),rz=1.4)
    cyl(.2,1.3,(-3.6,4.9,.65),paint((.35,.33,.28),.5),b=.08);cyl(.2,1.3,(-3.6,5.35,.65),paint((.08,.12,.06),.5),b=.08);cyl(.2,1.3,(3.6,5.1,.65),paint((.35,.05,.03),.5),b=.08)
    striplight((-2.2,2.3,H-.33),1.5,W8,26);striplight((2.2,2.3,H-.33),1.5,W8,26);striplight((0,5.4,H-.33),1.5,W8,14)
    if not K.cut:beacon((-3.4,6.99,2.75),e=30);beacon((3.4,6.99,2.75),e=30)
@mat
def thin():
    n=N('thin');t=n.t.nodes.new('ShaderNodeBsdfTransparent');g=n.t.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03
    f=n.t.nodes.new('ShaderNodeLayerWeight');f.inputs[0].default_value=.25;m=n.t.nodes.new('ShaderNodeMixShader');q=n.math('MULTIPLY',f.outputs[1],.5)
    n.l(q,m.inputs[0]);n.l(t.outputs[0],m.inputs[1]);n.l(g.outputs[0],m.inputs[2]);n.l(m.outputs[0],n.out.inputs[0]);t.inputs[0].default_value=(.93,.98,.95,1);return n.m
def imgmat(p,r=.75,e=0.):
    n=N('img');t=n.t.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);n.l(n.tc.outputs['UV'],t.inputs[0]);return n.bsdf(c=t.outputs[0],r=r) if not e else n.bsdf(c=t.outputs[0],r=r,e=t.outputs[0],es=e)
def plane(w,h,loc,m,rot=(math.pi/2,0,0),par=None):
    bm=bmesh.new();v=[bm.verts.new((x*w/2,y*h/2,0)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];f=bm.faces.new(v);l=bm.loops.layers.uv.new('UVMap')
    for lp,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):lp[l].uv=q
    return obj(fin(bm,False),loc,m,rot,par)
def desk(D=7):
    H=3.4;shell(8,D,H)
    # monitor wall
    fr=paint((.05,.065,.042),.5);top=2.2 if K.cut else 3.0
    box((6.4,.7,.9),(0,D-.45,.45),fr,b=.02)
    names=['chart','map','wave','pending','eye','chart','rows','wave','map','rows','chart','pending']
    i=0
    for r in range(1 if K.cut else 3):
        for c in range(7):
            s=.8;crt(((c-3)*.86,D-.78+.0,.95+r*.67),names[(i*5+c+r*3)%12] if not(r==1 and c==3) else 'pending',0,s,3.2,body=(.07,.08,.06));i+=1
    # console
    y=4.0
    for x,rz in((-2.05,.42),(0,0),(2.05,-.42)):
        k=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(k);k.location=V((x,y-(0 if x==0 else .4),0))+K.o;k.rotation_euler=(0,0,rz+math.pi if 0 else rz)
        g=paint((.07,.1,.055),.45);box((2.0,.75,.72),(0,.1,.36),g,par=k,b=.03);t=box((2.0,.8,.07),(0,0,.82),steel((.17,.18,.16),.4,.2),(.28,0,0),par=k,b=.015)
        box((2.0,.12,.42),(0,.42,1.05),g,(.0,0,0),par=k,b=.02)
        for a in range(15):
            for b in range(4):
                q=R.random();col=[(.03,.03,.028),(.03,.03,.028),(.35,.33,.27)][R.randrange(3)]
                m=emit((1,.35,.04),4) if q<.09 else emit((.1,1,.3),4) if q<.18 else emit((1,.05,.02),4) if q<.22 else flat(col,.4)
                if q<.8:box((.055,.05,.03),((a-7)*.12,(b-1.5)*.13,.05),m,par=t,b=.006)
                else:cyl(.02,.06,((a-7)*.12,(b-1.5)*.13,.06),steel((.6,.6,.58),.25,0.),par=t,seg=16)
        for a in range(5):
            cyl(.085,.02,((a-2)*.36,.352,1.07),steel(),'y',32,.005,k);cyl(.075,.022,((a-2)*.36,.35,1.07),flat((.6,.58,.48),.6),'y',32,0,k);box((.006,.008,.065),((a-2)*.36+.012,.336,1.09),flat((.4,.02,.01),.5),(0,R.uniform(-1,1),0),par=k,b=0)
    # launch button
    box((.34,.34,.1),(0,y-.13,.93),hazard(),(.28,0,0),b=.01);cyl(.1,.09,(0,y-.15,1.01),emit((1,.03,.01),.9),rot=(.28,0,0),b=.03)
    # chair
    sm=steel((.35,.35,.33),.35,.4);le=flat((.035,.04,.028),.45);cx,cy=1.0,2.6
    cyl(.03,.4,(cx,cy,.27),sm)
    for a in range(5):pipe([(cx,cy,.12),(cx+.32*math.cos(a*1.257),cy+.32*math.sin(a*1.257),.05)],.02,sm)
    box((.5,.5,.1),(cx,cy,.5),le,(0,0,.4),b=.04,seg=4);box((.46,.08,.55),(cx+.1,cy-.25,.88),le,(-.15,0,.4),b=.035,seg=4)
    text('LAUNCH DESK',.2,(0,D-.012,3.18),stencil()) if not K.cut else None
    crate((-3.35,2.4,0),rz=1.5);crate((-3.35,2.4,.42),(.6,.42,.3),rz=1.7);crate((3.4,1.8,0),rz=1.5) if K.cut else None
    striplight((-2.3,2.4,H-.33),1.5,W8,24);striplight((2.3,2.4,H-.33),1.5,W8,24)
    if not K.cut:
        light('AREA',(0,D-.95,2.),16,(.45,1.,.55),6,(0,3.5,.8),2);light('SPOT',(0,3.3,H-.3),50,WARM,.06,(0,y,.8),spot=75)
        beacon((-3.55,D-.01,2.8),e=45);beacon((3.55,D-.01,2.8),e=45)
        for x,z in((-3.8,2.9),(3.8,2.9),(3.8,2.6)):pipe([(x,0,z),(x,D-.4,z),(x,D-.4,0)],.07,steel((.3,.31,.29),.4,.6))
def records(D=7):
    H=3.4;shell(8,D,H)
    top=2.15 if K.cut else 2.35
    cab=paint((.075,.1,.06),.45);dk=flat((.02,.022,.02),.35)
    def rack(x,y,rz):
        k=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(k);k.location=V((x,y,0))+K.o;k.rotation_euler=(0,0,rz)
        box((.95,.7,top),(0,0,top/2),cab,par=k,b=.02);box((.83,.02,top-.2),(0,-.355,top/2),dk,par=k,b=.004)
        for q in(-.21,.21):
            torus(.15,.022,(q,-.375,top-.42),steel((.6,.6,.58),.25,0.),(math.pi/2,0,0),k);cyl(.13,.02,(q,-.37,top-.42),flat((.1,.055,.03),.35),'y',48,.002,k);cyl(.045,.04,(q,-.38,top-.42),steel((.6,.6,.58),.25,0.),'y',24,.004,k)
        for j in range(5):
            for i in range(10):
                c=R.random();m=emit((.1,1,.3),6) if c<.35 else emit((1,.45,.05),5) if c<.5 else flat((.05,.06,.05),.4)
                box((.03,.012,.016),(-.34+i*.052,-.37,.95+j*.09),m,par=k,b=0)
            box((.1,.014,.05),(.3,-.37,.95+j*.09),steel((.4,.4,.38),.3,.1),par=k,b=.003)
        for j in range(5):box((.76,.014,.012),(0,-.37,.25+j*.1),steel(),par=k,b=0)
    for i in range(7):
        if i!=3 or 1:rack((i-3)*1.0,D-.42,0)
    for y in(2.4,3.4,4.4,5.4):rack(-3.55,y,math.pi/2);(rack(3.55,y,-math.pi/2) if K.cut or y>3 else None)
    # terminal desk
    bench(0,3.7,2.6,.95,.8,paint((.06,.085,.05),.5));box((.7,.8,.76),(-.9,3.7,.38),paint((.06,.085,.05),.5),b=.015);box((.7,.8,.76),(.9,3.7,.38),paint((.06,.085,.05),.5),b=.015)
    for s in(-1,1):
        for j in range(3):box((.6,.02,.21),(s*.9,3.29,.16+j*.24),paint((.07,.1,.06),.5),b=.008);box((.16,.03,.02),(s*.9,3.27,.18+j*.24),steel(),b=.004)
    crt((0,3.75,.8),'term',0,1.05,2.6,body=(.15,.155,.12))
    box((.85,.3,.05),(0,3.42,.83),paint((.14,.145,.115),.3),(.1,0,0),b=.012)
    for j in range(4):
        for i in range(13):box((.045,.045,.03),((i-6)*.055,3.33+j*.055,.858+j*.006),flat((.3,.29,.24) if (i+j)%5 else (.06,.08,.05),.5),b=.006)
    for i in range(6):box((.24,.32,.012),(-.95+R.uniform(-.02,.02),3.6+R.uniform(-.02,.02),.807+i*.012),flat((.5,.47,.36),.8),(0,0,R.uniform(-.3,.3)),b=0)
    cyl(.045,.1,(.85,3.5,.85),paint((.4,.4,.34),.5));torus(.03,.007,(.9,3.5,.85),paint((.4,.4,.34),.5),(math.pi/2,0,0),seg=24,rs=8)
    if not K.cut:
        striplight((0,1.8,H-.33),1.6,W8,12);striplight((0,5.7,H-.33),2.2,W8,34)
        light('AREA',(0,3.4,1.25),9,(.35,1.,.45),.7,(0,1.5,.9));light('SPOT',(-1.6,3.0,H-.4),50,WARM,.06,(-.5,3.7,.8),spot=65)
        light('AREA',(-2.7,3.9,2.),10,(.3,1.,.45),3,(-4,3.9,1.3),.5);light('AREA',(2.7,3.9,2.),10,(.3,1.,.45),3,(4,3.9,1.3),.5)
        beacon((-1.0,D-.02,3.0),e=35);beacon((1.0,D-.02,3.0),e=35)
        for i in range(7):pipe([(-3+i*.95,D-.4,top),(-3+i*.95,D-.4,H-.25),(-3+i*.95,0,H-.25)],.03,flat((.02,.02,.018),.5))
def manual(D=7):
    H=3.4;shell(8,D,H)
    # shelves of binders on the back
    for x in(-2.9,-.0,2.9):
        HH=2.1 if K.cut else 2.5;e=shelf((x,D-.35,0),0,2.4,.5,HH,5)
        for lv in range(4 if K.cut else 5):
            z=.14+lv*(HH-.16)/4;q=-1.1
            if lv==4 or R.random()<.2:
                crate((x+R.uniform(-.5,-.3),D-.35,z),(.6,.4,.3),0);crate((x+.5,D-.35,z),(.7,.4,.28),0);continue
            while q<1.08:
                w=R.uniform(.045,.1)
                if R.random()<.08:q+=.14
                c=R.choice([(.06,.085,.045),(.06,.085,.045),(.12,.11,.07),(.2,.17,.1),(.18,.045,.025),(.03,.035,.03)]);h=R.uniform(.3,.4);box((w-.006,.3,h),(x+q+w/2,D-.38,z+h/2),flat(c,.6),(0,R.uniform(-.03,.03),0),b=.004);box((w*.6,.004,.09),(x+q+w/2,D-.532,z+h*.65),flat((.5,.46,.34),.8),b=0);q+=w
    # desk
    wd=flat((.13,.075,.035),.5);bench(0,3.7,2.9,1.2,.8,paint((.065,.09,.05),.7))
    # open manual
    for s in(-1,1):
        bm=bmesh.new();n=16;w,h=.36,.5;g=[]
        for i in range(n+1):
            t=i/n;zz=.055*math.sin(min(t*2.4,math.pi)*1.)*(1-t*.55)+.012
            g.append([bm.verts.new((s*t*w,y,zz)) for y in(-h/2,h/2)])
        l=bm.loops.layers.uv.new('UVMap')
        for i in range(n):
            q=(g[i][0],g[i+1][0],g[i+1][1],g[i][1]);u=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
            if s<0:u=[(1-a,b) for a,b in u]
            f=bm.faces.new(q)
            for lp,z in zip(f.loops,u):lp[l].uv=z
        key=('pg',s);_m[key]=_m.get(key) or imgmat(SC+('page1.png' if s<0 else 'page2.png'),.8);obj(fin(bm),(0,3.42,.815),_m[key],(.0,0,-.06))
    box((.78,.54,.016),(0,3.42,.811),flat((.05,.07,.035),.6),(0,0,-.06))
    # lamp
    gm=paint((.05,.085,.045),.4);cyl(.12,.03,(-.85,3.95,.815),gm);pipe([(-.85,3.95,.82),(-.95,4.0,1.25),(-.62,3.78,1.5)],.012,steel());cyl(.13,.16,(-.6,3.74,1.45),gm,r2=.05,rot=(.35,-.45,0));light('SPOT',(-.5,3.64,1.33),70,WARM,.04,(-.05,3.42,.8),spot=135);light('SPOT',(.2,3.2,H-.3),70,WARM,.06,(.1,3.6,.8),spot=70);[light('AREA',(q,D-1.1,H-.35),16,WARM,2.2,(q,D-.3,1.2),.15) for q in(-2.6,0,2.6)]
    # radio, canteen, mug, helmet
    box((.62,.3,.36),(.95,3.98,.98),paint((.065,.09,.05),.4),(0,0,-.25),b=.02)
    k=(-.25)
    for i in range(3):cyl(.035,.03,(.82+i*.12-.05,3.8-i*.03,.9),flat((.02,.02,.02),.3),'y',24,.004)
    cyl(.08,.02,(.8,3.86,1.05),flat((.55,.52,.4),.5),rot=(math.pi/2,0,-.25));pipe([(1.18,3.98,1.16),(1.22,4.0,1.95)],.006,steel())
    cyl(.05,.11,(.62,3.45,.855),paint((.4,.4,.34),.5));torus(.033,.007,(.68,3.45,.86),paint((.4,.4,.34),.5),(math.pi/2,0,0),seg=24,rs=8)
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=24,radius=.2)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.03],context='VERTS')
    for v in bm.verts:
        v.co.x*=1.15;v.co.z*=.95
        if v.co.z<.01:v.co.x*=1.08;v.co.y*=1.1
    obj(fin(bm),(-1.12,3.45,.83),paint((.06,.08,.042),.6),(0,0,.5))
    for i in range(4):box((.22,.3,.03),(.35+R.uniform(-.02,.02)+.8,3.4,.815+i*.03),flat(R.choice([(.06,.085,.045),(.2,.17,.1)]),.6),(0,0,.2+R.uniform(-.1,.1)),b=.004)
    # bunk left and lockers right
    fm=paint((.05,.06,.042),.7)
    for x in(-3.75,-2.95):
        for y in(2.0,4.0):box((.05,.05,1.75),(x,y,.875),fm,b=.005)
    for z in(.45,1.3):
        box((.85,2.05,.05),(-3.35,3.0,z),fm);box((.8,1.98,.14),(-3.35,3.0,z+.09),flat((.12,.13,.085),.9),b=.05,seg=4);box((.5,.35,.12),(-3.35,3.7,z+.2),flat((.3,.29,.22),.9),(.1,0,0),b=.05,seg=4)
    for i in range(3):
        y=2.3+i*.55;box((.5,.52,1.95),(3.7,y,.975),paint((.075,.1,.06),.6),b=.012)
        for j in range(4):box((.012,.26,.015),(3.445,y,1.55+j*.05),flat((.01,.01,.01),.5),b=0)
        box((.03,.03,.12),(3.43,y+.18,1.05),steel(),b=.005)
    crate((2.6,5.4,0),(.85,.5,.42),.1);crate((-2.2,5.6,0),(.8,.5,.4),-.1);
    if not K.cut:
        striplight((0,5.0,H-.33),2.,W8,30);striplight((-2.4,2.0,H-.33),1.4,W8,12);beacon((-1.45,D-.02,2.95),e=26);beacon((1.45,D-.02,2.95),e=26)
        for x,z in((-3.8,3.0),(3.8,2.9)):pipe([(x,0,z),(x,D-.7,z),(x,D-.7,0)],.07,steel((.3,.31,.29),.4,.6))
