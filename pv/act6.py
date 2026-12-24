from common import *
import act1, act5
# ================================================ 5:19.53 副歌八：整部影片倒退
R0=bar(170); RE=bar(178); TW=beat(26)
def schedule():
    """(clock time, film time) pairs: the camera backs out through every picture it has entered, resting on each for one beat, then half, then a quarter"""
    by={}
    for t,s,*_ in F.K: by.setdefault(id(s),[]).append(t)
    rest=[max(by[id(s)])-.06 for s in F.st if id(s) in by]; rest=rest[::-1]; rest[0]=R0; rest[-1]=TW
    n=len(rest)-1; a=min(8,n); b=min(16,n-a); c=n-a-b; w=[1.]*a+[.5]*b; m=32-sum(w)
    if c>3: w+=[(m-3.0)/(c-3)]*(c-3)+[.6,.9,1.5]
    t=R0; out=[(R0,rest[0])]
    for k,x in enumerate(w): t+=x*BEAT; out.append((t,rest[k+1]))
    return out
SCH=None
def tau(t):
    global SCH
    if t<R0 or t>=RE: return t
    if SCH is None: SCH=schedule()
    for (a,p),(b,q) in zip(SCH[:-1],SCH[1:]):
        if t<b: u=(t-a)/(b-a); last=q==TW; e=float(sim3.ease('out' if last else 'io',ss0((u-.16)/.84) if not last else u)); return p+(q-p)*e
    return TW
def ss0(u): return min(1.,max(0.,u))
F.tau=tau; F.TE=RE
H=F.hud=Hud()
V8=[(c,t) for i in (56,57,58,59) for c,t in zip(TX[i],LY[i])]
def spiral(t,i,ti):
    u=t-ti; k=math.exp(-.62*max(0,u)); a=math.radians(152-41*i); s=k*(1+1.9*math.exp(-u*11)); return dict(x=2.35*math.cos(a)*k*(1+.25*math.exp(-u*9)),y=.92*math.sin(a)*k*(1+.25*math.exp(-u*9)),s=s,a=min(1,u*14)*ss(.045,.11,k),rz=-7*u*(1 if i%2 else -1)*0+6*math.sin(i*2.3))
T8=txt(H,''.join(c for c,_ in V8),font='sansX',at=(.5,.5),size=.150,times=[t for _,t in V8],t0=R0,t1=RE+.6,anim='cut',col=(1.,.985,.96),gain=1.75,mod=spiral,shadow=[(.03,-.035,-.01,.10,.55)])
T8._l=[(i,c,(0.,0.)) for i,(c,_) in enumerate(V8)]
# ================================================ 5:34.53 副歌九：每唱一个字，熄灭一扇窗
m0=act1.m0
F.K2=[]
def cam2(t,u,v,w,ox=0,oy=0,roll=0,ease='io'): F.K2.append((t,m0,F.pose_later(m0,u=u,v=v,w=w,ox=ox,oy=oy,roll=roll),ease,HFOV))
cam2(RE-3,.500,.520,.66,ox=-3); cam2(RE,.500,.520,.66,ox=-3,ease='lin'); cam2(338.3,.500,.500,.93,ox=2,ease='io'); cam2(341.3,.500,.500,.95,ox=4,ease='lin'); cam2(345.2,.478,.473,.43,ox=-3,ease='io'); cam2(351.0,.476,.471,.385,ox=-6,ease='lin')
SG={**act1.SG,'t1':342.6,'t0':RE,'times':[RE-9],'out':'off','odur':1.6,'mod':act1.signflick}
txt(m0,'我还年轻',at=(.6105,.565),**SG); txt(m0,'我还年轻',at=(.6330,.625),**{**SG,'t1':343.4})
txt(m0,'2026',font='sansL',mono=False,at=(.7400,.5720),size=.016,t0=RE,t1=342.2,times=[RE-9],anim='none',out='off',odur=.8,col=(1,.85,.68),gain=1.2,track=.12)
# the half-line the song leaves unsung: six dead letters and two that light
END=344.86
DK=dict(font='serifX',align='l',ext=.10,side=(.02,.025,.035),light=(-.9,.2,.5),amb=.35)
txt(m0,'独自哭着无法',at=(.476,.440),size=.0270,track=.14,t0=341.8,t1=400,times=[341.8],anim='fade',dur=1.6,col=(.16,.19,.25),gain=lambda t:.30*(1-ss(347.2,348.6,t)),**DK)
txt(m0,'往前',at=(.476,.497),size=.0480,track=.08,t0=END,t1=400,times=[END,END+BEAT],anim='neon',dur=.6,col=(1.,.80,.56),gain=lambda t:1.7*(1-ss(349.0,349.5,t)),glow=.6,glowc=(1.,.50,.20),font='serifX',align='l',ext=.10,side=(.10,.07,.05),light=(0,.3,1),amb=1.,mod=lambda t,i,ti:dict(g=1+.03*math.sin(t*31+i*3)))
