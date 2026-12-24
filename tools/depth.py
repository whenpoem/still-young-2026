"""Monocular relative inverse depth (Depth Anything V2 Large) for every source photo -> 16-bit PNG, guided-refined to photo edges."""
import torch,cv2,numpy as np,sys,os,glob,time
from transformers import AutoModelForDepthEstimation
W=os.environ.get('PV_WORK',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'media')); torch.set_num_threads(int(os.environ.get('NT','4')))
M=AutoModelForDepthEstimation.from_pretrained('depth-anything/Depth-Anything-V2-Large-hf').eval()
mean=np.array([.485,.456,.406]);std=np.array([.229,.224,.225])
done=0
while True:
    fs=[f for f in ([W+'/src/'+n+'.jpg' for n in os.environ['ONLY'].split()] if os.environ.get('ONLY') else sorted(glob.glob(W+'/src/*.jpg'),key=os.path.getmtime)) if not os.path.exists(W+'/depth/'+os.path.basename(f)[:-4]+'.png')]
    if not fs: break
    for f in fs:
        t=time.time(); im=cv2.imread(f); 
        if im is None: time.sleep(2); continue
        h,w=im.shape[:2]; s=518/min(h,w); H=int(round(h*s/14))*14; Wd=int(round(w*s/14))*14
        x=cv2.resize(im,(Wd,H),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.; x=torch.from_numpy(((x-mean)/std).transpose(2,0,1)[None]).float()
        with torch.no_grad(): d=M(pixel_values=x).predicted_depth[0].numpy()
        d=(d-d.min())/(d.max()-d.min()+1e-6)
        cv2.imwrite(W+'/depth/'+os.path.basename(f)[:-4]+'.png',(d*65535).astype(np.uint16)); print(os.path.basename(f),d.shape,round(time.time()-t,1),flush=True)
print('DONE')
