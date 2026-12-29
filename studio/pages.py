"""Rewards explainer (5 cards) and survival manual (10 pages), 1080x1350 drawn at 2x. REEL=<dir> python pages.py <outdir> cards|manual [n]"""
from pack import *
import re
O=sys.argv[1];os.makedirs(O,exist_ok=True);PW,PH=1080,1350
CFG=open(HERE+'../config.js').read();g=lambda k:re.search(k+r': "([^"]+)"',CFG).group(1);CA=g('mint');GA,SA,UA=g('gold'),g('silver'),g('usdt')
def head(c,n):
    hazard(c,Rc(0,0,PW,34),0,w=30);hazard(c,Rc(0,PH-34,PW,34),0,w=30);text(c,'$BUNKER REWARDS',60,92,h=30,p=P(BONE),al=-1);text(c,f'{n} / 5',PW-60,92,h=30,p=P(BONE if n==2 else HAZ),al=1)
def grid(c,cc,a=.35):
    for y in range(-1,16):
        for x in range(-1,12):c.drawPath(poly(6,54,x*106+(y%2)*53,y*92),P(cc,a,stroke=3))
def arrow(c):ln(c,[(930,1250),(1010,1250)],HAZ,12);ln(c,[(984,1224),(1012,1250),(984,1276)],HAZ,12)
def c1(c):
    c.drawColor(col(OLIVE));grid(c,MOSS);head(c,1);tx(c,'HOW THE',540,220,width=700,fill=BONE,line=INK,lw=12);tx(c,'REWARDS WORK',540,360,width=960,fill=HAZ,line=INK,lw=12)
    door(c,540,820,1.75,20);text(c,'Three rewards. One bunker. One minute.',60,1250,h=30,f='C',p=P(BONE),al=-1);arrow(c)
def c2(c):
    c.drawColor(col((178,98,20)));grid(c,HAZ,.4);head(c,2);tx(c,'1. HOLD',540,226,width=760,fill=BONE,line=INK,lw=12)
    mask(c,540,690,1.2,'gold',body=True);c.drawRect(Rc(0,1010,PW,306),P(INK));hazard(c,Rc(0,PH-34,PW,34),0,w=30);y=para(c,'Keep $BUNKER in your own Solana wallet. Never share your seed phrase with anyone.',60,1086,34,960,1.75,'C',BONE);arrow(c)
def c3(c):
    c.drawColor(col((18,24,18)));grid(c,OLIVE,.7);head(c,3);tx(c,'2. THE VAULT FILLS',540,220,width=960,fill=BONE,line=INK,lw=12)
    x,y,r=540,680,330;h=poly(6,r,x,y,0);c.save();c.clipPath(h,doAntiAlias=True);c.drawColor(col(INK));
    for k,cc in enumerate((GOLD,SILV,TEAL)):
        p=skia.Path();yy=y+100-k*130;p.moveTo(-50,yy)
        for j in range(60):p.lineTo(j*20,yy+10*math.sin(j*.5+k))
        p.lineTo(1200,2000);p.lineTo(-50,2000);p.close()
    for k in(2,1,0):
        cc=(GOLD,SILV,TEAL)[k];yy=y+110-k*140;p=skia.Path();p.moveTo(-50,1500)
        for j in range(60):p.lineTo(j*20,yy+11*math.sin(j*.5+k*2))
        p.lineTo(1200,1500);p.close();c.drawPath(p,P(cc));c.drawPath(p,P(INK,stroke=9))
    c.restore();q=P(INK,stroke=44);c.drawPath(h,q);c.drawPath(h,P(MOSS,stroke=26))
    for k in range(6):a=k*math.pi/3;shp(c,ci(x+r*math.cos(a),y+r*math.sin(a),13),BONE,6)
    sprite(c,'gold',6,190,490,330,-14,shadow=14);sprite(c,'silver',10,905,520,320,14,shadow=14);sprite(c,'usdt',4,540,455,320,0,shadow=14)
    c.drawRect(Rc(0,1060,PW,256),P(INK));para(c,'Every transaction fills the vault that sends 3 rewards to Bunker holders.',60,1132,36,900,1.75,'C',BONE);arrow(c)
