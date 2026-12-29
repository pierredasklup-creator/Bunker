"""The reel, 1920x1080, 30 fps, 12 frames per beat (150 BPM), 1200 frames.
python reel.py <workdir> frames a:b:step   -> <workdir>/o/*.jpg     (needs <workdir>/p from reel3d.py and <workdir>/still)"""
import sys,os,math,random,functools,numpy as np,cv2,skia
W,H=1920,1080;WD=sys.argv[1];HERE=os.path.dirname(os.path.abspath(__file__))+'/'
INK=(10,13,9);OLIVE=(38,52,30);MOSS=(70,92,52);BONE=(236,231,207);HAZ=(240,170,30);RED=(214,34,16);DEEP=(92,10,6);GOLD=(250,184,36);SILV=(212,218,222);TEAL=(18,166,122);TDK=(5,60,46)
cl=lambda x,a=0.,b=1.:max(a,min(b,x));lerp=lambda a,b,u:a+(b-a)*u
def seg(t,a,b):return cl((t-a)/(b-a))
def io(u):u=cl(u);return u*u*u*(u*(u*6-15)+10)
def out(u,p=4):return 1-(1-cl(u))**p
def inn(u,p=4):return cl(u)**p
def back(u,s=1.9):u=cl(u)-1;return 1+(s+1)*u**3+s*u*u
def mixc(a,b,u):return tuple(lerp(x,y,cl(u)) for x,y in zip(a,b))
def col(c,a=1.):return skia.Color(int(cl(c[0],0,255)),int(cl(c[1],0,255)),int(cl(c[2],0,255)),int(255*cl(a)))
def P(c,a=1.,stroke=0,blur=0,add=False,join=None):
    p=skia.Paint(AntiAlias=True,Color=col(c,a))
    if stroke:p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(stroke);p.setStrokeJoin(skia.Paint.kMiter_Join)
    if blur:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if add:p.setBlendMode(skia.BlendMode.kPlus)
    return p
TF={k:skia.Typeface.MakeFromFile(HERE+'fonts/'+f) for k,f in(('S','SairaStencilOne.ttf'),('C','SairaCondensed.ttf'),('M','ShareTechMono.ttf'))}
@functools.lru_cache(4000)
def layout(s,f,tr=0.):
    """glyph paths at size 1000: [(path,x,width)], total width, cap height"""
    ft=skia.Font(TF[f],1000);ft.setHinting(skia.FontHinting.kNone);g=ft.textToGlyphs(s);w=ft.getWidths(g);x=0;o=[]
    for gi,wi in zip(g,w):p=ft.getPath(gi) or skia.Path();o.append((p,x,wi));x+=wi+tr*1000
    b=(ft.getPath(ft.textToGlyphs('H')[0])).getBounds();return o,x-tr*1000,-b.top()
def text(c,s,x,y,size=None,width=None,f='S',p=None,al=0,tr=0.,fn=None,h=None):
    """x,y = anchor on the middle of the capitals. fn(i,n)->(dx,dy,sx,sy,rot,alpha) per letter"""
    o,w,ch=layout(s,f,tr);k=(width/w if width else (h/ch if h else size/1000));n=len(o);c.save();c.translate(x-w*k*(al+1)/2,y+ch*k/2);c.scale(k,k)
    for i,(pt,gx,gw) in enumerate(o):
        if fn:
            r=fn(i,n)
            if r is None:continue
            dx,dy,sx,sy,ro,a=(list(r)+[0,0,1,1,0,1][len(r):]);c.save();c.translate(gx+gw/2+dx/k,-ch/2+dy/k);c.rotate(ro);c.scale(sx,sy);c.translate(-gw/2,ch/2);q=p
            if a<1:q=skia.Paint(p);q.setAlphaf(p.getAlphaf()*cl(a))
            c.drawPath(pt,q);c.restore()
        else:c.save();c.translate(gx,0);c.drawPath(pt,p);c.restore()
    c.restore();return w*k,ch*k
def poly(n,r,x=0,y=0,rot=-90,morph=0):
    p=skia.Path()
    if morph>=.999:p.addCircle(x,y,r);return p
    m=n*8
    for i in range(m):
        a=i*2*math.pi/m;s=2*math.pi/n;d=((a+s/2)%s)-s/2;rr=r*math.cos(math.pi/n)/math.cos(s/2-abs(d)) ;rr=lerp(rr,r,morph);t=a+math.radians(rot);q=(x+rr*math.cos(t),y+rr*math.sin(t))
        p.moveTo(*q) if i==0 else p.lineTo(*q)
    p.close();return p
@functools.lru_cache(200)
def img(p):return skia.Image.open(p)
@functools.lru_cache(500)
def near(k,i):
    for d in range(48):
        for q in(i+d,i-d):
            p=f'{WD}/p/{k}{q%48:03d}.png'
            if os.path.exists(p) and os.path.getsize(p)>999:return p
    return near('gold',i)
def spr(k,ph):return img(near(k,int(ph)%48))
SO=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
CF={k:skia.ColorFilters.Matrix([a,0,0,0,b, 0,a2,0,0,b, 0,0,a3,0,b, 0,0,0,1,0]) for k,(a,a2,a3,b) in dict(gold=(1.55,1.45,1.05,-.06),silver=(1.20,1.23,1.28,-.09),usdt=(1.05,1.12,1.1,-.02)).items()}
def sprite(c,k,ph,x,y,s,rot=0,a=1.,shadow=0,tint=None):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(s/640,s/640);q=skia.Paint(AntiAlias=True);q.setAlphaf(cl(a));q.setColorFilter(CF[k])
    if shadow:q.setImageFilter(skia.ImageFilters.DropShadow(0,shadow,shadow*.8,shadow*.8,col((0,0,0),.5)))
    c.drawImage(spr(k,ph),-320,-320,SO,q);c.restore()
def rays(c,x,y,n,rot,p,r=2400):
    q=skia.Path()
    for i in range(n):
        a=math.radians(rot)+i*2*math.pi/n;b=a+math.pi/n;q.moveTo(x,y);q.lineTo(x+r*math.cos(a),y+r*math.sin(a));q.lineTo(x+r*math.cos(b),y+r*math.sin(b));q.close()
    c.drawPath(q,p)
def radial(c,x,y,r,a,b):
    q=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x,y),r,[a,b]));c.drawPaint(q)
