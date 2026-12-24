"""Shared vocabulary of the film: sung syllable times, beat grid, scene helpers, documentary captions."""
import re, json, numpy as np, os, math, sim3
from engine import *; from text import Text; import prep
S=prep.W
LY=[[c[1] for c in l['chars']] for l in json.load(open(os.path.join(os.path.dirname(__file__),'lyrics.json')))]; TX=[l['text'] for l in json.load(open(os.path.join(os.path.dirname(__file__),'lyrics.json')))]
BEAT=.46877; B0=.781; BAR=4*BEAT
def bar(n): return B0+BAR*n
def beat(n): return B0+BEAT*n
def L(i,a=0,b=None): return LY[i][a:b]
def kick(t,t0,t1,dec=7.,every=1,off=0):
    if t<t0 or t>t1: return 0.
    n=math.floor((t-B0)/BEAT); k=n-((n-off)%every); return math.exp(-(t-beat(k))*dec)
F=Film(); CAP=[]
if os.path.exists(os.path.join(S,'meta.json')): _M=json.load(open(os.path.join(S,'meta.json'))); _N=json.load(open(os.path.join(S,'nasa','sel.json')))
else:   # a fresh checkout: the photographs actually used are listed in sources.json
    _q=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sources.json'))); _N={k:dict(by=v['author']) for k,v in _q.items() if 'id' in v}; _M={k:dict(author=v['author'],lic=v['licence']) for k,v in _q.items() if 'id' not in v}
def credit(code):
    """photographer and licence, taken from the archive record of the picture"""
    if code in _N: b=_N[code].get('by') or ''; return ('NASA / '+b if b and 'NASA' not in b else (b or 'NASA'))
    m=_M[code]; a=re.split(r'[(\n]|, Berria',m['author'])[0].strip(); l=m['lic'].strip().replace('Public domain','公有领域')
    return ('' if a.startswith('Unknown') else a+' / ')+l
CAPS={}   # scene -> (time, caption)
def cap(t0,t1,s,code=None): CAPS.setdefault(code or F.st[-1].name,(t0,s)); CAP.append((t0,t1,s,credit(code or F.st[-1].name)))
def scene(name,spec=None,link=None,**kw): return F.add(Stage(name,spec,**kw),link)
def cam(t,s,u=.5,v=.5,w=1.,ox=0,oy=0,roll=0,ease='io',**k): F.cam(t,s,u=u,v=v,w=w,ox=ox,oy=oy,roll=roll,ease=ease,**k)
def txt(s,rows,**k): T=Text(rows,**k); s.texts.append(T); return T
W0=1.; AMBER=(1.,.62,.22); WARM=(1.,.86,.68); ICE=(.75,.9,1.); RED=(1.,.13,.06)
_LB=json.load(open(os.path.join(os.path.dirname(__file__),'limbs.json')))
def limb(n,**k): return dict(m='circle',c=_LB[n],**k)
def ptxt(s,chars,pts,size,at=None,**k):
    """characters pinned to photo coordinates: pts=(u,v,relative size,roll in degrees); `size` is one em in photo widths"""
    s.load_meta(); at=at or (float(np.mean([p[0] for p in pts])),float(np.mean([p[1] for p in pts]))); T=txt(s,''.join(chars),at=at,size=size,**k)
    T._l=[(i,c,((p[0]-at[0])/size,-(p[1]-at[1])/s.asp/size)) for i,(c,p) in enumerate(zip(chars,pts))]; T.off=lambda i:(0,0,0,pts[i][3] if len(pts[i])>3 else 0.,pts[i][2] if len(pts[i])>2 else 1.); return T
def along(path,n,asp,a=0.,b=1.):
    """n evenly spaced stations on a poly-line in photo coordinates, with the local slope"""
    P=np.array(path,float); X=P*[1,1/asp]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))]; q=np.linspace(a,b,n)*d[-1]; u=np.interp(q,d,X[:,0]); v=np.interp(q,d,X[:,1]); e=d[-1]*.02; du=np.interp(q+e,d,X[:,0])-np.interp(q-e,d,X[:,0]); dv=np.interp(q+e,d,X[:,1])-np.interp(q-e,d,X[:,1]); return [(float(x),float(y*asp),1.,float(-math.degrees(math.atan2(w,z)))) for x,y,z,w in zip(u,v,du,dv)]
def smooth_noise(t,k):
    i=math.floor(t); f=t-i; f=f*f*(3-2*f); h=lambda n:(math.sin(n*127.1+k*311.7)*43758.5453)%1*2-1; return h(i)*(1-f)+h(i+1)*f
