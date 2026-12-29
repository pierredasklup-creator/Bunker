"""Shared drawing kit for the share pack: mascot, props, print texture. Used by stickers.py, posters.py, pages.py, loops.py, broadcast.py.
Set REEL to the reel work dir (needs its p/ sprite frames)."""
import os,sys,math,random
_a=sys.argv;sys.argv=['reel',os.environ.get('REEL','/tmp/reel')];import reel as R;sys.argv=_a
from reel import *
R.TF['E']=skia.Typeface.MakeFromFile(HERE+'fonts/SpecialElite.ttf')
PAPER=(222,208,170);AMB=(255,186,60);RUB=(30,34,30);STEEL=(120,132,124)
Rc=skia.Rect.MakeXYWH;RR=lambda x,y,w,h,r:skia.RRect.MakeRectXY(Rc(x,y,w,h),r,r)
def tx(c,s,x,y,width=None,h=None,f='S',fill=BONE,line=None,lw=0,al=0,rot=0,tr=0.,shadow=None,a=1.):
    """text with an outline that keeps its width at any size"""
    o,w,ch=layout(s,f,tr);k=width/w if width else h/ch;c.save();c.translate(x,y);c.rotate(rot)
    if shadow:text(c,s,shadow[0],shadow[1],h=ch*k,f=f,p=P(shadow[2],a),al=al,tr=tr)
    if line:
        q=P(line,a,stroke=lw*2/k);q.setStrokeJoin(skia.Paint.kRound_Join);text(c,s,0,0,h=ch*k,f=f,p=q,al=al,tr=tr)
    text(c,s,0,0,h=ch*k,f=f,p=P(fill,a),al=al,tr=tr);c.restore();return w*k,ch*k
def wrap(s,f,h,width):
    ch=layout('H',f)[2];L=[];cur=''
    for par in s.split('\n'):
        cur=''
        for w in par.split():
            t=(cur+' '+w).strip()
            if layout(t,f)[1]*h/ch>width and cur:L.append(cur);cur=w
            else:cur=t
        L.append(cur)
    return L
def para(c,s,x,y,h,width,lead=2.05,f='E',fill=INK,al=-1):
    for l in wrap(s,f,h,width):
        if l:text(c,l,x,y,h=h,f=f,p=P(fill),al=al)
        y+=h*lead
    return y
def shp(c,p,fill,lw=9,line=INK):
    c.drawPath(p,P(fill))
    if lw:q=P(line,stroke=lw);q.setStrokeJoin(skia.Paint.kRound_Join);q.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(p,q)
def ln(c,pts,col_=INK,w=9,close=False):
    p=skia.Path();p.addPoly([skia.Point(*q) for q in pts],close);q=P(col_,stroke=w);q.setStrokeCap(skia.Paint.kRound_Cap);q.setStrokeJoin(skia.Paint.kRound_Join);c.drawPath(p,q)
