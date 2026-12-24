from common import *
import act3
fades=act3.fades
# ================================================ 2:30.78 器乐：八七六五四三二一
HAN='八七六五四三二一'
def digit(s,k,at,size,**kw):
    t0=bar(80+k); d=dict(font='serifX',t0=t0,t1=t0+BAR+.02,times=[t0],anim='cut',col=(1.,.80,.50),gain=2.2,after=0,mod=lambda t,i,ti:dict(s=1+.10*(t-t0)+.55*math.exp(-(t-t0)*13),g=.55+2.4*math.exp(-(t-t0)*4.5),a=1-ss(1.45,1.88,t-t0),blur=.45*ss(1.35,1.88,t-t0))); d.update(kw); return txt(s,HAN[k],at=at,size=size,**d)
pad1=scene('L_s2',dict(F=3.0,maxw=3600,dopen=.05,fix=[([(-.1,-.1),(1.1,-.1),(1.1,.752),(-.1,.752)],.16)]),Link(.800,.110,.10,cu=.5,cv=.45,cw=.9,shape='ell',soft=.7,field=(0,0,.4,.6),open=(.09,.50),relief=(.6,1.)),
    grade=dict(exp=lambda t:.92+.35*kick(t,150.7,158.3,4,4),con=1.06,sat=1.05))
for k,u in zip(range(4),(.51,.51,.51,.51)): digit(pad1,k,(u,.465),.235)
cam(150.95,pad1,.50,.47,1.0,ox=-7,oy=2,ease='io5'); cam(154.4,pad1,.50,.475,.86,ox=-1,oy=0,ease='lin'); cam(157.75,pad1,.50,.49,.70,ox=6,oy=-2,ease='lin')
cap(151.2,157.6,'阿尔忒弥斯二号在39B发射台。2026年1月28日。')
moon4=scene('L_moon4',dict(F=2.8,maxw=3400,cuts=[dict(m='luma',thr=.115,soft=.03,poly=[(0,0),(.83,0),(.83,.14),(.40,.30),(0,.52)],psoft=12,plane=.4)][:0]),Link(.515,.585,.050,cu=.43,cv=.47,cw=.60,shape='ell',soft=.6,open=(.05,.34),relief=(.6,1.)),
    grade=dict(exp=lambda t:1.10+.3*kick(t,158.2,162.1,4,4),con=1.05,sat=.95))
for k in (4,5): digit(moon4,k,(.425,.475),.330,col=(.92,.96,1.),gain=1.5,ext=0.)
cam(158.45,moon4,.44,.48,.86,ox=7,oy=3,roll=6,ease='io5'); cam(161.6,moon4,.43,.475,.64,ox=-4,oy=0,roll=-3,ease='lin')
cap(158.6,161.5,'同一晚，发射台上空的月亮。2026年1月28日。')
pad2=scene('L_s1',dict(F=3.0,maxw=3600,dopen=.05,cuts=[dict(m='luma',thr=.150,soft=.05,box=(.36,.10,.76,.738),close=5,big=.0002,pd=.22)]),Link(.430,.470,.10,cu=.590,cv=.600,cw=.45,shape='ell',soft=.35,open=(.09,.36),relief=(.6,1.)),
    grade=dict(exp=lambda t:.95+.3*kick(t,162,165.8,4,4)+2.2*ss(165.2,165.78,t)**2,con=1.05,sat=1.08))
digit(pad2,6,(.505,.44),.300)
t7=bar(87); txt(pad2,'一',font='sansM',at=(.50,.738),size=.30,times=[t7],t0=t7,t1=t7+BAR+.1,anim='cut',col=(1.,.62,.24),gain=2.6,after=1,glow=.5,glowc=(1.,.35,.06),mod=lambda t,i,ti:dict(sx=.2+4.2*(1-math.exp(-(t-t7)*2.2)),g=.8+1.8*ss(1.2,1.875,t-t7)))
cam(162.20,pad2,.51,.52,.95,ox=-8,oy=2,ease='io5'); cam(164.0,pad2,.52,.555,.80,ox=0,ease='lin'); cam(165.35,pad2,.55,.585,.64,ox=4,ease='lin')
cap(162.4,165.2,'39B发射台，日落。2026年1月28日。')
# ------------------------------------------------ 2:45.78 点火：说走就走
def go(s,c,n,at,size,**kw):
    t0=bar(n); d=dict(font='sansX',times=[t0],t0=t0,t1=t0+BAR+.25,anim='slam',dur=.22,col=(1.,.98,.95),gain=2.0,mod=lambda t,i,ti:dict(g=1+1.2*kick(t,t0-.01,t0+3,6))); d.update(kw); return txt(s,c,at=at,size=size,**d)
