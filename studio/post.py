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
            d=cv2.resize(cv2.imread(f'r/{n}_d.png',0),(960,540),interpolation=cv2.INTER_AREA);d=cv2.GaussianBlur(cv2.dilate(d,np.ones((7,7))),(0,0),3);wp(n+'_d.webp',d,85)
        if os.path.exists(f'r/{n}_a.png'):wp(n+'_a.webp',grade(cv2.imread(f'r/{n}_a.png')),84)
    if os.path.exists('r/plan.png'):wp('plan.webp',grade(cv2.resize(cv2.imread('r/plan.png'),(1800,1238),interpolation=cv2.INTER_AREA),k=.6),86)
    if os.path.exists('r/blast.png'):
        b=grade(cv2.imread('r/blast.png'));wp('blast.webp',b[:,:960],80);wp('blast2.webp',b[:,960:],80);wp('slab.webp',cv2.resize(b[104:192],None,fx=1.6,fy=1.6),80)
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
if __name__=='__main__':
    for a in sys.argv[1:]:globals()[a]()
