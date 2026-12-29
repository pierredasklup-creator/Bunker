"""Eight seamless reaction loops, 25 fps, drawn at 1920x1080. REEL=<dir> python loops.py <outdir> <name> [frame,frame]  -> <name>.gif + <name>.mp4"""
from pack import *
import subprocess
O=sys.argv[1];os.makedirs(O,exist_ok=True);T2=2*math.pi
def vaultshot(c,i):c.drawImageRect(img(f'{WD}/p/vault{int(cl(i,0,95)):03d}.png'),Rc(0,0,W,H),skia.SamplingOptions(skia.CubicResampler.Mitchell()))
def big(c,s,y,w,fill=BONE,u=1.,rot=-3,lw=20):k=lerp(2.4,1,out(u,3));tx(c,s,W/2,y,width=w*k,fill=fill,line=INK,lw=lw*k,rot=rot,a=cl(u*4)) if u>0 else None
def doorsshut(c,t,n):                                             # door swings in, slams, holds, whips back open
    f=t*n;u=seg(f,0,18);k=lerp(84,42,inn(u,2.2)) if f<n-8 else lerp(42,84,io(seg(f,n-8,n)))
    c.save();e=20*math.exp(-(f-18)/3) if f>=18 else 0;c.translate(W/2+e*math.sin(f*2.6),H/2+e*math.cos(f*3.1));c.scale(1.04,1.04);c.translate(-W/2,-H/2);vaultshot(c,k);c.restore()
    if f>=18:big(c,"DOOR'S SHUT.",850,1500,HAZ,seg(f,18,23) if f<n-7 else 1-seg(f,n-7,n-3))
def goldrain(c,t,n):
    c.drawColor(col((52,20,6)));radial(c,W/2,H/2,1200,col((206,112,20)),col((58,20,6)));r=random.Random(4)
    for z in range(3):
        for k in range((26,15,7)[z]):
            x=r.uniform(-60,W+60);ph=r.random();v=1+(z>1)*0;s=(190,330,620)[z]*r.uniform(.85,1.15);y=((ph+t*v)%1)*(H+2*s)-s;kk='gold' if r.random()<.72 else ('silver','usdt')[r.random()<.5]
            sprite(c,kk,(r.randrange(48)+t*48*r.choice((1,-1)))%48,x,y,s,r.uniform(0,360),shadow=0,a=(.65,1,1)[z])
    tx(c,'IT\'S RAINING',W/2,440,width=1300,fill=BONE,line=INK,lw=20,rot=-3);tx(c,'ESSENTIALS',W/2,660,width=1400,fill=HAZ,line=INK,lw=20,rot=-3)
def incoming(c,t,n):
    c.drawColor(col((120,14,8)));a=t*T2
    for k in range(9,-1,-1):r=170*(k+(t*2)%1);c.drawPath(poly(6,r,W/2,430,0),P(mixc((206,44,22),(96,10,6),cl(r/1500)),1,stroke=46))
    for q in(-1,1):beacon(c,W/2+q*690,560,1.5,.5+.5*math.sin(a*2+(q>0)*math.pi))
    j=lambda s,q:6*math.sin(t*T2*s+q);mask(c,W/2+j(6,0),430+j(5,1),1.35,'wide',body=True,look=(math.sin(a),.1));k=1+.03*math.sin(t*T2*4);tx(c,'INCOMING!',W/2,900,width=1500*k,fill=BONE,line=INK,lw=22,rot=-2)
def holdit(c,t,n):
    c.drawColor(col((178,98,20)));c.save();c.rotate(-8)
    for y in range(-1,9):
        o,w,ch=layout('HOLD IT.   ','S');k=150/ch;d=(t if y%2 else 1-t)*w*k
        for x in range(-2,5):text(c,'HOLD IT.',x*w*k+d-600,y*200+140,h=150,p=P((206,122,30)),al=-1)
    c.restore();e=1-abs(2*t-1);p=1+.05*math.sin(t*T2*2);mask(c,W/2,400,1.3*p,'mad',body=True,rot=3*math.sin(t*T2))
    b=9*math.sin(t*T2*2);c.save();c.translate(W/2,870+b);c.rotate(-2+1.2*math.sin(t*T2));shp(c,rp(-760,-150,1520,300,22),(120,84,46),16);ln(c,[(-740,-70),(740,-70)],(92,62,32),7);ln(c,[(-740,84),(740,84)],(92,62,32),7);text(c,'HOLD IT.',0,0,width=1260,p=P(BONE));glove(c,-690,-110,1.25,90);glove(c,690,-110,1.25,90,-1);c.restore()
def getstocked(c,t,n):
    c.drawColor(col(INK));Q=(HAZ,(226,232,236),TEAL);K=('gold','silver','usdt');cw=W/6
    for y in range(4):
        for x in range(6):
            i=(x+2*y)%3;c.save();c.clipRect(Rc(x*cw+5,y*270+5,cw-10,260));c.drawColor(col(Q[i]));sprite(c,K[i],(t*48+x*5+y*9)%48,x*cw+cw/2,y*270+135,330,-12);c.restore()
    k=1+.035*abs(math.sin(t*T2*2));c.save();c.translate(W/2,H/2);c.rotate(-4);c.drawRect(Rc(-1200,-190,2400,380),P(INK));hazard(c,Rc(-1200,-190,2400,38),t*112*4);hazard(c,Rc(-1200,152,2400,38),-t*112*4);text(c,'GET STOCKED.',0,0,width=1560*k,p=P(BONE));c.restore()