ign=scene('L_pad',dict(F=2.0,flat=.5,flatd=.5,maxw=2600),Link(.590,.600,.060,cu=.5,cv=.58,cw=1.0,shape='ell',soft=.7,open=(.05,.34),relief=(.6,1.)),grade=dict(exp=lambda t:1.10+1.6*math.exp(-max(0,t-165.78)*3.5),con=1.08,sat=1.05))
go(ign,'说',88,(.815,.520),.300)
cam(165.86,ign,.50,.53,1.0,ox=5,oy=-8,ease='in'); cam(167.0,ign,.54,.66,.92,ox=0,oy=-3,ease='lin')
cap(166.0,167.4,'点火。阿尔忒弥斯二号，2026年4月1日。')
flame=scene('L_fire',dict(F=2.4,maxw=3000,cuts=[dict(m='bright',thr=.40,soft=.14,plane=.5)]),Link(.700,.905,.090,cu=.5,cv=.30,cw=.9,shape='ell',soft=.7,open=(.07,.42),relief=(.6,1.)),
    flow=dict(mask=[(.17,.15),(.86,.35),(.88,1),(.12,1)],amp=.060,type='smoke',dir=(0,1.),rate=.9,blur=20,fg=1),grade=dict(exp=lambda t:.95+.6*kick(t,167.6,169.6,6),con=1.05,sat=1.02))
