"""Film posters: type and grade over the plates from poster3d.py. REEL=<dir> python film_posters.py <platedir> <outdir> [names]"""
from pack import *
I,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);PW,PH=1080,1350;SS=2
def foot(c):
    text(c,'$BUNKER',64,1284,h=34,p=P(BONE),al=-1);text(c,'bunkertoken.xyz',PW-64,1284,h=27,p=P(HAZ),al=1);c.drawRect(Rc(64,1240,PW-128,3),P(BONE,.45))
def fit(c,s,y,w,cc=BONE,h=None,sh=.75):
    o,ww,ch=layout(s,'S');k=w/ww;text(c,s,PW/2,y,width=w,p=P((0,0,0),sh,blur=26));text(c,s,PW/2,y,width=w,p=P(cc));return ch*k
def tag(c,s,y,h=30,cc=INK,bg=HAZ):
    o,w,ch=layout(s,'S');w=w*h/ch;c.drawRect(Rc(PW/2-w/2-28,y-h*.95,w+56,h*1.9),P(bg));text(c,s,PW/2,y,h=h,p=P(cc))
def small(c,s,y,h=22,cc=(205,200,180)):text(c,s,PW/2,y,h=h,f='C',p=P(cc))
def embers(c,seed,n,cc,y0=0,y1=PH):
    r=random.Random(seed)
    for _ in range(n):x,y,s=r.uniform(0,PW),r.uniform(y0,y1),r.uniform(.8,3.4);c.drawCircle(x,y,s*2.6,P(cc,.20,blur=4));c.drawCircle(x,y,s,P(cc,r.uniform(.3,.9)))
FL='A token that follows a %s fund. Not physical metal.'
# name: (behind the floating pieces, in front, exposure gain, tint of the shadows)
def b_gold(c):fit(c,'GOLD',285,1000,GOLD)
def f_gold(c):embers(c,1,70,(255,190,80));tag(c,'REWARD 1 OF 3   $GLDx',1130);small(c,FL%'gold',1196)
def b_silver(c):fit(c,'SILVER',270,1000,(226,232,238))
def f_silver(c):embers(c,2,60,(210,228,255));tag(c,'REWARD 2 OF 3   $SLVx',1130,bg=(226,232,238));small(c,FL%'silver',1196)
def b_usdt(c):fit(c,'USDT',196,960,BONE)
def f_usdt(c):embers(c,3,60,(120,255,205));tag(c,'REWARD 3 OF 3   $USDT',1130,BONE and 30,BONE,(14,138,100));small(c,'The dollar-pegged stablecoin, on Solana.',1196)
def b_trio(c):fit(c,'3 REWARDS',150,980,BONE)
def f_trio(c):embers(c,4,80,(255,190,90));fit(c,'1 BUNKER',1076,860,HAZ);small(c,'GOLD, SILVER & USDT FOR $BUNKER HOLDERS',1190,26,BONE)
def f_closed(c):fit(c,'BEHIND',100,560,BONE);fit(c,'THIS DOOR',232,900,HAZ);tag(c,'GOLD.  SILVER.  USDT.',1186,32);embers(c,5,50,(255,150,80))
def f_ajar(c):
    embers(c,6,110,(255,206,120));fit(c,'THE DOOR',104,760,BONE);fit(c,'IS OPEN.',242,820,HAZ);tag(c,'$BUNKER IS LIVE ON SOLANA',1160,32)
