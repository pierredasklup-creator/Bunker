"""Soundtrack for the reel. 150 BPM, 0.4 s per beat, 25 bars = 40 s. Everything is synthesised. python reel_music.py out.wav"""
import sys,numpy as np,subprocess
sys.argv=[sys.argv[0]]+sys.argv[1:]
import sound as S
from sound import T,band,noise,env,modes,clank,thud,fade,hiss,groan,R
B=.4;BAR=1.6;N=int((25*BAR+.0)*R);rng=np.random.default_rng(3)
L=np.zeros((N+4*R,2));W=np.zeros_like(L);DUCK=np.zeros((N+4*R,2))
def add(bus,t,y,g=1.,pan=0.):
    i=int(round(t*R));
    if i<0:y=y[-i:];i=0
    n=min(len(y),len(bus)-i);
    if n<=0:return
    bus[i:i+n,0]+=y[:n]*g*np.cos((pan+1)*np.pi/4)*1.2;bus[i:i+n,1]+=y[:n]*g*np.sin((pan+1)*np.pi/4)*1.2
sat=lambda x,d:np.tanh(x*d)/np.tanh(d)
def kick(d=.34):
    t=T(d);f=46+170*np.exp(-t/.018)+60*np.exp(-t/.06);x=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t/.13);return sat(x+.25*noise(d,1500,7000)*env(d,.0005,.004),2.6)*np.minimum(1,(d-t)/.02)
def snare():
    d=.42;t=T(d);return sat(.9*noise(d,900,9000)*env(d,.001,.075)+.7*np.sin(2*np.pi*(185+90*np.exp(-t/.02))*t)*np.exp(-t/.07)+.5*clank(410,.7,d)*env(d,.001,.09),1.8)
def hat(o=0):d=.22 if o else .06;return noise(d,7500,16000)*env(d,.0006,.05 if o else .012)
def metal(f):d=.35;return sat(clank(f,1,d)*env(d,.0005,.07),2.2)
def saw(f,d,det=.007,k=5):
    t=T(d);return sum(2*((f*(1+det*(j-(k-1)/2)/k*2)*t+rng.random())%1)-1 for j in range(k))/k
def bass(f,d,cut=900,dr=3.5):
    t=T(d);x=saw(f,d,.004,3)+.9*np.sin(2*np.pi*f*t);x=band(x,28,cut);x/=np.abs(x).max();x=sat(x,dr);return x*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.02)
def stab(fs,d=.3,cut=4200):
    x=sum(saw(f,d,.012,5) for f in fs);x=band(x,150,cut);x/=np.abs(x).max();return x*env(d,.002,d*.38)
def boom(d=2.6,f0=80):
    t=T(d);f=30+f0*np.exp(-t/.10);x=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t/.75);return sat(x*1.1+.5*noise(d,40,900)*env(d,.002,.25)+.3*noise(d,900,6000)*env(d,.001,.05),2.)
def riser(d,lo=300,hi=9000):
    n=int(d*R);x=rng.standard_normal(n);o=np.zeros(n);k=24
    for j in range(k):
        a,b=j*n//k,min(n,(j+2)*n//k);u=(j+.5)/k;c=lo*(hi/lo)**u;y=band(x[a:b],c*.6,c*1.6)*np.hanning(b-a);o[a:b]+=y/np.abs(y).max()
    t=T(d)[:n];return (o*.7+.5*band(np.sign(np.sin(2*np.pi*np.cumsum(110*(8**(t/d)))/R)),200,5000))*(t/d)**2.2
