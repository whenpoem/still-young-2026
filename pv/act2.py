from common import *
import act1
# ------------------------------------------------ 0:45.78 给我一瓶酒 —— 成都，安顺廊桥
river=scene('F454',dict(F=5.,maxw=3600),Link(.715,.20,.16,cu=.5,cv=.55,cw=1.16,shape='ell',soft=.75,field=(-.0,0,.6,.5),nsc=7,open=(.10,.62),relief=(.6,1.)),
    flow=dict(mask=[(0,.605),(1,.605),(1,1.1),(0,1.1)],amp=.0065,type='water',blur=4),grade=dict(exp=lambda t:1.15+.30*kick(t,45.7,48,6),con=1.10,sat=1.15))
txt(river,'给我一瓶酒',font='serifX',at=(.505,.645),D=2.35,size=.135,times=L(6,0,5),t0=45.5,t1=48.6,anim='up',dur=.5,track=.06,gain=1.5,col=(1.,.62,.22),side=(.75,.25,.03),ext=.10,light=(0,.4,.7),amb=.7,glow=.45,glowc=(1.,.38,.06),reflect=(-.58,.11,.45))
cam(45.2,act1.hood,.62,.40,.66,ox=-6,ease='lin'); cam(46.12,river,.50,.585,.96,ox=0,ease='io5'); cam(47.25,river,.50,.575,.88,ox=3,ease='lin')
cap(46.2,47.6,'成都，安顺廊桥。2026年1月23日。')
# ------------------------------------------------ 0:47.61 再给我一支烟 —— 奥地利多纳维茨，烧结厂烟囱
smoke=scene('F286',dict(F=3.2,maxw=2600,cuts=[dict(m='luma',thr=.0,soft=.01)][:0]),Link(.5,.16,.92,cu=.5,cv=.72,cw=1.0,shape='full',field=(0,0,1.,.35),nsc=5.,openf=lambda t:ss(47.12,47.62,t),relief=(-2,-1)),
    flow=dict(mask=[(.30,0),(.95,0),(.60,.62),(.44,.62)],amp=.05,type='smoke',dir=(-.1,-1.),rate=.34,blur=16),grade=dict(exp=1.12,con=1.12,sat=.95))
SV=[.345,.388,.431,.468,.510,.556]
def rise(t,i,ti):
    u=min(1.,(t-ti)/1.5); v=1-(1-u)**2.4; y0=-( .64-SV[i])*22.
    return dict(y=y0*(1-v),x=.16*math.sin(t*1.1+i*1.7)*v,s=.55+.45*v,blur=.06+.16*(5-i)/5*v,dis=.06+.20*(5-i)/5*v,rz=6*math.sin(t*.8+i*2.1))
for i,(c,t) in enumerate(zip(TX[6][5:],LY[6][5:])):
    txt(smoke,c,font='serifR',at=(.495+(.0,-.012,.010,.004,-.006,.004)[i],SV[i]),D=2.6,size=.064+.003*(5-i),times=[t],t0=t,t1=51,anim='fade',dur=.25,col=(.86,.86,.93),gain=1.35,mod=(lambda i:(lambda t,_,ti:rise(t,i,ti)))(i))
cam(47.75,smoke,.50,.70,.98,ox=0,ease='io'); cam(49.45,smoke,.50,.475,1.0,ox=3,ease='softout')
cap(47.8,49.5,'奥钢联多纳维茨钢厂的烟囱。2026年2月。')
# ------------------------------------------------ 0:49.95 说走就走 —— 旧金山，线扫描
ride=scene('F1281',dict(F=2.6,maxw=3840,flat=1.,flatd=.12,cuts=[dict(m='rowdiff',thr=.085,box=(0,.55,1,.862),big=.002,close=31,plane=1.)]),Link(.5,.44,.98,cu=.30,cv=.55,cw=.74,shape='full',field=(0,0,.6,.0),nsc=3.,openf=lambda t:ss(49.50,49.85,t),relief=(-2,-1)),
    grade=dict(exp=1.15,con=1.05,sat=1.12))
