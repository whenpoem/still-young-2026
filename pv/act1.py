from common import *
WIN=json.load(open(os.path.join(os.path.dirname(__file__),'windows.json')))
# ------------------------------------------------ 0:00  the wall of 2026
def inwin(i,a=.10,b=.13): u0,v0,u1,v1=WIN[i]; w,h=u1-u0,v1-v0; return [(u0+a*w,v0+b*h),(u1-.03*w,v0+b*h),(u1-.03*w,v1-.03*h),(u0+a*w,v1-.03*h)]
order=[2,0,3,7,9,8,14,12,6,5,15,18,23,33,28,22,32,16,26,31,17,13,25,30,10,4,1,20,29,24,19,21,27]
pics={2:('L_pad',(.2,.0,.9,.47)),0:('A93',(.12,.1,.62,.85)),3:('N_set2',(.25,.2,.75,.95)),7:('A240',(.2,.1,.95,1)),9:('A5',(.1,.2,.9,.95)),8:('N_camel',(.28,.10,.66,.84)),14:('A3',(.45,.0,1,.98)),12:('F454',(.28,.2,.72,1)),6:('X_tot',(.25,.05,.75,.95)),5:('N_face',(.2,.1,.85,.97)),
15:('C46',(.25,0,.75,.45)),18:('A14',(.4,0,.9,1)),23:('A165',(.3,.1,.95,1)),33:('N_hug',(.3,.1,.85,.95)),28:('A103',(.2,.25,1,.8)),22:('E157',(.1,.1,.6,.85)),32:('A97',(.3,.3,.9,1)),16:('S_cap',(.12,.02,.88,1)),26:('A94',(.18,.25,.82,.85)),31:('F1769',(.3,.2,.9,1)),17:('N_los',(.4,.1,.95,.95)),13:('A102',(.1,.0,.95,.65)),25:('R65',(.12,.1,.85,.98)),30:('A145',(.1,.02,.85,1)),
10:('F1281',(.4,.3,.9,1)),4:('L_fire',(.15,.05,.8,1)),1:('S83',(.2,.05,.9,1)),20:('X_flower',(0,.55,1,1)),29:('F1808',(.1,.0,.8,.95)),24:('D97',(.6,.3,1,.95)),19:('A189',(.2,.1,.8,1)),21:('A159',(.25,.2,.9,1)),27:('N_ret',(.1,.05,1,.7))}
T_REV=319.94; T_END=334.53
LASTW=11
# final chorus: one sung character per window
last=[(c,t) for i in (60,61,62) for c,t in zip(TX[i],LY[i])]
wall_chars=[2,0,3,7,8,9,14,12,19,24,27, 6,5,1,4,10,13,15,18,23,33, 28,22,16,17,26,31,30,25,20,29]
charw={w:k for k,w in enumerate(wall_chars)}
m0=scene('F977',dict(flat=.9,F=2.2,maxw=3400),grade=dict(exp=lambda t: .012+.115*ss(.6,9,t) if t<30 else .112*(1-.76*ss(340.5,344.5,t))*(1-ss(347.0,348.8,t)),sat=.55,con=1.12,tint=(.50,.74,1.35)))
def lit(i):
    n=order.index(i) if i in order else 40; t_on=beat(1.*n) if n<4 else beat(4+(n-4)*.78)
    def f(t):
        if t<30: u=t-t_on; return 0. if u<0 else (1.15+1.6*math.exp(-u*5))*(1. if u>.12 or int(u*50)%2==0 else .25)
        if i in charw: tc=last[charw[i]][1]; return 1.15*(1-ss(tc-.12,tc,t)) if t<tc else 0.
        return 1.15*(1-ss(340+order.index(i)*.05 if i in order else 341,342,t))
    return f
for i,(p,c) in pics.items(): m0.insets.append(dict(quad=inwin(i),src=p,crop=c,res=1000,exp=lit(i),edge=.10,sat=.95))
def lampw(i):
    tc=last[charw[i]][1]
    def f(t): u=t-tc; return 0. if u<0 else (1+1.3*math.exp(-u*7))*(1-ss(.55 if charw[i]<30 else 1.8,1.15 if charw[i]<30 else 3.0,u))
    return f