def whoosh(d=.45,c=1800):t=T(d);return noise(d,c*.35,c*2.2)*np.sin(np.pi*np.clip(t/d,0,1)**1.6)**2
def rev(x):return x[::-1].copy()
def siren(d):t=T(d);f=330+190*np.sin(2*np.pi*t/3.2-1.2);p=2*np.pi*np.cumsum(f)/R;return band(np.sin(p)+.4*np.sin(2*p)+.25*np.sin(3*p),200,2600)*.5
n=lambda m:440*2**((m-69)/12)
bar=lambda b,q=0:(b-1)*BAR+q*B
E1,F1,G1,A1,D2=28,29,31,33,38;RT=[E1,E1,E1,F1,E1,E1,G1,F1]
def drums(b,full=1,fill=0):
    for q in((0,1.5,2.5) if full==1 else (0,1,2,3)):K(bar(b,q))
    add(L,bar(b,1),snare(),.62);add(L,bar(b,3),snare(),.66)
    add(W,bar(b,1),snare(),.16);add(W,bar(b,3),snare(),.18)
    for e in range(16):add(L,bar(b,e*.25),hat(e%4==2),.13 if e%2 else .2,.35*(-1)**e)
    for e,f in((.75,520),(1.75,390),(2.25,640),(3.5,460),(3.75,700)):add(L,bar(b,e),metal(f),.16,(-.6 if e<2 else .6))
    if fill:
        for e in range(fill):add(L,bar(b,4)-(fill-e)*B/4,snare(),.22+.4*e/fill)
KT=[]
def K(t,g=.95):add(L,t,kick(),g);KT.append(t)
def bassline(b,r,cut=900):
    for e,o in((0,0),(.75,0),(1.25,12),(1.5,0),(2.25,0),(2.75,7),(3,0),(3.5,12),(3.75,1)):add(DUCK,bar(b,e),bass(n(r+o),B*.24 if o else B*.48,cut),.5)