def drag(t,i,ti): return dict(x=-.35*max(0,t-ti-.35))
txt(ride,'说走就走',font='sansX',at=(.50,.525),D=1.9,size=.140,track=.25,times=L(7,0,4),t0=49.5,t1=52.5,anim='warp',dur=.38,col=(1.,.95,.88),gain=1.35,shear=.22,ext=0.,mod=drag)
ride.k['nearlayer']=1
cam(49.80,ride,.36,.54,.76,ox=-7,ease='io'); cam(51.05,ride,.62,.57,.80,ox=6,ease='lin')
cap(49.9,51.2,'旧金山，巡逻摩托的狭缝扫描照片。2026年7月24日。')
# ------------------------------------------------ 0:51.39 我有的是时间 —— 斯洛文尼亚，韦莱涅湖
pier=scene('F924',dict(F=3.4,maxw=3400),Link(.80,.915,.16,cu=.60,cv=.66,cw=.8,roll=36.5,shape='rect',box=(.60,.875,1.0,.955),soft=.35,openf=lambda t:ss(50.95,51.35,t),relief=(.3,.8),fade=(.52,.80)),
    decals=[dict(rows=['我有的是时间'],font='sansX',quad=[(.318,.332),(.985,.918),(.775,.985),(.222,.356)],times=L(7,4,10),dur=.22,mode='mul',col=(.035,.035,.045),win=(50,56))],
    flow=dict(mask=[[(0,.42),(.2,.35),(.75,1.02),(0,1.02)],[(0,0),(1,0),(1,.85),(.33,.30),(0,.28)]],amp=.0022,type='water'),grade=dict(exp=1.10,con=1.12,tint=(1.0,1.0,1.03)))
cam(51.75,pier,.58,.62,.92,ox=0,ease='io5'); cam(53.15,pier,.55,.60,.86,ox=-3,oy=3,ease='lin')
cap(51.8,53.2,'韦莱涅湖栈桥。2026年6月17日。')
# ------------------------------------------------ 0:53.59 我不想在未来的日子里 —— 珠海，黄茅海大桥
dusk=scene('F1108',dict(F=4.5,maxw=3600,cuts=[dict(m='luma',thr=.30,soft=.10,box=(0,.36,1,1),close=15,big=.02,plane=.0)]),Link(.48,.42,1.05,cu=.50,cv=.42,cw=1.,shape='full',field=(0,.6,.45,.0),nsc=4.,openf=lambda t:ss(53.15,53.75,t),relief=(-2,-1)),
    grade=dict(exp=1.22,con=1.05,sat=1.15))
txt(dusk,'未来',font='serifX',at=(.50,.345),D=4.2,size=.235,track=.45,times=L(8,4,6),t0=53,t1=58,anim='up',dur=.8,col=(1.,.86,.74),gain=1.55,glow=.35,glowc=(1.,.42,.30))
txt(dusk,'我不想在',font='serifM',at=(.215,.60),D=1.7,size=.052,track=.35,times=L(8,0,4),t0=53,t1=58,anim='focus',dur=.4,col=(1,.93,.88),gain=1.1,after=1)
txt(dusk,'的日子里',font='serifM',at=(.785,.60),D=1.7,size=.052,track=.35,times=L(8,6,10),t0=53,t1=58,anim='focus',dur=.4,col=(1,.93,.88),gain=1.1,after=1)
cam(53.85,dusk,.50,.42,.97,ox=0,ease='io'); cam(56.2,dusk,.54,.47,.86,ox=-3,ease='lin')
cap(54,56.3,'珠海，黄茅海跨海通道。2026年2月14日。')
# ------------------------------------------------ 0:56.94 独自哭着无法往前 —— 夜巷
alley=scene('F1159',dict(F=6.5,maxw=3000),Link(.922,.905,.018,cu=.287,cv=.282,cw=.07,shape='full',field=(0,0,.25,1.),nsc=9.,openf=lambda t:ss(56.55,57.0,t),relief=(-2,-1)),
    grade=dict(exp=lambda t:1.25+.25*kick(t,56.9,60.8,6),con=1.10,tint=(.92,.98,1.12)))
