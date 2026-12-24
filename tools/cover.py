"""Cover of the film: the title inside the eclipsed sun, every line of the song as its corona, and the crowd that watched it on 12 August 2026.
python cover.py out.jpg [width height]"""
import os,sys,json,math,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/pv'); import prep
N='/usr/share/fonts/opentype/noto/'; font=lambda f,s:ImageFont.truetype(N+f,round(s),index=2)
def blur(a,s): # wide blurs at reduced size
    k=max(1,int(s/6)); h,w=a.shape[:2]
    if k==1: return cv2.GaussianBlur(a,(0,0),s)
    return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA),(0,0),s/k),(w,h),interpolation=cv2.INTER_CUBIC)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lin(a): return a**2.2
def corona(W,H,cx,cy,r):
    """the photograph of the corona, placed so that the moon has centre (cx,cy) and radius r"""
    im=cv2.imread(prep.W+'/src/F1253.jpg').astype('f4')/255; g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),3); h,w=g.shape
    m=np.zeros_like(g); q=(g<.045); q[:int(.25*h)]=0; q[int(.8*h):]=0; q[:,:int(.3*w)]=0; q[:,int(.7*w):]=0; n,l,st,c=cv2.connectedComponentsWithStats(q.astype('u1')); i=1+int(st[1:,4].argmax()); r0=(st[i,2]+st[i,3])/4; x0,y0=st[i,0]+st[i,2]/2,st[i,1]+st[i,3]/2
    k=r/r0; M=np.float32([[k,0,cx-k*x0],[0,k,cy-k*y0]]); return lin(cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1))
def rays(W,H,cx,cy,r,n=60,seed=3):
    """each line of the lyrics runs along one streamer; characters grow with distance so that the rays keep their angular width"""
    L=[]; [L.append(l['text']) for l in json.load(open(R+'/pv/lyrics.json')) if l['text'] not in L]
    im=Image.new('L',(W,H)); f={}; far=math.hypot(max(cx,W-cx),max(cy,H-cy))
    for j in range(n):
        a=2*math.pi*(j+.5)/n; c,s=math.cos(a),math.sin(a); left=c<-1e-6; q=r*(1.055+.03*((j*seed)%4)); k=(j*7)%len(L)
        while q<far:
            t=L[k]; k=(k+5)%len(L); st=[]
            for _ in t: z=q*2*math.pi/n*.66; st.append((q+z/2,z)); q+=z*1.06
            for ch,(p,z) in zip(t[::-1] if left else t,st):
                x,y=cx+c*p,cy+s*p
                if not(-z<x<W+z and -z<y<H+z): continue
                b=int(round(z)); f.setdefault(b,font('NotoSerifCJK-Bold.ttc',b)); g=Image.new('L',(b*2,b*2)); ImageDraw.Draw(g).text((b,b),ch,font=f[b],fill=255,anchor='mm')
                g=g.rotate(-math.degrees(a)+(180 if left else 0),resample=Image.BICUBIC); im.paste(255,(round(x-b),round(y-b)),g)
            q+=z*1.3
    return np.asarray(im,'f4')/255
def crowd(W,H,scale,ox,oy,crop=(0.,1.)):
    """the people of the photograph with the sky removed (the same matte as in the film)"""
    import re; src=open(R+'/pv/act4.py').read(); i=src.index("scene('A210',")+len("scene('A210',"); d=0
    for j in range(i,len(src)):
        d+=src[j] in '([{'; d-=src[j] in ')]}'
        if d==0 and src[j]==')': break
    z=np.load(prep.build('A210',eval(src[i:j+1]))); n=int(z['n']); a=z[f'c{n-1}']; rgb=lin(a[...,2::-1].astype('f4')/255); al=a[...,3].astype('f4')/255; h,w=al.shape
    if crop!=(0.,1.): u=np.linspace(0,1,w,dtype='f4')[None]; al=al*(1-ss(crop[1]-.004,crop[1],u))
    k=scale*W/w; M=np.float32([[k,0,ox*W],[0,k,oy*H]]); wp=lambda x,b:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=b); return wp(rgb,cv2.BORDER_REPLICATE).clip(0,1),wp(al,cv2.BORDER_CONSTANT).clip(0,1)
def text(W,H,items):
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
    for t,f,s,x,y,tr in items:
        ft=font(f,s); w=[d.textlength(c,font=ft)+tr*s for c in t]; q=x-(sum(w)-tr*s)/2
        for c,v in zip(t,w): d.text((q,y),c,font=ft,fill=255,anchor='lm'); q+=v
    return np.asarray(im,'f4')/255