go(flame,'走',89,(.50,.34),.400,after=0,col=(1.,.97,.90),gain=2.4)
cam(167.76,flame,.50,.36,.95,ox=-5,oy=-6,ease='io5'); cam(169.0,flame,.50,.62,.80,ox=4,oy=6,ease='in')
cap(167.9,169.3,'罗曼空间望远镜升空，二十七台发动机。2026年8月30日。')
climb=scene('L_17',dict(F=2.0,flat=.75,flatd=.4,maxw=1581,cuts=[]),Link(.500,.900,.12,cu=.33,cv=.60,cw=.9,shape='ell',soft=.8,open=(.09,.46),relief=(.6,1.)),flow=dict(mask=[(.30,.40),(1,.33),(1,.86),(.05,.88),(.0,.65),(.25,.62)],amp=.020,type='smoke',dir=(.5,-.4),rate=.35,blur=14),grade=dict(exp=1.08,con=1.05,sat=1.05))
go(climb,'就',90,(.700,.235),.340)
cam(169.62,climb,.45,.56,1.0,ox=7,oy=-5,ease='io5'); cam(171.0,climb,.46,.20,.98,ox=-2,oy=-7,ease='io')
cap(169.7,171.1,'2026年4月1日。')
bridge=scene('L_br',dict(F=2.4,maxw=3600,dopen=.03,cuts=[dict(m='bi',plane=.55)]),Link(.780,.080,.22,cu=.52,cv=.40,cw=.9,shape='ell',soft=.8,field=(0,0,.4,.6),open=(.12,.55),relief=(.6,1.)),grade=dict(exp=1.08,con=1.05,sat=1.0))
go(bridge,'走',91,(.330,.420),.270,after=0)
cam(171.52,bridge,.50,.50,.97,ox=-7,oy=5,ease='io5'); cam(172.95,bridge,.52,.42,.82,ox=3,oy=1,ease='lin')
cap(171.6,173.0,'泰特斯维尔，桥上看发射的人。2026年4月1日。')
arc=scene('L_arc',dict(F=2.8,maxw=3600,cuts=[dict(m='poly',poly=[(.30,.985),(.36,.84),(.45,.77),(.52,.69),(.57,.70),(.66,.86),(.72,.80),(.735,.66),(.80,.66),(.92,.77),(1.02,.78),(1.02,1.02),(.30,1.02)],psoft=3,plane=.8)][:0]),Link(.5425,.300,.050,cu=.5,cv=.45,cw=.9,shape='ell',soft=.6,open=(.05,.40),relief=(.6,1.)),grade=dict(exp=1.08,con=1.06,sat=1.05))
AP=along([(.145,.97),(.18,.82),(.27,.66),(.36,.51),(.45,.41),(.53,.36),(.62,.295),(.72,.275),(.80,.28)],8,4096/2857,.13,.95); AN=[(u-.055*math.sin(math.radians(r))-.0,v-.055*math.cos(math.radians(r))*4096/2857,1.,r) for u,v,_,r in AP]
tb=[beat(4*92+j) for j in range(8)]
ptxt(arc,'我还年轻我还年轻',AN,.078,font='serifX',times=tb,t0=173.2,t1=177.6,anim='slam',dur=.24,col=(1.,1.,1.),gain=2.1)
cam(173.42,arc,.40,.56,.80,ox=-6,oy=-4,ease='io5'); cam(176.55,arc,.56,.42,.86,ox=5,oy=-7,ease='lin')
cap(173.6,176.6,'升空之后留下的尾迹。2026年4月1日。')
rocket=scene('L_l5',dict(F=2.0,flat=1.,flatd=.5,maxw=3600),Link(.795,.285,.045,cu=.5,cv=.45,cw=.9,shape='ell',soft=.7,open=(.05,.40),relief=(.6,1.)),flow=dict(mask=[(.45,.64),(.50,.64),(.50,1),(.40,1)],amp=.03,type='smoke',dir=(0,1.),rate=.9,blur=8),grade=dict(exp=lambda t:1.05-.80*ss(178.9,180.5,t),con=1.06,sat=1.05))
cam(177.12,rocket,.49,.56,.80,ox=6,oy=-9,roll=8,ease='io5'); cam(179.2,rocket,.50,.38,.72,ox=0,oy=-10,roll=2,ease='lin'); cam(180.3,rocket,.56,.16,.60,ox=-2,oy=-6,roll=0,ease='in')
cap(177.4,179.6,'四名宇航员，五十四年来第一次飞向月球。')
# ================================================ 3:00.78 桥段（画幅展开）
BR=dict(font='serifX',col=(.93,.97,1.),gain=1.9)
sliver=scene('N_sliver',dict(F=2.0,maxw=3600,flat=1.,flatd=.5),Link(.60,.10,.30,cu=.40,cv=.62,cw=.8,shape='ell',soft=.9,field=(0,0,.3,.7),open=(.16,.75),relief=(.6,1.)),mg=.5,grade=dict(exp=lambda t:1.15+.5*kick(t,180.7,184,5,2),con=1.02,sat=1.05))
SP=[(.1,.79),(.2,.795),(.3,.785),(.4,.76),(.5,.725),(.6,.67),(.7,.6),(.8,.51),(.9,.39),(1,.24)]
SQ=along(SP,9,1.5,.06,.90); SN=[(u-.050*math.sin(math.radians(r)),v-.050*1.5*math.cos(math.radians(r)),1.,r) for u,v,_,r in SQ]
ptxt(sliver,'我在青春的边缘挣扎',SN,.072,times=L(28),t0=180.5,t1=185,anim='up',dur=.42,**BR)
cam(180.98,sliver,.26,.70,.66,ox=-4,roll=2,ease='out'); cam(183.65,sliver,.70,.52,.56,ox=5,roll=-22,ease='io')
cap(181.2,183.7,'地球的边缘。2026年4月3日，飞往月球途中。')
face=scene('N_face',dict(F=1.7,maxw=3088,cuts=[dict(m='luma',thr=.200,soft=.07,poly=[(.15,.05),(.40,.0),(.62,.20),(.55,.245),(.43,.29),(.47,.62),(.46,.75),(.30,.73),(.10,.80)],psoft=4,close=41,plane=.85)]),Link(.905,.385,.036,cu=.52,cv=.54,cw=.62,shape='ell',soft=.6,open=(.04,.36),relief=(.6,1.)),grade=dict(exp=.92,con=1.03,sat=.95))
FA=[math.radians(a) for a in np.linspace(68,-52,9)]; ptxt(face,'我在自由的尽头凝望',[(.500+.272*math.cos(a),.560-.272*1.333*math.sin(a),1.,math.degrees(a)-90) for a in FA],.062,times=L(29),t0=184,t1=188.4,anim='focus',dur=.4,mod=lambda t,i,ti:dict(s=1.0+.35*(i>=7)*ss(0,.4,t-ti)),**BR)
cam(184.62,face,.54,.515,.94,ox=-7,oy=2,ease='io5'); cam(187.2,face,.55,.515,.86,ox=5,oy=-1,roll=-4,ease='lin')
cap(184.8,187.3,'宇航员克里斯蒂娜·科赫回望地球。2026年4月。')
terr=scene('N_terrain',dict(F=2.6,maxw=3600,cuts=[limb('N_terrain')]),Link(.605,.470,.050,cu=.5,cv=.52,cw=.9,shape='ell',soft=.6,open=(.05,.38),relief=(.6,1.)),grade=dict(exp=1.18,con=1.12,sat=.9))
MP=[(.150,.905),(.300,.862),(.445,.820),(.580,.780),(.705,.742),(.815,.700),(.735,.652),(.625,.620),(.520,.596),(.425,.578)]
for (u,v),c,t in zip(MP,TX[30],L(30)):
    z=.022+.120*((v-.53)/.40)**1.15; txt(terr,c,font='serifX',at=(u,v-.46*z*1.5),D=None,layer=1,after=1,size=z,times=[t],t0=t,t1=192.6,anim='rise',dur=.38,ext=.28,col=(1.,.99,.96),side=(.16,.16,.18),light=(-.62,.45,.60),amb=.16,gain=2.1,shadow=[(.34,-.50,-.02,.16,.75)])