def f_inside(c):fit(c,'GET',96,360,BONE);fit(c,'STOCKED.',1076,960,HAZ);small(c,'GOLD, SILVER & USDT FOR $BUNKER HOLDERS',1196,26,BONE);embers(c,7,60,(255,214,140))
def f_wheel(c):fit(c,'HOLD IT.',1010,960,BONE);fit(c,'TIGHTER.',1150,960*.5,HAZ);embers(c,8,60,(255,130,70))
L=dict(closed=(None,f_closed,1.),ajar=(None,f_ajar,1.),inside=(None,f_inside,1.),wheel=(None,f_wheel,1.),gold=(b_gold,f_gold,1.),silver=(b_silver,f_silver,1.),usdt=(b_usdt,f_usdt,1.),trio=(b_trio,f_trio,1.))
T_=dict(closed='1_behind_this_door',ajar='2_the_door_is_open',inside='3_get_stocked',wheel='4_hold_it',gold='5_gold',silver='6_silver',usdt='7_usdt',trio='8_three_rewards')
def over(i,fn):
    a=surf(PW,PH,fn,SS,True).toarray(colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType).astype(np.float32);return i*(1-a[...,3:]/255)+a[...,:3]
def make(n):
    b,f,g=L[n];w,h=PW*SS,PH*SS;i=cv2.imread(f'{I}/{n}.png').astype(np.float32)/255;i=cv2.resize(i,(w,h),interpolation=cv2.INTER_LANCZOS4);i=np.clip(i,0,1)
    i+=.45*(i-cv2.GaussianBlur(i,(0,0),2.2));i=np.clip(i*g,0,1)
    l=i.mean(2,keepdims=True);i=i+(i-l)*.16;i=np.clip(i,0,1);i=i*.35+(i*i*(3-2*i))*.65                      # contrast
    s=1-np.clip(l*3,0,1);i=i+s*np.float32([.006,.012,.0]);i*=255
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);v=((xx-w/2)/(w/2))**2*.55+((yy-h/2)/(h/2))**2*.6;vg=np.clip(1.04-.42*v**1.3,0,1.1)[...,None]
    dn=lambda a,b:np.clip((yy/SS-a)/(b-a),0,1)[...,None]
    base=i*vg;base*=1-(.70 if n!='closed' else .62)*dn(1000 if n!='closed' else 1150,1270);base*=1-.62*(1-dn(40,430))
    o=over(base,b) if b else base
    if b:
        m=cv2.resize(cv2.imread(f'{I}/{n}_m.png',-1)[...,3].astype(np.float32)/255,(w,h),interpolation=cv2.INTER_CUBIC)[...,None];m=np.clip(m,0,1)
        sh=cv2.GaussianBlur(np.roll(m[...,0],(26*SS//2,0),(0,1)),(0,0),20*SS//2)[...,None];o=o*(1-.55*sh*(1-m));o=o*(1-m)+i*1.04*m
    d=cv2.resize(o,(w//8,h//8),interpolation=cv2.INTER_AREA);gl=cv2.GaussianBlur(np.maximum(0,d-140)*1.4,(0,0),13);o=o+cv2.resize(gl,(w,h))*.30
    if n in('ajar','inside'):                                                                          # light pouring out
        lm=np.maximum(0,cv2.resize(i,(w//8,h//8),interpolation=cv2.INTER_AREA)-150)*np.float32([.35,.72,1.]);cx,cy=(.20 if n=='ajar' else .5)*w/8,.42*h/8;a=np.zeros_like(lm)
        for k in range(28):z=1+k*.045;M=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]);a+=cv2.warpAffine(lm,M,(w//8,h//8))*(1-k/28)
        o=o+cv2.GaussianBlur(cv2.resize(a/14,(w,h)),(0,0),6)*(.85 if n=='ajar' else .38)
    if n=='ajar':g_=np.exp(-(((xx/SS-235)/190)**2+((yy/SS-740)/330)**2))[...,None];o=o+g_*np.float32([26,92,150])*(.35+.65*np.clip(o/200,0,1))
    o=over(np.clip(o,0,255),lambda c:(f(c),foot(c)));gr=np.random.default_rng(5).normal(0,1,(h,w)).astype(np.float32);gr=cv2.GaussianBlur(gr,(0,0),.9);o+=gr[...,None]*6
    cv2.imwrite(f'{O}/{T_[n]}.jpg',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94]);print(n)
if __name__=='__main__':
    for n in(sys.argv[3:] or L):make(n)
