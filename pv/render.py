"""Final render.

    python render.py work OUT [W] [J]     render every segment still missing into OUT/seg (J processes; safe to interrupt and rerun)
    python render.py mux OUT song.mp3 film.mp4 [kbps]     concatenate, encode for delivery, add the song

Every segment is 96 frames, encoded at high quality; a segment only gets its final name once complete.
"""
import os,sys,time,glob,subprocess,re
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','LP_NUM_THREADS'): os.environ.setdefault(k,'1')
os.environ.setdefault('TAIL','0'); os.environ.setdefault('ACTS','act1,act2,act3,act4,act5,act6')
FPS,SEG,END=24,96,350.
NSEG=int(END*FPS+SEG-1)//SEG
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'

def clean(c):
    c=c.replace('[null Courtesy]','美国国防部').replace('NASA \\ ','NASA / ').replace('JJxFile, Jorge Jaramillo, info@jjxfile.com','Jorge Jaramillo').replace('Bergsma.','Bergsma').replace('Jacob Robertso','Jacob Robertson').replace('Robertsonn','Robertson')
    return re.sub(r'NASA/\s*','NASA / ',c)

class Captions:
    """what, where and when each photograph shows; set small in the lower bar, photographer and licence at the right"""
    def __init__(s,W,H,items):
        from PIL import ImageFont
        s.W,s.H=W,H; k=W/1920; s.k=k; s.items=items; s.f=ImageFont.truetype(FONT%'Regular',round(21*k),index=2); s.g=ImageFont.truetype(FONT%'Light',round(17*k),index=2); s.a=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',round(15*k)); s.c={}
    def layer(s,i):
        import numpy as np
        from PIL import Image,ImageDraw,ImageFilter
        if i not in s.c:
            _,_,t,c=s.items[i]; k=s.k; h=round(60*k); im=Image.new('L',(s.W,h)); d=ImageDraw.Draw(im); x0=round(72*k); y=round(38*k)
            d.text((x0,y),t,font=s.f,fill=215,anchor='ls')
            c=clean(c); x=s.W-x0
            runs=[r for r in re.split(r'([\u0600-\u06ff][\u0600-\u06ff\s]*[\u0600-\u06ff])',('摄影  ' if c else '')+c) if r]
            for r in runs[::-1]:
                f=s.a if re.match('[\u0600-\u06ff]',r) else s.g; x-=d.textlength(r,font=f); d.text((x,y),r,font=f,fill=168,anchor='ls')
            sh=np.asarray(im.filter(ImageFilter.GaussianBlur(7*k)),'f4')/255; s.c[i]=(np.asarray(im,'f4')[...,None]/255,np.clip(sh*3.2,0,.82)[...,None])
        return s.c[i]
    def draw(s,a,t):
        import numpy as np
        y=s.H-round(100*s.k)
        for i,(t0,t1,*_) in enumerate(s.items):
            if t0<=t<=t1+.3:
                o=min(1,(t-t0)/.35,(t1+.3-t)/.3); l,sh=s.layer(i); q=a[y:y+l.shape[0]].astype('f4'); q=q*(1-sh*o); a[y:y+l.shape[0]]=(q*(1-l*o)+np.array([238,236,230],'f4')*l*o).clip(0,255).astype('u1')
        return a

def work(out,W):
    import numpy as np
    from film import F; from engine import R; from common import CAP
    H=W*9//16; F.finalize(); r=R(F,W,H); os.makedirs(out+'/seg',exist_ok=True); cp=Captions(W,H,sorted([(1.6,8.2,'音乐：老王乐队《我还年轻 我还年轻》','')]+CAP,key=lambda c:c[0]))
    for n in range(NSEG):
        dst=f'{out}/seg/{n:03d}.mp4'; lock=dst+'.lock'
        if os.path.exists(dst): continue
        try: os.close(os.open(lock,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        t0=time.time(); tmp=dst+'.part.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',tmp],stdin=subprocess.PIPE)
        for i in range(n*SEG,min((n+1)*SEG,int(END*FPS))): p.stdin.write(cp.draw(np.array(r.frame((i+.5)/FPS)),(i+.5)/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0: os.replace(tmp,dst); print(n,round(time.time()-t0,1),flush=True)
        os.remove(lock)

def mux(out,song,dst,kbps='4200'):
    seg=[f'{out}/seg/{n:03d}.mp4' for n in range(NSEG)]; miss=[s for s in seg if not os.path.exists(s)]
    if miss: sys.exit(f'{len(miss)} segments missing: {miss[:3]}')
    open(out+'/list.txt','w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in seg)); src=['-f','concat','-safe','0','-i',out+'/list.txt']
    v=['-c:v','libx264','-preset','slow','-b:v',kbps+'k','-maxrate',str(int(kbps)*3)+'k','-bufsize',str(int(kbps)*6)+'k','-pix_fmt','yuv420p','-tune','film','-passlogfile',out+'/pass','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    subprocess.check_call(['ffmpeg','-y','-v','error',*src,*v,'-pass','1','-an','-f','null','-'])
    subprocess.check_call(['ffmpeg','-y','-v','error',*src,'-i',song,*v,'-pass','2','-map','0:v','-map','1:a','-af',f'apad,atrim=0:{END}','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=我还年轻 我还年轻 · 2026',dst])

if __name__=='__main__':
    if sys.argv[1]=='mux': mux(*sys.argv[2:])
    elif sys.argv[1]=='one': work(sys.argv[2],int(sys.argv[3]))
    else:
        out=sys.argv[2]; W=sys.argv[3] if len(sys.argv)>3 else '1920'; J=int(sys.argv[4]) if len(sys.argv)>4 else 4
        for l in glob.glob(out+'/seg/*.lock'): os.remove(l)
        P=[subprocess.Popen([sys.executable,__file__,'one',out,W]) for _ in range(J)]; sys.exit(max(p.wait() for p in P))
