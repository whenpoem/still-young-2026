from common import *
import act2
def fades(a,b): return lambda t: ss(a,b,t)
# ------------------------------------------------ 1:31.16 在这个世界里寻找着你的未来 —— 佩皮尼昂
wall=scene('A94',dict(F=2.0,maxw=3400,flat=.6,flatd=.35,cuts=[dict(m='bi',box=(0,.45,.32,1.),plane=.85)]),Link(.376,.49,.030,cu=.5,cv=.5,shape='ell',soft=.5,open=(.04,.34),relief=(.6,1.)),
    grade=dict(exp=1.18,con=1.05,sat=1.0),decals=[
    dict(rows=['在这个世界里'],font='brush',quad=[(.075,.060),(.985,-.035),(.985,.235),(.075,.275)],times=L(14,0,6),dur=.34,mode='paint',col=(1.45,1.38,1.25),pm=.55,win=(90,99)),
    dict(rows=['未','来'],font='brush',quad=[(.805,.265),(.985,.250),(.985,.865),(.805,.835)],times=L(14,11,13),dur=.40,mode='paint',col=(1.6,1.5,1.35),pm=.45,win=(90,99))])
txt(wall,'寻找着你的',font='brush',at=(.555,.905),size=.092,times=L(14,6,11),t0=90,t1=99,anim='write',dur=.32,rot=(0,0,-4.2),track=.10,col=(1.0,.95,.86),gain=.55,pm=.35)
cam(91.20,wall,.46,.335,.97,ox=-8,oy=2,ease='io5'); cam(92.95,wall,.50,.36,.95,ox=-3,ease='lin'); cam(94.35,wall,.52,.655,.93,ox=3,ease='io'); cam(96.45,wall,.625,.625,.86,ox=7,oy=-1,ease='lin')
cap(91.6,96.6,'“抱歉打扰，我们只想要一个未来”。佩皮尼昂，中学生行动日。2026年10月2日。')
# ------------------------------------------------ 1:37.36 你问我 未来在哪里 —— 被毁的教室
room=scene('A273',dict(crop=(.12,0,1,.72),F=3.0,maxw=3300),Link(.640,.625,.335,cu=.55,cv=.5,cw=1.05,shape='rect',box=(.485,.45,.785,.80),soft=.10,field=(-1.,0,.12,0),openf=fades(96.05,97.2),relief=(.4,1.),fade=(.70,1.0)),
    grade=dict(exp=1.05,con=1.06,sat=.85))
txt(room,'你问我',font='serifL',at=(.175,.105),size=.040,times=L(15,0,3),t0=96.8,t1=102,anim='focus',dur=.5,track=.5,col=(.03,.03,.04))
txt(room,'未来在哪里',font='serifL',at=(.725,.130),size=.082,times=L(15,3),t0=96.8,t1=102,anim='focus',dur=.55,track=.08,col=(1.,.97,.94),gain=1.7)
cam(97.45,room,.50,.36,.93,ox=4,ease='io5'); cam(100.35,room,.555,.36,.84,ox=-3,ease='lin')
cap(97.7,100.3,'伊朗米纳布，沙贾雷·塔耶贝小学的教室，遭袭之后。2026年4月。')
# ------------------------------------------------ 1:41.02 我还年轻 —— 新德里
delhi=scene('A256',dict(F=3.4,maxw=3200,cuts=[dict(m='bi',box=(0,.50,1,1),plane=.6)]),Link(.648,.500,.030,cu=.52,cv=.45,cw=.9,shape='ell',soft=.35,open=(.04,.34),relief=(.6,1.)),
    grade=dict(exp=lambda t:1.12+.3*kick(t,100.9,103,6,2),con=1.05,sat=.95))