def rp(x,y,w,h,r):p=skia.Path();p.addRRect(RR(x,y,w,h,r));return p
def ci(x,y,r):p=skia.Path();p.addCircle(x,y,r);return p
def lens(c,x,y,r,eye,side,look=(0,0),glass=AMB,t=0):
    shp(c,ci(x,y,r+15),STEEL,8);c.save();cp=ci(x,y,r);c.clipPath(cp,doAntiAlias=True)
    g=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(x,y-r),(x,y+r)],[col(mixc(glass,(255,250,220),.45)),col(mixc(glass,(170,70,10),.35))]));c.drawPaint(g)
    d=lambda px,py,rr:c.drawCircle(px,py,rr,P(INK))
    if eye in('calm','mad','flat','wide'):d(x+look[0]*r*.4,y+look[1]*r*.4+(r*.12 if eye!='wide' else 0),r*(.36 if eye!='wide' else .24))
    if eye=='calm':c.drawRect(Rc(x-r-5,y-r-5,2*r+10,r*.92),P(RUB));ln(c,[(x-r,y-r*.1),(x+r,y-r*.1)],INK,7)
    if eye=='flat':
        c.drawRect(Rc(x-r-5,y-r-5,2*r+10,r*1.02),P(RUB));c.drawRect(Rc(x-r-5,y+r*.55,2*r+10,r),P(RUB))
    if eye=='mad':
        p=skia.Path();p.addPoly([skia.Point(x-r*1.3,y-r*1.4),skia.Point(x+r*1.3,y-r*1.4),skia.Point(x+r*1.3,y-r*(.75 if side>0 else -.02)),skia.Point(x-r*1.3,y-r*(-.02 if side>0 else .75))],True);c.drawPath(p,P(RUB))
    if eye in('happy','sleep'):
        p=skia.Path();s=1 if eye=='sleep' else -1;p.addArc(Rc(x-r*.6,y-r*.55-(r*.25 if s>0 else -r*.2),r*1.2,r*1.1),0 if s>0 else 180,180);q=P(INK,stroke=r*.2);q.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(p,q)
    if eye=='heart':
        p=skia.Path();k=r*.75;p.moveTo(x,y+k*.85);p.cubicTo(x-k*1.5,y-k*.1,x-k*.7,y-k*1.1,x,y-k*.3);p.cubicTo(x+k*.7,y-k*1.1,x+k*1.5,y-k*.1,x,y+k*.85);c.drawPath(p,P(RED))
    if eye=='gold':
        p=skia.Path();p.addPoly([skia.Point(*q) for q in((x-r*.42,y-r*.3),(x+r*.42,y-r*.3),(x+r*.68,y+r*.36),(x-r*.68,y+r*.36))],True);shp(c,p,(255,232,130),6)
    if eye!='flat':q=skia.Path();q.addPoly([skia.Point(x-r*.9,y+r*.1),skia.Point(x-r*.2,y-r),skia.Point(x+r*.12,y-r),skia.Point(x-r*.75,y+r*.5)],True);c.drawPath(q,P((255,255,255),.33))
    c.restore();c.drawPath(cp,P(INK,stroke=8))
def mask(c,x,y,s=1.,eye='calm',rot=0,look=(0,0),helm=MOSS,rub=RUB,body=False,glass=AMB,shades=False,coat=OLIVE,tag='B-01'):
    """the Lookout: helmet, gas mask, round lenses. About 430 wide, 440 high, centred on the face"""
    c.save();c.translate(x,y);c.scale(s,s)
    if body:
        p=skia.Path();p.moveTo(-330,620);p.cubicTo(-330,330,-230,235,-90,205);p.lineTo(90,205);p.cubicTo(230,235,330,330,330,620);p.close();shp(c,p,coat,10)
        for q in(-1,1):
            p=skia.Path();p.addPoly([skia.Point(q*18,250),skia.Point(q*110,170),skia.Point(q*175,235),skia.Point(q*75,380)],True);shp(c,p,mixc(coat,MOSS,.7),9)
        ln(c,[(0,300),(0,620)],INK,8)
        for k in range(3):shp(c,ci(26,410+k*75,10),HAZ,5)
        ln(c,[(-215,330),(-150,620)],INK,8);ln(c,[(215,330),(150,620)],INK,8)
    c.rotate(rot)
    p=skia.Path();p.moveTo(-158,-40);p.cubicTo(-172,70,-150,140,-92,196);p.cubicTo(-50,232,50,232,92,196);p.cubicTo(150,140,172,70,158,-40);p.close();shp(c,p,rub,10)
    for q in(-1,1):ln(c,[(q*150,95),(q*118,112)],(74,82,74),11);ln(c,[(q*134,140),(q*104,150)],(74,82,74),11)
    if shades:
        p=skia.Path();p.addPoly([skia.Point(*q) for q in((-160,2),(160,2),(150,92),(28,92),(0,48),(-28,92),(-150,92))],True);shp(c,p,(14,16,15),9)
        for q in(-128,30):ln(c,[(q,76),(q+50,18)],(210,222,214),12);ln(c,[(q+34,78),(q+72,34)],(210,222,214),6)
    else:
        for q in(-1,1):lens(c,q*76,48,54,eye,q,look,glass)
    for q in(-1,1):
        c.save();c.translate(q*112,186);c.rotate(-q*38);shp(c,rp(-34,-30,68,72,12),helm,8);ln(c,[(-20,26),(20,26)],INK,6);ln(c,[(-20,10),(20,10)],INK,6);c.restore()
    shp(c,ci(0,158,54),STEEL,9);shp(c,ci(0,158,36),(58,66,60),7)
    for a in range(6):c.drawCircle(20*math.cos(a*math.pi/3),158+20*math.sin(a*math.pi/3),5.5,P(INK))
    c.drawCircle(0,158,5.5,P(INK))
    p=skia.Path();p.moveTo(-192,-28);p.cubicTo(-196,-260,196,-260,192,-28);p.close();shp(c,p,helm,10)
    c.save();c.clipPath(p,doAntiAlias=True);q=skia.Path();q.moveTo(-160,-40);q.cubicTo(-160,-190,-70,-205,-20,-206);q.cubicTo(-90,-185,-122,-140,-120,-40);q.close();c.drawPath(q,P(mixc(helm,BONE,.32)));q=skia.Path();q.moveTo(192,-28);q.cubicTo(196,-150,150,-210,90,-215);q.cubicTo(140,-160,140,-100,136,-28);q.close();c.drawPath(q,P(mixc(helm,INK,.35)));c.restore()
    shp(c,rp(-226,-50,452,36,18),mixc(helm,INK,.18),10);text(c,tag,0,-112,h=40,p=P(BONE))
    c.restore()
