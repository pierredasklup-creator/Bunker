"""Soundtracks for the clips in ../assets/film plus the room ambience. All synthesised. python sound.py -> ../assets/snd/*.mp3"""
import numpy as np,subprocess,os
R=44100;rng=np.random.default_rng(7);HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/../assets/snd/';os.makedirs(OUT,exist_ok=True)
def T(d):return np.arange(int(d*R))/R
def band(x,lo,hi,order=2):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);g=1/(1+(np.maximum(lo,1e-3)/np.maximum(f,1e-3))**(2*order))**.5/(1+(f/hi)**(2*order))**.5;return np.fft.irfft(F*g,len(x))
def noise(d,lo,hi,order=2):
    x=band(rng.standard_normal(int(d*R)),lo,hi,order);return x/(np.abs(x).max()+1e-9)
def env(d,a,r,p=1.):
    t=T(d);return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/r)**p
def modes(d,fs,amps,dec):
    t=T(d);return sum(a*np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-t/q) for f,a,q in zip(fs,amps,dec))
def thud(w=1.):
    d=1.6;t=T(d);f=34+52*np.exp(-t/.05);return w*(np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t/.32)+.5*noise(d,40,240)*env(d,.002,.09)+.22*noise(d,300,2600)*env(d,.001,.03))
def clank(f=310,w=1.,d=1.4):
    r=[1,1.51,2.13,2.83,3.94,5.17,6.61];return w*(modes(d,[f*k for k in r],[.5,.42,.36,.25,.18,.12,.07],[.3,.24,.2,.15,.1,.07,.05])*.7+.7*noise(d,700,6000)*env(d,.0008,.012)+.5*noise(d,60,260)*env(d,.001,.05))
def step(hard=1.,w=1.):
    d=.42;return w*(.8*noise(d,55,210)*env(d,.003,.045)+.35*hard*noise(d,900,4200)*env(d,.001,.014)+.22*noise(d,1800,7500)*env(d,.02,.05))
def scrape(d,lo=70,hi=900):
    x=noise(d,lo,hi);t=T(d);wob=1+.35*band(rng.standard_normal(len(t)),2,14)/.02*0+.3*np.sin(2*np.pi*(6.3*t+.4*np.sin(5*t)));gr=(rng.random(len(t))<55/R).astype(float);k=np.convolve(gr*rng.uniform(.3,1,len(t)),modes(.05,[420,910,1730],[1,.6,.3],[.012,.009,.006]))[:len(t)]
    return x*wob*.55+k*.35+.3*modes(d,[58,87,131],[1,.5,.3],[9,9,9])
def fade(x,a,b):
    n=len(x);w=np.ones(n);i,j=int(a*R),int(b*R);w[:i]=np.linspace(0,1,i)**.8;w[n-j:]*=np.linspace(1,0,j)**1.2;return x*w
def hiss(d):return noise(d,1800,9000)*env(d,.03,d*.3)
def groan(d,f0,f1):
    t=T(d);f=np.linspace(f0,f1,len(t))*(1+.02*np.sin(2*np.pi*3.1*t));p=2*np.pi*np.cumsum(f)/R;return fade((np.sin(p)+.5*np.sin(2.01*p)+.35*np.sin(3.7*p))*(.55+.45*np.sin(2*np.pi*11*t+np.sin(7*t))**2),.25*d,.4*d)*.4
class Mix:
    def __init__(s,d):s.d=d;s.x=np.zeros((int((d+2.5)*R),2));s.w=np.zeros_like(s.x)
    def add(s,t,y,g=1.,pan=0.,wet=.35):
        i=int(t*R);n=min(len(y),len(s.x)-i)
        if n<=0:return
        l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4);s.x[i:i+n,0]+=y[:n]*g*l;s.x[i:i+n,1]+=y[:n]*g*r;s.w[i:i+n,0]+=y[:n]*g*l*wet;s.w[i:i+n,1]+=y[:n]*g*r*wet
    def out(s,name,rt=1.5,peak=.89,tail=1.):
        n=int(rt*1.3*R);t=np.arange(n)/R;o=s.x.copy()
        for c in(0,1):
            ir=band(rng.standard_normal(n),90,4200)*np.exp(-6.9*t/rt);ir[:int(.018*R)]*=.1;ir/=np.sqrt((ir**2).sum());m=len(o)+n;o[:,c]+=np.fft.irfft(np.fft.rfft(s.w[:,c],m)*np.fft.rfft(ir,m),m)[:len(o)]
        o=o[:int((s.d+tail)*R)];o[-int(tail*.9*R):]*=(np.linspace(1,0,int(tail*.9*R))**1.5)[:,None];save(name,o,peak)
def save(name,o,peak=.89,br='112k'):
    o=np.tanh(o/np.abs(o).max()*1.5)/np.tanh(1.5)*peak
    p=subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','libmp3lame','-b:a',br,OUT+name+'.mp3'],input=o.astype(np.float32).tobytes());print(name,round(len(o)/R,2),'s rms',round(float(np.sqrt((o**2).mean())),3),os.path.getsize(OUT+name+'.mp3')//1024,'KB',p.returncode)
def walk(m,ts,hard=1.,g=.5):
    for i,t in enumerate(ts):m.add(t+rng.uniform(-.02,.02),step(hard,rng.uniform(.8,1.1)),g,.22*(-1)**i,.45)
