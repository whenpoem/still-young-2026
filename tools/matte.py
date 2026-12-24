"""BiRefNet foreground mattes for the photographs whose subjects are cut out as separate depth layers."""
import torch,cv2,numpy as np,sys,os,time
from transformers import AutoModelForImageSegmentation as A
W=os.environ.get('PV_WORK',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'media')); torch.set_num_threads(int(os.environ.get('NT','4'))); os.makedirs(W+'/matte',exist_ok=True)
m=A.from_pretrained('ZhengPeng7/BiRefNet',trust_remote_code=True).eval().float(); mean=np.array([.485,.456,.406]);std=np.array([.229,.224,.225])
for n in sys.argv[1:]:
    o=f'{W}/matte/{n}.png'
    if os.path.exists(o): continue
    t=time.time(); im=cv2.imread(f'{W}/src/{n}.jpg')[:,:,::-1]; x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)/255.; x=torch.from_numpy(((x-mean)/std).transpose(2,0,1)[None]).float()
    with torch.no_grad(): p=m(x)[-1].sigmoid()[0,0].numpy()
    cv2.imwrite(o,(p*255).astype('u1')); print(n,round(float(p.mean()),3),round(time.time()-t,1),flush=True)
print('DONE')