txt(delhi,'我还年轻',font='sansX',at=(.540,.425),D=2.4,size=.142,times=L(16,0,4),t0=100.5,t1=104,anim='slam',dur=.28,col=(1.,.15,.05),gain=1.15,side=(.35,.04,.02),ext=.12,amb=.6,track=.02,light=(0,.7,.5),after=0,dt=False)
cam(101.12,delhi,.515,.50,.86,ox=-4,oy=4,ease='io5'); cam(102.62,delhi,.545,.47,.78,ox=3,oy=2,ease='lin')
cap(101.2,102.6,'新德里，抗议医学院入学考试泄题。2026年7月20日。')
# ------------------------------------------------ 1:43.13 我还年轻 —— 巴黎，儒勒·费里中学
gatefr=scene('A90',dict(F=2.2,flat=.4,flatd=.4,dopen=.07,maxw=3300),Link(.600,.115,.10,cu=.46,cv=.30,cw=.62,shape='ell',soft=.7,field=(0,0,.5,.5),open=(.09,.50),relief=(.6,1.)),grade=dict(exp=lambda t:1.08+.25*kick(t,103,106,6,2),con=1.05,sat=1.))
ACX,ACY,ARX,ARY=.455,.300,.196,.245
for j,(c,t) in enumerate(zip('我还年轻',L(16,4,8))):
    th=math.radians((148,111,69,32)[j]); txt(gatefr,c,font='serifX',at=(ACX+ARX*math.cos(th),ACY-ARY*math.sin(th)),size=.070,rot=(0,0,(math.degrees(th)-90)*.62),times=[t],t0=t,t1=107,anim='slam',dur=.26,col=(1.,.06,.03),gain=.85,shadow=[(.04,-.05,-.03,.10,.5)])
cam(103.35,gatefr,.46,.25,.82,ox=-5,oy=5,ease='io5'); cam(105.75,gatefr,.46,.225,.72,ox=4,oy=2,ease='lin')
cap(103.6,105.8,'巴黎，儒勒·费里中学门前。2026年10月2日。')
# ------------------------------------------------ 1:46.70 他们都说 —— 空中加油机镜头里的 A-10
eyes=scene('E25',dict(F=2.2,maxw=3000,flat=.6,flatd=.4),Link(.455,.235,.060,cu=.49,cv=.45,cw=.9,shape='ell',soft=.7,open=(.05,.40),relief=(.6,1.)),
    grade=dict(exp=lambda t:1.5+.8*kick(t,106.6,108.4,5),con=1.05,sat=1.1))
txt(eyes,'他们都说',font='serifX',at=(.490,.705),size=.072,track=.22,times=L(17,0,4),t0=106.4,t1=109,anim='neon',dur=.35,col=(1.,.60,.22),gain=1.25,glow=.35,glowc=(1.,.35,.05))
cam(106.75,eyes,.49,.53,.95,ox=0,oy=-4,ease='io5'); cam(108.05,eyes,.50,.54,.86,ox=0,ease='lin')
cap(106.7,108.1,'A-10 攻击机等待空中加油。2026年3月9日。')
# ------------------------------------------------ 1:48.53 我们把理想都忘在 —— 空教室
# the sentence is painted along the back wall with two characters missing; the missing word has been left behind among the desks
room=scene('lecture_hall',dict(F=2.6,maxw=3400,grow=21,cuts=[dict(m='depth',thr=.47,soft=.04,big=.004,plane=.5),dict(m='depth',thr=.335,soft=.03,big=.002,plane=.5)]),Link(.668,.330,.040,cu=.52,cv=.68,cw=.95,shape='ell',soft=.35,open=(.05,.34),relief=(.6,1.)),
    grade=dict(exp=1.75,con=1.42,sat=0.,tint=(1.02,1.,.97)),decals=[dict(rows=['我们把　　都忘在','　'*8],font='serifX',quad=[(.335,.534),(.905,.534),(.905,.724),(.335,.724)],times=(L(17,4,7)+[0,0]+L(17,9,12))*2,dur=.26,mode='mul',col=(.02,.02,.022),win=(108,116))])
