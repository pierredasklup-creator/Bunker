from kit import *
Z=1.95
def vaultdoor(y=0):
    """returns (pivot,wheel,bars,rims). hinge on +x. front faces -y"""
    st=steel((.40,.41,.38),.36,.3);dk=steel((.2,.21,.19),.42,.5);gr=paint((.055,.085,.045),.55);ch=steel((.7,.71,.7),.16,0.);br=steel((.62,.42,.17),.28,.1)
    X=(math.pi/2,0,0)
    # frame
    obj(lathe([(1.5,-.2),(1.5,.7),(2.12,.7),(2.12,.02),(2.05,-.06),(1.78,-.06),(1.72,-.2),(1.5,-.2)],128),(0,y,Z),dk,X) if 0 else None
    fr=obj(lathe([(1.56,.12),(1.62,.16),(1.80,.16),(1.84,.1),(2.12,.1),(2.16,.05),(2.16,-.5),(1.56,-.5),(1.50,-.5),(1.50,-.02),(1.56,-.02),(1.56,.12)],128),(0,y,Z),gr,X)
    for i in range(32):
        a=2*math.pi*i/32;cyl(.042,.06,(1.98*math.cos(a),y-.12,Z+1.98*math.sin(a)),st,'y',6,.006)
    pv=bpy.data.objects.new('pivot',None);bpy.context.scene.collection.objects.link(pv);pv.location=V((2.02,y-.24,Z))+K.o
    def P(x,yy,z):return (x-2.02,yy+.24,z)
    # door body: axis -y (lathe z -> -y)
    body=obj(lathe([(0,.10),(.5,.10),(.52,.13),(.62,.13),(.64,.06),(.98,.06),(1.0,.17),(1.03,.19),(1.17,.19),(1.2,.17),(1.22,.1),(1.40,.1),(1.44,.06)],128),P(0,-.16,0),st,X,pv)
    obj(lathe([(1.36,.1),(1.40,.13),(1.50,.13),(1.55,.09),(1.55,-.02),(1.47,-.02),(1.47,-.2),(1.41,-.2),(1.41,-.4),(1.34,-.4),(1.34,-.58),(0,-.58)],128),P(0,-.16,0),gr if 0 else dk,X,pv)
    for i in range(24):
        a=2*math.pi*(i+.5)/24;cyl(.032,.05,P(1.1*math.cos(a),-.37,1.1*math.sin(a)),ch,'y',6,.005,pv)
        cyl(.05,.16,P(1.42*math.cos(a),.12,1.42*math.sin(a)),ch,par=pv,rot=(0,math.pi/2-a,0),b=.01)
    bars=[]
    for i in range(8):
        a=2*math.pi*(i+.5)/8;h=bpy.data.objects.new('h',None);bpy.context.scene.collection.objects.link(h);h.parent=pv;h.location=P(0,-.26,0);h.rotation_euler=(0,-a,0)
        b=bpy.data.objects.new('b',None);bpy.context.scene.collection.objects.link(b);b.parent=h;bars.append(b)
        cyl(.052,.72,(.98,-.05,0),ch,'x',32,.01,b);box((.2,.14,.2),(.78,-.04,0),gr,par=h,b=.02);box((.13,.15,.18),(1.29,-.03,0),br,par=h,b=.015)
        cyl(.02,.03,(.78,-.125,.06),st,'y',6,.003,h);cyl(.02,.03,(.78,-.125,-.06),st,'y',6,.003,h)
    # hub + wheel
    cyl(.4,.12,P(0,-.33,0),gr,'y',96,.02,pv);cyl(.24,.2,P(0,-.4,0),dk,'y',64,.02,pv);cyl(.07,.4,P(0,-.5,0),ch,'y',32,.01,pv)
    wh=bpy.data.objects.new('wheel',None);bpy.context.scene.collection.objects.link(wh);wh.parent=pv;wh.location=P(0,-.66,0)
    torus(.5,.034,(0,0,0),br,X,wh,seg=96);cyl(.11,.13,(0,0,0),br,'y',48,.02,wh)
    for i in range(5):
        a=2*math.pi*i/5+.3;pipe([(.09*math.cos(a),0,.09*math.sin(a)),(.5*math.cos(a),0,.5*math.sin(a))],.024,br,par=wh)
        cyl(.03,.15,(.5*math.cos(a),-.09,.5*math.sin(a)),st,'y',24,.012,wh)
    # hinge
    for z in(-.72,.72):
        box((.95,.2,.3),P(1.45,-.34,z*.72),gr,par=pv,b=.03);cyl(.13,.42,P(2.02,-.24,z*.72),st,'z',48,.015,pv)
        box((.34,.34,.16),(2.2,y-.12,Z+z*.72+.31),gr,b=.03);box((.34,.34,.16),(2.2,y-.12,Z+z*.72-.31),gr,b=.03)
        for q in(-.2,0,.2):cyl(.025,.03,P(1.35+q,-.45,z*.72),ch,'y',6,.003,pv)
    return pv,wh,bars