def hazard(c,rect,off,a=HAZ,b=INK,w=56):
    c.save();c.clipRect(rect);c.drawColor(col(a));q=skia.Path();h=rect.height();x=rect.left()-h-2*w+(off%(2*w))
    while x<rect.right()+h:q.moveTo(x,rect.bottom());q.lineTo(x+h,rect.top());q.lineTo(x+h+w,rect.top());q.lineTo(x+w,rect.bottom());q.close();x+=2*w
    c.drawPath(q,P(b));c.restore()
def shake(c,t,hits,amp=22,d=2.6):
    x=y=r=0
    for h in hits:
        if t>=h:e=amp*math.exp(-(t-h)/d);x+=e*math.sin((t-h)*2.7+h);y+=e*math.cos((t-h)*3.3+h*2);r+=e*.035*math.sin((t-h)*2.1+h)
    c.translate(W/2+x,H/2+y);c.rotate(r);c.scale(1+.0011*amp*0,1);c.translate(-W/2,-H/2)
def cam(c,z=1.,x=W/2,y=H/2,r=0):c.translate(W/2,H/2);c.rotate(r);c.scale(z,z);c.translate(-x,-y)
def sky(seed,n,w,lo,hi):
    r=random.Random(seed);p=skia.Path();x=-600
    while x<W+600:
        bw=r.uniform(*w);h=r.uniform(lo,hi)
        if r.random()<.35:p.addPoly([skia.Point(x,0),skia.Point(x,-h),skia.Point(x+bw*.4,-h*.8),skia.Point(x+bw*.55,-h*.93),skia.Point(x+bw,-h*.55),skia.Point(x+bw,0)],True)   # broken roof
        else:
            p.addRect(skia.Rect.MakeLTRB(x,-h,x+bw,0))
            if r.random()<.5:p.addRect(skia.Rect.MakeLTRB(x+bw*.45,-h-r.uniform(30,110),x+bw*.45+5,-h))
        x+=bw+r.uniform(4,70)
    return p
SK=[sky(4,0,(60,150),90,300),sky(9,0,(90,210),40,170)]
# =================================================================== 1. the horizon  0-96
def beam(c,x,y,a,w,p,r=2600):
    q=skia.Path();q.moveTo(x,y);q.lineTo(x+r*math.cos(a-w),y+r*math.sin(a-w));q.lineTo(x+r*math.cos(a+w),y+r*math.sin(a+w));q.close();c.drawPath(q,p)
def siren(c,x,y,t,pull):
    for k in(0,1):
        for w,al in((.62,.25),(.42,.3),(.2,.35)):beam(c,x,y,t*.16+k*math.pi,w,P((255,92,40),al*(1-pull)))
        beam(c,x,y,t*.16+k*math.pi+math.pi/2,.7,P(DEEP,.55*(1-pull)))
def SK0(t,hz):
    p=skia.Path(SK[0]);p.offset(-(t-24)*3,hz+4+260*(1-out(seg(t,24,36))));return p
def s_hook(c,t):
    hz=800;pull=io(seg(t,20,34));dive=inn(seg(t,82,97),2.6)
    c.save();shake(c,t,(0,12,24,48),30)
    z=lerp(1.,1.,pull);c.translate(0,-dive*2300)
    red=mixc(RED,(168,20,10),pull);c.drawColor(col(red))
    siren(c,W/2,H/2,t,pull)
    if pull>0:
        for k,(x0,sp,ph) in enumerate(((260,.05,0),(W-320,.043,2),(W/2+240,.036,4))):a=-math.pi/2+.55*math.sin(t*sp+ph);beam(c,x0,hz,a,.085,P((255,120,60),.26*pull))
        for k in range(5):y=120+k*105;c.drawRect(skia.Rect.MakeXYWH(-500+(t*(4+k*2)+k*377)%700-400,y,1100+k*260,5+k*3),P(DEEP,.45*pull))
        c.drawPath(SK0(t,hz),P(mixc(red,DEEP,.8)))
    # sun
    sr=lerp(0,430,back(seg(t,24,38),1.2))+26*math.exp(-max(0,(t-48))/5)*(t>48)+t*.6
    if t>=23:
        for k in(3,2,1):c.drawCircle(W/2,hz-120,sr+k*(52+6*math.sin(t*.3+k)),P(HAZ,.13))
        c.drawCircle(W/2,hz-120,sr,P(HAZ))
        c.save();c.clipRect(skia.Rect.MakeLTRB(0,hz-120,W,H));
        for k in range(7):y=hz-90+k*44-(t*1.3%44);c.drawRect(skia.Rect.MakeLTRB(0,y,W,y+3+k*2.2),P(red,.85))
        c.restore()
    # WW3
    if t<48:
        s=lerp(1.75,1.,out(seg(t,-3.5,5),3));cy=lerp(H/2,hz-300,pull);h=lerp(485,330,pull)*s
        def L(i,n):
            j=(t-12)
            if 0<=j<6:return ((-1)**i*46*(1-j/6),(i-1)*70*(1-j/6),1,1+.25*(1-j/6),(i-1)*5*(1-j/6))
            return (0,0)
        if t<12 or pull>0:text(c,'WW3',W/2,cy,h=h,p=P(INK),fn=L)
        else:
            text(c,'WW3',W/2,cy,h=h,p=P(INK),fn=L)
            for k in range(9):                                       # sliced on the second beat
                y0=cy-h/2+k*h/9;d=(1-out(seg(t,12,19)))*190*(-1)**k
                c.save();c.clipRect(skia.Rect.MakeLTRB(0,y0,W,y0+h/9));c.drawColor(col(red));siren(c,W/2,H/2,t,0);text(c,'WW3',W/2+d,cy,h=h,p=P(BONE if k%3==1 and t<17 else INK),fn=None);c.restore()
    else:
        # HORIZON rises letter by letter from behind the ground
        c.save();c.clipRect(skia.Rect.MakeLTRB(-400,-800,W+400,hz+2))
        text(c,'HORIZON',W/2,hz-170,width=1760,p=P(INK),fn=lambda i,n:(0,430*(1-back(seg(t,48+i*1.6,58+i*1.6),1.3)),1,1))
        c.restore()
    if 26<=t:
        c.save();c.translate(0,hz+4)
        c.save();c.translate(-(t-24)*7,190*(1-out(seg(t,24,38)))+(t>=48)*lerp(0,75,out(seg(t,48,60))));c.drawPath(SK[1],P(INK));c.restore();c.restore()
        c.drawRect(skia.Rect.MakeLTRB(-400,lerp(H+60,hz,out(seg(t,24,33))),W+400,H+900),P(INK))
        if t<48:text(c,'IS ON THE',W/2,930,h=92,p=P(BONE),tr=lerp(.5,.10,out(seg(t,33,44))),fn=lambda i,n:(0,0,1,1,0,seg(t,33+i*.5,35+i*.5)))
        else:
            for i in range(3):
                y=895+i*62;u=out(seg(t,50+i*2,62+i*2));c.drawRect(skia.Rect.MakeXYWH(W/2-u*(800-i*170),y,2*u*(800-i*170),lerp(18,5,i/2)),P(RED))
    # what the camera falls through: layers of ground, then the hatch
    if dive>0:
        for i,(y,k,cc) in enumerate(((1240,250,OLIVE),(1490,180,(24,32,19)),(1670,330,MOSS),(2000,130,HAZ),(2130,1700,INK))):
            c.drawRect(skia.Rect.MakeXYWH(-400,y,W+800,k),P(cc))
        hazard(c,skia.Rect.MakeXYWH(-400,2000,W+800,130),t*20)
        r=random.Random(5)
        for i in range(60):c.drawCircle(r.uniform(0,W),r.uniform(1240,1980),r.uniform(6,34),P(INK,.35))
    c.restore()