def glove(c,x,y,s=1.,rot=0,flip=1,colr=(150,96,44)):
    """a fist seen from the front, fingers wrapped over whatever is behind it"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(s*flip,s);shp(c,rp(-62,-58,124,120,34),colr,9)
    for k in range(4):shp(c,rp(-76,-60+k*30,92,34,17),mixc(colr,BONE,.10),8)
    c.restore()
def mug(c,x,y,s=1.,t=0,steam=True,label='GM'):
    c.save();c.translate(x,y);c.scale(s,s);p=skia.Path();p.addRRect(RR(58,-46,72,92,34));c.drawPath(p,P(INK,stroke=36));c.drawPath(p,P(BONE,stroke=17))
    shp(c,rp(-80,-76,160,160,20),BONE,10);c.drawRect(Rc(-75,38,150,16),P(RED));text(c,label,0,-14,h=52,p=P(OLIVE));e=skia.Path();e.addOval(Rc(-80,-94,160,36));shp(c,e,(66,38,20),9)
    if steam:
        for k,xx in enumerate((-38,2,42)):
            p=skia.Path();ph=t*2*math.pi+k*1.7
            for j in range(44):
                q=(xx+11*math.sin(ph+j*.15),-112-j*2.3);p.moveTo(*q) if j==0 else p.lineTo(*q)
            q=P(BONE,.95,stroke=11);q.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(p,q)
    c.restore()
def can(c,x,y,s=1.,name='BEANS',colr=RED,rot=0,face=None):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);p=skia.Path();p.moveTo(-100,-130);p.lineTo(-100,130);p.cubicTo(-100,172,100,172,100,130);p.lineTo(100,-130);p.close();shp(c,p,STEEL,10)
    q=skia.Path();q.moveTo(-100,-86);q.cubicTo(-100,-50,100,-50,100,-86);q.lineTo(100,96);q.cubicTo(100,136,-100,136,-100,96);q.close();shp(c,q,colr,9)
    c.save();c.clipPath(q,doAntiAlias=True);c.drawRect(Rc(-100,-140,30,320),P((255,255,255),.2));c.drawRect(Rc(70,-140,30,320),P((0,0,0),.25));c.restore()
    e=skia.Path();e.addOval(Rc(-100,-166,200,72));shp(c,e,(176,188,180),10);e=skia.Path();e.addOval(Rc(-74,-154,148,46));c.drawPath(e,P(INK,stroke=6))
    text(c,name,0,2 if face else 26,width=158,p=P(BONE))
    if face:
        for q in(-1,1):c.drawCircle(q*34,56,10,P(BONE))
        p=skia.Path();p.addArc(Rc(-20,52,40,34),20,140);u=P(BONE,stroke=8);u.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(p,u)
    c.restore()
def bar3(c,x,y,s,fill,rot=0,tag='BUNKER'):
    """flat ingot in three tones"""
    c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);A=lambda *q:(lambda p:(p.addPoly([skia.Point(*k) for k in q],True),p)[1])(skia.Path())
    shp(c,A((-120,-34),(120,-34),(150,46),(-150,46)),fill,9);shp(c,A((-120,-34),(-92,-66),(148,-66),(120,-34)),mixc(fill,(255,255,255),.5),9);shp(c,A((120,-34),(148,-66),(180,8),(150,46)),mixc(fill,INK,.4),9);text(c,tag,0,8,width=170,p=P(mixc(fill,INK,.72)));c.restore()
def coin(c,x,y,r,fill=TEAL):
    shp(c,ci(x,y,r),fill,r*.07);c.drawCircle(x,y,r*.82,P(mixc(fill,BONE,.55),stroke=r*.05));k=r/100
    c.drawRect(Rc(x-46*k,y-52*k,92*k,22*k),P(BONE));c.drawRect(Rc(x-12*k,y-40*k,24*k,98*k),P(BONE));e=skia.Path();e.addOval(Rc(x-62*k,y-20*k,124*k,30*k));c.drawPath(e,P(BONE,stroke=8*k))
def door(c,x,y,s=1.,turn=0,fill=MOSS):
    c.save();c.translate(x,y);c.scale(s,s);shp(c,ci(0,0,200),mixc(fill,INK,.35),12);shp(c,ci(0,0,168),fill,10)
    for k in range(12):a=k*math.pi/6;shp(c,ci(184*math.cos(a),184*math.sin(a),8),BONE,4)
    for k in range(8):
        a=k*45;c.save();c.rotate(a+22.5);shp(c,rp(96,-12,66,24,6),STEEL,7);c.restore()
    shp(c,ci(0,0,98),mixc(fill,INK,.3),9);c.rotate(turn)
    for k in range(3):c.save();c.rotate(k*60);ln(c,[(-84,0),(84,0)],INK,26);ln(c,[(-84,0),(84,0)],HAZ,12);c.restore()
    c.drawCircle(0,0,84,P(INK,stroke=28));c.drawCircle(0,0,84,P(HAZ,stroke=13));shp(c,ci(0,0,24),HAZ,8);c.restore()
def beacon(c,x,y,s=1.,on=1.):
    c.save();c.translate(x,y);c.scale(s,s);p=skia.Path();p.moveTo(-80,60);p.lineTo(-80,-20);p.cubicTo(-80,-130,80,-130,80,-20);p.lineTo(80,60);p.close();shp(c,p,mixc((120,16,10),(244,52,26),on),10);p=skia.Path();p.moveTo(-52,40);p.lineTo(-52,-18);p.cubicTo(-50,-80,-20,-90,0,-92);q=P((255,200,170),.9,stroke=13);q.setStrokeCap(skia.Paint.kRound_Cap);c.drawPath(p,q);shp(c,rp(-108,56,216,44,12),STEEL,10);c.restore()
def surf(w,h,fn,ss=1.,clear=False):
    s=skia.Surface(int(w*ss),int(h*ss));c=s.getCanvas();c.clear(0) if clear else None;c.scale(ss,ss);fn(c);return s
def arr(s):return s.toarray(colorType=skia.kBGRA_8888_ColorType)
def printed(i,seed=1,wear=.5,paper=1.):
    """offset-print look: paper fibre, worn ink, slight misregistration"""
    h,w=i.shape[:2];g=np.random.default_rng(seed);i=i[...,:3].astype(np.float32)
    k=max(1,w//1080);i[...,2]=np.roll(i[...,2],k,1);i[...,0]=np.roll(i[...,0],-k,0)
    def nz(sc):return cv2.resize(cv2.GaussianBlur(g.normal(0,1,(int(h/sc)+2,int(w/sc)+2)).astype(np.float32),(0,0),1.1),(w,h),interpolation=cv2.INTER_CUBIC)
    n=nz(k*1.0);b=nz(k*40);f=nz(k*5);n/=n.std();b/=b.std();f/=f.std()
    m=np.clip((n*.6+f*.7+b*.8-2.35)*1.4,0,1)[...,None]*wear;i=i*(1-m)+np.float32(PAPER[::-1])*m
    i*=(1+paper*(.022*n+.028*b))[...,None];return np.clip(i,0,255).astype(np.uint8)