def gm(c,t,n):
    lin=skia.Paint(Shader=skia.GradientShader.MakeRadial((W/2,380),1300,[col((255,214,120)),col((150,84,30))]),Dither=True);c.drawPaint(lin);s=math.sin(t*T2)
    c.drawRect(Rc(1180,240,620,26),P((92,56,30)));[can(c,1280+k*140,158,.5,'BEANS',(RED,MOSS,TEAL,HAZ)[k]) for k in range(4)]
    a=5*s;c.save();c.translate(480,-20);c.rotate(a);ln(c,[(0,0),(0,170)],INK,9);p=skia.Path();p.addPoly([skia.Point(*z) for z in((-90,250),(90,250),(46,168),(-46,168))],True);shp(c,p,MOSS,11);c.drawCircle(0,264,30,P((255,252,220)));c.restore()
    sip=io(seg(t,.25,.42))*(1-io(seg(t,.66,.84)));mask(c,760,420+7*s,1.25,'happy' if sip<.5 else 'sleep',rot=-3+5*sip,body=True);c.drawRect(Rc(0,800,W,300),P((92,56,30)));c.drawRect(Rc(0,800,W,12),P(INK))
    mug(c,lerp(1190,990,sip),lerp(720,600,sip),1.35,t*2);glove(c,lerp(1072,872,sip),lerp(742,622,sip),.72,8);tx(c,'GM FROM BELOW',W/2,945,width=1500,fill=HAZ,line=INK,lw=20)
def deeper(c,t,n):
    c.drawColor(col(INK));q=.74;N=16;C=[(18,166,122),(6,58,46),(250,184,36),(120,62,12),(212,218,222),(70,84,92)]
    for k in range(N):
        d=k-t*6;r=2300*q**d
        if r>6000:continue
        i=k%6;c.drawPath(poly(6,r,W/2,H/2,-90+d*9),P(mixc(C[i],INK,cl(d/N*1.05))));c.drawPath(poly(6,r,W/2,H/2,-90+d*9),P(INK,.5,stroke=max(2,r*.012)))
    for k in range(18):
        a=k*2.4;d=((k*.137)%1-t)%1;z=2600*q**(d*12);sprite(c,('gold','silver','usdt')[k%3],(t*48+k*7)%48,W/2+z*.42*math.cos(a),H/2+z*.36*math.sin(a),z*.34,k*40,a=cl((1-d)*5)*cl(d*12))
    tx(c,'GO DEEPER.',W/2,H/2,width=1300*(1+.03*math.sin(t*T2)),fill=BONE,line=INK,lw=22,rot=2*math.sin(t*T2))
def notmyproblem(c,t,n):
    c.drawColor(col((196,40,20)));radial(c,1300,420,900,col((255,170,60)),col((176,30,16)));r=random.Random(2)
    c.save();c.translate(0,470);c.drawPath(SK[0],P((120,24,12)));c.restore();c.save();c.translate(40,520);c.drawPath(SK[1],P((58,12,8)));c.restore()
    for k in range(34):x=r.uniform(0,W);ph=r.random();y=((ph-t)%1)*560-20;c.drawCircle(x+24*math.sin(T2*(t+ph)),y,r.uniform(3,9),P((255,200,90),.85))
    for k in range(3):
        d=(t+k/3)%1;x=(300,1500,1000)[k]+(d*300);c.drawCircle(x,440,60+190*out(d,2),P((255,220,140),.55*(1-d)));
    c.drawRect(Rc(0,508,W,700),P((52,40,28)));c.drawRect(Rc(0,508,W,18),P(INK));p=skia.Path();p.addRRect(RR(330,560,1260,330,60));c.drawPath(p,P((240,200,116)));c.drawPath(p,P(INK,stroke=34));c.drawPath(p,P((130,130,112),stroke=16))
    c.save();c.clipPath(p,True);b=5*math.sin(t*T2*2);mask(c,960,692+b,.66,shades=True,body=True,rot=4*math.sin(t*T2));c.drawRect(Rc(330,846,1260,60),P((110,70,38)));mug(c,1200,790,.62,t*2);[can(c,470+k*105,776,.42,'BEANS',(RED,TEAL)[k]) for k in(0,1)];[bar3(c,1370+k*96,830,.32,GOLD) for k in(0,1)];bar3(c,1418,793,.32,SILV);c.restore()
    tx(c,'NOT MY PROBLEM',W/2,978,width=1500,fill=BONE,line=INK,lw=20)
L=dict(doors_shut=(doorsshut,60),raining_essentials=(goldrain,75),incoming=(incoming,50),hold_it=(holdit,50),get_stocked=(getstocked,50),gm_from_below=(gm,75),go_deeper=(deeper,60),not_my_problem=(notmyproblem,60))
def fr(n,f,N,k=3):
    a=0
    for j in range(k):a=a+arr(surf(W,H,lambda c:L[n][0](c,((f+.5*j/k)%N)/N,N),.5))[...,:3].astype(np.float32)
    return np.clip(a/k,0,255).astype(np.uint8)
if __name__=='__main__':
    n=sys.argv[2];N=L[n][1]
    if len(sys.argv)>3:
        for f in sys.argv[3].split(','):cv2.imwrite(f'{O}/t_{n}_{int(f):03d}.png',fr(n,int(f),N))
    else:
        raw=b''.join(fr(n,f,N).tobytes() for f in range(N));I=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-r','25','-i','-']
        subprocess.run(I+['-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',f'{O}/{n}.mp4'],input=raw,check=True)
        subprocess.run(I+['-vf','scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle','-loop','0',f'{O}/{n}.gif'],input=raw,check=True);print(n,N,[os.path.getsize(f'{O}/{n}.{e}')//1024 for e in('gif','mp4')],'KB')
