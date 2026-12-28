"""python mov.py 0..5 : encode one camera move as real video, wide + portrait crop"""
import sys,json,subprocess,os
from post import *
from seq import SEG
SECS=[5,6.4,4.2,4.2,4.2,4.2]
st=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def go(k):
    segs=WALK[k][0];MO=json.load(open('motion.json'));keys=[];off=0;w=[]
    if segs is None:keys=[(f,f'r/f_{f:04d}.jpg','v') for f in range(181)];L=180
    else:
        for s in segs:
            n=SEG[s];keys+=[(off+f,f'r/q_{s}_{f:03d}.jpg',s) for f in range(n)]+[(off+f+.5,f'r/q_{s}_{f:03d}h.jpg',s) for f in range(n-1)];off+=n;w+=[m+7 for m in MO[s]]+[14]
        L=off-1;w=w[:L]
    ks=[(p,q,s) for p,q,s in sorted(keys) if os.path.exists(q) and os.path.getsize(q)>5000];N=int(SECS[k]*30);t=np.linspace(0,L,N)
    if segs:
        q=np.linspace(0,1,N);m=np.interp(q*sum(w),np.concatenate([[0],np.cumsum(w)]),np.arange(L+1));e=st;X=.5*t+.5*m
        cut=next(i for i in range(N) if X[i]>=SEG[segs[0]]-.5)/30
    else:X=t;cut=0
    A2='../assets/film/';os.makedirs(A2,exist_ok=True)
    enc=lambda out,sz,crf:subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',sz,'-r','30','-i','-','-an','-c:v','libx264','-threads','1','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart','-g','60',A2+out],stdin=subprocess.PIPE)
    a=enc(f'{k}.mp4','1280x720',25);b=enc(f'{k}m.mp4','540x720',25);C={}
    def im(p):
        if p not in C:
            if len(C)>4:C.pop(next(iter(C)))
            C[p]=rd(p)
        return C[p]
    for j in range(N):
        x=float(X[j]);lo=max((q for q in ks if q[0]<=x+1e-6),key=lambda q:q[0]);hi=min((q for q in ks if q[0]>=x-1e-6),key=lambda q:q[0]);p=j/(N-1)
        if hi[0]<=lo[0]:i=im(lo[1])
        else:
            u=(x-lo[0])/(hi[0]-lo[0]);i=flow(im(lo[1]),im(hi[1]),u) if lo[2]==hi[2] else cv2.addWeighted(im(lo[1]),1-u,im(hi[1]),u,0)
        r=0;c=(.5,.47);fx=.5
        if segs is None:T=x/24;u=st(2.4,5,T);r=st(1.9,2.7,T)*(1-st(4.6,6.2,T));c=(.655-.155*u,.47);fx=.655-.155*st(.32,.67,p)
        if k==0:fx=.5+.155*st(cut*30/N+.06,1,p)
        g=np.ascontiguousarray(grade(i,rays=1.*r,c=c,k=1+.4*r));a.stdin.write(g.tobytes());o=int(round(min(740,max(0,fx*1280-270))));b.stdin.write(np.ascontiguousarray(g[:,o:o+540]).tobytes())
    for e in(a,b):e.stdin.close();e.wait()
    print(k,'cut',round(cut,2),[os.path.getsize(A2+f)//1024 for f in(f'{k}.mp4',f'{k}m.mp4')],'KB',flush=True)
for k in sys.argv[1:]:go(int(k))