# =================================================================== 2. the dive  96-192
def s_tunnel(c,t):
    u=t-96;c.save();shake(c,t,(96,120,144),20)
    pal=[(DEEP,RED),(OLIVE,MOSS),(INK,HAZ),(INK,OLIVE)];k=u/24;i=min(3,int(k));fr=out(seg(k-i,0,.3),2);A,B=[mixc(pal[max(0,i-1)][q],pal[i][q],fr) for q in(0,1)]
    c.drawColor(col(A));mor=io(seg(u,70,92));v=u*.115+(u/60)**2*1.4+4.2*inn(seg(u,80,96),2.6);R0=1.72
    rot=-90+u*.9+14*math.sin(u*.05);cx=W/2+110*math.sin(u*.075)*(1-mor);cy=H/2+70*math.cos(u*.06)*(1-mor)
    n0=math.floor(v);
    for j in range(-3,10):
        e=j-(v-n0);r=1500*R0**(-e);idx=j+n0
        if r<4 or r>4600:continue
        sh=cl(1-e/8.5);cc=(A,B)[idx%2];cc=mixc(INK,cc,.25+.75*sh);x=lerp(W/2,cx,cl(e/5+.4,0,1.4));y=lerp(H/2,cy,cl(e/5+.4,0,1.4))
        c.drawPath(poly(6,r,x,y,rot+idx*5,mor),P(cc));c.drawPath(poly(6,r,x,y,rot+idx*5,mor),P(mixc(cc,BONE,.35),.7,stroke=max(1,r*.012)))
        if idx%2 and r>60:
            for q in range(6):a=math.radians(rot+idx*5+q*60);c.drawCircle(x+r*.86*math.cos(a),y+r*.86*math.sin(a),r*.022,P(BONE,.8*sh))
    g=inn(seg(u,83,96),2.6)
    if g>0:c.drawCircle(cx,cy,g*1250,P(HAZ,.9,blur=6+50*g));c.drawCircle(cx,cy,g*900,P((255,214,120),.8,blur=6+60*g))
    for a,w,cc in((96,'STOCK',BONE),(120,'YOUR',INK if 0 else BONE),(144,'BUNKER',HAZ)):
        d=t-a;L=24 if w!='BUNKER' else 40
        if 0<=d<L:
            q=lerp(.05,1.,out(seg(d,0,7),3))*(1+d*.008)*lerp(1,9,inn(seg(d,L-8,L),2.4));al=1-seg(d,L-3,L)
            c.save();c.translate(W/2,H/2);c.rotate((1-out(seg(d,0,8)))*-26+(d*.25-3));c.scale(q,q);wd={'STOCK':1240,'YOUR':1040,'BUNKER':1560}[w]
            for z in range(5,0,-1):text(c,w,0+z*5,z*9,width=wd,p=P(INK,al))
            text(c,w,0,0,width=wd,p=P(cc,al));c.restore()
    c.restore()
# =================================================================== 3. the vault  192-288
def s_vault(c,t):
    i=int(t)-192;c.save();shake(c,t,(192,216,222,228,240),17);z=1.055+(.05*seg(t,192,216) if t<216 else 0)
    c.translate(W/2,H/2);c.scale(z,z);c.drawImageRect(img(f'{WD}/p/vault{min(95,max(0,i)):03d}.png'),skia.Rect.MakeXYWH(-W/2,-H/2,W,H),skia.SamplingOptions(skia.CubicResampler.Mitchell()));c.restore()
    for h in(216,222,228):
        if t>=h:
            e=math.exp(-(t-h)/2.2);c.drawRect(skia.Rect.MakeWH(W,H),P(HAZ,.22*e,add=True))
    if t<196:c.drawRect(skia.Rect.MakeWH(W,H),P(HAZ,.5*(1-(t-192)/4),add=True))
    u=seg(t,277,288)
    if u>0:
        r=inn(u,2.2)*1250;c.drawPath(poly(6,r*1.16,W/2,H/2+100*(1-u),-90+u*50),P(BONE));c.drawPath(poly(6,r,W/2,H/2+100*(1-u),-90+u*50),P(GOLD))
# =================================================================== 4. rewards  288-576
def label(c,t,a,n,cc,y=965):
    u=out(seg(t,a+4,a+14));
    if u<=0:return
    c.save();c.clipRect(skia.Rect.MakeXYWH(W/2-330,y-60,660,120));text(c,f'REWARD {n} OF 3',W/2,y+110*(1-u),h=54,f='C',p=P(cc),tr=.05);c.restore()
def rows(c,w,t,p1,p2,sp=9.,h=186,rot=-9):
    c.save();c.translate(W/2,H/2);c.rotate(rot);wd=layout(w+' ','S')[1]*h/layout('H','S')[2]
    for j in range(-4,5):
        o=((t*sp*(1 if j%2 else -1))%wd)
        for q in range(-3,4):text(c,w,q*wd+o,j*h*1.3,h=h,p=p1 if (q+j)%2 else p2,al=0)
    c.restore()
