"""Bunker TV, a 16.7 s spoof broadcast. 1920x1080, 30 fps, 500 frames. REEL=<dir> python broadcast.py <outdir> frames a:b:s | sound | encode
An obvious joke on purpose: own station name, own chime, and a permanent NOT A REAL ALERT line. Never use real alert tones here."""
from pack import *
import subprocess
O=sys.argv[1];os.makedirs(O+'/f',exist_ok=True);NF=500;GRN=(150,255,170);CUTS=(54,150,270,390)
def typed(c,s,x,y,h,u,f='M',cc=BONE,al=-1):
    n=int(len(s)*cl(u));ww=layout(s,f)[1]*h/layout('H',f)[2];x0=x if al<0 else x-ww/2
    if n:text(c,s[:n],x0,y,h=h,f=f,p=P(cc),al=-1)
def bars(c,t):
    B=[(190,186,166),(196,150,40),(36,140,110),(64,96,56),(150,60,40),(110,24,18),(28,44,64)]
    for i,b in enumerate(B):c.drawRect(Rc(i*W/7,0,W/7+1,760),P(b));c.drawRect(Rc(i*W/7,760,W/7+1,90),P(B[6-i] if i%2 else INK))
    c.drawRect(Rc(0,850,W,240),P((16,20,16)));shp(c,poly(6,330,W/2,430,0),INK,22,BONE);mask(c,W/2,400,.72,'flat');tx(c,'BUNKER TV',W/2,700,width=760,fill=BONE,line=INK,lw=16);text(c,'PLEASE STAND BY. SOMEONE IS LOOKING FOR THE CABLE.',W/2,960,h=38,f='M',p=P(BONE))
def interrupt(c,t):
    c.drawColor(col((16,30,48)))
    for k in range(9):c.drawPath(poly(6,200+k*170+(t*3)%170,W/2,H/2,t*.25),P((44,74,104),.7,stroke=10))
    u=lambda a:out(seg(t,a,a+7),3)
    if u(4):tx(c,'WE INTERRUPT',W/2,330,width=1240*lerp(1.5,1,u(4)),fill=BONE,line=INK,lw=18,a=u(4))
    if u(18):tx(c,'YOUR BEANS',W/2,560,width=1460*lerp(1.5,1,u(18)),fill=HAZ,line=INK,lw=20,a=u(18))
    if t>40:typed(c,'FOR A MESSAGE FROM SLIGHTLY BELOW GROUND',W/2,790,40,(t-40)/26,cc=BONE,al=0)
def anchor(c,t):
    c.drawColor(col((40,54,34)))
    for y in range(5):
        for x in range(9):c.drawPath(poly(6,120,x*236+(y%2)*118,y*206,0),P((54,72,44),1,stroke=8))
    c.save();c.translate(1370,350);c.rotate(2);c.drawRect(Rc(-400,-245,800,490),P(BONE));c.clipRect(Rc(-380,-225,760,450));c.drawColor(col((206,50,24)));radial(c,60,60,420,col((255,176,60)),col((180,34,18)));c.save();c.translate(-500,130);c.scale(.62,.62);c.drawPath(SK[0],P((90,18,10)));c.restore();c.save();c.translate(-430,170);c.scale(.6,.6);c.drawPath(SK[1],P((40,10,8)));c.restore();c.drawRect(Rc(-400,165,800,90),P((40,10,8)))
    for k in range(3):d=((t/40)+k/3)%1;c.drawCircle((-220,60,250)[k],130,30+90*out(d,2),P((255,226,150),.6*(1-d)))
    c.restore();text(c,'THE SURFACE, EARLIER',1370,640,h=30,f='M',p=P(BONE))
    b=5*math.sin(t*.9)*(1 if 10<t<100 else .3);mask(c,560,400+b,1.12,'calm' if t<78 else 'wide',rot=2.2*math.sin(t*.21),body=True)
    p=skia.Path();p.addPoly([skia.Point(*q) for q in((-20,760),(1940,760),(1940,1100),(-20,1100))],True);shp(c,p,(112,72,38),14);mug(c,960,712,.9,t/45);ln(c,[(330,790),(330,690),(400,640)],INK,16);shp(c,rp(384,600,60,74,28),STEEL,10)
    for k in range(3):c.save();c.translate(690+k*8,746-k*10);c.rotate(-4+k*3);shp(c,rp(-80,-8,160,16,3),BONE,5);c.restore()
    e=out(seg(t,8,18),4);c.save();c.translate(-W*(1-e),0);c.drawRect(Rc(0,806,1500,132),P(RED));c.drawRect(Rc(0,806,26,132),P(HAZ));text(c,'END TIMES ARE NEAR.',66,872,h=74,p=P(BONE),al=-1);c.restore()
    c.drawRect(Rc(0,952,W,90),P(INK));s='BEANS: STABLE   ///   DOOR: SHUT   ///   SURFACE: NOT GREAT   ///   MORALE: ALSO BEANS   ///   GM   ///   ';text(c,s+s,-t*9,998,h=36,f='M',p=P(HAZ),al=-1)