for i in charw:
    m0.insets.append(dict(quad=inwin(i,.06,.08),src='F189',crop=(.42,.02,.47,.10),res=64,exp=(lambda f:(lambda t:f(t)*.62))(lampw(i)),a=(lambda f:(lambda t:min(1.,f(t)*2)))(lampw(i)),sat=.0,tint=(1.,.70,.40),edge=.35))
    u0,v0,u1,v1=WIN[i]; tc=last[charw[i]][1]
    txt(m0,last[charw[i]][0],font='serifB',at=((u0+u1)/2+.001,(v0+v1)/2+.002),size=(u1-u0)*.70,times=[tc],t0=tc,t1=tc+(3.2 if charw[i]==30 else 1.2),anim='cut',col=(.02,.012,.01),a=(lambda f:(lambda t:min(1.,f(t)*2)))(lampw(i)))
# illuminated sign on the wall
def signflick(t,i,ti): u=t-ti; return dict(g=1+.05*math.sin(t*37+i*5)+(.0 if u>.9 else .5*rnd2(int(u*24)+i*9)),gg=1.)
def rnd2(x): x=math.sin(x*91.7)*4375.5; return x-math.floor(x)
SG=dict(font='serifX',size=.0445,track=.10,anim='neon',dur=.55,ext=.10,col=(1.,.80,.56),side=(.10,.07,.05),light=(0,.3,1),amb=1.,glow=.55,glowc=(1.,.50,.20),t1=15.9,mod=signflick,gain=1.55)
txt(m0,'我还年轻',at=(.6105,.565),t0=0,times=[beat(12),beat(13),beat(14),beat(15)],**SG)
txt(m0,'我还年轻',at=(.6330,.625),t0=0,times=[beat(16),beat(17),beat(18),beat(19)],**SG)
txt(m0,'2026',font='sansL',mono=False,at=(.7400,.5720),size=.016,t0=beat(20),t1=15.9,times=[beat(20)]*4,anim='neon',dur=.4,col=(1,.85,.68),gain=1.2,track=.12)
cam(-1.,m0,.80,.150,.20,ox=48,oy=-6,roll=-5,ease='lin')
cam(beat(6),m0,.735,.265,.30,ox=34,oy=-8,roll=-4,ease='lin')
cam(beat(13),m0,.615,.520,.42,ox=14,oy=-10,roll=-1.5,ease='io')
cam(beat(21),m0,.600,.590,.46,ox=-7,oy=-4,roll=0,ease='lin')
cam(beat(26),m0,.500,.520,.66,ox=-3,oy=0,ease='io')
cap(beat(20),15.2,'埃森，关税同盟矿区的“SANAA立方体”。2026年6月。窗里的照片大多摄于这一年。')
# ------------------------------------------------ 0:15.68 在这个世界里 寻找着你的梦想
u0,v0,u1,v1=WIN[LASTW]
corr=scene('F1645',dict(pad=(.6,.0,.6,.0),padfade=.75,F=4.5,maxw=1900,fix=[([(.468,.150),(.553,.150),(.553,.592),(.468,.592)],.0)],cuts=[dict(m='luma',thr=.17,soft=.06,poly=[(.473,.60),(.55,.60),(.56,.84),(.473,.84)],psoft=3,big=.001,plane=.8)]),
    Link((u0+u1)/2+.002,(v0+v1)/2+.003,(u1-u0)*.90,cu=.5,cv=.62,cw=.70,shape='rect',box=(inwin(LASTW)[0][0],inwin(LASTW)[0][1],inwin(LASTW)[2][0],inwin(LASTW)[2][1]),soft=.02,openf=lambda t: ss(beat(10),beat(11),t) if t<300 else 1.,relief=(.5,1.05)),hfov=80,
    grade=dict(exp=lambda t:1.12+.5*ss(20.4,22.,t),con=1.06,sat=.92,tint=(1.,1.,1.04)))
def far(n,rev):  # characters nearer to the window catch more of its light
    return lambda t,i,ti: dict(g=.55+1.25*((n-1-i) if rev else i)/(n-1))
