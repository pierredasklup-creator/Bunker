"""Six print-style posters, 2160x2700 (4:5). REEL=<dir> python posters.py <outdir> [names]"""
from pack import *
O=sys.argv[1];os.makedirs(O,exist_ok=True);PW,PH=1080,1350
def lin(c,a,b,y0=0,y1=PH):c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[col(a),col(b)]),Dither=True))
def sun(c,x,y,n,rot,cc,a=1.):rays(c,x,y,n,rot,P(cc,a),2200)
def foot(c,fill=BONE,bg=INK,y=1262):
    c.drawRect(Rc(0,y,PW,PH-y),P(bg));text(c,'$BUNKER',60,y+44,h=34,p=P(fill),al=-1);text(c,'bunkertoken.xyz',PW-60,y+44,h=27,p=P(HAZ),al=1)
def sk(c,i,y,fill,s=1.,x=0):c.save();c.translate(x,y);c.scale(s,s);c.drawPath(SK[i],P(fill));c.restore()
def stock(c):
    c.drawColor(col((196,52,26)));[c.drawPath(poly(6,1300*.8**k,540,590),P(((214,74,30),(196,52,26))[k%2])) for k in range(6)];c.drawPath(poly(6,455,540,590),P(HAZ))
    mask(c,540,590,1.32,'calm',body=True,look=(0,.2))
    tx(c,'STOCK YOUR',540,118,width=940,fill=BONE,line=INK,lw=13)
    for k in range(5):bar3(c,92+k*216,1010,.82,GOLD)
    for k in range(4):bar3(c,200+k*216,916,.82,SILV)
    c.drawRect(Rc(0,1046,PW,300),P(INK));tx(c,'BUNKER',540,1150,width=960,fill=HAZ);foot(c)
def hold(c):
    c.drawColor(col((38,52,30)));c.drawRect(Rc(0,470,PW,900),P((92,112,66)))
    sun(c,540,1200,18,0,(104,126,74),.8);c.save();c.clipRect(Rc(0,0,PW,470));c.drawRect(Rc(0,0,PW,470),P((40,36,30)));c.restore()
    r=random.Random(8)                                                                  # the weight above
    for row in range(7):
        x=-80+r.uniform(-60,0);y=row*70-10
        while x<PW+60:
            w=r.uniform(90,190);p=skia.Path();j=lambda:r.uniform(-14,14);p.addPoly([skia.Point(x+8+j(),y+6+j()*.6),skia.Point(x+w-8+j(),y+6+j()*.6),skia.Point(x+w-6+j(),y+62+j()*.6),skia.Point(x+6+j(),y+62+j()*.6)],True);shp(c,p,mixc((94,84,68),(150,60,30),r.random()*.75*(1-row/8)),7);x+=w
    c.save();c.translate(0,-0);sk(c,0,34,INK,.8);c.restore()
    p=skia.Path();p.addPoly([skia.Point(-20,458),skia.Point(1100,470),skia.Point(1100,530),skia.Point(-20,520)],True);shp(c,p,(150,146,128),11)
    for x in(230,560,850):ln(c,[(x,470),(x+24,494),(x+6,524)],INK,6)
    o,w,ch=layout('HOLD','S');k=960/w;c.save();c.translate(60,1062);c.scale(k,520/ch)
    for g,gx,gw in o:c.save();c.translate(gx,0);q=P(INK,stroke=26/k);c.drawPath(g,q);c.drawPath(g,P(BONE));c.restore()
    c.restore()
    p=skia.Path();p.addPoly([skia.Point(*q) for q in((-20,1064),(1100,1064),(1100,1280),(-20,1280))],True);shp(c,p,(58,48,36),11)
    mask(c,540,1130,.62,'mad',body=True);glove(c,392,1156,.62,-10);glove(c,688,1156,.62,10,-1)
    tx(c,'THE',206,1164,h=74,fill=HAZ,line=INK,lw=12);tx(c,'LINE.',884,1164,h=74,fill=HAZ,line=INK,lw=12);foot(c)
def gold(c):
    lin(c,(250,196,70),(214,98,22));sun(c,540,690,20,3,(255,216,110),.75)
    for i,y,cc,s in((1,1000,(196,92,28),1.),(0,1090,(120,48,16),.95)):sk(c,i,y,cc,s,40);c.drawRect(Rc(0,y-2,PW,500),P(cc))
    c.drawCircle(540,640,300,P((255,236,170),.55,blur=60));sprite(c,'gold',6,540,640,1240,-32,shadow=26)
    c.drawRect(Rc(0,1086,PW,300),P(INK));tx(c,'GOLD',540,180,width=900,fill=INK);c.save();text(c,'THE OLDEST RESERVE THERE IS.',540,1134,h=40,f='C',p=P(BONE));text(c,'NOW IT LIVES UNDERGROUND.',540,1204,h=40,f='C',p=P(HAZ));c.restore();foot(c)
