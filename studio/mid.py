import sys,cv2,numpy as np,glob,json,os
from seq import *
import seq
M=json.load(open('motion.json'))
def go(name):
    fs=[i+.5 for i,m in enumerate(M[name]) if m>20]
    s,pose=seg(name);setup(1024,576,6,4);s.cycles.diffuse_bounces=2;cap(4.5);threads(2);s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
    for f in fs:
        out=f'{HERE}/r/q_{name}_{int(f):03d}h.jpg'
        if os.path.exists(out):continue
        open(out,'w').close();pose(f);t=time.time();render(out);print('##',name,f,round(time.time()-t,1),flush=True)
for n in sys.argv[1:]:go(n)