WL=dict(font='serifM',size=.080,track=.16,ext=.0,amb=1.,anim='focus',dur=.6,col=(.80,.90,1.),gain=1.,t0=15,t1=22.4,D=2.37)
txt(corr,TX[0][:6],at=(.360,.615),rot=(83,0,0),times=L(0,0,6),mod=far(6,False),**WL)
txt(corr,TX[0][6:],at=(.622,.600),rot=(-81,0,0),times=L(0,6),mod=far(7,True),**{**WL,'size':.0600,'D':2.62,'track':.12})
cam(15.70,corr,.495,.660,.66,ox=1.5,ease='io5'); cam(21.45,corr,.497,.630,.585,ox=-1.5,ease='lin')
cap(16.2,21.4,'波尔图，苏亚雷斯·多斯雷斯国家博物馆。2026年10月12日。')
# ------------------------------------------------ 0:22.26 你问我 梦想在哪里
ask=scene('C46',dict(crop=(0,0,1,.80),pad=(.10,.0,.72,.0),padfade=0.,padcol=(255,255,255),F=2.4,maxw=3000,cuts=[dict(m='bi',plane=.55)]),Link(.511,.335,.070,cu=.50,cv=.5,shape='rect',soft=.45,open=(.05,.34)),hdr=.30,grade=dict(exp=1.02,sat=.85,tint=(.97,1.,1.03)))
EX,EY=(.10+.5795)/1.82,.1965/.80
INK=dict(col=(.012,.013,.016),amb=1.,anim='write',dur=.34)
txt(ask,'你问我',font='serifXL',at=(.580,.150),D=2.3,size=.030,times=L(1,0,3),t0=22,t1=25.9,track=.55,**INK)
txt(ask,['梦想','在哪里'],font='serifL',at=(.715,.440),D=2.3,size=.108,times=L(1,3),t0=22,t1=25.9,lead=.12,align='l',off=lambda i:(-1.4+(0 if i<2 else 0),0,0,0,1.),**INK)
cam(22.35,ask,.50,.42,.93,ox=5,ease='io'); cam(25.42,ask,.485,.41,.88,ox=-5,ease='lin')
cap(22.6,25.4,'仿真人形机器人 Ameca。2021年。')
# ------------------------------------------------ 0:26.06 我还年轻 我还年轻
sea=scene('S83',dict(F=4.2,maxw=3000,dopen=.035,cuts=[dict(m='luma',thr=.115,soft=.05,box=(.24,.475,.91,1),close=9,big=.004,plane=.92)]),Link(EX,EY,.0165,cu=.492,cv=.45,shape='ell',soft=.25,open=(.03,.35),relief=(.6,1.),layer=1),
    flow=dict(mask=[(0,.33),(1,.33),(1,1),(0,1)],amp=.0045,type='water'),grade=dict(exp=lambda t:1.08+.25*kick(t,26,31.3,5,4),con=1.06,sat=1.08))
SUN=dict(font='serifX',ext=.07,amb=.45,light=(.0,.25,-.5),pm=.0,side=(1.,.45,.12))
txt(sea,'我还年轻',at=(.50,.395),D=3.3,size=.150,times=L(2,0,4),t0=26,t1=34,anim='rise',dur=.7,col=(1.,.80,.55),gain=1.15,track=-.02,reflect=(-.56,.12,.22),glow=.0,glowc=(1.,.42,.12),**SUN)
sea.decals=[dict(rows=['我','还','年','轻'],font='brush',quad=[(.436,.52),(.548,.52),(.615,.98),(.372,.98)],times=L(2,4,8),dur=.40,mode='add',col=(2.4,1.25,.42),pm=.85,win=(27.8,34))]
cam(26.45,sea,.492,.44,.96,ox=0,ease='io5'); cam(30.2,sea,.47,.52,.86,ox=5,ease='lin')
cap(26.6,30.6,'2026年8月12日，日全食前后。穆尔西亚，拉曼加。')
# ------------------------------------------------ 0:31.66 他们都说 我们把理想都忘在
# an open microphone with nobody behind it: 'they all say' comes out of it, and the rest of the sentence lands in the lights out of focus behind
mic=scene('podium_mic',dict(F=1.9,maxw=3400,flat=.8,flatd=.05,grow=41,cuts=[dict(m='bi',pd=.95)]),Link(.332,.66,.060,layer=1,cu=.50,cv=.33,cw=1.10,shape='rect',soft=.5,open=(.10,.42),relief=(.6,1.)),
    grade=dict(exp=.92,con=1.10,sat=.88,tint=(1.02,1.,.98)))
MU,MV=.290,.505                                    # the head of the microphone
SAY=[(.425,.560),(.530,.560),(.635,.560),(.740,.560)]
T_say=ptxt(mic,'他们都说',SAY,.088,font='serifX',D=1.12,times=L(3,0,4),t0=31.2,t1=38,anim='fade',dur=.10,ext=.08,col=(1.,.93,.80),gain=1.25,side=(.30,.22,.14),light=(-.3,.7,.6),amb=.75,shadow=[(.05,-.06,-.06,.14,.45)],
    mod=lambda t,i,ti:(lambda v:dict(x=-(SAY[i][0]-MU)/.088*(1-v),y=-(MV-SAY[i][1])/mic.asp/.088*(1-v)*-1,s=.12+.88*v,ry=-55*(1-v)))(1-math.exp(-(t-ti)*9)))