def s_gold(c,t):
    u=t-288;c.save();shake(c,t,(288,312,336),24)
    if t<312:
        c.drawColor(col(GOLD));rays(c,W/2,H/2,14,t*1.4,P((255,214,96),.75))
        text(c,'GOLD',W/2,H/2,width=1820,p=P(INK),fn=lambda i,n:(0,(-1)**i*1100*(1-out(seg(u,-1+i*1.5,5+i*1.5),3)),1,1))
        sprite(c,'gold',u*1.6+2,W/2,H/2+30,lerp(3400,1240,out(seg(u,-1,9),3))-u*3,rot=-20+u,shadow=30);label(c,t,288,1,INK)
    elif t<336:
        c.drawColor(col((26,16,3)));rows(c,'GOLD',t,P(GOLD),P(GOLD,.9,stroke=6),13);sprite(c,'gold',u*1.6+2,W/2+lerp(0,30,seg(t,312,336)),H/2,1180*(1+.10*math.exp(-(t-312)/4)),rot=4+(t-312)*.7,shadow=40)
    else:
        v=t-336;c.drawColor(col(mixc((255,196,50),GOLD,.5)));rays(c,W/2,H/2,14,-t*1.4,P((255,214,96),.6))
        g=io(seg(v,30,46));c.save();cam(c,lerp(1.0,1.12,seg(v,0,48)),r=lerp(-10,6,seg(v,0,48)))
        for a in range(-3,4):
            for b in range(-2,3):
                if a==b==0 and g>0:continue
                d=abs(a)+abs(b);e=back(seg(v,d*1.8-2,6+d*1.8),1.5);x=W/2+(a*380+(b%2)*190)*(1-g);y=H/2+b*285*(1-g)-(1-e)*900
                if a==b==0:sprite(c,'gold',u*1.6+2,W/2,H/2,lerp(1300,430,out(seg(v,-1,9),3)),rot=lerp(20,0,out(seg(v,0,9))),shadow=20)
                elif e>0:sprite(c,'gold',u*1.6+a*5+b*7,x,y,430*(1-g*.6),shadow=16)
        c.restore()
        if g>0:sprite(c,'gold',u*1.6+2,W/2,H/2,lerp(430,1500,inn(seg(v,30,48),2)),rot=lerp(0,-6,g),shadow=30)
    c.restore()
def s_silver(c,t):
    u=t-384;c.save();shake(c,t,(384,408,432),24)
    if t<408:
        c.drawColor(col(SILV));rays(c,W/2,H/2,14,-t*1.2,P((240,243,245),.9))
        for k in range(12):                                              # venetian slats
            y0=H/2-190+k*32;q=out(seg(u,k*.7-1,k*.7+6),3);c.save();c.clipRect(skia.Rect.MakeLTRB(0,y0+16-16.6*q,W,y0+16+16.6*q));text(c,'SILVER',W/2+(-1)**k*(1-q)*520,H/2,width=1840,p=P(INK));c.restore()
        sprite(c,'silver',(384-288)*1.6+2+u*1.6,W/2,H/2+20,lerp(1500,1150,out(seg(u,0,10),3)),rot=-6-u*.5,shadow=30);label(c,t,384,2,INK)
        x=lerp(-700,W+900,seg(u,-1,8))
        q=skia.Path();q.moveTo(x,-50);q.lineTo(x+380,-50);q.lineTo(x+80,H+50);q.lineTo(x-300,H+50);q.close();c.drawPath(q,P((255,255,255),.95));
        if u<8:c.save();c.clipRect(skia.Rect.MakeLTRB(x+300,-50,W+10,H+50));c.drawColor(col(GOLD));sprite(c,'gold',(384-288)*1.6+2+u*1.6,W/2,H/2,1500,rot=-6,shadow=30);c.restore()
    elif t<432:                                                          # kaleidoscope
        v=t-408;c.drawColor(col((17,21,25)));c.save();cam(c,1+.25*math.exp(-v/4)+v*.006,r=v*2.4)
        for ring,(n,r,s) in enumerate(((6,300,460),(12,640,520),(18,1020,560))):
            for k in range(n):
                a=k*2*math.pi/n+(-1)**ring*v*.03;rr=r*back(seg(v,ring*2,8+ring*2),1.4);sprite(c,'silver',u*1.6+ring*8+(k%2)*4,W/2+rr*math.cos(a),H/2+rr*math.sin(a),s,rot=math.degrees(a)+90)
        c.restore();c.drawPath(poly(6,205,W/2,H/2,-90-v*3),P(SILV));text(c,'Ag',W/2,H/2,h=150,p=P(INK),f='S')
    else:                                                                # pyramid, one hit per bar
        v=t-432;tip=inn(seg(v,38,48),2.4);c.drawColor(col(mixc(SILV,TEAL,tip)));c.save();rays(c,W/2,H+500,24,t*.6,P((240,243,245),.8*(1-tip)))
        rows(c,'SILVER',t,P((186,194,199),1-tip),P((186,194,199),1-tip,stroke=5),6,150,0)
        k=0
        for row in range(3):
            for q in range(3-row):
                a=k*6;d=v-a;k+=1
                if d<-5:continue
                e=inn(seg(d,-5,0),2);x=W/2+(q-(2-row)/2)*560+0;y=H/2+330-row*300-(1-e)*1000-tip*(500+row*300);sq=1-.10*math.exp(-max(0,d)/2.)*(d>=0);c.save();c.translate(x-tip*2600,y);c.rotate(-tip*160);c.scale(2-sq,sq);sprite(c,'silver',7,0,0,760,rot=18,shadow=22);c.restore()
        c.restore()
    c.restore()
def wave(c,t,u):
    v=t-504;c.drawColor(col(TDK));c.save();cam(c,1.08+.2*math.exp(-v/4),r=-7+v*.35);pr=[]
    for k in range(44):
        s=(k*.42-v*.17-3);z=.55+.45*math.sin(s*.8+1.2);x=W/2+(k-22)*96-(v*26)%96;y=H/2+310*math.sin(s*.62+k*.11);pr.append((z,k,x,y))
    for z,k,x,y in sorted(pr):sprite(c,'usdt',k*3+u*1.8,x,y,lerp(190,640,z),shadow=10 if z>.6 else 0)
    c.restore()