def cover(W,H,cx=.5,cy=.44,r=.315,people=None,note=None):
    K=H/2160 if W>=H else W/2160; cx,cy,r=cx*W,cy*H,r*min(W,H); yy,xx=np.mgrid[0:H,0:W].astype('f4'); rr=np.hypot(xx-cx,yy-cy)/r; e=lambda b,g,rd:np.float32([b,g,rd])
    c=corona(W,H,cx,cy,r); l=blur(c.mean(2),3*K).clip(1e-4,None)[...,None]; c=c*(l/.30).clip(0,2.)**.42*(.80+.75*ss(1.05,1.7,rr)-.80*ss(1.9,3.6,rr)+.35*(1-ss(1.,1.07,rr)))[...,None]; disc=1-ss(.985,1.004,rr)[...,None]; glow=blur(c,40*K)
    T=rays(W,H,cx,cy,r); lum=np.clip(glow.mean(2),0,None); w=(.030+2.5*lum**.74)*(1-.62*ss(1.5,3.4,rr)); T=T*w*(rr>1.03)
    out=c*(1-.60*blur(T,7*K)[...,None].clip(0,1)); out=out+T[...,None]*e(.50,.74,1.)*.92; out=out*(1-disc)+disc*e(.0011,.0007,.0006)
    s=.372*r; t1=text(W,H,[('我还年轻','NotoSerifCJK-Black.ttc',s,cx-.10*r,cy-.335*r,.04),('我还年轻','NotoSerifCJK-Black.ttc',s,cx+.10*r,cy+.105*r,.04)]); t2=text(W,H,[('2026','NotoSansCJK-Regular.ttc',.115*r,cx,cy+.545*r,.46)])
    gl=e(.16,.42,1.); out=out+(blur(t1,16*K)*.30+blur(t1,60*K)*.28)[...,None]*gl; out=out*(1-t1[...,None])+t1[...,None]*e(.66,.86,1.)*1.0; out=out*(1-t2[...,None])+t2[...,None]*e(.50,.70,.86)*.8
    if people:
        rgb,al=crowd(W,H,**people); wrap=blur(out,26*K)*(blur(1-al,14*K).clip(0,1)[...,None]**1.6)*.75; p=rgb*np.float32([.55,.42,.40])*.55+wrap; out=out*(1-al[...,None])+p*al[...,None]
        out*=(1-.75*ss(.80,1.02,yy/H))[...,None]
    if note:
        m=.030*W; b=ImageFont.truetype(N+'NotoSansCJK-Regular.ttc',round(24*K),index=2); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); y=H-.040*H; d.text((m,y),note[0],font=b,fill=150,anchor='ls'); d.text((W-m,y),note[1],font=b,fill=110,anchor='rs'); t3=np.asarray(im,'f4')[...,None]/255
    out=out+blur(np.maximum(out-.55,0),30*K)*.35; v=np.hypot((xx/W-.5)*1.0,(yy/H-.5)*.9); out*=(1-.55*ss(.38,.78,v))[...,None]
    out=np.clip(out,0,None); out=1-np.exp(-1.25*out); out=(out/(1-math.exp(-1.25*1.05))).clip(0,1)**(1/2.2); g=np.random.default_rng(7).normal(0,1,(H,W)).astype('f4'); out=out+(cv2.GaussianBlur(g,(0,0),.8)*.016*(1-.5*out.mean(2)))[...,None]; out=out*(1-t3)+t3*e(.86,.90,.92) if note else out; return (out.clip(0,1)*255).round().astype('u1')
NOTE=('音乐：老王乐队','摄影：Lviatour、Zachariah Chou / CC BY-SA 4.0')
WIDE=dict(cx=.365,cy=.415,r=.345,people=dict(scale=1.05,ox=-.022,oy=.045),note=NOTE)
TALL=dict(cx=.5,cy=.34,r=.37,people=dict(scale=1.25,ox=-.2125,oy=.425),note=NOTE)      # 3:4
if __name__=='__main__':
    W,H=map(int,sys.argv[2:4]) if len(sys.argv)>3 else (3840,2160); cv2.imwrite(sys.argv[1],cover(W,H,**(WIDE if W>H else TALL)),[cv2.IMWRITE_JPEG_QUALITY,95])