def lst(c,t):
    c.drawColor(col((5,16,9)));typed(c,'STOCK YOUR $BUNKER WITH ESSENTIALS;',130,170,56,t/18,cc=GRN);c.drawRect(Rc(130,232,1660*io(t/20),5),P(GRN))
    for k,(kk,n,s) in enumerate((('gold','GOLD','HEAVY. SHINY. BAD PILLOW.'),('silver','SILVER','ALSO SCARES WEREWOLVES.'),('usdt','USDT','FITS UNDER THE DOOR.'))):
        a=24+k*24;y=370+k*210
        if t<a:continue
        e=back(seg(t,a,a+8));c.drawRect(Rc(134,y-52,104,104),P(GRN,1,stroke=9));sprite(c,kk,((6,10,4)[k]+5*math.sin((t-a)*.09))%48,480,y,360*max(.01,e));text(c,n,700,y-24,h=80,p=P(GRN),al=-1);typed(c,s,704,y+58,28,(t-a-5)/12,cc=GRN)
        if t>a+6:q=out(seg(t,a+6,a+11));ln(c,[(150,y-4),(180,y+28)],HAZ,20) if q>.1 else None;ln(c,[(180,y+28),(lerp(180,262,q),lerp(y+28,y-70,q))],HAZ,20) if q>.3 else None
def end(c,t):
    f=int(cl(20+t*.4,1,46));p=f'{WD}/clip/c0_{f:03d}.jpg';i=img(p);z=1.05+.0012*t;c.save();cam(c,z);c.drawImageRect(i,Rc(0,0,W,H),SO);c.restore();c.drawRect(Rc(0,0,W,H),P(INK,.5))
    e=out(seg(t,3,11),3);tx(c,'$BUNKER',W/2,430,width=1300*lerp(1.6,1,e),fill=BONE,line=INK,lw=22,a=e)
    if t>16:e=out(seg(t,16,24));c.drawRect(Rc(W/2-470*e,640,940*e,116),P(HAZ))
    if t>21:text(c,'bunkertoken.xyz',W/2,700,h=52,p=P(INK))
    if t>30:typed(c,'WE NOW RETURN YOU TO YOUR BEANS.',W/2,860,38,(t-30)/20,cc=BONE,al=0)
def content(c,f):
    if f<54:bars(c,f)
    elif f<150:interrupt(c,f-54)
    elif f<270:anchor(c,f-150)
    elif f<390:lst(c,f-270)
    else:end(c,f-390)
    c.drawRect(Rc(W-690,34,650,52),P(INK,.72));text(c,'COMEDY. NOT A REAL ALERT.',W-365,60,h=26,f='M',p=P(BONE));text(c,'BTV 01',110,62,h=32,p=P(BONE,.85),al=-1)