cam(188.25,terr,.47,.655,.90,ox=-6,oy=3,ease='io5'); cam(191.2,terr,.505,.645,.76,ox=5,oy=1,ease='lin')
cap(188.5,191.4,'月球表面。2026年4月6日，阿尔忒弥斯二号绕月时拍摄。')
mud=scene('F1685',dict(F=4.5,maxw=3400),Link(.5,.525,.62,cu=.5,cv=.33,cw=1.,shape='full',field=(0,.6,.4,0),nsc=4.,openf=fades(191.35,192.15),relief=(-2,-1)),grade=dict(exp=1.08,con=1.12,sat=0.,tint=(.94,.98,1.06)),
    decals=[dict(rows=['理想'],font='serifX',quad=[(.345,.468),(.655,.468),(.715,.760),(.285,.760)],times=L(31,3),dur=.7,mode='add',col=(2.1,2.05,2.0),pm=.93,win=(192,196))])
txt(mud,'寻找着',font='serifM',at=(.50,.215),size=.052,track=.9,times=L(31,0,3),t0=192,t1=196,anim='focus',dur=.5,col=(1,1,1),gain=2.0)
cam(192.45,mud,.50,.50,.98,ox=-4,oy=2,ease='io'); cam(194.95,mud,.50,.505,.84,ox=3,oy=0,ease='lin')
cap(192.6,195.0,'荷兰，瓦登海退潮后的滩涂。2026年7月27日。')
wave=scene('F1808',dict(F=3.0,maxw=3400,cuts=[]),Link(.500,.370,.045,cu=.45,cv=.42,cw=.9,shape='ell',soft=.6,open=(.05,.40),relief=(.6,1.)),
    flow=dict(mask=[[(0,.07),(1,.07),(1,.30),(.80,.30),(.70,.05),(.20,.14),(.15,.35),(0,.36)],[(.60,.55),(1,.45),(1,1),(.75,1)]],amp=.006,type='water',blur=10),grade=dict(exp=lambda t:1.08+.45*kick(t,195.6,199,5,2),con=1.08,sat=1.05))
