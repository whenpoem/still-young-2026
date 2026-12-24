"""Photo -> layered 2.5D asset: matte(s), inpainted background, per-layer depth. Cached as npz."""
import cv2, numpy as np, os, sys, json, time
W=os.environ.get('PV_WORK',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'media'))
_lama=None
def lama(rgb, mask):
    """rgb uint8 HxWx3 (RGB), mask bool. LaMa fill of occluded strips behind cut-outs."""
    global _lama
    import torch
    if _lama is None:
        from huggingface_hub import hf_hub_download as h
        from torch.jit._recursive import wrap_cpp_module   # torch.jit.load was dropped from recent wheels; the TorchScript archive still imports
        _lama=wrap_cpp_module(torch._C.import_ir_module(torch._C.CompilationUnit(),h('fashn-ai/LaMa','big-lama.pt'),torch.device('cpu'),{},False)).eval()
    H,Wd=mask.shape; s=min(1,960/max(H,Wd)); h8=int(round(H*s/8))*8; w8=int(round(Wd*s/8))*8
    a=cv2.resize(rgb,(w8,h8),interpolation=cv2.INTER_AREA).astype('f4')/255; m=(cv2.resize(mask.astype('f4'),(w8,h8))>0.01).astype('f4')
    with torch.no_grad(): o=_lama(torch.from_numpy(a.transpose(2,0,1)[None]),torch.from_numpy(m[None,None]))[0].numpy().transpose(1,2,0)
    o=cv2.resize(np.clip(o,0,1),(Wd,H),interpolation=cv2.INTER_CUBIC)
    k=cv2.GaussianBlur(cv2.dilate(mask.astype('f4'),np.ones((5,5))),(0,0),2.5)[...,None]; k=np.maximum(k,mask[...,None])
    return np.clip(rgb/255.*(1-k)+o*k,0,1)