LAMP=[(.3785,.073,1.),(.4445,.195,1.),(.4970,.256,1.),(.5420,.350,1.),(.6010,.413,1.),(.7900,.208,1.),(.8200,.308,1.),(.8560,.380,1.)]   # centres of the out-of-focus lights
ptxt(mic,'我们把理想都忘在',LAMP,.0560,font='serifX',layer=0,times=L(3,4,12),t0=33.2,t1=38,anim='fade',dur=.16,col=(.004,.004,.006),amb=1.,ext=0.)
cam(31.75,mic,.50,.420,1.0,ox=4,ease='io5'); cam(33.45,mic,.500,.410,.97,ox=1.5,ease='lin'); cam(34.75,mic,.500,.335,.97,ox=-1,ease='io'); cam(36.45,mic,.510,.330,.92,ox=-3,ease='lin')
cap(32.2,36.3,'讲台上的话筒。2026年7月19日。')
# ------------------------------------------------ 0:37.3 在那轻狂的日子里
youth=scene('A97',dict(crop=(0,.0,1,1),F=3.0,maxw=3400,cuts=[]),Link(.820,.308,.0560,cu=.50,cv=.52,cw=1.16,shape='sdf',glyph=('serifX','忘'),open=(.13,.20),relief=(.5,1.),layers=(0,),layer=0),
    grade=dict(exp=1.12,con=1.02,sat=1.05,tint=(1.10,1.0,.86)),grid=320)
txt(youth,'在那',font='run',at=(.25,.33),D=1.5,size=.085,times=L(4,0,2),t0=36,t1=42,anim='write',dur=.3,col=(1,.96,.86),gain=1.25,dt=True,rot=(6,0,6))
txt(youth,'轻狂',font='brush',at=(.50,.43),D=1.66,size=.270,times=L(4,2,4),t0=36,t1=42,anim='write',dur=.36,col=(1.,.07,.03),gain=1.7,dt=True,rot=(-4,0,5),track=.02)
txt(youth,'的日子里',font='run',at=(.665,.665),D=1.38,size=.095,times=L(4,4,8),t0=36,t1=42,anim='write',dur=.3,col=(1,.96,.86),gain=1.25,dt=False,rot=(-6,0,4))
cam(37.25,youth,.48,.52,.98,ox=-5,oy=3,ease='io5'); cam(40.1,youth,.44,.48,.82,ox=5,oy=1,ease='lin')
cap(37.6,40.2,'巴约讷，中学生抗议。2026年10月6日。')
# ------------------------------------------------ 0:40.96 我不哭泣 我不逃避
hood=scene('A93',dict(F=4.4,maxw=3400,cuts=[dict(m='bi',box=(.13,.10,.48,1.),plane=.7)]),Link(.291,.283,.040,cu=.52,cv=.5,cw=1.16,shape='ell',soft=.2,open=(.05,.30),relief=(.6,1.),roll=-14),
    flow=dict(mask=[(.57,0),(.90,0),(.86,.44),(.58,.50)],amp=.045,type='smoke',dir=(.25,-1),rate=.30,blur=14),grade=dict(exp=1.12,con=1.08,sat=1.05,tint=(.96,1.,1.06)))
YEL=dict(font='sansX',col=(1.,.80,.0),ext=.10,amb=.55,light=(-.5,.6,.6),side=(.45,.30,0.))
txt(hood,'我不哭泣',at=(.645,.375),D=2.7,size=.118,times=L(5,0,4),t0=40.5,t1=46.6,anim='slam',dur=.30,track=-.03,shadow=[(.06,-.07,-.12,.12,.5)],**YEL)
hood.decals=[dict(rows=['我不逃避'],font='sansX',quad=[(.40,.635),(.965,.612),(1.05,.800),(.285,.835)],times=L(5,4,8),dur=.22,mode='paint',col=(1.55,1.12,.02),pm=.62,win=(43,46.6))]
cam(41.0,hood,.50,.55,.98,ox=6,ease='io5'); cam(43.1,hood,.51,.55,.92,ox=0,ease='lin'); cam(44.9,hood,.54,.55,.85,ox=-5,ease='lin')
cap(41.4,44.9,'巴黎，2026年10月17日。')