gy,gx=np.mgrid[0:H,0:W].astype(np.float32);nx=(gx-W/2)/(W/2);ny=(gy-H/2)/(H/2);r2=nx*nx+ny*ny
BX=(nx*(1+.028*ny*ny+.012*r2)*W/2+W/2);BY=(ny*(1+.045*nx*nx+.012*r2)*H/2+H/2);VIG=np.clip(1.06-.34*r2**1.5,0,1.05)[...,None]
SL=(1-.17*(.5+.5*np.cos(gy*2*math.pi/4)))[...,None]
def frame(f):
    s=skia.Surface(W,H);c=s.getCanvas();content(c,f);i=arr(s)[...,:3].astype(np.float32);g=np.random.default_rng(f)
    st=max([0]+[1-abs(f-q)/5 for q in CUTS if abs(f-q)<5])
    y=cv2.cvtColor(i/255,cv2.COLOR_BGR2YCrCb);ch=cv2.GaussianBlur(y[...,1:],(31,1),7);ch=np.roll(ch,7,1);y=np.dstack([cv2.GaussianBlur(y[...,:1],(5,1),1.1),ch]);i=cv2.cvtColor(y.astype(np.float32),cv2.COLOR_YCrCb2BGR)*255
    rows=np.arange(H);d=1.6*np.sin(rows*.03+f*.9)+(rows>H-26)*(18+10*g.random());b=(f*7)%(H+300)-150;d=d+7*np.exp(-((rows-b)/26)**2)
    d=d+st*90*np.sin(rows*.011+f)*np.exp(-((rows-(f*97)%H)/190.)**2);roll=0
    if st>0:roll=int(st*160*g.random())
    mx=(BX+np.interp(BY.ravel(),rows,d).reshape(BY.shape)).astype(np.float32);my=((BY+roll)%H).astype(np.float32) if roll else BY.astype(np.float32)
    i=cv2.remap(i,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    n=cv2.resize(g.normal(0,1,(H//2,W//3)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None];i=i*(1-.8*st)+st*(62+58*n);i+=n*5
    hb=np.exp(-((rows-b)/60.)**2)[:,None,None]*9;i+=hb;bl=cv2.resize(cv2.GaussianBlur(cv2.resize(i,(W//4,H//4)),(0,0),10),(W,H));i=i*.93+bl*.17;i*=SL*VIG*1.05
    if f<10:                                                             # tube warms up
        u=out(f/9,2);h=max(3,int(H*u*u));k=np.zeros_like(i);j=cv2.resize(i,(W,h));k[(H-h)//2:(H-h)//2+h]=j;i=k+(1-u)*60*np.exp(-((rows-H/2)/(20+300*u))**2)[:,None,None]
    if f>=478:                                                           # and switches off
        u=seg(f,478,484);v=seg(f,484,490);h=max(4,int(H*(1-out(u,3))));w=max(6,int(W*(1-out(v,3))));k=np.zeros_like(i);j=cv2.resize(i,(w,h))*(1+u)+90*u;k[(H-h)//2:(H-h)//2+h,(W-w)//2:(W-w)//2+w]=j;i=k*(1-seg(f,489,497));i=i+cv2.GaussianBlur(cv2.resize(i,(W//4,H//4)),(0,0),9).repeat(4,0).repeat(4,1)*.8
    return np.clip(i,0,255).astype(np.uint8)
def sound():
    from sound import T as TT,R as SR,band,noise,env,clank,thud,modes
    n=int(NF/30*SR);L=np.zeros((n,2));rng=np.random.default_rng(2)
    def add(f,y,g=1.,pan=0.):
        i=int(f/30*SR);m=min(len(y),n-i)
        if m>0:L[i:i+m,0]+=y[:m]*g*(1-max(0,pan));L[i:i+m,1]+=y[:m]*g*(1+min(0,pan))
    t=TT(NF/30);L+=((.012*np.sin(2*np.pi*60*t)+.008*np.sin(2*np.pi*180*t))*(t<16.0))[:n,None];L+=(band(rng.standard_normal(n),900,7000)*.010*(t[:n]<16.0))[:,None]
    def tone(fr,d,a=.004,r=.25):x=TT(d);return (np.sin(2*np.pi*fr*x)+.35*np.sin(4*np.pi*fr*x)+.15*np.sin(6*np.pi*fr*x))*np.minimum(1,x/a)*np.exp(-x/r)*np.minimum(1,(d-x)/.02)
    add(0,thud(.6),.5);add(1,noise(.5,2000,9000)*env(.5,.01,.12),.18)
    for k,q in enumerate((523,659,392)):add(14+k*7,tone(q,1.1,.004,.4),.2)                            # station chime
    for q in CUTS:add(q-5,noise(.36,500,9000)*np.hanning(int(.36*SR)),.34);add(q,clank(180,1,.6),.22)
    for f in(58,72):add(f,thud(1.),.8);add(f,clank(220,.7,.7),.3)
    def keys(f0,f1,st=1.6):
        f=f0
        while f<f1:add(f,noise(.03,1500,6500)*env(.03,.0006,.006),.16+.08*rng.random(),rng.uniform(-.3,.3));f+=st
    keys(94,120);keys(270,288,1.1);keys(420,440)
    M=[0,3,7,10,12,10,7,3];x=np.zeros(n)                                                               # bed: walking bass and brushes, 120 bpm
    for k in range(int((476-62)/7.5)):
        f=62+k*7.5
        if any(q-6<f<q+4 for q in CUTS):continue
        if k%2==0:d=.42;u=TT(d);fr=55*2**(M[(k//2)%8]/12);add(f,np.tanh(2*(np.sin(2*np.pi*fr*u)+.4*np.sin(4*np.pi*fr*u)))*np.exp(-u/.2)*np.minimum(1,(d-u)/.03),.26)
        add(f,noise(.09,5000,13000)*env(.09,.002,.02 if k%4 else .04),.10,.3);
        if k%4==2:add(f,noise(.2,1200,7000)*env(.2,.002,.05),.17,-.2)
    f=162
    while f<252:                                                                                       # the newsreader mumbles through the mask
        d=rng.uniform(.07,.15);u=TT(d);p=rng.choice([110,123,131,147])*(1-.4*u);v=band(np.sign(np.sin(2*np.pi*np.cumsum(p*np.ones(len(u)))/SR)),250,rng.choice([700,1000,1500]));add(f,v/np.abs(v).max()*np.hanning(len(u)),.17);f+=d*30+rng.choice([.4,.6,3.5],p=[.5,.35,.15])
    for k in range(3):a=294+k*24;add(a,thud(.8),.6);add(a,clank((620,760,430)[k],.8,1.),.3);add(a+6,tone((784,988,1175)[k],.5,.003,.14),.22)
    add(393,thud(1.),1.);add(393,clank(150,1,1.6),.45);add(406,thud(.7),.5)
    add(478,tone(1400,.35,.002,.09)*np.linspace(1,.2,int(.35*SR)),.10);add(478,thud(.5),.45)
    o=np.tanh(L/np.abs(L).max()*2.0)/np.tanh(2.0)*.86;o[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',O+'/bc.wav'],input=o.astype(np.float32).tobytes(),check=True)
if __name__=='__main__':
    m=sys.argv[2]
    if m=='sound':sound()
    elif m=='encode':subprocess.run(f'ffmpeg -loglevel error -y -framerate 30 -i {O}/f/%04d.jpg -i {O}/bc.wav -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 28M -vf scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 224k -shortest -movflags +faststart {O}/bunker-tv.mp4',shell=True,check=True)
    else:
        q=list(map(int,sys.argv[3].split(':'))) if ':' in sys.argv[3] else None
        for f in(range(*q) if q else map(int,sys.argv[3].split(','))):cv2.imwrite(f'{O}/f/{f:04d}.jpg',frame(f),[cv2.IMWRITE_JPEG_QUALITY,95])