txt(wave,'我在青春的边缘',at=(.500,.165),size=.062,track=.22,times=L(32,0,7),t0=195.4,t1=199.4,anim='up',dur=.35,font='serifX',col=(1.,.95,.86),gain=1.9)
txt(wave,'挣扎',at=(.310,.705),size=.205,track=-.02,times=L(32,7,9),t0=195.4,t1=199.4,anim='slam',dur=.24,font='brush',col=(1.,.95,.86),gain=2.2,shadow=[(.03,-.05,-.03,.12,.6)])
cam(195.82,wave,.50,.465,.97,ox=-6,oy=2,ease='io5'); cam(198.55,wave,.475,.48,.88,ox=5,oy=-1,roll=2,ease='lin')
cap(196.0,198.6,'特内里费岛，风暴中的海浪。2026年11月12日。')
gw=scene('F1733',dict(F=3.0,maxw=2700),Link(.425,.400,.075,cu=.45,cv=.74,cw=.9,shape='ell',soft=.7,open=(.06,.42),relief=(.6,1.)),hdr=.55,grade=dict(exp=1.08,con=1.08,sat=.95))
WP=[(.215,.815,1.),(.375,.735,.92),(.475,.640,.84),(.610,.560,.74),(.790,.470,.66),(.835,.405,.58),(.690,.355,.50),(.545,.305,.44),(.495,.205,.40)]
ptxt(gw,'我在自由的尽头凝望',[(u-.075*s,v-.045*s,s) for u,v,s in WP],.115,font='serifX',times=L(33),t0=199.2,t1=203.2,anim='slam',dur=.26,col=(.78,.035,.025),gain=1.0,shadow=[(.04,-.05,-.02,.12,.35)])
cam(199.55,gw,.44,.72,1.0,ox=-7,oy=5,ease='io5'); cam(202.25,gw,.56,.27,.94,ox=5,oy=-3,ease='io')
cap(199.8,202.3,'雪中的八达岭长城。2026年11月8日。')
marsh=scene('F1769',dict(F=1.8,maxw=3400),Link(.50,.13,.22,cu=.52,cv=.72,cw=.9,shape='ell',soft=.9,field=(0,0,.4,.6),open=(.14,.62),relief=(.6,1.)),grade=dict(exp=1.05,con=1.08,sat=1.08))
BP=[(.355,.925,1.),(.470,.845,.86),(.560,.765,.76),(.615,.695,.68),(.622,.630,.62),(.603,.565,.55),(.562,.500,.50),(.518,.440,.45),(.478,.385,.40),(.455,.338,.35)]
ptxt(marsh,TX[34],BP,.105,font='brush',times=L(34),t0=202.8,t1=207.4,anim='write',dur=.26,col=(1.,.98,.92),gain=1.9,shadow=[(.03,-.05,-.02,.12,.7)],mod=lambda t,i,ti:dict(rx=-38))
cam(203.22,marsh,.48,.74,.92,ox=-6,oy=3,ease='io5'); cam(206.35,marsh,.53,.46,.66,ox=5,oy=0,ease='io')
cap(203.4,206.4,'安大略省皮利角，沼泽里的木栈道。2026年10月24日。')
flower=scene('X_flower',dict(F=3.6,maxw=3000,cuts=[]),Link(.620,.275,.050,cu=.5,cv=.58,cw=.95,shape='ell',soft=.6,open=(.05,.40),relief=(.6,1.)),grade=dict(exp=lambda t:1.35,con=1.05,sat=1.1))
ptxt(flower,'寻找着寻找着',[(.185+.054*j,.215+.050*j,1.+.06*j) for j in range(6)],.058,font='serifB',times=L(35,0,6),t0=207,t1=211,anim='focus',dur=.35,col=(1.,.50,.26),gain=1.9)
cam(207.50,flower,.50,.435,1.0,ox=-4,oy=-4,ease='io5'); cam(209.95,flower,.52,.355,.84,ox=2,oy=-2,ease='lin')
cap(207.7,210.0,'西班牙，向日葵田上空的日全食（全程合成）。2026年8月12日。')
# ================================================ 3:30.78 独奏：日全食
tot=scene('X_tot',dict(F=1.8,maxw=3600,flat=1.,flatd=.5),Link(.5455,.3585,.0635,cu=.498,cv=.49,cw=.54,shape='ell',soft=.55,open=(.05,.24),relief=(.6,1.)),mg=.5,grade=dict(exp=lambda t:1.05+.6*kick(t,210.7,214.8,5,2),con=1.02,sat=1.08))
def ring(s,chars,c,asp,r,size,a0=90.,span=360.,**k):
    n=len(chars); A=[math.radians(a0-span*j/n) for j in range(n)]; return ptxt(s,chars,[(c[0]+r*math.cos(a),c[1]-r*asp*math.sin(a),1.,math.degrees(a)-90) for a in A],size,at=c,**k)