def c4(c):
    c.drawColor(col(INK));head(c,4);tx(c,'3. GET STOCKED',540,190,width=900,fill=HAZ,line=INK,lw=4)
    for k,(kk,ph,n,t,d,a,cc,tc) in enumerate((('gold',6,'GOLD','GLDx','Follows a gold fund',GA,GOLD,INK),('silver',10,'SILVER','SLVx','Follows a silver fund',SA,SILV,INK),('usdt',4,'USDT','USDT','Follows the US dollar',UA,TEAL,BONE))):
        y=272+k*286;c.drawRRect(RR(50,y,980,264,14),P(cc));c.save();c.clipRRect(RR(50,y,980,264,14),True);rays(c,215,y+132,16,k*7,P((255,255,255),.2),900);c.restore();sprite(c,kk,ph,215,y+132,360,0,shadow=16)
        text(c,n,400,y+66,h=66,p=P(tc),al=-1);text(c,'$'+t,1000,y+66,h=40,p=P(tc),al=1);text(c,d,400,y+146,h=30,f='C',p=P(tc),al=-1);text(c,a,400,y+210,width=600,f='M',p=P(tc),al=-1)
    para(c,'GLDx and SLVx are xStocks tokens issued by Backed. They are not physical metal and are not available in every country, including the US.',60,1172,23,820,1.72,'C',(190,190,170));arrow(c)
def c5(c):
    c.drawColor(col(OLIVE));grid(c,MOSS);head(c,5);tx(c,'CHECK THE ADDRESS',540,210,width=960,fill=BONE,line=INK,lw=12);tx(c,'EVERY CHARACTER.',540,322,width=800,fill=HAZ,line=INK,lw=11)
    mask(c,540,610,.86,'wide',look=(0,.8));shp(c,rp(50,810,980,190,14),INK,8);c.drawRRect(RR(50,810,980,190,14),P(HAZ,stroke=6))
    text(c,CA[:22],540,870,width=880,f='M',p=P(BONE));text(c,CA[22:],540,942,width=880,f='M',p=P(BONE))
    text(c,'bunkertoken.xyz',540,1078,width=700,p=P(HAZ));text(c,'@BunkerTokenX',540,1144,h=34,f='C',p=P(BONE))
    para(c,'Reward split, schedule and minimum holding are still to be announced. Rewards are not guaranteed and token prices can fall. Not financial advice.',540,1204,22,900,1.72,'C',(205,205,182),0)
# ---------------------------------------------------------------- manual
def stamp(c,s,x,y,rot,w):
    c.save();c.translate(x,y);c.rotate(rot);c.drawRRect(RR(-w/2-24,-44,w+48,88,8),P(RED,.75,stroke=7));text(c,s,0,0,width=w,p=P(RED,.75));c.restore()
def i_door(c):door(c,540,520,1.35,20)
def i_beans(c):
    for k,(cc,r) in enumerate(((MOSS,-5),(RED,0),(TEAL,5))):can(c,310+k*230,530+(k==1)*-40,1.02 if k!=1 else 1.25,'BEANS',cc,r,face=k==1)
def i_key(c):
    c.save();c.translate(540,520);c.rotate(-18);shp(c,rp(-60,-34,400,68,12),HAZ,11);shp(c,rp(230,20,50,76,6),HAZ,11);shp(c,rp(300,20,40,56,6),HAZ,11);shp(c,ci(-150,0,140),HAZ,12);shp(c,ci(-150,0,72),PAPER,11);c.restore()
    for k in range(3):shp(c,rp(300+k*170,760,140,50,8),INK,6);[c.drawCircle(328+k*170+j*28,785,7,P(BONE)) for j in range(4)]
def i_peri(c):
    shp(c,rp(470,300,110,560,10),MOSS,12);shp(c,rp(330,260,250,130,26),MOSS,12);shp(c,ci(338,325,52),AMB,11);shp(c,rp(500,740,250,100,26),MOSS,12);shp(c,ci(756,790,40),STEEL,11);ln(c,[(470,640),(400,690)],INK,14);ln(c,[(580,640),(650,600)],INK,14)
    ln(c,[(110,430),(160,360),(200,400),(260,290)],RED,13)
    mask(c,890,700,.5,'wide',look=(-.8,0))
def i_siren(c):
    for k in range(9):a=math.radians(180+k*22.5);ln(c,[(540+300*math.cos(a),560+300*math.sin(a)),(540+385*math.cos(a),560+385*math.sin(a))],INK,17)
    beacon(c,540,620,2.3)
def i_raid(c):
    shp(c,rp(270,330,540,370,16),BONE,13);ln(c,[(280,345),(540,560),(800,345)],INK,12);mask(c,540,640,.72,'mad',helm=(120,24,16),tag='FREE');stamp(c,'NICE TRY',800,360,14,230)
def i_bunk(c):
    for y in(470,730):
        shp(c,rp(170,y,740,44,8),(120,84,46),11);shp(c,rp(190,y-56,700,58,22),MOSS,11);shp(c,rp(200,y-92,150,60,24),BONE,10)
    for x in(150,890):shp(c,rp(x,300,42,560,8),(120,84,46),11)
    mask(c,330,375,.42,'sleep',rot=-78,tag='A');mask(c,330,640,.40,'flat',rot=-78,tag='B');tx(c,'Z',520,330,h=66,fill=INK);tx(c,'Z',600,280,h=48,fill=INK);tx(c,'Z',664,245,h=34,fill=INK)
