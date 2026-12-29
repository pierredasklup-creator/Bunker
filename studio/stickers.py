"""Telegram stickers: 512x512, transparent, die-cut. REEL=<dir> python stickers.py <outdir>"""
from pack import *
O=sys.argv[1];os.makedirs(O,exist_ok=True)
def cap(c,s,y,w=440,fill=HAZ,rot=-4,x=256,h=None):tx(c,s,x,y,width=None if h else w,h=h,fill=fill,line=INK,lw=11,rot=rot)
def gm(c):mask(c,244,196,.80,'happy',rot=-4);mug(c,384,322,.74);glove(c,318,336,.42,8);cap(c,'GM FROM BELOW',452,470)
def gn(c):
    mask(c,256,230,.86,'sleep',rot=8);tx(c,'Z',408,120,h=62,fill=BONE,line=INK,lw=9,rot=10);tx(c,'Z',452,62,h=42,fill=BONE,line=INK,lw=8,rot=16);cap(c,'LIGHTS OUT',452,430,BONE)
def shut(c):door(c,256,206,.92,20);cap(c,"DOOR'S SHUT",430,480,HAZ)
def stacked(c):
    for x,y in((120,330),(256,330),(392,330)):bar3(c,x,y,.46,GOLD)
    for x,y in((188,276),(324,276)):bar3(c,x,y,.46,SILV)
    coin(c,256,166,84);cap(c,'STACKED',436,430)
def hold(c):mask(c,256,190,.86,'mad');cap(c,'HOLD IT.',440,430,BONE,-3)
def nmp(c):mask(c,256,190,.86,shades=True,rot=-5);cap(c,'NOT MY PROBLEM',446,480,HAZ,-3)
def beans(c):can(c,256,206,1.06,face=1,rot=6);cap(c,'EMERGENCY BEANS',452,480,BONE,-3)
def inc(c):
    for k in range(7):
        a=math.radians(180+k*30);ln(c,[(256+130*math.cos(a),200+130*math.sin(a)),(256+182*math.cos(a),200+182*math.sin(a))],INK,30);ln(c,[(256+130*math.cos(a),200+130*math.sin(a)),(256+182*math.cos(a),200+182*math.sin(a))],HAZ,14)
    beacon(c,256,230,1.12);cap(c,'INCOMING!',436,450,(255,84,48))
def stocked(c):mask(c,256,186,.84,'gold');bar3(c,122,344,.42,GOLD,-12);bar3(c,392,344,.42,SILV,12);cap(c,'GET STOCKED',450,470)
def scam(c):
    p=skia.Path();p.addPoly([skia.Point(256,20),skia.Point(478,372),skia.Point(34,372)],True);q=P(INK,stroke=44);q.setStrokeJoin(skia.Paint.kRound_Join);c.drawPath(p,q);q=P(HAZ,stroke=22);q.setStrokeJoin(skia.Paint.kRound_Join);c.drawPath(p,q);c.drawPath(p,P(HAZ))
    mask(c,256,254,.50,'mad',helm=(120,24,16),tag='SCAM');cap(c,'RAIDER ALERT',444,470,BONE,-3)
def love(c):mask(c,256,196,.86,'heart',rot=6);cap(c,'BUNKMATE',444,430,BONE)
def peek(c):
    mask(c,256,176,.84,'wide',look=(.9,-.2))
    p=skia.Path();p.addPoly([skia.Point(*q) for q in((26,298),(486,276),(492,372),(20,372))],True);shp(c,p,(110,112,100),11);ln(c,[(140,320),(170,340),(160,362)],INK,6);ln(c,[(380,300),(360,330)],INK,6)
    glove(c,112,296,.46,90);glove(c,400,284,.46,90,-1);cap(c,'IS IT OVER YET?',450,478,HAZ,-2)
L=dict(gm=gm,hold_it=hold,stacked=stacked,doors_shut=shut,not_my_problem=nmp,get_stocked=stocked,emergency_beans=beans,incoming=inc,is_it_over_yet=peek,raider_alert=scam,bunkmate=love,lights_out=gn)
for k,(n,f) in enumerate(L.items()):
    a=surf(512,512,lambda c:(c.translate(256,256),c.scale(.93,.93),c.translate(-256,-256),f(c)),3,True).toarray(colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType).astype(np.float32)
    A=a[...,3];d=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(43,43)));d=cv2.GaussianBlur(d,(0,0),1.5)
    o=a.copy();o[...,:3]+=(d*(1-A/255))[...,None]*np.float32([.96,.985,.99]);o[...,3]=A+d*(1-A/255);o=cv2.resize(o,(512,512),interpolation=cv2.INTER_AREA)
    al=np.maximum(o[...,3:],1e-3)/255;o[...,:3]/=al;o=np.clip(o,0,255).astype(np.uint8);e=o[...,3];edge=max(e[0].max(),e[-1].max(),e[:,0].max(),e[:,-1].max())
    cv2.imwrite(f'{O}/{k+1:02d}_{n}.png',o,[cv2.IMWRITE_PNG_COMPRESSION,9]);cv2.imwrite(f'{O}/{k+1:02d}_{n}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,95]);print(n,'edge',edge,os.path.getsize(f'{O}/{k+1:02d}_{n}.webp')//1024,'KB')