def s_usdt(c,t):
    u=t-480;c.save();shake(c,t,(480,504,528),22)
    if t<504:
        c.drawColor(col(TEAL))
        for k in range(9,0,-1):c.drawCircle(W/2,H/2,(k*170+t*7)%1530,P((40,196,150),.55,stroke=26))
        text(c,'USDT',W/2,H/2,width=1780,p=P(BONE),fn=lambda i,n:(lerp(-1500,0,out(seg(u,i*1.4-2,i*1.4+7),3)),0,1,1,lerp(-200,0,out(seg(u,i*1.4-2,i*1.4+7),3))))
        q=out(seg(u,-1,12),3);sprite(c,'usdt',u*1.6+30,lerp(-700,W/2,q),H/2+15,lerp(1150,960,q),rot=lerp(-420,0,q),shadow=34);label(c,t,480,3,BONE)
    elif t<528:
        wave(c,t,u)
    else:                                                                # all three, locked in step, then the coin swallows the lens
        v=t-528;z=inn(seg(v,34,48),3);wave(c,t,u);q=[(GOLD,'gold',INK,'GOLD'),(TEAL,'usdt',BONE,'USDT'),(SILV,'silver',INK,'SILVER')]
        for k,(b,n,tc,w) in enumerate(q):
            e=out(seg(v,k*3-1,k*3+8),3);x=k*640-z*1500*(1-k)*-1 if 0 else k*640+(k-1)*z*900;c.save();sl=130;p=skia.Path();y0=(1-e)*(-1)**k*1300
            p.moveTo(x+(sl/2 if k else -300),y0-20);p.lineTo(x+640+(sl/2 if k<2 else 400),y0-20);p.lineTo(x+640-(sl/2 if k<2 else -400),y0+H+20);p.lineTo(x-(sl/2 if k else 300),y0+H+20);p.close();c.clipPath(p,True);c.drawColor(col(b))
            if k==1 and z>0:p2=0
            text(c,w,x+320,y0+H-150,h=112,p=P(tc));sprite(c,n,21+(min(v,34)-34)*1.6 if n=='usdt' else u*1.6+12,x+320,y0+H/2-90,620+20*math.sin(v*.26),rot=0,shadow=24);c.restore()
        if z>0:sprite(c,'usdt',21,W/2,H/2-90*(1-z),620+z*7000);c.drawPaint(P(TDK,seg(v,42,48)))
    c.restore()
# =================================================================== 5. every transaction fills the vault  576-720
RR=random.Random(11);PK=[(RR.uniform(0,1),RR.choice(range(12)),RR.uniform(.7,1.5),RR.choice((GOLD,SILV,(60,220,165)))) for _ in range(190)]
def lane(a,s):
    """a lane from the edge to the middle with one hexagonal kink. s 0..1 -> point"""
    th=math.radians(a*30+15);r0=1250;kx=520;p0=(r0*math.cos(th),r0*math.sin(th));ta=math.radians(round((a*30+15)/60)*60);p1=(kx*math.cos(th),kx*math.sin(th));p2=(210*math.cos(ta),210*math.sin(ta))
    return (lerp(p0[0],p1[0],s/.6),lerp(p0[1],p1[1],s/.6)) if s<.6 else (lerp(p1[0],p2[0],(s-.6)/.4),lerp(p1[1],p2[1],(s-.6)/.4))
def vaulthex(c,x,y,r,fill,t,glow=0):
    if glow:c.drawPath(poly(6,r*1.05,x,y),P(HAZ,.8*glow,blur=70))
    c.drawPath(poly(6,r*1.16,x,y),P(MOSS));c.drawPath(poly(6,r*1.16,x,y),P(BONE,.5,stroke=4));c.drawPath(poly(6,r,x,y),P(INK))
    for k in range(6):a=math.radians(k*60-90);c.drawCircle(x+r*1.08*math.cos(a),y+r*1.08*math.sin(a),r*.04,P(BONE))
    c.save();c.clipPath(poly(6,r*.95,x,y),True)
    for k,cc in enumerate((GOLD,SILV,(40,200,150))):
        lv=cl(fill*3-k);
        if lv<=0:continue
        y0=y+r-(k+lv)*r*2/3;p=skia.Path();p.moveTo(x-r,y+r-k*r*2/3+3)
        for q in range(41):xx=x-r+q*r/20;p.lineTo(xx,y0+r*.035*math.sin(q*.5+t*.45+k)*(lv<1 or k==2))
        p.lineTo(x+r,y+r-k*r*2/3+3);p.close();c.drawPath(p,P(cc))
    c.restore()