RS='我还年轻'*6
ring(tot,RS,(.498,.49),1.7778,.180,.032,font='serifB',times=[bar(112)+j*BEAT/4 for j in range(24)],t0=210.7,t1=216,anim='focus',dur=.3,col=(1.,.74,.40),gain=2.0,rot=lambda t:(0,0,-9*(t-210.78)))
ring(tot,'你问我梦想在哪里你问我未来在哪里',(.498,.49),1.7778,.228,.022,font='serifM',times=[bar(113)+j*BEAT/4 for j in range(16)],t0=210.7,t1=216,anim='focus',dur=.3,col=(1.,.66,.34),gain=1.3,track=0,rot=lambda t:(0,0,7*(t-210.78)))
txt(tot,'理想',font='serifR',at=(.498,.49),size=.062,track=.35,times=L(35,6,8),t0=210.4,t1=213.0,out='blur',odur=.7,anim='focus',dur=.5,col=(1.,.84,.58),gain=1.7)
cam(211.0,tot,.498,.49,.98,ox=0,ease='out'); cam(213.75,tot,.498,.49,.70,ox=0,roll=10,ease='lin')
cap(211.2,213.8,'日全食。西班牙圣米连-德洛斯卡瓦列罗斯，2026年8月12日。')
ship=scene('A210',dict(F=2.2,maxw=3400,grow=61,cuts=[dict(m='luma',thr=.215,soft=.06,box=(0,.16,1.,1),close=9,big=.002,plane=.85,sky=1,sub=[[(.875,.14),(1.01,.14),(1.01,.405),(.989,.42),(.980,.455),(.972,.49),(.953,.503),(.934,.520),(.918,.527),(.900,.517),(.878,.490),(.868,.45),(.866,.36)]],skymatte=dict(defocus=[(.655,.14,1.,.53)],strands=[[(.118,.52),(.128,.485),(.150,.462),(.185,.468),(.212,.50),(.222,.55),(.218,.60),(.13,.60)]]),asoft=7,
    add=[[(.740,.235),(.729,.275),(.713,.300),(.703,.312),(.700,.345),(.697,.390),(.699,.425),(.760,.440),(.800,.350),(.770,.235)],[(.118,.522),(.149,.527),(.150,.580),(.142,.625),(.112,.625),(.114,.565)],[(.3185,.512),(.3335,.512),(.3335,.550),(.3185,.550)],[(.984,.425),(1.01,.415),(1.01,.560),(.972,.560)],[(-.01,.585),(.014,.600),(.014,.680),(-.01,.680)]])]),Link(.498,.49,.235,cu=.502,cv=.43,cw=1.0,shape='ell',soft=.25,open=(.26,.60),relief=(.6,1.)),grade=dict(exp=1.08,con=1.05,sat=1.05))
tq=[bar(114)+.2+BEAT*j for j in (0,1,2,3)]
ptxt(ship,'我还年轻',[(.150,.160),(.300,.160),(.660,.160),(.810,.160)],.120,font='serifX',times=tq,t0=214.4,t1=219,anim='focus',dur=.7,col=(1.,.86,.66),gain=1.5,after=0)
cam(214.75,ship,.470,.44,.90,ox=-5,oy=2,ease='io5'); cam(217.6,ship,.502,.43,.74,ox=4,oy=0,ease='lin')
cap(214.9,217.6,'地中海上，伊维萨岛以北。2026年8月12日。')
corona=scene('F1253',dict(F=1.8,maxw=3400,flat=1.,flatd=.5),Link(.502,.430,.0890,cu=.50,cv=.525,cw=.71,shape='ell',soft=.75,open=(.05,.28),relief=(.6,1.)),mg=.5,grade=dict(exp=lambda t:.82+.35*kick(t,218.2,229.6,5,2),con=1.05,sat=1.0))
ALL=['给我一瓶酒','再给我一支烟','说走就走','我有的是时间','我不想在未来的日子里','独自哭着无法往前','我还年轻我还年轻','他们都说我们把理想都忘在','在那轻狂的日子里','我不哭泣我不逃避','我在青春的边缘挣扎','我在自由的尽头凝望','我在荒芜的草原上流浪','寻找着理想','在这个世界里寻找着你的梦想','你问我未来在哪里']
NS=48; pc=[]; pp=[]; pt=[]; CA=1.352
for j in range(NS):
    a=360*j/NS+3; ln=ALL[(j*7)%16]; r=.143+.006*((j*5)%3); t=218.45+((j*5)%NS)/NS*7.5; t=beat(round((t-B0)/BEAT*2)/2)
    for i,c in enumerate(ln):
        z=.55+.085*i; r+=.0165*z*1.12; A=math.radians(a); pc.append(c); pp.append((.50+r*math.cos(A),.525-r*CA*math.sin(A),z,a if -90<=((a+180)%360-180)<=90 else a)); pt.append(t+i*.05); r+=.0165*z*.0
