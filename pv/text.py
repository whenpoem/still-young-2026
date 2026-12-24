"""Chinese kinetic typography: layout, per-character timing from the sung syllables, and entrance/exit behaviours."""
import numpy as np, math, glyphs
from sim3 import ease
from engine import rot, S4, ev
def e(k,u): return float(ease(k,u))
def rnd(i,s=0): x=math.sin(i*127.1+s*311.7+13.7)*43758.5453; return x-math.floor(x)
# entrance: u in [0,1] -> dict of offsets (em units)
def a_cut(u,i): return dict(a=float(u>0))
def a_fade(u,i): return dict(a=e('io',u))
def a_focus(u,i): v=e('out',u); return dict(a=min(1,u*2.2),blur=max(0,1-v*1.02),s=1+.10*(1-v))
def a_slam(u,i): v=e('out4',u); return dict(a=min(1,u*6),s=1+2.4*(1-v),g=1+2.2*max(0,1-u*1.4),z=1.4*(1-v))
def a_rise(u,i): v=e('out4',u); return dict(a=min(1,u*5),rx=-88*(1-v)+7*math.sin(min(1,u)*math.pi)*(1-u))
def a_up(u,i): v=e('out4',u); return dict(a=min(1,u*4),y=-1.1*(1-v))
def a_write(u,i): return dict(a=1. if u>0 else 0.,rev=u)
def a_flip(u,i): v=e('out4',u); return dict(a=min(1,u*5),ry=92*(1-v))
def a_drop(u,i):
    b=u*1.6; y=1-b*b if b<1 else .10*math.sin(min(1,(b-1)/.6)*math.pi); return dict(a=min(1,u*8),y=max(0,y)*2.6,rz=(rnd(i)-.5)*34*max(0,1-b))
def a_drift(u,i): v=e('out',u); r=lambda s:(rnd(i,s)-.5); return dict(a=min(1,u*1.8),x=r(1)*2.6*(1-v),y=r(2)*1.8*(1-v),z=r(3)*6*(1-v),rz=r(4)*70*(1-v),ry=r(5)*90*(1-v),blur=max(0,.7*(1-u*1.3)))
def a_neon(u,i):
    f=1. if u>=1 else (0. if u<.05 else (1. if (u<.16 or .3<u<.38 or u>.55) else .08)); return dict(a=1. if u>0 else 0.,g=max(.05,f)*(1+1.4*max(0,1-u)))