def silver(c):
    lin(c,(22,34,50),(72,92,112));c.drawCircle(540,640,372,P((226,232,236)));c.drawCircle(540,640,372,P((120,136,150),stroke=8))
    for x,y,r in((380,480,54),(690,760,78),(450,850,40),(720,450,32)):c.drawCircle(x,y,r,P((196,206,214)))
    rr=random.Random(3)
    for k in range(90):x,y=rr.uniform(0,PW),rr.uniform(230,900);c.drawCircle(x,y,rr.uniform(1,3.2),P(BONE,.8)) if math.hypot(x-540,y-640)>390 else None
    for x,a in((150,-1.25),(930,-1.95)):beam(c,x,1090,a,.07,P((200,220,235),.22))
    for i,y,cc,s in((1,1020,(34,48,64),1.),(0,1092,(14,20,28),.95)):sk(c,i,y,cc,s,60);c.drawRect(Rc(0,y-2,PW,500),P(cc))
    sprite(c,'silver',10,540,640,1220,22,shadow=30);tx(c,'SILVER',540,160,width=960,fill=(226,232,236))
    text(c,'HALF METAL. HALF MOONLIGHT.',540,1160,h=44,f='C',p=P(BONE));foot(c)
def usdt(c):
    c.drawColor(col((4,40,32)));n=11
    for k in range(n):
        r=1150*(.72**k);cc=(18,120,92) if k%2==0 else (6,58,46);c.drawPath(poly(6,r,540,640,-90+k*5),P(mixc(cc,(160,235,205),k/n*.6)))
    c.drawCircle(540,640,250,P((220,255,240),.55,blur=70));sprite(c,'usdt',4,540,640,1060,0,shadow=30)
    tx(c,'USDT',540,160,width=900,fill=BONE,line=(4,40,32),lw=14);c.drawRect(Rc(0,1086,PW,300),P((4,30,24)));text(c,'THE DOLLAR THAT TOOK THE STAIRS.',540,1164,h=44,f='C',p=P(BONE));foot(c,bg=INK)
def enter(c):
    lin(c,(190,36,18),(250,130,40),0,470);c.drawCircle(780,330,130,P((255,206,90)))
    for i,y,cc,s in((1,400,(150,34,18),.9),(0,452,(60,14,10),.75)):sk(c,i,y,cc,s,30)
    c.drawRect(Rc(0,448,PW,1000),P((52,40,28)));r=random.Random(5)
    for k in range(110):x,y=r.uniform(0,PW),r.uniform(480,1250);s=r.uniform(6,26);c.drawPath(poly(r.choice((5,6,7)),s,x,y,r.uniform(0,90)),P(mixc((78,62,44),(32,24,18),r.random())))
    c.drawRect(Rc(0,446,PW,22),P(INK))
    shp(c,rp(168,390,184,70,8),(150,146,128),9);hazard(c,Rc(172,436,176,20),0,w=20);c.drawRect(Rc(222,440,76,300),P(INK));c.drawRect(Rc(230,440,60,300),P((120,112,88)))
    for k in range(9):ln(c,[(236,462+k*32),(284,462+k*32)],INK,7)
    H6=skia.Path();H6.addRRect(RR(90,690,900,440,70));shp(c,H6,(236,196,112),20,(120,120,104));c.drawPath(H6,P(INK,stroke=8));c.save();c.clipPath(H6,doAntiAlias=True)
    q=skia.Paint(Shader=skia.GradientShader.MakeRadial((540,740),560,[col((255,232,160)),col((206,140,60))]));c.drawPaint(q);c.drawRect(Rc(0,1062,PW,120),P((110,70,38)));c.drawRect(Rc(0,1062,PW,9),P(INK));c.drawRect(Rc(222,680,76,382),P(INK));c.drawRect(Rc(230,680,60,382),P((150,120,70)))
    for k in range(12):ln(c,[(236,700+k*31),(284,700+k*31)],INK,7)
    ln(c,[(560,690),(560,730)],INK,6);p=skia.Path();p.addPoly([skia.Point(*z) for z in((522,766),(598,766),(576,728),(544,728))],True);shp(c,p,MOSS,7);c.drawCircle(560,772,13,P((255,250,210)))
    for y in(846,):
        shp(c,rp(660,y,286,16,4),(110,70,38),6)
        for k,cc in enumerate((RED,MOSS,TEAL)):can(c,708+k*92,y-52,.32,'BEANS',cc)
    for k in range(3):bar3(c,720+k*96,1040,.32,GOLD)
    for k in range(2):bar3(c,768+k*96,1003,.32,SILV)
    coin(c,816,944,36);mask(c,500,930,.42,'happy',body=True);c.drawRect(Rc(390,1040,226,20),P((110,70,38)));shp(c,rp(384,1026,240,20,6),(150,96,52),7);mug(c,604,992,.42,label='GM');c.restore()
    tx(c,"IT'S NICER",540,92,width=760,fill=BONE,line=INK,lw=11);tx(c,'DOWN HERE.',540,200,width=760,fill=HAZ,line=INK,lw=11)
    tx(c,'ENTER THE BUNKER',540,1192,width=880,fill=BONE,line=INK,lw=9);foot(c)
L=dict(stock_your_bunker=stock,hold_the_line=hold,gold=gold,silver=silver,usdt=usdt,enter_the_bunker=enter)
if __name__=='__main__':
    for k,(n,f) in enumerate(L.items()):
        if len(sys.argv)>2 and not any(n.startswith(a) for a in sys.argv[2:]):continue
        def fr(c):
            f(c)
            c.drawRect(Rc(16,16,PW-32,PH-32),P(BONE,1,stroke=6))
        i=printed(arr(surf(PW,PH,fr,2)),k+3,.32);cv2.imwrite(f'{O}/{k+1}_{n}.jpg',i,[cv2.IMWRITE_JPEG_QUALITY,93]);print(n)
