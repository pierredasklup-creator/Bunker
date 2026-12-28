from PIL import Image,ImageDraw,ImageFont
import random,math,os
os.makedirs("scr",exist_ok=True)
R=random.Random(3);F=lambda n,s:ImageFont.truetype(f'fonts/{n}.ttf',s)
G=(90,255,130);D=(30,110,55)
def crt():im=Image.new('RGB',(640,480),(3,14,7));return im,ImageDraw.Draw(im)
def grid(d):
    for x in range(0,640,40):d.line((x,0,x,480),fill=(10,46,22))
    for y in range(0,480,40):d.line((0,y,640,y),fill=(10,46,22))
def sv(im,n):
    d=ImageDraw.Draw(im)
    for y in range(0,im.height,4):d.line((0,y,im.width,y),fill=(2,8,4))
    im.save(f'scr/{n}.png')
im,d=crt();grid(d);d.text((30,24),'SIGNAL',font=F('ShareTechMono',34),fill=G)
for i in range(18):h=R.randint(30,250);d.rectangle((40+i*32,430-h,60+i*32,430),fill=G if i%3 else D)
sv(im,'chart')
im,d=crt();grid(d)
for k in(1,.5):d.line([(x,240+math.sin(x*.03*(2-k))*110*k*math.sin(x*.008)) for x in range(640)],fill=G if k==1 else D,width=6)
sv(im,'wave')
im,d=crt();grid(d)
for r in(200,140,80):d.ellipse((320-r,240-r,320+r,240+r),outline=G if r==200 else D,width=5)
d.pieslice((120,40,520,440),-70,-30,fill=(25,120,55));d.line((320,240,320,40),fill=D,width=3)
for _ in range(6):x,y=R.randint(200,440),R.randint(120,360);d.ellipse((x-7,y-7,x+7,y+7),fill=G)
sv(im,'eye')
im,d=crt();grid(d)
for _ in range(9):
    x,y=R.randint(40,500),R.randint(50,380);d.rectangle((x,y,x+R.randint(40,120),y+R.randint(30,80)),outline=G,width=4)
d.line((60,400,300,240,580,90),fill=D,width=5);sv(im,'map')
im,d=crt()
for i in range(12):d.rectangle((40,34+i*36,40+R.randint(120,540),50+i*36),fill=G if i%4==0 else D)
sv(im,'rows')
im,d=crt();d.rectangle((30,120,610,360),outline=(255,170,50),width=8);d.text((320,240),'PENDING',font=F('SairaStencilOne',120),fill=(255,180,60),anchor='mm');sv(im,'pending')
im,d=crt();f=F('ShareTechMono',32)
for i,t in enumerate(['BUNKER RECORDS TERMINAL','','LINK ........ STANDBY','LEDGER ...... SOLANA','ACCESS ...... PUBLIC KEY','','ENTER WALLET ADDRESS','> _']):d.text((44,50+i*46),t,font=f,fill=G)
sv(im,'term')
im=Image.new('RGB',(1680,448),(14,42,44));d=ImageDraw.Draw(im);c=(150,190,175);c2=(50,90,88)
for x in range(0,1680,28):d.line((x,0,x,448),fill=(20,54,55))
for y in range(0,448,28):d.line((0,y,1680,y),fill=(20,54,55))
f=F('SairaStencilOne',44)
for x,t in((280,'GOLD'),(840,'USDT'),(1400,'SILVER')):
    d.ellipse((x-110,110,x+110,330),outline=c,width=4);d.ellipse((x-130,90,x+130,350),outline=c2,width=2);d.text((x,220),t,font=f,fill=c,anchor='mm')
d.text((40,24),'THREE-ASSET SYSTEM',font=F('ShareTechMono',34),fill=c);d.text((1640,410),'ALLOCATION: PENDING',font=F('ShareTechMono',30),fill=c,anchor='rm');im.save('scr/blueprint.png')
for n in(1,2):
    im=Image.new('RGB',(720,1000),(196,182,142));d=ImageDraw.Draw(im);k=(38,34,24)
    d.text((360,90),['FIELD MANUAL','STANDING ORDERS'][n-1],font=F('SairaStencilOne',62),fill=k,anchor='mm');d.line((70,140,650,140),fill=k,width=5)
    y=190
    while y<920:
        if n==1 and 380<y<640:
            d.ellipse((250,400,470,620),outline=k,width=8);d.ellipse((310,460,410,560),outline=k,width=8)
            for a in range(8):d.line((360+60*math.cos(a*.785),510+60*math.sin(a*.785),360+105*math.cos(a*.785),510+105*math.sin(a*.785)),fill=k,width=9)
            y=660;continue
        d.rectangle((70,y,70+R.randint(380,580),y+9),fill=(84,76,56));y+=27 if R.random()>.18 else 56
    im.save(f'scr/page{n}.png')