ptxt(corona,pc,pp,.0165,at=(.50,.525),font='serifB',times=pt,t0=218.3,t1=231,anim='fade',dur=.35,col=(1.,.88,.68),gain=1.9,pm=.55,rot=lambda t:(0,0,1.6*(t-218)))
cam(218.55,corona,.50,.525,.98,ox=0,ease='out'); cam(223.5,corona,.50,.525,.90,ox=9,oy=-5,roll=20,ease='lin'); cam(228.4,corona,.50,.525,.60,ox=0,oy=0,roll=52,ease='lin')
cap(218.9,228.4,'日冕。西班牙，2026年8月12日。')
ecl=scene('N_ecl',dict(F=2.0,flat=.92,flatd=.3,maxw=3600,cuts=[dict(m='poly',poly=[(-.02,-.02),(.19,-.02),(.20,.18),(.25,.235),(.29,.33),(.31,.46),(.305,.62),(.27,.74),(.20,.87),(.13,1.02),(-.02,1.02)],psoft=4,plane=.6)]),Link(.50,.525,.232,cu=.60,cv=.485,cw=.98,shape='ell',soft=.22,open=(.26,.62),relief=(.6,1.)),grade=dict(exp=lambda t:1.25+.3*kick(t,229.5,235,4,4),con=1.05,sat=.9))
txt(ecl,['我在自由的','尽头凝望'],font='serifR',at=(.700,.490),size=.030,track=.45,lead=.8,step=.22,t0=230.6,t1=236,anim='focus',dur=.6,col=(.80,.92,.90),gain=1.4)
cam(229.95,ecl,.60,.49,.96,ox=-6,ease='io5'); cam(234.2,ecl,.66,.488,.70,ox=6,ease='lin')
cap(230.2,234.2,'从飞船上看，月球遮住了太阳。2026年4月6日。')
los=scene('N_los',dict(F=1.3,maxw=3600,flat=1.,flatd=.0,cuts=[limb('N_los',pd=1.)]),Link(.695,.485,.20,cu=.62,cv=.45,cw=.9,shape='ell',soft=.25,open=(.22,.60),relief=(.6,1.)),grade=dict(exp=lambda t:1.30*(1-.45*ss(240.6,241.6,t)),con=1.05,sat=.95))
# once the Earth is behind the limb the camera may move on: the sky there stays empty until contact returns
los.insets.append(dict(quad=[(.615,.330),(.800,.330),(.800,.600),(.615,.600)],src='N_los',crop=(.86,.10,.96,.20),res=64,D=1.2995,exp=.8,edge=.001,a=lambda t:float(t>241.6)))
cam(235.55,los,.690,.468,.66,ox=-2,ease='io5'); cam(238.2,los,.702,.463,.62,ox=-11,ease='lin'); cam(240.78,los,.705,.462,.57,ox=-23.6,ease='lin'); cam(243.7,los,.705,.462,.55,ox=-27,ease='out')
cap(236.0,240.7,'失去信号前的最后时刻。2026年4月6日。')
cap(241.3,244.4,'月球背面。飞船与地球失去联系，约四十分钟。')
def shake(t):
    A=.0
    for t0,a,d in ((165.78,.30,.45),(167.655,.22,.7),(169.53,.12,1.),(120.78,.10,2.5),(135.78,.10,2.5),(45.78,.08,2.5),(195.7,.08,1.5)):
        if t>=t0: A+=a*math.exp(-(t-t0)*d)
    if A<.003: return np.eye(4)
    return S4(rot(A*smooth_noise(t*11,1),A*smooth_noise(t*13,2),A*1.2*smooth_noise(t*9,3)),np.zeros(3),1.)
F.shake=shake
F.look_ar=keys((179.9,2.39),(181.0,1.7778),(236.5,1.7778),(240.7,2.39))
