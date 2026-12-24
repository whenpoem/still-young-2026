"""python still.py out.jpg W t0 t1 ... : contact sheet of single frames"""
import os; os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",LP_NUM_THREADS=os.environ.get("LP_NUM_THREADS","1"))
import sys,time,cv2,numpy as np
from film import F; from engine import R
out,W=sys.argv[1],int(sys.argv[2]); ts=[]
for a in sys.argv[3:]:
    if ':' in a: x,y,n=a.split(':'); ts+=list(np.linspace(float(x),float(y),int(n)))
    else: ts.append(float(a))
F.finalize(); r=R(F,W,W*9//16); ims=[]; t0=time.time()
for t in ts:
    print(round(t,2),round(time.time()-t0,1),end=' ',flush=True); im=r.frame(t,nmin=3,nmax=5)[:,:,::-1].copy(); h=im.shape[0]; wide=any(F.lookat(q).get('ar',2.39)<2.38 for q in ts) and W>400; c=0 if wide else int((h-W/2.39)/2); im=im[c:h-c] if c else im; cv2.putText(im,f'{t:.2f}',(6,16),0,.45,(0,0,0),3); cv2.putText(im,f'{t:.2f}',(6,16),0,.45,(0,255,120),1); ims.append(im)
C=int(1920//W) if W<1900 else 1; ims=[cv2.resize(i,(W,ims[0].shape[0])) for i in ims]
while len(ims)%C: ims.append(ims[-1]*0)
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+C]) for i in range(0,len(ims),C)]),[1,90]); print(len(ts),'frames',round(time.time()-t0,1),'s')