# --- 1-2 hook
add(L,0,boom(3.),1.);add(W,0,boom(1.5),.3);add(L,0,clank(120,1,2.),.5);add(L,0,siren(3.4)*np.minimum(1,T(3.4)/.25)*np.minimum(1,(3.4-T(3.4))/.5),.34);add(W,0,siren(3.),.2)
for q in(1,2,3):K(bar(1,q),.8);add(L,bar(1,q),metal(200+60*q),.3)
for q in range(4):K(bar(2,q),.9);add(L,bar(2,q),boom(.7,50),.35)
for e in range(16):add(L,bar(2,e*.25),hat(),.12+.01*e,.3*(-1)**e)
add(L,bar(2),riser(BAR),.4)
# --- 3-4 dive
for b in(3,4):
    for q in range(4):K(bar(b,q))
    for e in range(8):add(DUCK,bar(b,e*.5+.25),bass(n(E1+(e//4)*(b==4)),B*.22,300+260*e+(b-3)*1500),.5)
    for q in range(4):add(L,bar(b,q),whoosh(.4,900+500*q+1200*(b-3)),.35,.5*(-1)**q);add(L,bar(b,q),metal(300+70*q),.22)
    for e in range(8):add(L,bar(b,e*.5+.5),hat(1),.2)
add(L,bar(3),riser(2*BAR,200,8000),.5)
# --- 5-6 vault: space, wheel, bolts, door
add(L,bar(5),boom(2.4),.95);add(W,bar(5),boom(1.),.25);add(L,bar(5),fade(S.scrape(.75,200,2600),.02,.2),.3)
for k in range(12):add(L,bar(5)+.75*(k/12)**1.7,clank(700+40*(k%3),.5,.2),.16,.3*(-1)**k)
for e,f in((2,190),(2.5,215),(3,240)):add(L,bar(5,e),clank(f,1.,1.2),.8);add(L,bar(5,e),thud(.9),.7);add(W,bar(5,e),clank(f,1.,1.),.3)
for k in(3.5,3.75):add(L,bar(5,k),snare(),.3)
add(L,bar(6)-.03,hiss(1.1),.3);add(L,bar(6),boom(2.2,60),.8);add(L,bar(6),groan(1.35,70,44),.75);add(L,bar(6),riser(BAR,250,10000),.75)
for e in range(8):add(L,bar(6,2+e*.25),snare(),.08+.05*e)
# --- 7-12 rewards (drop). gold, silver, usdt
ch={7:(52,59,64,67),9:(50,57,62,65),11:(48,55,60,67)}
for b in range(7,13):
    drums(b,1,4 if b%2==0 else 0);r=[E1,E1,D2-12,D2-12,24+12-12+0,F1][b-7] if 0 else {7:28,8:28,9:26,10:26,11:24,12:29}[b];bassline(b,r+0,1300)
    c=ch[b-(b+1)%2];
    for e in(0,.75,1.5,2.5,3.25):add(DUCK,bar(b,e),stab([n(m+12) for m in c],.32),.27,.2);add(W,bar(b,e),stab([n(m+12) for m in c],.2),.1)
for b,f in((7,880),(9,1320),(11,1046)):
    add(L,bar(b),boom(1.6),.85);add(L,bar(b)-.42,rev(boom(.45)),.3);add(W,bar(b),modes(1.8,[f,f*2.76,f*5.4,f*1.5],[1,.5,.3,.4],[.7,.45,.25,.6]),.22);add(L,bar(b),modes(1.2,[f,f*2.76,f*5.4],[1,.5,.3],[.5,.3,.15]),.2)
    add(L,bar(b+1,2),whoosh(.6,2200),.4)
# --- 13-15 every transaction fills the vault, sends three rewards
for b in(13,14):
    for q in range(4):K(bar(b,q))
    add(L,bar(b,1),snare(),.45);add(L,bar(b,3),snare(),.5)
    for e in range(16):
        m=[64,67,71,76,79,76,71,67][e%8]+(12 if b==14 else 0);t=T(.16);y=np.sign(np.sin(2*np.pi*n(m)*t))*np.exp(-t/.05);add(L,bar(b,e*.25),band(y,200,3000+400*e),.17,.7*(-1)**e);add(W,bar(b,e*.25),band(y,200,5000),.09)
        add(L,bar(b,e*.25),hat(),.13)
    bassline(b,{13:28,14:31}[b],700+600*(b-13))
add(L,bar(14),riser(BAR,300,9000),.5)
for q,f in((0,880),(1,1320),(2,1046)):
    add(L,bar(15,q),boom(1.1),.8);K(bar(15,q));add(L,bar(15,q),whoosh(.4,3000),.5,(-.7,.0,.7)[q]);add(W,bar(15,q),modes(1.5,[f,f*2.76,f*5.4],[1,.5,.3],[.6,.4,.2]),.3);add(L,bar(15,q),stab([n(m) for m in(64,71,76)],.4),.35)
for e in range(4):add(L,bar(15,3+e*.25),snare(),.3+.1*e)
# --- 16-17 hold it / get stocked
add(L,bar(16),boom(2.2),1.);add(W,bar(16),clank(98,1,2.),.4);add(L,bar(16),clank(98,1,2.),.5);K(bar(16));add(L,bar(16,2),boom(1.6,50),.7);K(bar(16,2));add(L,bar(16,3),riser(B,800,9000),.5);add(L,bar(16,3.5),snare(),.4);add(L,bar(16,3.75),snare(),.5)
drums(17,2,4);bassline(17,28,1600)
for e in range(16):add(L,bar(17,e*.25),clank(260+22*e,.7,.25),.22,.5*(-1)**e)
# --- 18-19 through the rooms
for b in(18,19):
    drums(b,2,4 if b==19 else 0);bassline(b,28 if b==18 else 31,1600)
    for q in range(4):add(L,bar(b,q)-.2,whoosh(.38,2400),.5,.7*(-1)**q);add(L,bar(b,q),thud(.8),.4)
    for e in(0,1.5,3):add(DUCK,bar(b,e),stab([n(m+12) for m in((52,59,64,67) if b==18 else (55,62,67,71))],.34),.28)
# --- 20 build, then nothing
for e in range(12):t=bar(20,e*.25);add(L,t,snare(),.2+.045*e);add(L,t,kick(.2),.35+.03*e)
add(L,bar(20),riser(BAR*.78,400,12000),.95);add(L,bar(20),siren(1.25)*np.linspace(.3,1,int(1.25*R)),.3)
L[int(bar(20,3.1)*R):int(bar(21)*R)-int(.09*R)]*=.0;W[int(bar(20,3.05)*R):int(bar(21)*R)]*=.1
add(L,bar(21)-.09,rev(boom(.09)),.1)
# --- 21-22 the logo: a plate on every beat, then the rivets
for q,f in enumerate((92,110,124,82)):
    t=bar(21,q);add(L,t,boom(1.8,90),.95);add(L,t,clank(f,1,2.),.75);add(L,t,clank(f*2.4,1,1.),.4,(.4,-.3,0,-.5)[q]);add(W,t,clank(f,1,1.6),.5);K(t);add(L,t-.22,whoosh(.24,1400),.5)
for k in range(26):t=bar(22)+(k-4+0)/30+4/30;add(L,t,clank(520+37*(k*7%11),.8,.22),.3,.7*np.sin(k*2.1));add(L,t,noise(.05,1500,9000)*env(.05,.0005,.008),.16)
for q in range(4):K(bar(22,q))
bassline(22,28,2200);add(L,bar(22),riser(BAR,300,9000),.45)
# --- 23-25 name, line, address, rest
add(L,bar(23),boom(3.2,110),1.);add(L,bar(23),clank(82,1,3.),.7);add(W,bar(23),clank(82,1,2.),.6);K(bar(23))
for m in(40,47,52,59,64,71):add(DUCK,bar(23),band(saw(n(m),4.6,.012,5),90,2600)*np.exp(-T(4.6)/1.7),.13);add(W,bar(23),band(saw(n(m),1.2,.012,5),90,3000)*np.exp(-T(1.2)/.6),.05)
for q in(2,3):K(bar(23,q),.7)
for q,g in((0,.8),(1.5,.5),(2.5,.5)):K(bar(24,q),g)
add(L,bar(24,2.5),clank(210,1,1.4),.4);add(W,bar(24,2.5),clank(210,1,1.4),.4)
add(L,bar(25),boom(1.5,70),.55);K(bar(25),.6)
# --- mix
t=np.arange(len(L))/R;d=np.ones(len(L))
for k in KT:i=int(k*R);m=int(.2*R);seg=1-.8*np.exp(-np.arange(m)/R/.06);d[i:i+m]=np.minimum(d[i:i+m],seg[:len(d[i:i+m])])
o=L+DUCK*d[:,None];rt=1.4;m=int(rt*1.3*R);tt=np.arange(m)/R
for c in(0,1):
    ir=band(rng.standard_normal(m),180,6500)*np.exp(-6.9*tt/rt);ir[:int(.012*R)]*=.1;ir/=np.sqrt((ir**2).sum());z=len(W)+m;o[:,c]+=np.fft.irfft(np.fft.rfft(W[:,c]+.05*DUCK[:,c],z)*np.fft.rfft(ir,z),z)[:len(o)]*1.3
o=o[:N];low=np.stack([band(o[:,c],1,110) for c in(0,1)],1);o=o-low+low.mean(1,keepdims=True)
pk=np.percentile(np.abs(o),99.6);o=np.tanh(o/pk*1.05)*.93;f=int(.35*R);o[-f:]*=np.linspace(1,0,f)[:,None]
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','pcm_s16le',sys.argv[1]],input=o.astype(np.float32).tobytes(),check=True)
print(len(o)/R,'s rms',[round(float(np.sqrt((o[int((b)*BAR*R):int((b+1)*BAR*R)]**2).mean())),2) for b in range(25)])