txt(room,'理想',font='serifX',at=(.715,.795),D=1.42,size=.114,track=.10,times=L(17,7,9),t0=109.8,t1=116,anim='rise',dur=.50,col=(1.,.98,.94),gain=2.3,ext=.12,amb=.6,light=(-.7,.5,.6),after=1,shadow=[(.02,-.02,-.10,.30,.60)])
cam(108.75,room,.515,.685,.94,ox=3,ease='io5'); cam(111.75,room,.525,.675,.87,ox=-2,ease='io')
cap(108.9,111.7,'空着的大学教室。2026年7月17日。')
# ------------------------------------------------ 1:52.37 在那轻狂的日子里 —— 共和国广场
repub=scene('A4',dict(F=2.6,maxw=3400,grow=41,cuts=[dict(m='depth',thr=.34,soft=.10,big=.004,plane=.9)]),Link(.2905,.652,.130,cu=.60,cv=.42,cw=.80,shape='rect',box=(.2785,.597,.3025,.722),soft=.10,openf=fades(111.75,112.1),relief=(.4,1.),fade=(.40,.76)),
    flow=dict(mask=[(.50,0),(1,0),(1,.60),(.60,.62)],amp=.040,type='smoke',dir=(.7,-.35),rate=.22,blur=18),grade=dict(exp=1.10,con=1.10,sat=1.0))
FR=dict(font='run',anim='write',dur=.32,col=(1.,.97,.92),gain=1.7,t0=112,t1=117,dt=True)
txt(repub,'在那',at=(.600,.150),size=.070,times=L(18,0,2),**FR)
txt(repub,'轻狂',at=(.765,.330),size=.190,times=L(18,2,4),**{**FR,'font':'brush','dur':.4,'col':(1.,.92,.84),'gain':2.0})
txt(repub,'的日子里',at=(.830,.555),size=.066,times=L(18,4,8),**FR)
cam(112.45,repub,.50,.40,.97,ox=7,oy=6,ease='io5'); cam(115.35,repub,.585,.38,.80,ox=-5,oy=3,ease='lin')
cap(112.7,115.3,'巴黎，共和国广场。2026年10月17日。')
# ------------------------------------------------ 1:56.06 我不哭泣 我不逃避 —— 拉瓜伊拉，搜救
lift=scene('A147',dict(F=3.0,maxw=3300,cuts=[dict(m='bi',plane=.75)]),Link(.66,.60,.11,cu=.20,cv=.72,cw=.30,shape='ell',soft=.6,field=(0,0,.4,.6),open=(.09,.50),relief=(.6,1.)),
    grade=dict(exp=1.15,con=1.05,sat=.95),decals=[dict(rows=['我不哭泣'],font='sansX',quad=[(.0,.115),(.475,.470),(.435,.560),(-.06,.375)],times=L(19,0,4),dur=.24,mode='paint',col=(1.5,1.25,.12),pm=.75,win=(115.5,122))])
txt(lift,'我不逃避',font='sansX',at=(.205,.700),size=.092,times=L(19,4,8),t0=115.8,t1=122,anim='slam',dur=.28,col=(1.,.98,.95),gain=1.9,after=0)
cam(116.12,lift,.44,.52,.94,ox=-6,oy=4,ease='io5'); cam(118.05,lift,.42,.54,.86,ox=2,ease='lin'); cam(119.85,lift,.33,.62,.64,ox=6,oy=-2,ease='io')
cap(116.4,120.0,'委内瑞拉地震后的搜救。拉瓜伊拉，2026年6月28日。')
# ================================================ 2:00.78 第三遍副歌：战争
teh=scene('A54',dict(F=3.4,maxw=3400,cuts=[dict(m='depth',thr=.10,soft=.05,big=.004,plane=.35)]),Link(.075,.66,.070,cu=.26,cv=.16,cw=.22,shape='ell',soft=.6,field=(0,0,.4,.6),open=(.08,.50),relief=(.6,1.)),
    flow=dict(mask=[(.28,.10),(.62,.0),(.66,.30),(.55,.62),(.24,.66),(.27,.35)],amp=.045,type='smoke',dir=(.35,-1.),rate=.26,blur=16,fg=1),grade=dict(exp=lambda t:1.02+.3*kick(t,120.7,122.6,5,2),con=1.12,sat=.82))