txt(alley,['独自哭着','无法往前'],font='sansX',at=(.485,.545),D=2.9,size=.128,track=.02,lead=.04,times=L(9),t0=56.5,t1=61.3,anim='slam',dur=.24,ext=.55,col=(.62,.64,.68),side=(.16,.17,.19),amb=.10,light=(-.62,.55,.45),shadow=[(.10,-.12,-.6,.22,.75)],dt=False)
cam(57.05,alley,.49,.52,1.0,ox=5,oy=3,ease='io'); cam(59.15,alley,.485,.54,.66,ox=-3,oy=0,ease='lin'); cam(60.05,alley,.485,.545,.63,ox=-3.5,ease='out')
cap(57.2,60.2,'安大略省伦敦市，约克街旁小巷。2026年7月31日。')
# ------------------------------------------------ 1:00.78 第二遍副歌：狂欢之夜 —— 蒙特勒爵士音乐节
gig=scene('D97',dict(F=4.2,maxw=3000,cuts=[dict(m='luma',thr=.085,soft=.045,box=(0,.655,1,1),close=21,big=.01,plane=.9)]),Link(.478,.545,.075,cu=.5,cv=.5,cw=1.16,shape='rect',soft=.6,openf=lambda t:ss(59.9,60.7,t),relief=(.5,1.)),
    grade=dict(exp=lambda t:1.12+1.0*kick(t,60.7,64.9,6,2),con=1.08,sat=1.15))
BEAM=dict(font='sansX',ext=0.,amb=1.,col=(.80,.88,1.),glow=.75,glowc=(.45,.55,1.))
txt(gig,'给我一瓶酒',at=(.47,.375),D=2.6,size=.135,track=.0,times=L(10,0,5),t0=60.8,t1=65.3,anim='slam',dur=.25,gain=1.6,mod=lambda t,i,ti:dict(g=.75+.9*kick(t,60,66,7)),**BEAM)
txt(gig,'再给我一支烟',at=(.455,.565),D=2.5,size=.088,track=.10,times=L(10,5),t0=60.8,t1=65.3,anim='slam',dur=.25,gain=1.4,mod=lambda t,i,ti:dict(g=.75+.9*kick(t,60,66,7)),**BEAM)
cam(60.90,gig,.50,.50,1.0,ox=-4,ease='in'); cam(64.25,gig,.52,.52,.84,ox=5,ease='lin')
cap(61.4,64.4,'蒙特勒爵士音乐节。2026年7月5日。')
# ------------------------------------------------ 1:04.93 说走就走 我有的是时间 —— 拜科努尔，横穿公路的骆驼
def lane(far,near):      # road markings: one character after another towards the vanishing point; the homography supplies the foreshortening
    P=lambda h,e:(.6435+(.020+.245*e)*h/.56,.357+h); return [P(far,-.5),P(far,.5),P(near,.5),P(near,-.5)]
steppe=scene('N_camel',dict(F=3.2,dopen=.03,maxw=3800,cuts=[dict(m='bi',plane=.9)]),Link(.608,.660,.030,cu=.50,cv=.52,cw=1.16,shape='ell',soft=.5,open=(.05,.40),relief=(.6,1.)),
    grade=dict(exp=lambda t:1.05+.22*kick(t,64.8,68.4,7),con=1.10,sat=1.08,tint=(1.04,1.,.95)),
    decals=[dict(rows=['的','有','我'],quad=lane(.170,.555),times=L(11,4,7)[::-1],font='sansX',dur=.24,mode='paint',col=(1.30,1.26,1.14),pm=.25,win=(63.5,69.5)),
            dict(rows=['间','时','是'],quad=lane(.066,.160),times=[t-.06 for t in L(11,7,10)][::-1],font='sansX',dur=.24,mode='paint',col=(1.30,1.26,1.14),pm=.25,win=(63.5,69.5))])