def blastdoor(m,t):
    """bolts, slide, stop. t = leaves start to move"""
    m.add(t-.62,clank(250,.8),.5,-.3);m.add(t-.5,clank(268,.8),.5,.3);m.add(t-.3,hiss(.6),.3,0,.5);m.add(t-.04,thud(.8),.75)
    m.add(t,fade(scrape(1.15),.08,.25),.75,-.35);m.add(t,fade(scrape(1.15),.08,.25),.75,.35);m.add(t+1.08,clank(150,1.,1.8),.62,-.5);m.add(t+1.1,thud(1.),.9)
def clips():
    m=Mix(5);t=T(5.4);w=noise(5.4,180,900)*(.6+.4*np.sin(2*np.pi*.31*t+1));m.add(0,fade(w*np.interp(t,[0,1.6,2.6,5.4],[1,.8,.12,.03]),.1,.5),.34,0,.1)
    walk(m,[.25,.72,1.18,1.62],.7,.5);walk(m,[2.02,2.42],1.2,.5);blastdoor(m,3.08);walk(m,[3.95,4.4,4.8],1.,.5);m.out('0')
    k=6.4/7.5;m=Mix(6.4)                                                     # the vault
    a=np.linspace(0,1,26)
    for u in a:
        s=3*u*u-2*u**3;m.add((.25+1.5*u)*k,clank(720+90*rng.random(),.5,.25)*.6,.16+.16*np.sin(np.pi*u),.12)
    m.add(.25*k,fade(scrape(1.5*k,200,2400),.2,.3),.16,.1)
    for i in range(8):m.add((1.1+.085*i)*k,clank(180+9*i,.8,1.),.42,-.6+.17*i)
    m.add(1.8*k,thud(1.),.8);m.add(1.88*k,hiss(1.1),.42,0,.5);m.add(2.05*k,groan(2.9*k,64,47),.75,.25,.6);m.add(2.1*k,fade(scrape(2.8*k,38,330),.5,.7),.6,.35)
    m.add(4.85*k,thud(1.2),1.,.5);m.add(4.87*k,clank(96,1.,2.2),.6,.5);walk(m,[(x)*k for x in(4.3,4.8,5.3,5.8,6.3,6.8)],1.,.42)
    t=T(3.4);m.add(2.9,fade(sum(np.sin(2*np.pi*f*t*(1+.0006*np.sin(3*t)))/n for n,f in enumerate((110,164.8,220,277.2,329.6),1)),1.6,1.4),.15,0,.8);m.out('1',2.2)
    for n in(2,3,4,5):
        c={2:2.5,3:2.5,4:2.47,5:2.43}[n];m=Mix(4.2);walk(m,[.3,.74,1.16,1.56],1.,.45);blastdoor(m,c+.05);walk(m,[c+.85,c+1.27,c+1.62],1.,.42);m.out(str(n),1.6+.1*n)
def loop(x,s=2.):
    n=int(s*R);w=np.linspace(0,1,n)[:,None];y=x[:-n].copy();y[:n]=y[:n]*np.sqrt(w)+x[-n:]*np.sqrt(1-w);return y
def ambience():
    d=26;t=T(d);C=[]
    for c in(0,1):
        lfo=lambda f,p:.5+.5*np.sin(2*np.pi*f*t+p+c*.9);dr=sum(a*np.sin(2*np.pi*f*t+rng.uniform(0,6))*lfo(q,p) for f,a,q,p in((36.7,1.,.05,0),(55,.7,.07,1),(55.4,.6,.043,2),(73.4,.35,.09,4),(110.3,.16,.06,3),(164.6,.07,.05,5)))
        C.append(dr*.5+noise(d,30,170)*.8+noise(d,300,900)*.05*lfo(.08,2))
    x=np.stack(C,1)
    for tt,f,g in((3.4,140,.16),(8.9,1650,.05),(9.35,1720,.03),(14.2,92,.22),(19.7,1580,.045),(21.5,210,.1)):       # far-off metal, drips
        y=clank(f,1,2.);y=np.convolve(y,np.exp(-T(1.2)/.3)*rng.standard_normal(int(1.2*R)))[:int(3*R)] if False else band(np.pad(y,(0,int(2*R))),60,900 if f<1000 else 4000)
        i=int(tt*R);n=min(len(y),len(x)-i);x[i:i+n,0]+=y[:n]*g*rng.uniform(.6,1.3);x[i:i+n,1]+=y[:n]*g*rng.uniform(.6,1.3)
    save('ambient',loop(x),.6,'96k')
    d=16;t=T(d);w=np.stack([noise(d,120,620)*(.5+.3*np.sin(2*np.pi*.11*t+c)+.2*np.sin(2*np.pi*.27*t+2*c))+.12*noise(d,700,1500)*(.5+.5*np.sin(2*np.pi*.17*t+c)) for c in(0,1)],1);save('wind',loop(w),.6,'80k')
    d=10;t=T(d);f=300+120*(.5-.5*np.cos(2*np.pi*t/4));p=2*np.pi*np.cumsum(f)/R;s=np.sin(p)+.3*np.sin(2*p)+.12*np.sin(3*p);s=band(s,200,800);m=np.stack([s,np.roll(s,900)],1);save('siren',m[:int(8*R)],.5,'64k')
if __name__=='__main__':clips();ambience()