def i_stack(c):
    for x,cc in((230,GOLD),(850,SILV)):
        for r in range(3):
            for k in range(3-r):bar3(c,x+(k-(2-r)/2)*112-10,720-r*66,.40,cc,tag='Au' if cc is GOLD else 'Ag')
    for k in range(5):shp(c,rp(445,716-k*46,190,40,12),TEAL,9)
    coin(c,540,418,92)
def i_map(c):
    p=skia.Path();p.addPoly([skia.Point(*q) for q in((130,350),(400,300),(680,350),(950,300),(950,770),(680,820),(400,770),(130,820))],True);shp(c,p,(236,226,190),13);ln(c,[(400,300),(400,770)],INK,7);ln(c,[(680,350),(680,820)],INK,7)
    q=P(RED,stroke=13);q.setPathEffect(skia.DashPathEffect.Make([30,24],0));p=skia.Path();p.moveTo(210,740);p.cubicTo(300,520,470,760,540,560);p.cubicTo(590,430,740,640,820,440);c.drawPath(p,q);ln(c,[(790,400),(860,470)],RED,18);ln(c,[(860,400),(790,470)],RED,18);c.save();c.translate(540,560);mask(c,-250,-60,.36,'calm');c.restore()
def i_gm(c):mask(c,440,540,1.15,'happy',rot=-5);mug(c,790,690,1.35)
M=[('SHUT THE DOOR',i_door,'Close it behind you. Yes, all the way. You were not raised on the surface.'),
('RESPECT THE BEANS','i',"Beans are for emergencies. Being bored is not an emergency. Neither is Tuesday."),
('GUARD YOUR KEY','k','Your seed phrase is the only key to your bunker. Command will never ask for it. Anyone who does is a raider.'),
('USE THE PERISCOPE','p','Look at the chart, then put it down. The periscope is for looking. It is not for living in.'),
('KNOW YOUR SIRENS','s','Loud does not mean important. Finish your coffee. Then find out what it was.'),
('SPOT THE RAIDER','r','A stranger in your messages with a free airdrop is not a friend. Do not click. Do not open. Do not wave.'),
('LOVE THY BUNKMATE','b','Your bunkmate snores. Your bunkmate also brought the only tin opener. Be nice to your bunkmate.'),
('STACK IT NEATLY','t','Gold on the left. Silver on the right. USDT in the middle. We live underground, not in chaos.'),
('READ THE MAP','m','Check the contract address, every character, every time. Maps drawn by strangers lead to strange places.'),
('ALWAYS SAY GM','g','There is no sunrise down here. There is no sunset either. Say GM anyway. Someone needs it.')]
IC=[i_door,i_beans,i_key,i_peri,i_siren,i_raid,i_bunk,i_stack,i_map,i_gm]
def manual(k):
    T_,_,b=M[k]
    def f(c):
        c.drawColor(col(PAPER));c.drawRect(Rc(0,0,54,PH),P((70,82,52)))
        for y in(190,675,1160):c.drawCircle(98,y,17,P((60,54,40)));c.drawCircle(99,y+2,14,P((30,28,22)))
        c.save();c.translate(76,0);c.scale(.93,1);text(c,'BUNKER SURVIVAL MANUAL',90,78,h=22,f='E',p=P(INK),al=-1);text(c,f'RULE No. {k+1}',1010,78,h=22,f='E',p=P(RED),al=1);c.drawRect(Rc(90,108,920,5),P(INK));w=min(920,layout(T_,'S')[1]*96/layout('H','S')[2]);text(c,T_,90,180,width=w,p=P(INK),al=-1);c.restore()
        c.save();c.translate(125,98);c.scale(.86,.86);c.drawPath(poly(6,385,540,540),P((198,182,138)));IC[k](c);c.restore()
        c.drawRect(Rc(160,868,860,4),P(INK));para(c,b,160,938,37,850,1.9,'E',INK)
        c.drawRect(Rc(160,1246,860,3),P(INK,.6));text(c,'$BUNKER',160,1286,h=25,p=P((70,82,52)),al=-1);text(c,'bunkertoken.xyz',1020,1286,h=21,p=P((70,82,52)),al=1)
    return f
if __name__=='__main__':
    w=sys.argv[2];N=[int(a) for a in sys.argv[3:]] or range(1,11 if w=='manual' else 6)
    for n in N:
        f=manual(n-1) if w=='manual' else (c1,c2,c3,c4,c5)[n-1];i=arr(surf(PW,PH,f,2))[...,:3];i=printed(i,n+20,.22) if w=='manual' else i
        cv2.imwrite(f'{O}/{w}_{n:02d}.jpg',i,[cv2.IMWRITE_JPEG_QUALITY,94]);print(w,n)