def matte(src,sl,flip,shape,pad=None):
    """soft foreground matte pre-computed by tools/matte.py, brought into the crop's pixel grid"""
    m=cv2.imread(f'{W}/matte/{src}.png',0); H0,W0=cv2.imread(f'{W}/src/{src}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_8).shape
    x0,y0,x1,y1=sl; H=m.shape[0]; m=m[:,::-1] if flip else m; m=m[int(y0*H):int(y1*H),int(x0*H):int(x1*H)].astype('f4')/255
    if pad:
        l,t_,r_,b_=pad; ph,pw=shape[0]/ (1+0), shape[1]/(1+l+r_); w=int(round(pw)); T,B=int(t_*w),int(b_*w); Lp=int(l*w); h=shape[0]-T-B; m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC); m=cv2.copyMakeBorder(m,T,B,Lp,shape[1]-w-Lp,cv2.BORDER_CONSTANT,value=0)
        return m.clip(0,1)
    return cv2.resize(m,(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
def guided(I,p,r,e):
    I=I.astype('f4');p=p.astype('f4'); b=lambda x:cv2.blur(x,(2*r+1,2*r+1))
    m=b(I);mp=b(p);a=(b(I*p)-m*mp)/(b(I*I)-m*m+e);c=mp-a*m
    return b(a)*I+b(c)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fill_from(vals, valid):
    """extend vals outward from valid region by nearest neighbour, then smooth"""
    from scipy.ndimage import distance_transform_edt as edt
    if not valid.any(): return vals
    i=edt(~valid,return_distances=False,return_indices=True); return vals[tuple(i)]
def build(name, spec):
    """spec: crop(x0,y0,x1,y1) maxw, F(far/near), cuts=[dict(m='bi'|'depth'|'luma'|'poly', thr, soft, box)], disc=(cx,cy,r)"""
    key=json.dumps([name,spec],sort_keys=True); import hashlib
    p=f"{W}/asset/{name}_{hashlib.md5(key.encode()).hexdigest()[:8]}.npz"; os.makedirs(W+'/asset',exist_ok=True)
    if os.path.exists(p): return p
    src=spec.get('src',name); im=cv2.imread(f'{W}/src/{src}.jpg')[:,:,::-1]; d=cv2.imread(f'{W}/depth/{src}.png',-1).astype('f4')/65535
    d=cv2.resize(d,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
    if spec.get('flip'): im=im[:,::-1]; d=d[:,::-1]
    x0,y0,x1,y1=spec.get('crop',(0,0,1,1)); H,Wd=im.shape[:2]; sl=(slice(int(y0*H),int(y1*H)),slice(int(x0*Wd),int(x1*Wd))); im=im[sl];d=d[sl]
    mw=spec.get('maxw',2560); s=min(1,mw/im.shape[1],3000/im.shape[0])
    im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) if s<1 else im.copy(); d=cv2.resize(d,(im.shape[1],im.shape[0]))
    if 'pad' in spec:
        l,t_,r_,b_=[int(q*im.shape[1]) for q in spec['pad']]; h0,w0=im.shape[:2]; B=lambda x:cv2.copyMakeBorder(x,t_,b_,l,r_,cv2.BORDER_REFLECT); im2=B(im).astype('f4'); d=B(d)
        yy,xx=np.mgrid[0:im2.shape[0],0:im2.shape[1]].astype('f4'); q=np.maximum(np.maximum(l-xx,xx-(l+w0-1)),np.maximum(t_-yy,yy-(t_+h0-1))).clip(0)/w0
        for sg,q0 in ((6,.004),(18,.03),(50,.10)): k=ss(q0*.3,q0*1.5,q)[...,None]; im2=im2*(1-k)+cv2.GaussianBlur(im2,(0,0),sg)*k
        if 'padcol' in spec: c0=np.float32(spec['padcol']); im2=np.where(q[...,None]>0,c0*ss(0,.02,q)[...,None]+im2*(1-ss(0,.02,q))[...,None],im2); d=np.where(q>0,d*(1-ss(0,.02,q)),d).astype('f4')
        im=(im2*(1-spec.get('padfade',.5)*ss(0,max(spec['pad'])+1e-3,q))[...,None]).clip(0,255).astype('u1')
    H,Wd=im.shape[:2]; g=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype('f4')/255
    # drop caption bars etc.
    ds=cv2.resize(d,(Wd//2,H//2)); gs=cv2.resize(g,(Wd//2,H//2)); r=max(4,Wd//320); d=cv2.resize(guided(gs,ds,r,1e-3),(Wd,H)); d=(d-d.min())/(d.max()-d.min()+1e-6)
    if 'dopen' in spec:     # remove structures thinner than this (photo widths) from the depth map: single stalks, lattice masts
        k=max(3,int(spec['dopen']*Wd/4))|1; q=cv2.morphologyEx(cv2.resize(d,(Wd//4,H//4)),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); d=cv2.resize(cv2.GaussianBlur(q,(0,0),k*.25),(Wd,H)); d=(d-d.min())/(d.max()-d.min()+1e-6)
    if 'dgamma' in spec: d=d**spec['dgamma']
    if 'flat' in spec: d=d*(1-spec['flat'])+spec['flat']*spec.get('flatd',.5)
    if 'disc' in spec:
        cx,cy,rr=spec['disc']; yy,xx=np.mgrid[0:H,0:Wd]; q=((xx/Wd-cx)**2+((yy/H-cy)*H/Wd)**2)/rr**2; dd=np.sqrt(np.clip(1-q,0,1)); d=np.where(q<1.02,.45+.55*dd,spec.get('discbg',.45)).astype('f4')
    for poly,val in spec.get('fix',[]):     # flatten a known planar area (glass, sky, screen)
        m=np.zeros((H,Wd),'f4'); cv2.fillPoly(m,[np.int32([[x*Wd,y*H] for x,y in poly])],1.); val=float(np.median(d[m>0])) if val is None else val; m=cv2.GaussianBlur(m,(0,0),2); d=d*(1-m)+val*m
    if 'skyd' in spec: d=np.where(g<spec['skyd'],0,d)
    layers=[]; union=np.zeros((H,Wd),bool); rem=np.ones((H,Wd),'f4'); fgs=[]
    for c in spec.get('cuts',[]):
        if c['m']=='bi': a=matte(src,spec.get('crop',(0,0,1,1)),spec.get('flip'),(H,Wd),spec.get('pad')); a=np.clip(guided(g,a,max(3,Wd//700),1e-4),0,1); a=ss(.12,.88,a)
        elif c['m']=='depth':
            a=ss(c['thr']-c.get('soft',.03),c['thr']+c.get('soft',.03),d); a=np.clip(guided(g,a,max(3,Wd//500),2e-4),0,1); a=ss(.15,.85,a)
        elif c['m']=='luma':   # dark silhouettes against bright ground
            l=cv2.GaussianBlur(g,(0,0),1.0); a=1-ss(c['thr']-c.get('soft',.05),c['thr']+c.get('soft',.05),l)
            if c.get('close'): 
                k=np.ones((c['close'],)*2,np.uint8); a=np.maximum(a,cv2.GaussianBlur(cv2.erode(cv2.dilate((a>.5).astype('u1'),k),k).astype('f4'),(0,0),1.2))
            for q in c.get('add',[]):   # parts of the figures that are lit: hand-drawn
                m=np.zeros((H,Wd),'f4'); cv2.fillPoly(m,[np.int32([[x*Wd,y*H] for x,y in q])],1.0); a=np.maximum(a,cv2.GaussianBlur(m,(0,0),c.get('asoft',6)))
            for q in c.get('sub',[]):   # dark sky that the threshold takes for a figure
                m=np.zeros((H,Wd),'f4'); cv2.fillPoly(m,[np.int32([[x*Wd,y*H] for x,y in q])],1.0); a=a*(1-m)
            if c.get('sky'):        # whatever the open sky does not reach belongs to the figures
                n,lab=cv2.connectedComponents((a<=.5).astype('u1')); top=np.unique(lab[2]); top=top[top>0]; o=cv2.dilate(np.isin(lab,top).astype('u1'),np.ones((9,9)))>0; a=np.where(o,a,1.).astype('f4')
        elif c['m']=='bright': l=cv2.GaussianBlur(g,(0,0),.8); a=ss(c['thr']-c.get('soft',.08),c['thr']+c.get('soft',.08),l)
        elif c['m']=='circle':  # a body with a known limb: centre and radius in photo widths
            cx,cy,rr=c['c']; yy,xx=np.mgrid[0:H,0:Wd].astype('f4'); q=np.sqrt((xx-cx*Wd)**2+(yy-cy*H)**2)-rr*Wd; a=1-ss(-1.6,1.2,q+c.get('in',0.))
        elif c['m']=='hue':   # one saturated object
            hv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV); h=hv[...,0].astype(int); lo,hi=c['hue']; ok=((h>=lo)|(h<=hi)) if lo>hi else ((h>=lo)&(h<=hi)); a=(ok&(hv[...,1]>c.get('sat',140))&(hv[...,2]>c.get('val',60))).astype('u1'); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(c.get('close',41),)*2); a=cv2.morphologyEx(cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,k); ct,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); a=np.zeros_like(a); cv2.drawContours(a,ct,-1,1,-1); a=cv2.GaussianBlur(a.astype('f4'),(0,0),1.6); a=np.clip(guided(g,a,max(3,Wd//600),1e-3),0,1); a=ss(.2,.8,a)
        elif c['m']=='rowdiff':  # line-scan photographs: the static background is constant along every row
            med=np.median(im[:,::7].astype('f4'),axis=1,keepdims=True); df=cv2.GaussianBlur(np.abs(im-med).max(2)/255,(0,0),1.2); a=ss(c['thr']*.6,c['thr']*1.4,df); k=np.ones((c.get('close',25),)*2,np.uint8); h1=cv2.erode(cv2.dilate((a>.5).astype('u1'),k),k); ct,_=cv2.findContours(h1,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); h2=np.zeros_like(h1); cv2.drawContours(h2,ct,-1,1,-1); a=np.maximum(a,cv2.GaussianBlur(cv2.erode(h2,np.ones((5,5))).astype('f4'),(0,0),1.3))
        elif c['m']=='poly': a=np.zeros((H,Wd),'f4')
        if 'poly' in c:
            m=np.zeros((H,Wd),'f4'); cv2.fillPoly(m,[np.int32([[x*Wd,y*H] for x,y in c['poly']])],1.0); m=cv2.GaussianBlur(m,(0,0),c.get('psoft',2)); m=1-m if c.get('inv') else m; a=m if c['m']=='poly' else a*m
        if 'box' in c:
            bx=c['box']; m=np.zeros((H,Wd),'f4'); m[int(bx[1]*H):int(bx[3]*H),int(bx[0]*Wd):int(bx[2]*Wd)]=1; a=a*m
        if c.get('big'):  # keep only largest components
            n,lab,st,_=cv2.connectedComponentsWithStats((a>.5).astype('u1')); keep=np.zeros(n,bool)
            for i in range(1,n): keep[i]=st[i,4]>c['big']*H*Wd
            a=a*cv2.dilate(keep[lab].astype('u1'),np.ones((5,5))).astype('f4')
        if 'skymatte' in c:     # silhouettes against a smooth sky: opacity = how much of the estimated sky luminance is missing (keeps defocused edges and single strands)
            q=c['skymatte']; l=cv2.GaussianBlur(g,(0,0),1.0); m0=(a>.5).astype('u1'); el=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); reach=cv2.dilate(m0,el(q.get('out',61))); lit=np.zeros((H,Wd),'f4')
            for pl in q.get('strands',[]): cv2.fillPoly(reach,[np.int32([[x*Wd,y*H] for x,y in pl])],1)
            for pl in c.get('add',[]): cv2.fillPoly(lit,[np.int32([[x*Wd,y*H] for x,y in pl])],1.)
            est=cv2.GaussianBlur(fill_from(l,reach==0),(0,0),25); am=np.clip((est-l-.012)/np.maximum(est-.062,.05),0,1); solid=cv2.erode(m0,el(5))
            for bx in q.get('defocus',[]): z=slice(int(bx[1]*H),int(bx[3]*H)),slice(int(bx[0]*Wd),int(bx[2]*Wd)); solid[z]=cv2.erode(m0,el(q.get('in',61)))[z]
            a=np.maximum(np.maximum(cv2.GaussianBlur(solid.astype('f4'),(0,0),1.5),am*reach),cv2.GaussianBlur(lit,(0,0),c.get('asoft',6)))
        a=np.minimum(a,rem); rem=rem-a; fgs.append((a,c))
        union|=a>.02
    # background
    if union.any():
        mk=cv2.dilate(union.astype('u1'),np.ones((spec.get('grow',9),)*2)).astype(bool)
        bg=fill_from(im,~mk)/255. if spec.get('edgefill') else lama(im,mk) if not spec.get('nolama') else cv2.inpaint(im[:,:,::-1].copy(),mk.astype('u1'),9,cv2.INPAINT_TELEA)[:,:,::-1]/255.
        s4=(Wd//4,H//4); dv=cv2.resize(d,s4); mv=cv2.dilate(cv2.resize(union.astype('u1'),s4,interpolation=cv2.INTER_NEAREST),np.ones((7,7))).astype(bool)
        dbg=fill_from(dv,~mv); dbg=np.where(mv,cv2.GaussianBlur(dbg,(0,0),Wd/160),dv)
    else: bg=im/255.; dbg=cv2.resize(d,(Wd//4,H//4))
    if spec.get('bgblur'): bg=cv2.GaussianBlur(np.asarray(bg,'f4'),(0,0),spec['bgblur']*Wd)      # backdrop beyond the plane of focus
    layers.append((np.dstack([np.clip(bg*255,0,255).astype('u1'),np.full((H,Wd),255,'u1')]),dbg))
    for a,c in fgs[::-1]:   # far -> near order: cuts given near-first
        inner=a>.92; col=im.astype('u1')
        if inner.any():
            s2=(Wd//2,H//2); ci=cv2.resize(im,s2); vi=cv2.erode(cv2.resize(inner.astype('u1'),s2,interpolation=cv2.INTER_NEAREST),np.ones((3,3))).astype(bool)
            if vi.any(): e=cv2.resize(fill_from(ci,vi),(Wd,H)); k=ss(.98,.6,a)[...,None] if False else (1-ss(.6,.98,a))[...,None]; col=(im*(1-k)+e*k).astype('u1')
        s4=(Wd//4,H//4); dv=cv2.resize(d,s4); vi=cv2.erode(cv2.resize(inner.astype('u1'),s4,interpolation=cv2.INTER_NEAREST),np.ones((3,3))).astype(bool)
        df=fill_from(dv,vi) if vi.any() else dv; df=cv2.GaussianBlur(df,(0,0),1.5)
        if 'plane' in c: df=df*(1-c['plane'])+c['plane']*float(np.median(dv[vi]) if vi.any() else .5)
        if 'pd' in c: df=np.full_like(df,c['pd'])
        layers.append((np.dstack([col,(a*255).astype('u1')]),df))
    tmp=p[:-4]+f'.{os.getpid()}.tmp.npz'; np.savez(tmp,n=len(layers),F=spec.get('F',6.),**{f'c{i}':l[0] for i,l in enumerate(layers)},**{f'd{i}':l[1].astype('f4') for i,l in enumerate(layers)}); os.replace(tmp,p)
    return p