def s_tx(c,t):
    u=t-576;c.save();shake(c,t,(576,624,672,684,696,708),20);c.drawColor(col(mixc(TDK,(15,21,13),out(seg(u,0,10)))))
    if t<672:
        z=lerp(2.5,1.,io(seg(u,30,54)))*(1+.02*math.exp(-(u%12)/3));X=lerp(-560,0,io(seg(u,30,54)));X+=lerp(-900,0,out(seg(u,0,30),2));ox=lerp(0,430,io(seg(u,44,58)))
        fill=out(seg(u,46,94),1.3);c.save();cam(c,z,W/2+X,H/2,r=lerp(-24,0,io(seg(u,28,54))));c.translate(W/2+ox,H/2)
        for a in range(12):
            p=skia.Path();p.moveTo(*lane(a,0));p.lineTo(*lane(a,.6));p.lineTo(*lane(a,1));c.drawPath(p,P(OLIVE,1,stroke=16));c.drawPath(p,P(MOSS,.8,stroke=2))
        for ph,a,sp,cc in PK:
            s=(ph+u*.017*sp*(1+u/70))%1;x,y=lane(a,s);x2,y2=lane(a,max(0,s-.05));c.drawLine(x2,y2,x,y,P(cc,.55,stroke=9));c.save();c.translate(x,y);c.rotate(a*30+15);c.drawRect(skia.Rect.MakeXYWH(-13,-9,26,18),P(cc));c.restore()
        vaulthex(c,0,0,230*(1+.05*math.exp(-(u%6)/2)),fill if u>=44 else 0,t,.5*seg(u,46,90));c.restore()
        if t<624:
            q=inn(seg(u,40,48),2);c.save();c.translate(-q*1900,0)
            text(c,'EVERY',110,395,h=205,p=P(BONE),al=-1,fn=lambda i,n:(420*(1-out(seg(u,i*1.2-1,i*1.2+6))),0,1,1,0,seg(u,i*1.2-1,i*1.2+2)))
            text(c,'TRANSACTION',110,668,width=1700,p=P(HAZ),al=-1,fn=lambda i,n:(0,0,1,back(seg(u,11+i,17+i),1.6) if u>11+i else 0));c.restore()
        else:
            v=t-624;q=inn(seg(v,42,48),2)
            for k,(w,cc) in enumerate((('FILLS',BONE),('THE',BONE),('VAULT',HAZ))):
                e=out(seg(v,k*6-1,k*6+7),4);c.save();c.clipRect(skia.Rect.MakeXYWH(0,170+k*255,W,250));text(c,w,110-q*1500,295+k*255+(1-e)*260,h=212,p=P(cc),al=-1);c.restore()
    else:
        v=t-672;zz=out(seg(v,0,10));c.save();cam(c,1.12-.12*zz+.02*math.exp(-(v%12)/3));
        # holders: a field of hexagons that lights up
        for a in range(-11,12):
            for b in range(-6,7):
                x=W/2+(a+(b%2)*.5)*132;y=H/2+b*114;d=math.hypot(x-W/2,y-H/2);k=min(2,int((x)//(W/3)));k=max(0,k);h0=(0,12,24)[k];l=seg(v,h0+3+d/110,h0+9+d/110)*(d>330);cc=(GOLD,SILV,(40,200,150))[k]
                hit=math.exp(-max(0,v-h0-6-d/110)/5)*l;c.drawPath(poly(6,58,x,y),P(mixc((30,41,24),cc,l*.9)));
                if hit>.02:c.drawPath(poly(6,58*(1+.25*hit),x,y),P((255,255,255),.55*hit))
        vaulthex(c,W/2,H/2-95,205*(1+.12*sum(math.exp(-(v-h)/3) for h in(0,12,24) if v>=h)),1-.0*v,t,.8)
        c.restore()
        for k,(n,h0,x1) in enumerate((('gold',0,330),('usdt',12,W/2),('silver',24,W-330))):
            n=('gold','silver','usdt')[k];d=v-h0
            if d>=0:e=out(seg(d,0,11),3);sprite(c,n,d*1.6+4,lerp(W/2,x1,e),lerp(H/2-40,330 if k!=1 else 270,e)-120*math.sin(math.pi*e),lerp(80,600,back(seg(d,0,11),1.5)),shadow=26)
        q=seg(v,-1,6);c.save();c.translate(0,0);e=out(q);c.drawRect(skia.Rect.MakeXYWH(-10,H-330+(1-e)*400,W+20,340),P(INK));hazard(c,skia.Rect.MakeXYWH(0,H-330+(1-e)*400,W,20),t*4)
        if v<36:text(c,'SENDS 3 REWARDS',W/2,H-155,width=1700,p=P(BONE),fn=lambda i,n:(0,300*(1-out(seg(v,i*.5,i*.5+7))),1,1))
        else:text(c,'TO BUNKER HOLDERS',W/2,H-155,width=1700,p=P(HAZ),fn=lambda i,n:(0,0,1,out(seg(v,35.5+i*.3,38+i*.3))));
        c.restore()
    c.restore()
# =================================================================== 6. hold it. get stocked.  720-816
CELL=[(a,b) for b in range(4) for a in range(8)];random.Random(6).shuffle(CELL)
def s_hold(c,t):
    c.save()
    if t<768:
        v=t-720;shake(c,t,(720,744),46,3.4);c.drawColor(col(RED));[c.drawRect(skia.Rect.MakeXYWH(-100,k*135+(v*5)%135-135,W+200,60),P(DEEP,.28)) for k in range(10)];s=lerp(3.2,1.,out(seg(v,-1.5,4),3));sq=1-.22*math.exp(-max(0,v-24)/4)*math.cos((v-24)*.9)*(v>=24)
        c.save();c.translate(W/2,H/2);c.scale(s*(1+v*.0012),s*sq*(1+v*.0012));
        for k in range(12,0,-1):text(c,'HOLD IT.',k*3,k*5,width=1620,p=P(INK))
        text(c,'HOLD IT.',0,0,width=1620,p=P(BONE));c.restore()
        g=io(seg(v,24,34));                                              # jaws close on the words
        for d in(-1,1):y=(0 if d<0 else H)-d*0;hh=g*225;hazard(c,skia.Rect.MakeLTRB(0,0 if d<0 else H-hh,W,hh if d<0 else H),v*6*d,w=80)
        z=inn(seg(v,42,48),2)
        if z>0:c.drawRect(skia.Rect.MakeLTRB(0,0,W,z*H/2+225*(1-z)),P(INK));c.drawRect(skia.Rect.MakeLTRB(0,H-z*H/2-225*(1-z),W,H),P(INK))
    else:
        v=t-768;shake(c,t,(768,780,792,804),14);c.drawColor(col(INK));c.save();cam(c,1.0+.05*seg(v,0,48));cw,ch=W/8,H/4
        for i,(a,b) in enumerate(CELL):
            d=v+4-i*1.2
            if d<0:continue
            k=(a+b*2)%3;e=back(seg(d,0,6),2.2);x,y=(a+.5)*cw,(b+.5)*ch;cc=(GOLD,SILV,TEAL)[k];c.save();c.clipRect(skia.Rect.MakeXYWH(a*cw+3,b*ch+3,cw-6,ch-6));c.save();c.translate(x,y);c.scale(e,e);c.drawRect(skia.Rect.MakeXYWH(-cw/2,-ch/2,cw,ch),P(mixc((255,255,255),cc,.3+.7*seg(d,0,5))));c.restore()
            sprite(c,('gold','silver','usdt')[k],i*5+v*1.6,x,y+(1-e)*220,(265,265,240)[k]*1.0,shadow=9);c.restore()
        c.restore();e=out(seg(v,-3,4));c.save();c.translate(W/2,H/2);c.rotate(-4);hh=172*e*(1+.05*math.exp(-(v%12)/3));c.drawRect(skia.Rect.MakeXYWH(-1300,-hh,2600,2*hh),P(INK));c.save();c.clipRect(skia.Rect.MakeXYWH(-1300,-hh,2600,2*hh));hazard(c,skia.Rect.MakeXYWH(-1300,-hh,2600,22),t*5);hazard(c,skia.Rect.MakeXYWH(-1300,hh-22,2600,22),-t*5)
        text(c,'GET STOCKED.',0,0,width=1660,p=P(BONE),fn=lambda i,n:(0,340*(1-out(seg(v,i*.6-3,i*.6+4))),1,1));c.restore();c.restore()
        z=inn(seg(v,40,48),2)
        if z>0:c.save();c.drawRect(skia.Rect.MakeXYWH(W*(1-z),0,W+10,H),P(HAZ));c.restore()
    c.restore()
# =================================================================== 7. through the rooms  816-912
ROOM=[('c0',14,1.5),('c0',104,1.2),('c1',84,2.),('c1',150,1.),('c2',92,1.4),('c3',92,1.4),('c4',92,1.4),('c5',88,1.4)]
def s_rooms(c,t):
    v=t-816;k=min(7,int(v//12));d=v-k*12;pos=k-1+out(d/9 if d<9 else 1,4) if k else out(seg(d,-3,8),4)-1+0
    pos=pos if k else lerp(-.35,0,out(seg(d,0,8)));c.save();c.drawColor(col(INK));shake(c,t,[816+12*q for q in range(8)],15);vel=1-out(cl(d/9),4)
    G=1990;c.translate(W/2,H/2);sc=lerp(1.03,.86,vel);c.scale(sc,sc);c.skew(-.16*vel*(1 if k else 0),0);c.translate(-W/2,-H/2)
    diag=[(0,0),(1,0),(1,1),(2,1),(2,0),(3,0),(3,1),(4,1)];a=diag[max(0,k-1)];b=diag[k];w=out(cl(d/9),4) if k else 1;cx,cy=lerp(a[0],b[0],w),lerp(a[1],b[1],w)
    for q,(n,f0,sp) in enumerate(ROOM):
        x,y=(diag[q][0]-cx)*G,(diag[q][1]-cy)*(H+70)
        if abs(x)>G*1.2 or abs(y)>H*1.3:continue
        fr=min({'c0':150,'c1':192}.get(n,126),int(f0+max(-6,(v-q*12))*sp));c.save();c.clipRect(skia.Rect.MakeXYWH(x,y,W,H));zz=1.05+.05*cl((v-q*12)/12);c.translate(x+W/2,y+H/2);c.scale(zz,zz);c.drawImageRect(img(f'{WD}/clip/{n}_{max(1,fr):03d}.jpg'),skia.Rect.MakeXYWH(-W/2,-H/2,W,H),skia.SamplingOptions(skia.CubicResampler.Mitchell()));c.restore()
        c.drawRect(skia.Rect.MakeXYWH(x,y,W,H),P(HAZ if q%2 else BONE,1,stroke=16))
    c.restore()
    for a,b,w,cc in((0,24,'ENTER',BONE),(24,48,'THE',BONE),(48,97,'BUNKER',HAZ)):
        if a<=v<b:
            d=v-a;e=out(seg(d,-1,6),3);q=inn(seg(d,b-a-5,b-a),2) if b<97 else 0;c.save();c.translate(W/2,H/2);c.scale(lerp(2.6,1,e)*(1+d*.004),lerp(2.6,1,e)*(1+d*.004)*(1-q));wd={'ENTER':1300,'THE':820,'BUNKER':1440}[w]
            text(c,w,0,0,width=wd,p=P(INK,.55*e,blur=30));text(c,w,0,0,width=wd,p=P(cc,e));c.restore()
    if v<6:c.drawRect(skia.Rect.MakeXYWH(-10,0,W*(1-out(v/6,3)),H),P(HAZ))
# =================================================================== 8. the squeeze  912-960
def s_build(c,t):
    v=t-912;c.drawColor(col(INK))
    if v<37:
        L=[('3 REWARDS',MOSS,BONE),('GOLD',GOLD,INK),('SILVER',SILV,INK),('USDT',TEAL,BONE),('HOLD IT.',DEEP,BONE),('GET STOCKED.',HAZ,INK)];k0=inn(seg(v,29,37),2.2)
        c.save();cam(c,(1+v*.004)*(1-k0*.995),r=k0*200+v*.5);n=min(5,int(v//6))      # every new plate is smaller than the last: movement, not a strobe
        for j in range(n+1):
            d=v-j*6;w,b,f=L[j];e=back(seg(d,-1,4),1.6);r=(1300,860,690,550,435,340)[j]*lerp(.0,1,e) if j else 1300;c.save();c.translate(W/2,H/2);c.rotate((-1)**j*(4+j)+(1-e)*50*(j>0));c.scale(1.3,1)
            if r>5:
                c.drawPath(poly(6,r,0,0),P(b));c.drawPath(poly(6,r,0,0),P(INK,1,stroke=max(5,r*.014)));c.scale(1/1.3,1)
                if j==n:text(c,w,0,0,width=min(1500,r*(1.75 if len(w)>5 else 1.4)),p=P(f))
            c.restore()
        c.restore()
    else:                                                               # silence: one rivet of light
        d=v-37;r=7*(1+.4*math.sin(d));c.drawCircle(W/2,H/2,r*3.5,P(HAZ,.35,blur=22));c.drawCircle(W/2,H/2,r,P((255,236,190)))
        c.drawRect(skia.Rect.MakeXYWH(W/2-900*inn(d/11,3),H/2-1.5,1800*inn(d/11,3),3),P(HAZ,.9))
# =================================================================== 9. the mark  960-1200
SP=[(RR.uniform(0,2*math.pi),RR.uniform(.35,1.),RR.uniform(.4,1.)) for _ in range(70)]
def sparks(c,x,y,d,s=1.,sx=1.):
    if not 0<=d<16:return
    for a,v,l in SP:
        r=v*900*s*(1-math.exp(-d/5));r2=max(0,r-60*v*s*math.exp(-d/6)-10);g=26*(d/8)**2;e=1-d/(16*l)
        if e>0:c.drawLine(x+r2*math.cos(a)*sx,y+r2*math.sin(a)*.8+g*.8,x+r*math.cos(a)*sx,y+r*math.sin(a)*.8+g,P((255,200,110),e,stroke=3.2*e+1,add=True))
def s_logo(c,t):
    v=t-960;i=int(v);c.save();shake(c,t,(960,972,984,996,1056),24,3.)
    if t<1056 and i<86:c.drawImageRect(img(f'{WD}/p/logo{i:03d}.png'),skia.Rect.MakeXYWH(-W*.025,-H*.025,W*1.05,H*1.05),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    else:
        m=out(seg(t,1055,1074),4);dr=seg(t,1056,1200);z=1+.0*m+.035*dr*0;st=img(f'{WD}/still/logo095.png');s=lerp(1.05,.88,m)*(1+.018*(1-(1-dr)**2)*(m>0));ox=lerp(0,-505,m);c.save();c.translate(W/2+ox,H/2);c.scale(s,s)
        q=skia.Paint(Shader=st.makeShader(skia.TileMode.kMirror,skia.TileMode.kMirror,SO,skia.Matrix.Translate(-W*.75,-H*.75).preConcat(skia.Matrix.Scale(W*1.5/st.width(),W*1.5/st.width()))));c.drawPaint(q);c.restore()
        g=skia.Paint(Shader=skia.GradientShader.MakeLinear([(620,0),(1250,0)],[col(INK,0),col(INK,.82*m)]));c.drawRect(skia.Rect.MakeXYWH(-50,-50,W+100,H+100),g)
    if v<4:c.drawRect(skia.Rect.MakeXYWH(-50,-50,W+100,H+100),P((255,226,170),.75*(1-v/4)))
    for h,x,y in((0,1200,560),(12,1090,560),(24,1060,570),(36,760,560)):sparks(c,x,y,v-h,1.)
    c.restore()
    if t>=1056:
        d=t-1056;x0=905;c.save();shake(c,t,(1056,1134),12)
        sparks(c,1390,400,d,1.2)
        n=lambda i,n:(0,0,*(lambda e:(e,e))(lerp(2.2,1,out(seg(d,i*.7-2,i*.7+5),3))),0,seg(d,i*.7-2,i*.7+1))
        text(c,'$BUNKER',x0,372,width=900,p=P((0,0,0),.6,blur=16),al=-1,fn=n);text(c,'$BUNKER',x0,372,width=900,p=P(BONE),al=-1,fn=n)
        for k,(a,w,cc) in enumerate(((24,'End times are near.',BONE),(30,'Stock your $BUNKER with essentials;',BONE),(36,'Gold, Silver & USDT.',HAZ))):
            e=out(seg(d,a,a+12));y=530+k*72;c.save();c.clipRect(skia.Rect.MakeXYWH(x0-10,y-38,1020,78));text(c,w,x0+3,y+84*(1-e),h=46 if k!=1 else 45,f='C',p=P(cc),al=-1);c.restore()
        e=out(seg(d,76,86),4);
        if e>0:
            c.save();c.clipRect(skia.Rect.MakeXYWH(x0,760,900*e,130));c.drawRect(skia.Rect.MakeXYWH(x0,760,900,100),P(HAZ));text(c,'bunkertoken.xyz',x0+30,810,h=44,f='S',p=P(INK),al=-1);text(c,'@BunkerTokenX',x0+872,810,h=33,f='C',p=P(INK),al=1);c.restore()
        c.restore()
SC=[(0,96,s_hook,10),(96,192,s_tunnel,8),(192,288,s_vault,2),(288,384,s_gold,8),(384,480,s_silver,8),(480,576,s_usdt,8),(576,720,s_tx,5),(720,816,s_hold,8),(816,912,s_rooms,12),(912,960,s_build,8),(960,1200,s_logo,2)]
HITS=[0,12,24,48,96,120,144,192,216,222,228,240,288,312,336,384,408,432,480,504,528,576,624,672,684,696,708,720,744,768,816,828,840,852,864,876,888,900,960,972,984,996,1056]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VG=(1-.34*(((xx-W/2)/(W/2))**2*.6+((yy-H/2)/(H/2))**2*.5)**1.3)[...,None]
GR=np.random.default_rng(1).normal(0,1,(4,H+64,W+64)).astype(np.float32);GR=np.stack([cv2.GaussianBlur(g,(0,0),.7)*1.6 for g in GR])
def frame(f):
    a,b,fn,k=next(s for s in SC if s[0]<=f<s[1]);acc=np.zeros((H,W,3),np.float32)
    if f>=1100 or 1040<=f<1055:k=1
    elif f>=1055:k=10 if f<1076 else 3
    for j in range(k):
        s=skia.Surface(W,H);c=s.getCanvas();fn(c,min(f+.55*j/k,b-.001));acc+=s.toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3]
    i=acc/k
    e=sum(math.exp(-(f-h)/2.2) for h in HITS if 0<=f-h<10)
    if e>.08:                                                            # lens splits on every hit
        d=1+.0065*min(1.2,e)
        for ch,q in((2,d),(0,1/d)):M=np.float32([[q,0,W/2*(1-q)],[0,q,H/2*(1-q)]]);i[...,ch]=cv2.warpAffine(i[...,ch],M,(W,H),borderMode=cv2.BORDER_REFLECT)
    sm=cv2.resize(i,(W//4,H//4),interpolation=cv2.INTER_AREA);gl=cv2.GaussianBlur(np.maximum(0,sm-150)*1.5,(0,0),16);i+=cv2.resize(gl,(W,H))*(.20 if f>=960 or 192<=f<288 else .12)
    i*=VG;g=GR[f%4][(f*13)%64:(f*13)%64+H,(f*29)%64:(f*29)%64+W];i+=g[...,None]*4.2*(1-.5*i/255)
    return np.clip(i,0,255).astype(np.uint8)
if __name__=='__main__':
    o=sys.argv[3] if len(sys.argv)>3 else WD+'/o';os.makedirs(o,exist_ok=True)
    for r in sys.argv[2].split(','):
        q=list(map(int,r.split(':')));q=q+[1]*(3-len(q)) if len(q)>1 else [q[0],q[0]+1,1]
        for f in range(*q):cv2.imwrite(f'{o}/{f:04d}.jpg',frame(f),[cv2.IMWRITE_JPEG_QUALITY,97])
