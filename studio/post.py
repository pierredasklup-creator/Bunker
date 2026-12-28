import cv2,numpy as np,glob,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);A='../assets/'
def grade(i,rays=0,c=(.5,.5),grain=0,seed=0,k=1.):
    x=i.astype(np.float32)/255;h,w=x.shape[:2];l=x**2.2
    sm=cv2.resize(l,(w//4,h//4),interpolation=cv2.INTER_AREA);br=np.clip(sm-.55,0,None)
    if rays:
        acc=np.zeros_like(br);src=np.clip(sm-.42,0,None)
        for n in range(24):
            s=1+n*.022;M=np.float32([[s,0,(1-s)*c[0]*w/4],[0,s,(1-s)*c[1]*h/4]]);acc+=cv2.warpAffine(src,M,(w//4,h//4))*(1-n/24)
        br+=cv2.GaussianBlur(acc/12,(0,0),1.5)*rays*np.float32([.55,.85,1.15])
    b=sum(cv2.GaussianBlur(br,(0,0),s)*g for s,g in((2,.35),(7,.3),(22,.35)))
    l=l+cv2.resize(b,(w,h))*k;y=l.max(2,keepdims=True);l=np.where(y>.8,l*(.8+.2*np.tanh((y-.8)/.5*1.))/np.maximum(y,1e-4),l)
    g=(l@np.float32([.07,.72,.21]))[...,None];l=np.clip(g+(l-g)*1.1,0,1)
    o=l**(1/2.2);sh=(1-g**.45)**2*.018;o=o+sh*np.float32([.35,1,.3])
    if grain:o=o+cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(h,w)).astype(np.float32),(0,0),.7)[...,None]*grain*(1-g*.6)
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
def wp(p,i,q=88):cv2.imwrite(A+p,i,[cv2.IMWRITE_WEBP_QUALITY,q]);print(p,os.path.getsize(A+p)//1024,'KB')
def stills():
    for n in 'airlock reward lab desk records manual surface'.split():
        if os.path.exists(f'r/{n}.png') and (os.path.exists(f'r/{n}_d.png')):
            wp(n+'.webp',grade(cv2.imread(f'r/{n}.png')))
            d=cv2.resize(cv2.imread(f'r/{n}_d.png',0),(960,540),interpolation=cv2.INTER_AREA);far=n=='surface';d=cv2.GaussianBlur(cv2.dilate(d,np.ones((15,15) if far else (7,7))),(0,0),14 if far else 3);wp(n+'_d.webp',d,85)
        if os.path.exists(f'r/{n}_a.png'):wp(n+'_a.webp',grade(cv2.imread(f'r/{n}_a.png')),84)
    if os.path.exists('r/plan.png'):wp('plan.webp',grade(cv2.resize(cv2.imread('r/plan.png'),(1800,1238),interpolation=cv2.INTER_AREA),k=.6),86)
    for a in('gold','silver','usdt'):
        f=sorted(glob.glob(f'r/a_{a}_*.png'))
        if len(f)<32:continue
        s=np.zeros((4*440,8*440,4),np.uint8)
        for i,p in enumerate(f[:32]):s[i//8*440:i//8*440+440,i%8*440:i%8*440+440]=cv2.resize(cv2.imread(p,-1),(440,440),interpolation=cv2.INTER_AREA)
        wp(a+'.webp',s,80)
def film():
    os.makedirs('g',exist_ok=True);fr=sorted(int(p[-8:-4]) for p in glob.glob('r/f_*.jpg'));N=181
    raw={f:cv2.imread(f'r/f_{f:04d}.jpg') for f in fr}
    st=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
    def one(f):
        im=raw.get(f)
        if im is None:
            lo=max([q for q in fr if q<f],default=None);hi=min([q for q in fr if q>f],default=None)
            if lo is None or hi is None:return
            a,b=raw[lo],raw[hi];t=(f-lo)/(hi-lo);ga,gb=[cv2.cvtColor(z,cv2.COLOR_BGR2GRAY) for z in(a,b)]
            D=cv2.DISOpticalFlow_create(2);F=D.calc(ga,gb,None);B=D.calc(gb,ga,None);h,w=ga.shape;X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
            pa=cv2.remap(a,X-F[...,0]*t,Y-F[...,1]*t,1,borderMode=1);pb=cv2.remap(b,X-B[...,0]*(1-t),Y-B[...,1]*(1-t),1,borderMode=1);im=cv2.addWeighted(pa,1-t,pb,t,0)
        t=f/24;u=st(2.4,5,t);r=st(1.9,2.7,t)*(1-st(4.6,6.2,t))
        cv2.imwrite(f'g/{f:04d}.png',grade(im,rays=1.1*r,c=(.655-.155*u,.47),grain=.012,seed=f,k=1+.5*r))
    with ThreadPoolExecutor(3) as e:list(e.map(one,range(N)))
    subprocess.run(f"ffmpeg -y -loglevel error -framerate 24 -i g/%04d.png -vf format=yuv420p -c:v libx264 -preset slow -crf 21 -movflags +faststart -an {A}vault.mp4",shell=True,check=True);print(os.path.getsize(A+'vault.mp4')//1024,'KB film; real frames',len(fr))
WALK=[(['surface_out','airlock_in'],159),(None,121),(['reward_out','lab_in'],143),(['lab_out','desk_in'],143),(['desk_out','records_in'],143),(['records_out','manual_in'],143)]

def flow(a,b,t):
    ga,gb=[cv2.cvtColor(cv2.resize(z,(640,360),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for z in(a,b)]
    D=cv2.DISOpticalFlow_create(2);h,w=a.shape[:2];F,B=[cv2.resize(D.calc(p,q,None),(w,h))*(w/640) for p,q in((ga,gb),(gb,ga))]
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    pa=cv2.remap(a,X-F[...,0]*t,Y-F[...,1]*t,1,borderMode=1);pb=cv2.remap(b,X-B[...,0]*(1-t),Y-B[...,1]*(1-t),1,borderMode=1);return cv2.addWeighted(pa,1-t,pb,t,0)
def rd(p):
    i=cv2.imread(p) if os.path.exists(p) and os.path.getsize(p)>5000 else None;return i if i is None else cv2.resize(i,(1280,720),interpolation=cv2.INTER_LANCZOS4) if i.shape[1]!=1280 else i
def walk(only=None):
    from seq import SEG
    import json;meta=[];MO=json.load(open('motion.json'));st=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
    for k,(segs,N) in enumerate(WALK):
        keys=[];off=0;cut=0;L=0
        if segs is None:keys=[(f,f'r/f_{f:04d}.jpg','v') for f in range(181)];L=180
        else:
            for s in segs:
                n=SEG[s]
                for f in range(n):keys.append((off+f,f'r/q_{s}_{f:03d}.jpg' if os.path.exists(f'r/q_{s}_{f:03d}.jpg') and os.path.getsize(f'r/q_{s}_{f:03d}.jpg')>5000 else f'r/t_{s}_{f:03d}.jpg',s))
                if not cut:cut=(off+n-.5)/(sum(SEG[x] for x in segs)-1)
                for f in range(n-1):
                    q=f'r/q_{s}_{f:03d}h.jpg'
                    if os.path.exists(q) and os.path.getsize(q)>5000:keys.append((off+f+.5,q,s))
                off+=n
            L=off-1;keys.sort()
        # spend the frames where the picture moves: equal motion per frame, not equal time
        if segs is None:X=np.linspace(0,L,N)
        else:
            w=[]
            for s in segs:w+=[m+7 for m in MO[s]]+[14]
            X=np.interp(np.linspace(0,sum(w[:L]),N),np.concatenate([[0],np.cumsum(w[:L])]),np.arange(L+1))
        meta.append(dict(n=N,cut=round(cut,4),at=[round(float(x/L),4) for x in X]))
        if only is not None and k not in only:continue
        ks=[(p,rd(q),s) for p,q,s in keys];ks=[x for x in ks if x[1] is not None];os.makedirs(A+f'walk/{k}',exist_ok=True)
        def one(j):
            x=float(X[j]);lo=max((q for q in ks if q[0]<=x+1e-6),key=lambda q:q[0],default=ks[0]);hi=min((q for q in ks if q[0]>=x-1e-6),key=lambda q:q[0],default=ks[-1])
            if hi[0]<=lo[0]:im=lo[1]
            else:
                t=(x-lo[0])/(hi[0]-lo[0]);im=flow(lo[1],hi[1],t) if lo[2]==hi[2] else cv2.addWeighted(lo[1],1-t,hi[1],t,0)
            r=0;c=(.5,.47)
            if segs is None:T=x/24;u=st(2.4,5,T);r=st(1.9,2.7,T)*(1-st(4.6,6.2,T));c=(.655-.155*u,.47)
            g=grade(im,rays=1.0*r,c=c,k=1+.4*r);cv2.imwrite(A+f'walk/{k}/{j:03d}.webp',g,[cv2.IMWRITE_WEBP_QUALITY,60])
        with ThreadPoolExecutor(2) as e:list(e.map(one,range(N)))
        print('walk',k,len(ks),'real',sum(os.path.getsize(p) for p in glob.glob(A+f'walk/{k}/*'))//1024,'KB',flush=True)
    os.makedirs(A+'walk',exist_ok=True);open(A+'walk/frames.js','w').write('window.FRAMES = '+json.dumps(meta)+';\n')
def walks():walk()
if __name__=='__main__':
    for a in sys.argv[1:]:globals()[a]()