txt(teh,'给我一瓶酒',font='serifX',at=(.425,.350),D=1.9,after=1,size=.108,times=L(20,0,5),t0=120.8,t1=122.62,anim='slam',dur=.25,col=(1.,.95,.88),gain=2.0,ext=.08,side=(.3,.05,.03),amb=.8,dt=False)
cam(121.0,teh,.505,.44,.90,ox=2,oy=2,ease='io5'); cam(122.25,teh,.475,.46,.82,ox=1,ease='lin')
cap(121.1,122.4,'德黑兰，战争第四天。2026年3月3日。')
himars=scene('E157',dict(F=2.4,maxw=3200),Link(.520,.200,.090,cu=.36,cv=.42,cw=.8,shape='ell',soft=.6,open=(.08,.42),relief=(.6,1.)),
    flow=dict(mask=[(0,.18),(.30,.22),(.40,.45),(.40,.66),(0,.66)],amp=.020,type='smoke',dir=(-.4,-1),rate=.30,blur=16),grade=dict(exp=lambda t:.95+1.3*kick(t,122.5,124.7,6),con=1.05,sat=.9))
txt(himars,'再给我一支烟',font='serifX',at=(.695,.440),size=.086,track=.05,times=L(20,5),t0=122.4,t1=124.72,anim='cut',ext=.25,col=(1.,.86,.66),side=(1.,.70,.40),light=(-.9,.05,.42),amb=.10,mod=lambda t,i,ti:dict(g=(2.6-.28*i)*(.75+1.0*kick(t,122.5,125,6))))
cam(122.62,himars,.50,.44,.98,ox=-9,ease='io5'); cam(124.15,himars,.49,.44,.80,ox=5,ease='lin')
cap(122.8,124.3,'“海马斯”火箭炮发射。2026年3月1日。')
b52=scene('E168',dict(F=3.4,maxw=3200,cuts=[dict(m='bi',box=(.12,.5,.85,.86),plane=.8)]),Link(.345,.400,.045,cu=.49,cv=.32,cw=.7,shape='ell',soft=.6,open=(.05,.36),relief=(.6,1.)),
    grade=dict(exp=lambda t:1.30+.45*kick(t,124.8,126.2,6),con=1.06,sat=.95))
txt(b52,'说走就走',font='sansX',at=(.488,.400),D=3.0,size=.172,track=.02,times=L(21,0,4),t0=124.6,t1=127,anim='slam',dur=.25,col=(1.,.96,.90),gain=1.9,after=0,ext=.05,side=(.2,.2,.24))
cam(124.82,b52,.49,.48,.96,ox=0,oy=9,roll=-7,ease='io5'); cam(125.98,b52,.49,.47,.80,ox=0,oy=2,roll=4,ease='lin')
cap(124.95,126.05,'B-52H 轰炸机。2026年3月20日。')
clock=scene('R67',dict(crop=(0,0,1,.95),F=2.2,maxw=3300),Link(.480,.130,.060,cu=.395,cv=.70,cw=.60,shape='ell',soft=.5,open=(.05,.36),relief=(.6,1.)),grade=dict(exp=1.0,con=1.05,sat=.80))
CK=[(.322,.594),(.428,.549),(.505,.637),(.470,.767),(.366,.800),(.283,.722)]
for j,(c,t) in enumerate(zip('我有的是时间',L(21,4,10))):
    u,v=CK[j]; txt(clock,c,font='serifX',at=(u,v/.95),size=.062,times=[t],t0=t,t1=129.2,anim='slam',dur=.2,col=(.50,.012,.010),shadow=[(.05,-.06,-.02,.10,.45)],rot=(0,0,(30,0,-25,0,20,45)[j]*.0))
cam(126.36,clock,.40,.70,.78,ox=0,oy=8,roll=-16,ease='io5'); cam(127.95,clock,.396,.715,.70,ox=0,oy=3,roll=9,ease='lin')
cap(126.4,127.9,'德黑兰，瓦砾中的钟。2026年4月20日。')
bear=scene('R65',dict(crop=(0,0,1,.95),F=2.2,maxw=3300,cuts=[dict(m='hue',hue=(168,8),sat=150,val=90,close=61,box=(.27,.12,.68,.72),big=.02,plane=.5)]),Link(.396,.710,.030,cu=.5,cv=.5,cw=.9,shape='ell',soft=.5,open=(.04,.34),relief=(.6,1.)),
    grade=dict(exp=.62,con=1.05,sat=.78))