def stroll(t,i,ti): u=(t-B0)/BEAT*math.pi/2+i*.9; return dict(y=.035*abs(math.sin(u)),rz=2.2*math.sin(u))
ptxt(steppe,'说走就走',[(.095,.270,1.,0),(.228,.270,1.,0),(.742,.270,1.,0),(.880,.270,1.,0)],.116,D=2.6,times=L(11,0,4),t0=64.5,t1=68.8,anim='up',dur=.34,dt=True,font='serifX',col=(.62,.035,.012),gain=1.,mod=stroll,ext=0.)      # the camel is the comma
cam(65.0,steppe,.50,.525,.97,ox=-3,oy=1,ease='io5'); cam(67.58,steppe,.515,.535,.91,ox=2,oy=1,ease='lin')
cap(65.2,67.8,'哈萨克斯坦，拜科努尔附近的公路。2026年7月11日。')
# ------------------------------------------------ 1:08.28 我不想在未来的日子里 —— 米兰—科尔蒂纳冬奥会开幕式
rings=scene('A240',dict(F=2.4,flat=.88,flatd=.35,maxw=3400),Link(.6435,.357,.040,cu=.52,cv=.52,cw=1.02,shape='ell',soft=.5,open=(.05,.40),relief=(.6,1.)),
    grade=dict(exp=lambda t:.50+.30*kick(t,68.1,71.9,5,2),con=1.08,sat=1.05),mg=.06)
RC=[(.341,.487),(.4205,.588),(.5075,.480),(.590,.587),(.681,.473)]
for j,(c,t) in enumerate(zip(TX[12],LY[12])):
    u,v=RC[j%5]; t1=LY[12][j+5]-.02 if j<5 else 72.2
    txt(rings,c,font='serifX',at=(u,v),size=.076,times=[t],t0=t,t1=t1,anim='slam',dur=.22,col=(1.,.96,.88),gain=1.9,shadow=[(0,0,-.02,.45,.95)],glow=.25,glowc=(1.,.45,.1))
cam(68.15,rings,.51,.52,.95,ox=0,oy=-3,ease='io5'); cam(71.0,rings,.51,.525,.66,ox=0,oy=3,roll=0,ease='lin')
cap(68.4,71.2,'米兰—科尔蒂纳冬奥会开幕式。2026年2月6日。')
# ------------------------------------------------ 1:11.94 独自哭着无法往前 —— 布达佩斯，人群中的手机灯
phones=scene('A300',dict(F=3.4,maxw=3400),Link(.5075,.480,.085,cu=.5,cv=.48,cw=1.16,shape='ell',soft=.12,open=(.09,.30),relief=(.6,1.)),
    grade=dict(exp=lambda t:.62-.35*ss(74.2,75.7,t),con=1.10,sat=.85,tint=(.85,.95,1.18)),ap=9.,focus=lambda t:2.6)
PX=[(.175,.415,2.6),(.262,.432,2.5),(.372,.418,2.55),(.452,.440,2.45),(.560,.420,2.5),(.645,.438,2.4),(.742,.418,2.45),(.852,.432,2.3)]
for (c,t),(u,v,d) in zip(zip(TX[13],LY[13]),PX):
    txt(phones,c,font='sansM',at=(u,v),D=d,size=.046,times=[t],t0=t,t1=76,anim='neon',dur=.35,col=(.95,.98,1.),gain=2.4,glow=.9,glowc=(.5,.7,1.),mod=lambda t,i,ti:dict(g=1-.92*ss(74.3,75.5,t)))
cam(71.95,phones,.50,.46,.96,ox=0,ease='io5'); cam(74.9,phones,.51,.46,.84,ox=2,ease='lin')
cap(72.2,74.6,'布达佩斯，大选前夜的音乐会。2026年4月10日。')
# ------------------------------------------------ 1:15.78 间奏：机器所见
def ptsf(t0,t1,t2,t3,sc=.9,sz=1.5,n=960):
    """photograph -> points at t0..t1, points scatter outward t2..t3"""
    def f(t):
        a=ss(t0,t1,t); return dict(amt=a,mesh=1-ss(t0+(t1-t0)*.35,t1,t),scat=.02*a+sc*ss(t2,t3,t)**2,sz=sz,n=n)
    return f
def wavef(t0,every=BAR,spd=7.,col=(.35,.75,1.6),amp=2.2,far=7.5):
    def f(t):
        u=((t-t0)%every)/every; return (.8+u*spd,.10,amp*(1-u)**1.5 if t>=t0 else 0.,col)
    return f
dog=scene('C16',dict(F=3.6,maxw=3000,cuts=[dict(m='bi',plane=.45)]),Link(.879,.415,.012,cu=.66,cv=.5,cw=.62,shape='ell',soft=.4,open=(.02,.30),relief=(.6,1.)),
    pts=ptsf(77.3,78.2,78.9,80.0,.55),scan=wavef(75.78,BAR,5.),grade=dict(exp=lambda t:1.02,sat=lambda t:1.0-.72*ss(77.2,78.2,t),con=1.05,tint=(.96,1.,1.05)))