def a_zip(u,i): v=e('out4',u); return dict(a=min(1,u*5),x=7*(1-v))
def a_warp(u,i): v=e('out4',u); return dict(a=min(1,u*5),x=5*(1-v),sx=1+5*(1-v),g=1+1.5*(1-v))
def a_none(u,i): return {}
def x_fade(u,i): return dict(a=1-e('io',u))
def x_diss(u,i): return dict(dis=u)
def x_fall(u,i): return dict(y=-3.2*u*u,rz=(rnd(i,7)-.5)*140*u*u,rx=(rnd(i,8)-.5)*160*u*u,z=(rnd(i,9)-.3)*1.2*u,a=1-max(0,u*2.2-1.2))
def x_blow(u,i): v=u*u; return dict(x=(2.5+3*rnd(i,3))*v,y=(rnd(i,4)*2.6-.4)*v,z=(rnd(i,5)-.3)*4*v,rz=200*(rnd(i,6)-.5)*v,ry=260*(rnd(i,2)-.5)*v,dis=min(1,u*1.05))
def x_blur(u,i): v=e('in',u); return dict(blur=v,a=1-v)
def x_off(u,i): return dict(a=0. if u>rnd(i,9)*.8 and u>.02 else 1.,g=1. if (u<=0) else (.4+.6*rnd(int(u*30)+i,2)))
IN={k[2:]:v for k,v in globals().items() if k.startswith('a_')}; OUT={k[2:]:v for k,v in globals().items() if k.startswith('x_')}
class Text:
    def __init__(T,rows,font='serifX',at=(.5,.5),D=None,size=.08,times=None,t0=0,t1=1e9,step=.08,dur=.45,anim='focus',out=None,odur=.5,ostep=0.,col=(1,1,1),side=None,ext=0.,rot=(0,0,0),track=0.,lead=.18,vert=False,align='c',after=0,dt=False,light=(.3,.6,1),amb=1.,glow=0.,glowc=None,shadow=None,reflect=None,outline=0.,pm=0.,fill=None,mod=None,a=1.,wdir=(.8,-.35),nf=(.05,.2),rx=6.,mono=True,off=None,gain=1.,follow=None,shear=0.,layer=0,scl=None):
        T.rows=[rows] if isinstance(rows,str) else list(rows); T.__dict__.update({k:v for k,v in locals().items() if k not in ('T','rows')}); T.off=off or (lambda i:(0,0,0,0,1.)); T._l=None
    def layout(T):
        if T._l is not None: return T._l
        L=[]; n=0; widths=[]
        for y,row in enumerate(T.rows):
            x=0; line=[]
            for ch in row:
                ad=glyphs.glyph(T.font,ch)['adv'] if ch!=' ' else .35; cjk=ord(ch)>0x2e80; w=(1. if (cjk and T.mono) else ad)+T.track; line.append((x+w/2,ch)); x+=w
            widths.append(x-T.track); L.append(line)
        out=[]
        for y,line in enumerate(L):
            sh={'c':-widths[y]/2,'l':0,'r':-widths[y]}[T.align]; yy=-(y-(len(L)-1)/2)*(1+T.lead)
            for x,ch in line:
                px=x+sh-T.track/2
                if ch!=' ': out.append((n,ch,(px,yy) if not T.vert else (-(yy),-(px)))) 
                n+= ch!=' '
        T._l=out; return out
    def frame(T,s,t):
        """block transform; `at` is a photo coordinate, `D` its distance, `size` one em as a fraction of the photo's width at that distance"""
        at=ev(T.at,t); D=ev(T.D,t) or s.dist(at[0],at[1],T.layer); P=s.P(at[0],at[1],D); k=ev(T.size,t)*s.W*D; r=ev(T.rot,t); return S4(rot(*r),P,k)
    def items(T,t):
        R=[]; L=T.layout(); n=len(L)
        for i,ch,(x,y) in L:
            ti=T.times[min(i,len(T.times)-1)] if T.times is not None else T.t0+i*T.step
            if t<ti: continue
            o=T.off(i); d=dict(a=1.,x=0.,y=0.,z=0.,rx=0.,ry=0.,rz=0.,s=1.,g=1.,rev=1.,dis=0.,blur=0.); f=IN[T.anim] if isinstance(T.anim,str) else T.anim; d.update(f(min(1.,(t-ti)/T.dur),i))
            if T.out:
                te=T.t1-T.odur-T.ostep*(n-1-i if T.ostep<0 else (n-1-i))*1.0; u=(t-te)/T.odur
                if u>0:
                    q=OUT[T.out](min(1.,u),i)
                    for k,v in q.items(): d[k]=d[k]*v if k in('a','s','g') else (max(d[k],v) if k in('dis','blur') else d[k]+v)
            if T.mod:
                for k,v in T.mod(t,i,ti).items():
                    if k=='col': d['col']=v
                    else: d[k]=d.get(k,1.)*v if k in('a','s','g','gg') else d.get(k,0.)+v
            it=dict(i=i,ch=ch,a=d['a']*ev(T.a,t),p=(x+o[0]+d['x'],y+o[1]+d['y'],o[2]+d['z']),r=(d['ry'],d['rx'],d['rz']+o[3]),s=d['s']*o[4],g=1.22*d['g']*ev(T.gain,t),sx=d.get('sx',1.),rev=d['rev'],dis=d['dis'],blur=d['blur'])
            if 'col' in d: it['col']=d['col']
            if 'gg' in d: it['gg']=d['gg']
            R.append(it)
        return R