BT=dict(font='serifX',after=0,col=(1.,.97,.93),gain=1.75,t0=128,t1=132.6,anim='focus',dur=.4,shadow=[(.03,-.04,-.02,.14,.55)])
txt(bear,'我不      想在',at=(.505,.315),size=.082,track=.16,times=L(22,0,4),**BT)
txt(bear,'未',at=(.165,.520),size=.215,times=L(22,4,5),**BT); txt(bear,'来',at=(.805,.520),size=.215,times=L(22,5,6),**BT)
txt(bear,'的日子里',at=(.500,.745),size=.078,track=.30,times=L(22,6),**BT)
cam(128.45,bear,.50,.52,1.0,ox=0,oy=6,roll=5,ease='io5'); cam(131.4,bear,.50,.52,.95,ox=0,oy=0,roll=0,ease='lin')
cap(128.7,131.4,'德黑兰，2026年4月20日。')
shoes=scene('A280',dict(crop=(.15,.10,1,.72),F=3.2,maxw=3200),Link(.5,.5,1.0,cu=.5,cv=.5,cw=1.,shape='full',field=(0,.5,.5,0),nsc=4.,openf=fades(131.35,132.15),relief=(-2,-1)),
    grade=dict(exp=.80,con=1.10,sat=.55),decals=[dict(rows=['独自哭着无法往前'],font='serifX',quad=[((a-.15)/.85,(b-.10)/.62) for a,b in ((.195,.330),(.690,.330),(.722,.440),(.170,.440))],times=L(23),dur=.5,mode='mul',col=(.06,.06,.065),win=(131.5,138))])
cam(132.3,shoes,.47,.55,.97,ox=0,oy=3,ease='io'); cam(135.3,shoes,.47,.56,.90,ox=0,oy=2,ease='lin')
cap(132.4,135.2,'伊朗米纳布，沙贾雷·塔耶贝小学，遭袭之后。2026年3月。')
# ================================================ 2:15.78 第四遍副歌：水、火、地震
flood=scene('A14',dict(F=1.7,flat=.72,dopen=.02,maxw=3400),Link(.5,.5,1.0,cu=.5,cv=.5,cw=1.,shape='full',field=(0,.0,1.,0),nsc=5.,openf=fades(135.25,135.95),relief=(-2,-1)),
    flow=dict(mask=[[(.40,0),(.62,0),(1.,.42),(1.,.62),(.86,.50),(.62,.22)],[(.50,.20),(.60,.18),(.44,1.),(.38,1.)]],amp=.0035,type='water'),grade=dict(exp=lambda t:.80+.25*kick(t,135.7,137.6,6),con=1.08,sat=1.0),
    decals=[dict(rows=['给我一瓶酒'],font='serifX',quad=[(.592,-.03),(.998,.459),(.961,.585),(.555,.095)],times=L(24,0,5),dur=.15,mode='paint',col=(1.6,1.5,1.4),pm=.15,win=(135.5,139))])
cam(136.05,flood,.66,.36,.80,ox=-6,oy=5,roll=8,ease='in'); cam(137.48,flood,.745,.300,.60,ox=0,oy=2,roll=27,ease='lin')
cap(136.2,137.5,'巴西米纳斯吉拉斯州，暴雨之后。2026年2月26日。')
fire=scene('D72',dict(F=3.0,maxw=3400,cuts=[dict(m='poly',poly=[(-.02,.52),(.42,.535),(.50,.52),(.56,.475),(.70,.455),(.80,.485),(.90,.51),(1.02,.525),(1.02,1.02),(-.02,1.02)],psoft=3,plane=.9)]),Link(.760,.300,.080,cu=.5,cv=.42,cw=.7,shape='ell',soft=.6,field=(0,0,.4,.6),open=(.07,.46),relief=(.6,1.)),
    flow=dict(mask=[(0,.28),(.18,.40),(.42,.50),(.42,.56),(0,.56)],amp=.030,type='smoke',dir=(-.5,-.8),rate=.18,blur=14),grade=dict(exp=1.15,con=1.06,sat=1.15))