cam(75.95,dog,.545,.50,.86,ox=2,ease='io5'); cam(77.6,dog,.52,.52,.84,ox=-6,oy=3,ease='lin'); cam(78.75,dog,.55,.555,.40,ox=-14,oy=2,ease='io')
cap(76.2,79.2,'宇树四足机器人与孩子。布加勒斯特，2023年4月22日。')
shop=scene('A103',dict(pad=(.55,0,.55,0),padfade=.8,F=1.5,flat=.6,flatd=.45,maxw=1900,cuts=[dict(m='bi',plane=1.)]),Link(.553,.565,.030,cu=.55,cv=.50,cw=.55,shape='full',field=(0,0,.4,1.),openf=lambda t:ss(79.0,79.75,t),relief=(-2,-1)),hfov=78,
    pts=lambda t:dict(amt=1-ss(81.0,81.9,t)*1.0+ss(82.3,82.9,t),mesh=ss(80.9,81.8,t)*(1-ss(82.4,83.0,t)),scat=.7*(1-ss(79.2,80.5,t))+.02+.6*ss(82.6,83.8,t)**2,sz=1.5,n=1000),scan=wavef(79.53,BAR,5.),grade=dict(exp=1.15,con=1.05,sat=lambda t:.35+.65*ss(80.8,81.8,t)-.6*ss(82.4,83,t)))
cam(80.0,shop,.50,.55,.66,ox=-7,oy=2,ease='io'); cam(81.6,shop,.52,.52,.56,ox=4,ease='lin'); cam(82.75,shop,.55,.48,.44,ox=9,oy=-2,ease='io')
cap(80.6,82.9,'巴黎，被砸开的橱窗。2026年10月17日。')
march=scene('C95',dict(F=1.7,flat=.72,flatd=.45,dopen=.012,maxw=3200),Link(.60,.33,.10,cu=.5,cv=.55,cw=1.16,shape='full',field=(0,0,.4,1.),openf=lambda t:ss(82.9,83.6,t),relief=(-2,-1)),
    pts=lambda t:dict(amt=1-ss(84.4,85.3,t)+ss(86.2,86.8,t),mesh=ss(84.3,85.2,t)*(1-ss(86.3,86.9,t)),scat=.8*(1-ss(83.1,84.3,t))+.02+.7*ss(86.5,87.6,t)**2,sz=1.5,n=1000),scan=wavef(83.28,BAR,6.),grade=dict(exp=1.12,con=1.08,sat=lambda t:.30+.70*ss(84.4,85.2,t)-.6*ss(86.2,86.9,t)))
cam(83.75,march,.50,.60,.95,ox=10,oy=2,ease='io'); cam(85.6,march,.38,.63,.66,ox=-6,oy=0,ease='lin'); cam(86.6,march,.33,.62,.46,ox=-3,ease='io')
cap(84.2,86.8,'“米兰拒绝人工智能数据中心”。米兰，2026年11月21日。')
city=scene('V_obs',dict(F=1.8,flat=.4,flatd=.4,dopen=.05,maxw=3400,cuts=[dict(m='luma',thr=.0,soft=.01)][:0]),Link(.33,.60,.10,cu=.42,cv=.55,cw=1.16,shape='full',field=(0,0,.4,1.),openf=lambda t:ss(86.7,87.4,t),relief=(-2,-1)),
    pts=lambda t:dict(amt=1-ss(88.2,89.2,t),mesh=ss(88.0,89.0,t),scat=.9*(1-ss(86.8,88.4,t))+.012,sz=1.5,n=1050),scan=wavef(87.03,BAR,6.,col=(1.4,.8,.3)),grade=dict(exp=1.25,con=1.08,sat=lambda t:.5+.55*ss(88,89.2,t)))
cam(87.6,city,.45,.55,.95,ox=-5,oy=2,ease='io'); cam(90.3,city,.42,.55,.70,ox=4,ease='lin')
cap(88.2,90.4,'纽约，2026年11月17日。旅行者一号距地球约一光日。')