txt(fire,'再给我一支烟',font='serifB',at=(.545,.370),size=.098,times=L(24,5),t0=137.3,t1=140.2,anim='fade',dur=.3,col=(.10,.035,.045),after=0,mod=lambda t,i,ti:dict(y=.10*max(0,t-ti),dis=.42*ss(ti+.6,ti+2.6,t),blur=.10*ss(ti+.5,ti+2.2,t)))
cam(137.88,fire,.52,.46,.96,ox=5,ease='io5'); cam(139.1,fire,.53,.47,.92,ox=-3,ease='lin')
cap(137.8,139.2,'法国特雷维亚克，山火。2026年7月4日。')
night=scene('A5',dict(F=3.0,maxw=3300,cuts=[dict(m='poly',poly=[(.0,.72),(.10,.56),(.36,.30),(.44,.33),(.52,.305),(.60,.36),(.635,.355),(.74,.395),(.83,.52),(1.0,.60),(1.02,1.02),(-.02,1.02)],psoft=3,plane=.0)]),Link(.553,.672,.030,cu=.5,cv=.5,cw=.8,shape='ell',soft=.6,open=(.04,.36),relief=(.6,1.)),
    grade=dict(exp=lambda t:1.25+.35*kick(t,139.6,143,6),con=1.05,sat=.95))
txt(night,'说走就走',font='sansX',at=(.480,.285),D=2.4,size=.112,times=L(25,0,4),t0=139.6,t1=144,anim='slam',dur=.26,col=(1.,.97,.92),gain=1.7,ext=.35,side=(.30,.27,.24),light=(.2,-.8,.5),amb=.35,after=0)
txt(night,'我有的是时间',font='sansX',at=(.480,.655),D=None,size=.078,track=.08,times=L(25,4,10),t0=139.6,t1=144,anim='slam',dur=.24,col=(1.,.97,.92),gain=1.35,ext=.25,side=(.30,.27,.24),light=(.0,.8,.5),amb=.35,after=1,shadow=[(.05,-.10,-.10,.18,.7)])
cam(140.02,night,.48,.405,1.0,ox=-7,oy=-4,ease='io5'); cam(141.15,night,.48,.45,.95,ox=0,ease='lin'); cam(142.55,night,.49,.575,.84,ox=5,ease='lin')
cap(140.3,142.7,'委内瑞拉拉瓜伊拉，洛斯科拉莱斯。2026年6月24日。')
ruin=scene('A131',dict(F=3.0,maxw=3400,cuts=[dict(m='luma',thr=.745,soft=.035,sky=1,plane=.35)]),Link(.852,.507,.020,cu=.55,cv=.42,cw=.8,shape='ell',soft=.6,open=(.03,.34),relief=(.6,1.)),grade=dict(exp=1.05,con=1.06,sat=lambda t:.95-.45*ss(146,149,t)))
RK=dict(font='serifX',col=(.03,.032,.04),t0=143,t1=150.0,out='diss',odur=.7,anim='focus',dur=.4,after=0)
txt(ruin,'我不想在',at=(.800,.085),size=.052,track=.25,times=L(26,0,4),**RK)
txt(ruin,'未来',at=(.800,.190),size=.125,track=.12,times=L(26,4,6),**RK)
txt(ruin,'的日子里',at=(.790,.300),size=.052,track=.25,times=L(26,6),**RK)
RW=dict(font='serifX',col=(1.,.98,.95),gain=1.7,t0=146.2,t1=150.2,out='diss',odur=.6,anim='focus',dur=.4,vert=True,lead=.05,track=.10,after=1,shadow=[(.04,-.05,-.03,.16,.65)])
txt(ruin,'独自哭着',at=(.325,.585),size=.046,times=L(27,0,4),**RW); txt(ruin,'无法往前',at=(.565,.585),size=.046,times=L(27,4,8),**RW)
cam(143.42,ruin,.54,.29,.86,ox=-3,oy=2,ease='io5'); cam(145.7,ruin,.555,.31,.80,ox=1,ease='lin'); cam(147.4,ruin,.46,.57,.60,ox=2,ease='io'); cam(149.3,ruin,.45,.57,.54,ox=0,ease='lin')
cap(143.7,149.0,'拉瓜伊拉，2026年6月28日。')
