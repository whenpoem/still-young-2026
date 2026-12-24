"""Offline renderer: one continuous Sim(3) camera through nested, depth-reconstructed photographs."""
import moderngl, numpy as np, cv2, os, math, hashlib, json
from collections import OrderedDict
import glyphs, prep, sim3
WK=prep.W; HFOV=55.
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def enc(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
LIN8=lin(np.arange(256)/255.).astype('f4')
def ss(a,b,x):
    if a==b: return float(x>=a)
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def ev(v,t): return v(t) if callable(v) else v
def keys(*ks,ease='io'):
    """piecewise function of time from (t,value) pairs"""
    T=[k[0] for k in ks]; V=[np.asarray(k[1],float) for k in ks]
    def f(t):
        if t<=T[0]: return V[0]
        if t>=T[-1]: return V[-1]
        i=int(np.searchsorted(T,t,side='right'))-1; u=(t-T[i])/(T[i+1]-T[i]); return V[i]+(V[i+1]-V[i])*float(sim3.ease(ks[i+1][2] if len(ks[i+1])>2 else ease,u))
    return f
NOISE='''
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return .5*vn(p)+.27*vn(p*2.03+7.1)+.15*vn(p*4.1+3.3)+.08*vn(p*8.3+1.7);}
'''
VS_STAGE='''#version 330
in vec2 uv; uniform sampler2D dtex; uniform mat4 VP,V0,V1; uniform vec4 geo; uniform float relief; out vec2 v; out vec4 p0,p1; out vec2 dd;
void main(){ float d=textureLod(dtex,clamp(uv,vec2(0),vec2(1)),0.).r; float D=1./mix(geo.w,mix(geo.z,1.,d),relief);
 vec4 P=vec4((uv.x-.5)*geo.x*D,(.5-uv.y)*geo.y*D,-D,1.); v=uv; dd=vec2(d,D); gl_Position=VP*P; p0=V0*P; p1=V1*P; }'''
FS_STAGE='''#version 330
in vec2 v; in vec4 p0,p1; in vec2 dd; layout(location=0) out vec4 o; layout(location=1) out vec4 o1;
uniform sampler2D tex,hm,fm,dc0,dc1; uniform vec2 res; uniform vec4 g0; /*exp,con,sat,_*/ uniform vec3 tint,lift; uniform float fade,lyr,time;
uniform int hs; uniform vec4 hr,hw; uniform vec3 ho; /*open,soft,noisescale*/ uniform float hrot,hasp;
uniform int ft; uniform vec4 fl; uniform vec4 scan; uniform vec3 scol; uniform vec3 dof; uniform vec2 nf; uniform float margin;
uniform int nd; uniform mat3 dh[2]; uniform vec4 dcol[2]; uniform vec4 dpar[2]; /*cols,rows,mode,photomix*/ uniform float dpr[64];
'''+NOISE+'''
uniform float hk; uniform vec4 pc; uniform float pcs;
vec4 smp(vec2 u){ return texture(tex,1.-abs(1.-mod(u,2.))); }
float cov(int i,vec2 u,out float g){ vec3 q=dh[i]*vec3(u,1.); vec2 w=q.xy/q.z; g=0.; if(q.z<=0.||any(lessThan(w,vec2(0)))||any(greaterThan(w,vec2(1)))) return 0.;
 vec2 c=floor(w*dpar[i].xy); int id=i*32+int(c.y*dpar[i].x+c.x); float a=(i==0)?texture(dc0,w).r:texture(dc1,w).r; float pr=dpr[id]; vec2 f=fract(w*dpar[i].xy); float n=fbm(f*9.+float(id)*3.);
 float e=(f.x*.7+f.y*.3)*.8+n*.2; g=pr; return a*smoothstep(e-.12,e+.02,pr*1.15); }
void main(){
 vec2 u=v; float m=0.;
 vec4 c;
 if(ft>0){ m=texture(fm,v).r; }
 if(ft==1&&m>.003){ float k=fl.z*m; float y=1./max(.02,1.-dd.x); vec2 w=vec2(fbm(v*vec2(38.,190.)+vec2(time*.7,time*1.9))-.5,fbm(v*vec2(60.,260.)-vec2(time*.4,time*1.3))-.5); u+=w*vec2(k,k*.45); c=smp(u);}
 else if(ft==2&&m>.003){ vec2 dir=fl.xy*fl.z*m; vec2 cu=(vec2(fbm(v*9.+time*.13),fbm(v*9.+31.-time*.11))-.5)*fl.z*m*1.1; float a=fract(time*fl.w),b=fract(a+.5); vec4 A=smp(u-(dir+cu)*(a-.5)),B=smp(u-(dir+cu)*(b-.5)); c=mix(B,A,1.-abs(2.*a-1.)); }
 else c=smp(u);
 if(margin>0.){ vec2 e=max(-v,v-1.); float q=max(max(e.x,e.y),0.); c*=1.-smoothstep(0.,margin,q)*.85; }
 if(c.a<.004) discard;
 vec3 x=c.rgb/c.a; 
 float L0=dot(x,vec3(.2126,.7152,.0722));
 float al=c.a*fade;
 if(hs>=0){ float M=1.; vec2 q=v-hr.xy; q.y/=hasp; float cr=cos(hrot),sr=sin(hrot); q=mat2(cr,-sr,sr,cr)*q; q.y*=hasp; q/=hr.zw;
  if(hs==0){ float e=max(abs(q.x),abs(q.y)); M=1.-smoothstep(1.-ho.y,1.,e);} else if(hs==1) M=1.-smoothstep(1.-ho.y,1.,length(q)); 
  else if(hs==2){ vec2 w=q*.5+.5; float s=(all(greaterThan(w,vec2(0)))&&all(lessThan(w,vec2(1))))?texture(hm,vec2(w.x,w.y)).r:0.; float th=.5-max(0.,ho.x-1.)*.6; float fw=max(fwidth(s),.002); M=smoothstep(th-fw,th+fw,s);} 
  else if(hs==4) M=texture(hm,v).r;
  float W=abs(hw.x)+hw.y+hw.z+hw.w; float op=min(ho.x,1.);
  if(W>0.){ float f=((hw.x>0.?hw.x*(1.-pow(L0,.45)):-hw.x*pow(L0,.45))+hw.y*dd.x+hw.z*fbm(v*vec2(1.,1./hasp)*ho.z+3.)+hw.w*clamp(length((v-hr.xy)*vec2(1.,1./hasp))*1.1,0.,1.))/W; float s=.16; M*=smoothstep(f-.0,f+s,op*(1.+s)); }
  else if(hs==2) M*=min(1.,ho.x*4.); else M*=op;
  al*=1.-M; }
 if(al<.004) discard;
 x=x/(1.-hk*min(x,vec3(1.))); 
 for(int i=0;i<nd;i++){ float g; float a=cov(i,v,g); if(a>.002){ float lb=dot(textureLod(tex,v,3.).rgb,vec3(.33)); float lf=dot(x,vec3(.33)); vec3 dc=dcol[i].rgb; vec3 y;
   if(dpar[i].z<.5) y=dc*mix(1.,clamp(lf*3.2,0.,3.),dpar[i].w); else if(dpar[i].z<1.5) y=x*dc; else y=x+dc*mix(1.,lf*2.5+.15,dpar[i].w); x=mix(x,y,a*dcol[i].a); } }
 x*=g0.x; float Y=dot(x,vec3(.2126,.7152,.0722)); x=mix(vec3(Y),x,g0.z); x=max(x,vec3(0)); if(g0.y!=1.) x=.18*pow(x/.18+1e-5,vec3(g0.y)); x=x*tint+lift;
 if(scan.z>0.){ float D=dd.y; float b=exp(-pow((D-scan.x)/(scan.y*D),2.)); x+=(scol*(L0*2.4+.03))*b*scan.z; }
 if(pc.z>0.) al*=1.-smoothstep(1.-pcs,1.,length((gl_FragCoord.xy-pc.xy)/pc.zw));
 float z=gl_FragCoord.w; float cz=1./z; al*=smoothstep(nf.x,nf.y,cz); if(al<.004) discard;
 vec2 vel=(p1.xy/max(p1.w,1e-3)-p0.xy/max(p0.w,1e-3))*.5*res; float coc=clamp(dof.x*abs(1.-dof.y/cz),0.,dof.z);
 o=vec4(x*al,al); o1=vec4(vel*al,coc*al,al); }'''
VS_PTS='''#version 330
uniform sampler2D dtex,ctex; uniform ivec2 grid; uniform mat4 VP,V0,V1; uniform vec4 geo; uniform float relief,scat,psz,time,amt; uniform vec4 g0; uniform vec3 tint; uniform vec4 scan; uniform vec3 scol; out vec4 p0,p1; out vec3 col; out float a;
'''+NOISE+'''
void main(){ ivec2 q=ivec2(gl_VertexID%grid.x,gl_VertexID/grid.x); float r=h21(vec2(q)*.137), r2=h21(vec2(q)*.731+3.); vec2 uv=(vec2(q)+vec2(r,r2))/vec2(grid); float d=textureLod(dtex,uv,0.).r; float D=1./mix(geo.w,mix(geo.z,1.,d),relief);
 vec3 P=vec3((uv.x-.5)*geo.x*D,(.5-uv.y)*geo.y*D,-D); vec3 n=vec3(fbm(uv*6.+time*.1),fbm(uv*6.+17.+time*.09),fbm(uv*6.+41.-time*.1))-.5; P+=n*scat*D*1.6+(vec3(r,r2,fract(r*7.3))-.5)*scat*scat*D*.8;
 vec4 c=textureLod(ctex,uv,2.); vec3 x=c.rgb/max(c.a,.01); x=x/(1.-.86*min(x,vec3(1.))); float Y=dot(x,vec3(.2126,.7152,.0722)); x=mix(vec3(Y),x,g0.z)*g0.x*tint; if(scan.z>0.) x+=scol*exp(-pow((D-scan.x)/(scan.y*D),2.))*scan.z*(Y*2.+.12);
 col=x; a=step(r,amt); vec4 pp=vec4(P,1.); gl_Position=VP*pp; p0=V0*pp;p1=V1*pp; gl_PointSize=clamp(psz*D*(.6+.8*r2)/gl_Position.w,1.,40.); if(a<.5) gl_Position=vec4(9,9,9,1); }'''
FS_PTS='''#version 330
in vec4 p0,p1; in vec3 col; in float a; uniform vec2 res; uniform vec3 dof; uniform float fade; layout(location=0) out vec4 o; layout(location=1) out vec4 o1;
void main(){ vec2 q=gl_PointCoord*2.-1.; if(dot(q,q)>1.) discard; float al=fade; vec2 vel=(p1.xy/max(p1.w,1e-3)-p0.xy/max(p0.w,1e-3))*.5*res; o=vec4(col*al,al); o1=vec4(vel*al,0.,al); }'''
VS_TXT='''#version 330
in vec3 p; in vec3 n; uniform mat4 M,VP,V0,V1; uniform float ext; out vec4 p0,p1; out vec3 lp,nn,wp;
void main(){ vec4 P=M*vec4(p.xy,p.z*ext,1.); lp=p; nn=mat3(M)*n; wp=P.xyz; gl_Position=VP*P; p0=V0*P; p1=V1*P; }'''
FS_TXT='''#version 330
in vec4 p0,p1; in vec3 lp,nn,wp; uniform sampler2D ptex,fill,sd; uniform vec2 res; uniform vec3 dof; uniform vec4 geo; uniform vec4 col; uniform vec3 side; uniform vec4 L; /*dir,amb*/ uniform float gain,rev,dis,seed,pm,time; uniform vec2 wdir; uniform int mode; uniform vec4 fmap; uniform vec4 sp; /*soft,bias,ripple,outline*/ uniform vec2 nf; uniform float rx;
layout(location=0) out vec4 o; layout(location=1) out vec4 o1;
'''+NOISE+'''
void main(){ float al=col.a; vec3 c=col.rgb*gain; vec2 q=lp.xy;
 if(mode==1){ vec2 u=lp.xy; if(sp.z>0.){ float k=sp.z; u.x+=(fbm(vec2(wp.x*3.,wp.y*30.)+vec2(0.,time*1.6))-.5)*k*(1.+2.*(.75-lp.y)); u.y+=(vn(vec2(wp.x*8.,wp.y*24.-time*2.))-.5)*k*.5; } u=u/1.5+.5; u.y=1.-u.y; float s=(any(lessThan(u,vec2(0)))||any(greaterThan(u,vec2(1))))?0.:texture(sd,u).r; float f=max(sp.x,fwidth(s)*.8); float a=smoothstep(.5+sp.y-f,.5+sp.y+f,s); if(sp.w>0.) a*=1.-smoothstep(.5+sp.y+sp.w-f,.5+sp.y+sp.w+f,s); if(sp.x>.12) a*=a; al*=a; }
 else { vec3 N=normalize(nn); bool fr=abs(lp.z)<1e-5&&true; float df=max(0.,dot(N,L.xyz)); c=c*(L.w+(1.-L.w)*df); }
 if(mode==2){ vec2 u=wp.xy*fmap.xy+fmap.zw; vec3 x=texture(fill,u).rgb; x=x/(1.-.86*min(x,vec3(1.))); c=x*col.rgb*gain; }
 if(mode==3) c=side*gain*(L.w+(1.-L.w)*max(0.,dot(normalize(nn),L.xyz)));
 if(rev<1.){ float e=dot(q+.5,wdir)*.82+fbm(q*7.+seed)*.18; al*=smoothstep(e-.03,e+.03,rev*1.12-.05); }
 if(dis>0.){ float n=fbm(q*rx+seed*7.); al*=smoothstep(dis*1.1-.08,dis*1.1,n+.05); }
 if(pm>0.){ vec2 h=vec2(wp.x/-wp.z/geo.x+.5,.5-wp.y/-wp.z/geo.y); float lb=dot(textureLod(ptex,h,2.5).rgb,vec3(.33)); lb=lb/(1.-.8*min(lb,1.)); c*=mix(1.,clamp(lb*4.,.04,2.2),pm); }
 float cz=1./gl_FragCoord.w; al*=smoothstep(nf.x,nf.y,cz); if(al<.004) discard; vec2 vel=(p1.xy/max(p1.w,1e-3)-p0.xy/max(p0.w,1e-3))*.5*res; float coc=clamp(dof.x*abs(1.-dof.y/cz),0.,dof.z);
 float add=(L.w<0.)?0.:1.; o=vec4(c*al,al*add); o1=vec4(vel*al,coc*al,al)*add; }'''
VS_Q='''#version 330
in vec2 uv; uniform mat4 VP,V0,V1; uniform vec3 q[4]; out vec2 v; out vec4 p0,p1;
void main(){ vec3 P=mix(mix(q[0],q[1],uv.x),mix(q[3],q[2],uv.x),uv.y); v=uv; vec4 h=vec4(P,1.); gl_Position=VP*h;p0=V0*h;p1=V1*h; }'''
FS_Q='''#version 330
in vec2 v; in vec4 p0,p1; uniform sampler2D tex; uniform vec4 crop; uniform vec3 mul; uniform vec4 par; /*alpha,edge,sat,round*/ uniform vec2 res; uniform vec3 dof; layout(location=0) out vec4 o; layout(location=1) out vec4 o1;
void main(){ vec3 x=texture(tex,mix(crop.xy,crop.zw,v)).rgb; x=x/(1.-.86*min(x,vec3(1.))); float Y=dot(x,vec3(.2126,.7152,.0722)); x=mix(vec3(Y),x,par.z)*mul; vec2 e=min(v,1.-v); float s=smoothstep(0.,par.y,min(e.x,e.y)); x*=mix(.25,1.,s); float al=par.a>0.?par.x*smoothstep(0.,par.a,min(e.x,e.y)):par.x; if(al<.003) discard; float cz=1./gl_FragCoord.w; vec2 vel=(p1.xy/max(p1.w,1e-3)-p0.xy/max(p0.w,1e-3))*.5*res; float coc=clamp(dof.x*abs(1.-dof.y/cz),0.,dof.z); o=vec4(x*al,al); o1=vec4(vel*al,coc*al,al); }'''
VS_F='''#version 330
in vec2 uv; out vec2 v; void main(){ v=uv; gl_Position=vec4(uv*2.-1.,0,1); }'''
FS_ACC='''#version 330
in vec2 v; uniform sampler2D a,b; uniform float w; layout(location=0) out vec4 o; layout(location=1) out vec4 o1; void main(){ ivec2 q=ivec2(gl_FragCoord.xy); o=vec4(texelFetch(a,q,0).rgb*w,w); o1=vec4(texelFetch(b,q,0).rgb*w,w); }'''
FS_MB='''#version 330
in vec2 v; uniform sampler2D a,b; uniform vec2 res; uniform float seed,ns; uniform vec4 clip; out vec4 o;
void main(){ vec3 m=texture(b,v).rgb; vec2 vel=m.xy/ns; float L=length(vel); if(L>90.) vel*=90./L; float c=m.z; float mc=c; 
 for(int i=0;i<6;i++){ float t=float(i)*1.0472; vec3 q=texture(b,clamp(v+vec2(cos(t),sin(t))*9./res,clip.xy,clip.zw)).rgb; mc=max(mc,min(q.z,14.)*.9); }
 if(mc<.8&&L<1.2){ o=vec4(texture(a,v).rgb,1.); return; }
 float n=fract(52.9829189*fract(dot(gl_FragCoord.xy+seed*5.588,vec2(.06711056,.00583715)))); vec3 s=vec3(0); float w=0.; const int N=26;
 for(int i=0;i<N;i++){ float f=(float(i)+n)/float(N); float r=sqrt(f)*mc; float t=float(i)*2.39996+n*6.283; vec2 of=vec2(cos(t),sin(t))*r; vec2 u=clamp(v+(of+vel*(fract(float(i)*.618+n)-.5))/res,clip.xy,clip.zw); float cc=texture(b,u).z; float k=smoothstep(r-1.5,r+.5,max(cc,min(c,cc+2.)))+.02; vec3 x=texture(a,u).rgb; k*=1.+min(dot(x,vec3(.33)),4.)*.25*step(2.,mc); s+=x*k; w+=k; }
 o=vec4(s/w,1.); }'''
FS_DN='''#version 330
in vec2 v; uniform sampler2D a; uniform vec2 px; uniform float th; out vec4 o; vec3 g(vec2 d){ vec3 x=texture(a,v+d*px).rgb; if(th>0.){ float m=max(x.r,max(x.g,x.b)); x=min(x,vec3(24.)); x*=.045+smoothstep(th,th*2.4,m); } return x; }
void main(){ o=vec4((g(vec2(-1,-1))+g(vec2(1,-1))+g(vec2(-1,1))+g(vec2(1,1)))*.125+(g(vec2(0))*.5),1.); }'''
FS_UP='''#version 330
in vec2 v; uniform sampler2D a,c; uniform vec2 px; uniform float k; out vec4 o; void main(){ vec3 s=vec3(0); s+=texture(a,v+vec2(-1,-1)*px).rgb+texture(a,v+vec2(1,-1)*px).rgb+texture(a,v+vec2(-1,1)*px).rgb+texture(a,v+vec2(1,1)*px).rgb; s+=2.*(texture(a,v+vec2(1,0)*px).rgb+texture(a,v+vec2(-1,0)*px).rgb+texture(a,v+vec2(0,1)*px).rgb+texture(a,v+vec2(0,-1)*px).rgb)+4.*texture(a,v).rgb; o=vec4(texture(c,v).rgb+s/16.*k,1.); }'''
FS_FIN='''#version 330
in vec2 v; uniform sampler2D a,bl; uniform vec2 res; uniform float seed,bloom,ca,grain,vig,expo,con,sat; uniform vec3 shd,hil,flash; uniform vec4 clip; out vec4 o;
float h(vec2 p,float s){ return fract(sin(dot(p+s,vec2(12.9898,78.233)))*43758.5453); }
void main(){ if(v.y<clip.y||v.y>clip.w){ o=vec4(0,0,0,1); return; } vec2 c=v-.5; vec2 d=c*dot(c,c)*ca; vec3 x; if(ca>0.){ x=vec3(texture(a,clamp(v+d,clip.xy,clip.zw)).r,texture(a,v).g,texture(a,clamp(v-d,clip.xy,clip.zw)).b);} else x=texture(a,v).rgb;
 vec3 b=texture(bl,v).rgb; x=x+b*bloom*vec3(1.06,.98,.92); x*=expo; vec2 q=c*vec2(1.,(clip.w-clip.y)*.9+.1); x*=1.-vig*smoothstep(.12,.62,dot(q,q)*2.);
 x+=flash; float Y=dot(x,vec3(.2126,.7152,.0722)); x=max(mix(vec3(Y),x,sat),0.); x=.22*pow(x/.22+1e-6,vec3(con)); x=x/(1.+.86*x); 
 vec3 s=mix(12.92*x,1.055*pow(max(x,1e-5),vec3(1./2.4))-.055,step(.0031308,x)); float l=dot(s,vec3(.3,.59,.11)); s+=shd*(1.-smoothstep(0.,.55,l))+hil*smoothstep(.4,1.,l);
 vec2 g=gl_FragCoord.xy; float n=(h(g,seed)+h(g+17.3,seed)-1.)*.6+(h(floor(g*.5),seed+3.)+h(floor(g*.5)+9.,seed+5.)-1.)*.4; s+=n*grain*(.35+.65*sqrt(max(0.,l*(1.-l)))*2.); s+=(h(g,seed+9.)-.5)/255.; o=vec4(clamp(s,0.,1.),1.); }'''
def mat(M): return M.T.astype('f4').tobytes()
def rot(yaw=0,pitch=0,roll=0):
    a,b,c=np.radians([yaw,pitch,roll]); Y=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); X=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]]); Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); return Y@X@Z
def homog(src,dst):
    H=cv2.getPerspectiveTransform(np.float32(src),np.float32(dst)); c=np.mean(np.float64(src),0); return H*np.sign(H[2]@np.r_[c,1.])
class Stage:
    def __init__(s,name,spec=None,hfov=HFOV,**kw):
        s.name=name; s.spec=dict(spec or {}); s.hfov=hfov; s.W=2*math.tan(math.radians(hfov/2)); s.k=kw; s.texts=[]; s.insets=[]; s.decals=kw.get('decals',[]); s.grade=kw.get('grade',{}); s.flow=kw.get('flow'); s.scan=kw.get('scan'); s.pts=kw.get('pts'); s.link=None; s.i=None; s._d=None
    def asset(s): return prep.build(s.name,s.spec)
    def load_meta(s):
        if s._d is None:
            z=np.load(s.asset(),mmap_mode=None); s.n=int(z['n']); s.F=float(z['F']); s._d=[z[f'd{i}'] for i in range(s.n)]; h,w=z['c0'].shape[:2]; s.asp=w/h; s.H=s.W/s.asp; s.px=(w,h)
        return s
    def dist(s,u,v,layer=0,rad=2):
        s.load_meta(); 
        d=s._d[layer]; h,w=d.shape; x=int(np.clip(u*w,0,w-1)); y=int(np.clip(v*h,0,h-1)); return 1/(1/s.F+(1-1/s.F)*float(np.median(d[max(0,y-rad):y+rad+1,max(0,x-rad):x+rad+1])))
    def P(s,u,v,D=None,layer=0):
        s.load_meta(); D=D or s.dist(u,v,layer); return np.array([(u-.5)*s.W*D,(.5-v)*s.H*D,-D])
class Hud(Stage):
    """a plane carried by the camera; `at` is a screen coordinate, sizes are in picture widths"""
    def __init__(s,asp=2.39): Stage.__init__(s,'hud'); s.asp=asp; s.H=s.W/asp; s._d=[np.ones((4,4))]; s.F=1.; s.n=1
    def load_meta(s): return s
    def dist(s,*a,**k): return 1.
class Link:
    """child stage sits on parent's region (u,v,w)"""
    def __init__(s,u,v,w,cu=.5,cv=.5,cw=1.16,yaw=0,pitch=0,roll=0,shape='rect',box=None,soft=.04,field=(0,0,0,0),nsc=5.,open=(.10,.24),openf=None,layers=None,D=None,cD=None,relief=(.45,1.),fade=None,glyph=None,mask=None,layer=0):
        s.__dict__.update(locals()); del s.__dict__['s']; s.fade=fade or (.74*cw,.965*cw)
def S4(R,p,k): M=np.eye(4); M[:3,:3]=R*k; M[:3,3]=p; return M
class Film:
    def __init__(f): f.st=[]; f.K=[]; f.sig=[]; f.kick=[]; f.look=[]; f.ar=lambda t:2.39; f.flash=lambda t:(0,0,0); f.post={}
    def add(f,st,link=None): st.i=len(f.st); st.link=link; f.st.append(st); return st
    def finalize(f):
        for i,s in enumerate(f.st):
            s.load_meta(); L=s.link
            if L is None or i==0: s.T=np.eye(4); s.D0=s.dist(.5,.5); s.reg=None; continue
            p=f.st[i-1]; D=L.D or p.dist(L.u,L.v,L.layer); s.D0=L.cD or s.dist(L.cu,L.cv); P=p.P(L.u,L.v,D); Q=s.P(L.cu,L.cv,s.D0); k=(L.w*p.W*D)/(L.cw*s.W*s.D0); R=rot(L.yaw,L.pitch,L.roll); s.T=S4(R,P-k*R@Q,k); s.reg=(P,L.w*p.W*D)
            hw=L.w/2; hh=L.w/2*p.asp/s.asp
            if L.box: u0,v0,u1,v1=L.box; s.hr=((u0+u1)/2,(v0+v1)/2,(u1-u0)/2,(v1-v0)/2)
            elif L.shape=='ell': s.hr=(L.u,L.v,hw,hw*p.asp)
            elif L.shape=='sdf': s.hr=(L.u,L.v,hw,hw*p.asp)
            else: s.hr=(L.u,L.v,hw,hh)
        f.path()
    def rel(f,a,b):
        """matrix taking stage-b coords to stage-a coords"""
        M=np.eye(4)
        if b>=a:
            for i in range(a+1,b+1): M=M@f.st[i].T
            return M
        return np.linalg.inv(f.rel(b,a))
    def pose(f,i,u=.5,v=.5,w=1.,ox=0,oy=0,roll=0,yaw=0,pitch=0,fov=None,D=None,dx=0,dy=0,dz=0,layer=0):
        """camera that frames width w of photo i around (u,v), measured at the depth found there; ox/oy orbit the target"""
        s=f.st[i] if isinstance(i,(int,np.integer)) else i; Dt=s.dist(u,v,layer,rad=4); q=.5+.5*ss(.75,.35,w); Dd=D or Dt**q; P=s.P(u,v,Dd); T=s.P(u,v,D or Dt); fov=fov or HFOV; r=w*s.W*Dd/(2*math.tan(math.radians(fov/2)))
        R=rot(ox,-oy,0); p=P+R@np.array([dx*r,dy*r,r*(1+dz)]); return S4(sim3.look(p,T,-roll)@rot(yaw,pitch,0),p,1.)
    def cam(f,t,i,ease='io',fov=None,scale=None,**k): f.K.append((t,i,f.pose_later(i,fov=fov,**k),ease,fov or HFOV))
    def pose_later(f,i,**k): return lambda: f.pose(i,**k)
    HZ=60
    TE=1e9; K2=None; tau=staticmethod(lambda t:t); hud=None
    def path(f):
        f.solve(f.K); f.P1=(f.T0,f.fr,f.Ms,f.De,f.fv)
        if f.K2: f.solve(f.K2); f.P2=(f.T0,f.fr,f.Ms,f.De,f.fv); f.T0,f.fr,f.Ms,f.De,f.fv=f.P1
    def solve(f,K0):
        K=sorted(K0,key=lambda k:k[0]); T0,T1=K[0][0],K[-1][0]; n=int((T1-T0)*f.HZ)+1; ts=T0+np.arange(n)/f.HZ; f.T0=T0; fr=np.zeros(n,int); Ms=np.zeros((n,4,4)); fv=np.zeros(n)
        Kp=[(t,(i.i if hasattr(i,'i') else i),p(),e,o) for t,i,p,e,o in K]
        # characteristic scale: distance scale of the framing, kept so velocities are natural in log space
        j=0
        for a in range(n):
            t=ts[a]
            while j<len(Kp)-2 and t>=Kp[j+1][0]: j+=1
            t0,i0,M0,_,o0=Kp[j]; t1,i1,M1,e1,o1=Kp[j+1]; b=min(i0,i1); 
            if a==0 or getattr(f,'_seg',None)!=j:
                f._seg=j; A=f.rel(b,i0)@M0; B=f.rel(b,i1)@M1; D=np.linalg.inv(A)@B; Lg=sim3.log(D)
            u=float(sim3.ease(e1,(t-t0)/max(1e-6,t1-t0))); Ms[a]=A@sim3.expm(Lg*u); fr[a]=b; fv[a]=o0+(o1-o0)*u
        f._seg=None
        # chain deltas
        De=np.zeros((n-1,4,4)); 
        for a in range(n-1): De[a]=np.linalg.inv(Ms[a])@(Ms[a+1] if fr[a]==fr[a+1] else f.rel(fr[a],fr[a+1])@Ms[a+1])
        sg=np.full(n,.17)
        for a,b,s in f.sig: sg[(ts>=a)&(ts<b)]=s
        sg=np.convolve(np.pad(sg,20,mode='edge'),np.ones(41)/41,'valid'); lam=(sg*f.HZ)**2; it=int(math.ceil(lam.max()/(2*.24))); lam=lam/(2*it)
        X=np.tile(np.eye(4),(n,1,1)); I=np.eye(4)
        def ex(v): v2=v@v; return I+v+v2/2+v2@v/6
        inv=np.linalg.inv
        for _ in range(it):
            C=inv(X[:-1])@De@X[1:]; l=sim3.slog(C); g=np.zeros((n,4,4)); g[1:-1]=lam[1:-1,None,None]*(l[1:]-l[:-1]); X=X@ex(g)
        f.Ms=Ms@X; f.fr=fr; f.ts=ts; f.De=inv(X[:-1])@De@X[1:]; f.fv=np.convolve(np.pad(fv,10,mode='edge'),np.ones(21)/21,'valid')
    def camera(f,t):
        T0,fr,Ms,De,fv=f.P2 if (t>=f.TE and f.K2) else f.P1; a=min(max(((t if t>=f.TE else f.tau(t))-T0)*f.HZ,0),len(Ms)-1.001); i=int(a); u=a-i; M=Ms[i]@sim3.expm(sim3.slog(De[i])*u); fov=fv[i]*(1-u)+fv[min(i+1,len(fv)-1)]*u
        sh=getattr(f,'shake',None)
        if sh: M=M@sh(t)
        return fr[i],M,fov
class R:
    def __init__(r,film,w=1920,h=1080,cap=9):
        r.f=film; r.w,r.h=w,h; r.ctx=c=moderngl.create_context(standalone=True,backend='egl',require=330); r.cap=cap; r.cache=OrderedDict(); r.gl={}; r.sd={}; r.th={}; r.dcache={}
        P=lambda a,b:c.program(vertex_shader=a,fragment_shader=b); r.pS=P(VS_STAGE,FS_STAGE); r.pP=P(VS_PTS,FS_PTS); r.pT=P(VS_TXT,FS_TXT); r.pQ=P(VS_Q,FS_Q); r.pA=P(VS_F,FS_ACC); r.pM=P(VS_F,FS_MB); r.pD=P(VS_F,FS_DN); r.pU=P(VS_F,FS_UP); r.pF=P(VS_F,FS_FIN)
        r.q=c.buffer(np.float32([0,0,1,0,0,1,1,1]).tobytes()); r.va={p:c.vertex_array(p,[(r.q,'2f','uv')]) for p in (r.pA,r.pM,r.pD,r.pU,r.pF,r.pQ)}
        tx=lambda w,h,t='f2',n=4: r._t(w,h,t,n); r.c0,r.c1=tx(w,h),tx(w,h); r.fb=c.framebuffer([r.c0,r.c1],c.depth_renderbuffer((w,h))); r.a0,r.a1=tx(w,h,'f4'),tx(w,h,'f4'); r.fa=c.framebuffer([r.a0,r.a1]); r.m=tx(w,h); r.fm=c.framebuffer([r.m]); r.bl=[]
        a,b=w,h
        for i in range(6): a,b=max(2,a//2),max(2,b//2); t=tx(a,b); u=tx(a,b); r.bl.append((t,c.framebuffer([t]),u,c.framebuffer([u]),a,b))
        r.o=c.texture((w,h),4,dtype='f1'); r.fo=c.framebuffer([r.o]); r.white=c.texture((1,1),1,b'\xff'); r.vaP=c.vertex_array(r.pP,[]); c.enable(moderngl.PROGRAM_POINT_SIZE)
        qs=np.float32([[-.75,-.75],[.75,-.75],[.75,.75],[-.75,-.75],[.75,.75],[-.75,.75]]); r.sq=c.vertex_array(r.pT,[(c.buffer(np.c_[qs,np.zeros((6,3)),np.ones(6)].astype('f4').tobytes()),'3f 3f','p','n')])
    def _t(r,w,h,t='f2',n=4): x=r.ctx.texture((w,h),n,dtype=t); x.repeat_x=x.repeat_y=False; x.filter=(moderngl.LINEAR,moderngl.LINEAR); return x
    def U(r,p,**k):
        for a,b in k.items():
            if a in p: 
                if isinstance(b,bytes): p[a].write(b)
                else: p[a].value=b
    def srgb(r,a,mip=True):
        t=r.ctx.texture((a.shape[1],a.shape[0]),4,a.tobytes(),internal_format=0x8C43); t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=8.; t.repeat_x=t.repeat_y=False; return t
    def stage(r,s):
        if s.i in r.cache: r.cache.move_to_end(s.i); return r.cache[s.i]
        z=np.load(s.asset()); out=dict(L=[]); h,w=z['c0'].shape[:2]
        for i in range(int(z['n'])):
            c=z[f'c{i}']
            if i>0: l=LIN8[c[...,:3]]*(c[...,3:]/255.); c=np.dstack([(enc(l)*255+.5).astype('u1'),c[...,3]])
            t=r.srgb(c)
            t.repeat_x=t.repeat_y=True
            d=z[f'd{i}'].astype('f4'); dt=r.ctx.texture((d.shape[1],d.shape[0]),1,d.tobytes(),dtype='f4'); dt.filter=(moderngl.LINEAR,moderngl.LINEAR); dt.repeat_x=dt.repeat_y=False
            gx=s.k.get('grid',220); gy=int(gx/s.asp); m=(s.k.get('mg') or (.5 if s.link is not None and s.link.shape in ('full','ell','sdf') else .12)); xs=np.linspace(-m,1+m,gx+1); ys=np.linspace(-m,1+m,gy+1); g=np.stack(np.meshgrid(xs,ys),-1).astype('f4'); idx=np.arange((gx+1)*(gy+1)).reshape(gy+1,gx+1); cl=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[:-1,1:],idx[:-1,1:],idx[1:,:-1],idx[1:,1:]],-1)
            if i>0: k=cv2.resize(cv2.dilate(c[...,3],np.ones((9,9))),(gx,gy),interpolation=cv2.INTER_AREA)>0; k=cv2.dilate(k.astype('u1'),np.ones((3,3)))>0; mi=lambda n:((1-np.abs(1-np.mod((np.linspace(-m,1+m,n+1)[:-1]+np.linspace(-m,1+m,n+1)[1:])/2,2)))*n).astype(int).clip(0,n-1); cl=cl[k[np.ix_(mi(gy),mi(gx))]]
            vb=r.ctx.buffer(g.tobytes()); ib=r.ctx.buffer(cl.reshape(-1).astype('u4').tobytes()); out['L'].append((t,dt,r.ctx.vertex_array(r.pS,[(vb,'2f','uv')],ib),vb,ib))
        fm=s.flow
        if fm: 
            m=fm['mask'](LIN8[z['c0'][::4,::4,:3]],s._d[0]) if callable(fm['mask']) else polymask(fm['mask'],w//4,h//4,fm.get('blur',6)); m=(np.clip(m,0,1)*255).astype('u1').copy(); out['fm']=r.ctx.texture((m.shape[1],m.shape[0]),1,m.tobytes(),alignment=1)
        r.cache[s.i]=out
        while len(r.cache)>r.cap:
            _,o=r.cache.popitem(last=False)
            for L in o['L']: [x.release() for x in L[::-1]]
            if 'fm' in o: o['fm'].release()
        return out
    def soft(r): r.fb.depth_mask=False; r.sq.render(); r.fb.depth_mask=True
    def gmesh(r,f,ch):
        if (f,ch) not in r.gl: g=glyphs.glyph(f,ch); r.gl[f,ch]=None if g['vb'] is None else r.ctx.vertex_array(r.pT,[(r.ctx.buffer(g['vb'].tobytes()),'3f 3f','p','n')])
        return r.gl[f,ch]
    def gsdf(r,f,ch,n=256):
        if (f,ch,n) not in r.sd: a=glyphs.sdf(f,ch,n); t=r.ctx.texture((n,n),1,a.tobytes(),alignment=1); t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.repeat_x=t.repeat_y=False; r.sd[f,ch,n]=t
        return r.sd[f,ch,n]
    def thumb(r,name,crop=(0,0,1,1),w=1100):
        k=(name,crop,w)
        if k not in r.th:
            p=f"{WK}/thumb/{name}_{hashlib.md5(str(k).encode()).hexdigest()[:8]}.png"; os.makedirs(WK+'/thumb',exist_ok=True)
            if not os.path.exists(p): im=cv2.imread(f'{WK}/src/{name}.jpg'); H,Wd=im.shape[:2]; im=im[int(crop[1]*H):int(crop[3]*H),int(crop[0]*Wd):int(crop[2]*Wd)]; cv2.imwrite(p,cv2.resize(im,(w,int(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA))
            im=cv2.imread(p)[:,:,::-1]; r.th[k]=r.srgb(np.dstack([im,np.full(im.shape[:2],255,'u1')]))
        return r.th[k]
    def poly(r,p):
        k=str(p)
        if k not in r.dcache: m=(polymask(p['poly'],p.get('n',512),p.get('n',512),p.get('blur',2))*255).astype('u1'); t=r.ctx.texture((m.shape[1],m.shape[0]),1,m.tobytes(),alignment=1); t.repeat_x=t.repeat_y=False; r.dcache[k]=t
        return r.dcache[k]
    def decal(r,f,rows):
        k=(f,tuple(rows))
        if k not in r.dcache: a=glyphs.raster(f,rows); t=r.ctx.texture((a.shape[1],a.shape[0]),1,a.tobytes(),alignment=1); t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=16.; t.repeat_x=t.repeat_y=False; r.dcache[k]=t
        return r.dcache[k]
    # ---- one sub-frame
    def view(r,t):
        i,M,fov=r.f.camera(t); return i,M,fov
    def sub(r,t,dt,jit,fbo):
        F=r.f; c=r.ctx; i,M,fov=r.view(t); i0,M0,fv0=r.view(t-dt/2); i1,M1,fv1=r.view(t+dt/2); fx=1/math.tan(math.radians(fov/2)); asp=r.w/r.h; near,far=.004,400.
        Pj=np.array([[fx,0,-jit[0]*2/r.w,0],[0,fx*asp,-jit[1]*2/r.h,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]]); P0=Pj.copy();P0[0,2]=P0[1,2]=0
        V=np.linalg.inv(M); Va=np.linalg.inv(M0);Vb=np.linalg.inv(M1); tw=t; t=t if t>=F.TE else F.tau(t)
        def frac(k):
            s=F.st[k]; q=(V@F.rel(i,k-1)@np.r_[s.reg[0],1]); z=-q[2]; sc=np.cbrt(np.linalg.det((V@F.rel(i,k-1))[:3,:3])); return 99. if z<=1e-6 else s.reg[1]*sc/(z*2/fx)
        def opn(k,fr):
            L=F.st[k].link; return float(L.openf(t)) if L.openf else ss(L.open[0],L.open[1],fr)
        N=len(F.st); lst=[]
        # deeper
        k=i; 
        while True:
            lst.append(k)
            if k+1>=N or len(lst)>3: break
            fr=frac(k+1); o=opn(k+1,fr)
            if o<=0 or fr<.004: break
            k+=1
        lst=lst[::-1]; k=i
        while k>0 and len(lst)<6:
            fr=frac(k); L=F.st[k].link; o=opn(k,fr); fd=1. if L.shape=='full' else 1-ss(L.fade[0],L.fade[1],fr)
            if fd<=0 or (L.shape=='full' and o>=1): break
            lst.append(k-1); k-=1
        ent=[]
        for k in lst:
            lay=F.st[k+1].link.layer if (k+1) in lst else 0
            if lay>0: ent.insert(len(ent)-1,(k,0,lay)); ent.append((k,lay,99))
            else: ent.append((k,0,99))
        lst=ent; inl={k for k,_,_ in lst}
        fbo.use(); c.enable(moderngl.BLEND|moderngl.DEPTH_TEST); c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA); c.depth_func='<='; nS=len(lst)+(F.hud is not None)
        for si,(k,ja,jb) in enumerate(lst):
            s=F.st[k]; g=r.stage(s); T=F.rel(i,k); VT=V@T; m0=Va@F.rel(i0,k); m1=Vb@F.rel(i1,k)
            def slot(j):   # painter slots carved out of the depth range
                n=nS*8; a=1-(si*8+j+1)/n*2+0; # ndc z range [lo,hi]
                hi=1-2*(si*8+j)/n; lo=1-2*(si*8+j+1)/n; B=np.eye(4); B[2,2]=(hi-lo)/2; B[2,3]=(hi+lo)/2; return B
            vpb=Pj@VT; v0=mat(P0@m0); v1=mat(P0@m1)
            rel=1. if k==0 or s.link is None else (ss(s.link.relief[0],s.link.relief[1],frac(k)) if not callable(s.link.relief) else s.link.relief(t))
            geo=(s.W,s.H,1/s.F,1/s.D0); fade=1.; hole=-1
            ftx=1.
            if k+1<N and (k+1) in inl:
                ch=F.st[k+1]; L=ch.link; fr=frac(k+1); o=opn(k+1,fr); fade=1. if L.shape=='full' else 1-ss(L.fade[0],L.fade[1],fr); hole={'rect':0,'ell':1,'sdf':2,'full':3,'mask':4}[L.shape]; ftx=(1-o) if L.shape=='full' else 1.
            gr={a:ev(b,t) for a,b in s.grade.items()}; p=r.pS; pc=(0.,0.,0.,0.); pcs=.1
            if s.link is not None and s.link.layer>0 and (k-1) in inl and s.link.shape=='ell':   # a portal cut into a foreground layer: the child is only visible through it
                q=V@F.rel(i,k-1)@np.r_[s.reg[0],1]; 
                if q[2]<-1e-6: rr=frac(k)*r.w*.5*1.03; pc=((fx*q[0]/-q[2]*.5+.5)*r.w,(fx*asp*q[1]/-q[2]*.5+.5)*r.h,rr,rr); pcs=float(max(.02,s.link.soft))
            foc=ev(s.k.get('focus',None),t); ap=ev(s.k.get('ap',0.),t)*r.w/1920; dof=(float(ap),float(foc if foc else 1.),float(26*r.w/1920)) if foc else (0.,1.,0.)
            if foc: # focus given as stage distance -> camera depth along axis
                pass
            sc=ev(s.scan,t) if s.scan else (0,1,0,(1,1,1)); com=dict(V0=v0,V1=v1,geo=geo,relief=rel,res=(float(r.w),float(r.h)),dof=dof,time=t%600,nf=(.05,.16),scan=tuple(map(float,sc[:3]))+(0.,),scol=tuple(sc[3]))
            g0=(float(gr.get('exp',1.)),float(gr.get('con',1.)),float(gr.get('sat',1.)),0.); tint=tuple(map(float,gr.get('tint',(1,1,1))))
            r.U(p,**com,pc=pc,pcs=pcs,g0=g0,tint=tint,lift=tuple(map(float,gr.get('lift',(0,0,0)))),tex=0,dtex=1,hm=2,fm=3,dc0=4,dc1=5,ptex=0)
            pts=ev(s.pts,t) if s.pts else None; ma=1. if pts is None else pts.get('mesh',0.)
            if s.flow and 'fm' in g: g['fm'].use(3); fl=s.flow; am=ev(fl.get('amp',.004),t); r.U(p,ft={'water':1,'smoke':2}[fl.get('type','water')],fl=(*map(float,fl.get('dir',(0,-1))),float(am),float(fl.get('rate',.2))))
            else: r.U(p,ft=0)
            nd=0
            for d in s.decals:
                a,b=d.get('win',(-1,999))
                if t<a or t>b or nd>=2: continue
                rows=d['rows']; C,Rw=max(map(len,rows)),len(rows); H=homog(d['quad'],[(0,0),(1,0),(1,1),(0,1)]); r.decal(d['font'],rows).use(4+nd); pr=np.zeros(32,'f4'); n=0
                for y,row in enumerate(rows):
                    for x,chh in enumerate(row): pr[y*C+x]=np.clip((t-d['times'][n])/d.get('dur',.3),0,1) if n<len(d['times']) else 0; n+=1
                if not hasattr(r,'_dp'): r._dp=np.zeros(64,'f4'); r._dh=np.zeros((2,3,3),'f4'); r._dc=np.zeros((2,4),'f4'); r._dq=np.zeros((2,4),'f4')
                r._dp[nd*32:nd*32+32]=pr; r._dh[nd]=H.T; r._dc[nd]=(*np.array(ev(d.get('col',(1,1,1)),t),float),float(ev(d.get('a',1.),t))); r._dq[nd]=(C,Rw,{'paint':0,'mul':1,'add':2}[d.get('mode','paint')],d.get('pm',.8)); nd+=1
            if nd: r.U(p,dpr=r._dp.tobytes(),dh=r._dh.tobytes(),dcol=r._dc.tobytes(),dpar=r._dq.tobytes())
            hl=None
            if hole>=0:
                L=ch.link; hl=L.layers; r.U(p,hr=tuple(map(float,ch.hr)),hw=tuple(map(float,L.field)),ho=(o if L.shape!='sdf' else o*(1+ss(.45,.95,fr)),float(L.soft),float(L.nsc)),hrot=-math.radians(L.roll),hasp=s.asp)
                if L.shape=='sdf': r.gsdf(L.glyph[0],L.glyph[1],1024).use(2)
                if L.shape=='mask': r.poly(L.mask).use(2)
            tx=[T_ for T_ in s.texts if T_.t0<=t<T_.t1]
            for j in range(ja,min(s.n,jb)):
                tt,dtx,va,_,_=g['L'][j]; tt.use(0); dtx.use(1); hd={}
                if hole>=0:
                    if j<L.layer: hd=dict(hs=-1)
                    else: hd=dict(hs=hole if (hl is None or j in hl) else -1,hr=tuple(map(float,ch.hr)),hw=tuple(map(float,L.field)),ho=(o if L.shape!='sdf' else o*(1+ss(.45,.95,fr)),float(L.soft),float(L.nsc)))
                else: hd=dict(hs=-1)
                r.U(p,ft=0 if not (s.flow and 'fm' in g) or (j>0 and not s.flow.get('fg')) else {'water':1,'smoke':2}[s.flow.get('type','water')],hk=float(s.k.get('hdr',.86)),VP=mat(slot(j*2)@vpb),lyr=float(j),nd=nd if j==s.k.get('declayer',0) else 0,fade=fade*ma,margin=float(s.k.get('mg') or (.5 if s.link is not None and s.link.shape in ('full','ell','sdf') else .12)),**hd)
                if ma>0: va.render()
                if pts is not None and pts.get('amt',0)>0:
                    gx=pts.get('n',900); gy=int(gx/s.asp); r.U(r.pP,**com,VP=mat(slot(j*2)@vpb),dtex=1,ctex=0,grid=(gx,gy),g0=g0,tint=tint,scat=float(pts.get('scat',0)),amt=float(pts['amt']),psz=float(pts.get('sz',1.)*r.w*.55*s.W/gx),fade=fade)
                    if j==0 or True: r.vaP.render(moderngl.POINTS,vertices=gx*gy)
                if j==0:
                    for q in s.insets: r.inset(q,s,t,mat(slot(1)@vpb),v0,v1,dof,fade*ftx)
                for T_ in tx:
                    if T_.after==j: r.text(T_,s,t,mat(slot(j*2 if T_.dt else j*2+1)@vpb),v0,v1,geo,dof,fade*ftx,rel,g)
        if F.hud is not None:   # words that belong to the traveller, not to any one photograph
            for T_ in F.hud.texts:
                if T_.t0<=tw<T_.t1:
                    s=F.hud; n=nS*8; B=np.eye(4); lo,hi=1-2*(n-1)/n,1-2*(n-8)/n; B[2,2]=(hi-lo)/2; B[2,3]=(hi+lo)/2; f0=1/math.tan(math.radians(s.hfov/2)); Ph=Pj.copy(); Ph[0,0]=f0; Ph[1,1]=f0*asp; h0=Ph.copy(); h0[0,2]=h0[1,2]=0
                    r.text(T_,s,tw,mat(B@Ph),mat(h0),mat(h0),(s.W,s.H,1.,1.),(0.,1.,0.),1.,1.,g)
    def inset(r,q,s,t,VP,v0,v1,dof,fade):
        e=ev(q.get('exp',1.),t); a=ev(q.get('a',1.),t)*fade
        if e<=0 or a<=0: return
        if 'pts' not in q: 
            D=q.get('D'); q['pts']=np.array([s.P(u,v,D or s.dist(*np.mean(q['quad'],0)))*.999 for u,v in q['quad']]).astype('f4')
        r.thumb(q['src'],q.get('crop',(0,0,1,1)),q.get('res',1100)).use(0); m=np.array(q.get('tint',(1,1,1)))*e; r.U(r.pQ,VP=VP,V0=v0,V1=v1,q=q['pts'].tobytes(),tex=0,crop=q.get('uv',(0.,0.,1.,1.)),mul=tuple(map(float,m)),par=(float(a),float(q.get('edge',.06)),float(ev(q.get('sat',1.),t)),float(q.get('soft',0.))),res=(float(r.w),float(r.h)),dof=dof); r.va[r.pQ].render(moderngl.TRIANGLE_STRIP)
    def text(r,T,s,t,VP,v0,v1,geo,dof,fade,rel,g):
        p=r.pT; B=T.frame(s,t); r.U(p,VP=VP,V0=v0,V1=v1,geo=geo,dof=dof,res=(float(r.w),float(r.h)),ptex=0,fill=6,sd=7,time=t%600,nf=T.nf,rx=T.rx,wdir=T.wdir)
        L=np.array(T.light,float); L=L/np.linalg.norm(L); items=T.items(t)
        for it in items:
            if it['a']<=.003: continue
            f,chh=T.font,it['ch']; va=r.gmesh(f,chh)
            if va is None: continue
            G=np.eye(4); k=it['s']; G[:3,:3]=rot(*it['r'])@np.array([[it['sx'],T.shear,0],[0,1,0],[0,0,1]])*k; G[:3,3]=it['p']; M=B@G; a=it['a']*fade; col=np.array(it.get('col',T.col),float); gn=it['g']
            st=dict(M=mat(M),seed=float(it['i']*1.7),rev=float(it['rev']),dis=float(it['dis']),time=t%600)
            if T.shadow:
                for sh in T.shadow: # (dx,dy,dz em, soft, alpha[,plane-tilt])
                    GS=G.copy(); GS[:3,3]+=np.array(sh[:3]); r.gsdf(f,chh).use(7); r.U(p,**{**st,'M':mat(B@GS)},mode=1,col=(0.,0.,0.,a*sh[4]),gain=1.,L=(0.,0.,1.,1.),sp=(sh[3],-sh[3]*.6,0.,0.),pm=0.); r.soft()
            if T.reflect: # (water height y in em, ripple, alpha)
                y,rp,ra=T.reflect; GR=np.eye(4); GR[1,1]=-1; GR[1,3]=2*y; r.gsdf(f,chh).use(7); r.U(p,**{**st,'M':mat(B@GR@G)},mode=1,col=(*col,a*ra),gain=gn,L=(0.,0.,1.,1.),sp=(.03,0.,rp,0.),pm=T.pm); r.soft()
            if T.glow: r.gsdf(f,chh).use(7); gc=T.glowc if T.glowc is not None else col; r.U(p,**st,mode=1,col=(*map(float,gc),a*T.glow*it.get('gg',1.)),gain=gn,L=(0.,0.,1.,-1.),sp=(.5,-.02,0.,0.),pm=0.); r.soft()
            mode=0 
            if T.fill: r.thumb(*T.fill['src']).use(6) if isinstance(T.fill['src'],tuple) else r.thumb(T.fill['src']).use(6); mode=2; r.U(p,fmap=tuple(map(float,T.fill['map'](s,B,t))))
            if T.outline or it['blur']>0.02:
                r.gsdf(f,chh).use(7); r.U(p,**st,mode=1,col=(*col,a*(1-.35*it['blur'])),gain=gn,L=(0.,0.,1.,1.),sp=(max(.004,.25*it['blur']),-.1*it['blur'] if it['blur']>0 else 0.,0.,T.outline),pm=T.pm); r.soft()
            else:
                lz=(*map(float,L),T.amb); r.U(p,**st,mode=mode,col=(*col,a),side=tuple(T.side if T.side is not None else col*.3),gain=gn,L=lz,ext=float(T.ext),pm=T.pm)
                va.render()
        return
    # ---- full frame
    def frame(r,t,fps=24.,shutter=.5,nmin=4,nmax=14,look=None,raw=False):
        c=r.ctx; F=r.f; lk=F.lookat(t); asp=lk.get('ar',2.39); hh=int(round(r.w/asp/2))*2; hh=min(hh,r.h); y0=(r.h-hh)//2; clip=(0.5/r.w,(y0+.5)/r.h,1-.5/r.w,(y0+hh-.5)/r.h); sc=(0,y0,r.w,hh); dt=shutter/fps
        sp=F.speed(t)*r.w; N=int(min(nmax,max(nmin,math.ceil(sp*dt/ (14 if nmax>6 else 40))))); r.fa.use(); r.fa.scissor=None; r.fa.clear(0,0,0,0)
        rng=[((j+.5)/N-.5) for j in range(N)]
        for j,u in enumerate(rng):
            r.fb.scissor=sc; r.fb.clear(0,0,0,0,depth=1.); jx=((j*.7549+.5)%1)-.5; jy=((j*.5698+.5)%1)-.5; r.sub(t+u*dt,dt,(jx,jy),r.fb)
            r.fa.use(); r.fa.scissor=sc; c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func=(moderngl.ONE,moderngl.ONE); r.c0.use(0); r.c1.use(1); r.U(r.pA,a=0,b=1,w=1./N); r.va[r.pA].render(moderngl.TRIANGLE_STRIP)
        c.disable(moderngl.BLEND|moderngl.DEPTH_TEST); fr=int(t*fps)
        r.fm.use(); r.fm.scissor=None; r.fm.clear(); r.fm.scissor=sc; r.a0.use(0); r.a1.use(1); r.U(r.pM,a=0,b=1,res=(float(r.w),float(r.h)),seed=float(fr%64),ns=float(N),clip=clip); r.va[r.pM].render(moderngl.TRIANGLE_STRIP)
        src=r.m; pw,ph=r.w,r.h
        for n,(tx,fb,u,fu,a,b) in enumerate(r.bl): fb.use(); src.use(0); r.U(r.pD,a=0,px=(1./pw,1./ph),th=1.05 if n==0 else 0.); r.va[r.pD].render(moderngl.TRIANGLE_STRIP); src=tx; pw,ph=a,b
        up=r.bl[-1][0]
        for n in range(len(r.bl)-2,-1,-1): tx,fb,u,fu,a,b=r.bl[n]; fu.use(); up.use(0); tx.use(1); r.U(r.pU,a=0,c=1,px=(1.2/r.bl[n+1][4],1.2/r.bl[n+1][5]),k=lk.get('bspread',.85)); r.va[r.pU].render(moderngl.TRIANGLE_STRIP); up=u
        r.fo.use(); r.m.use(0); up.use(1); r.U(r.pF,a=0,bl=1,res=(float(r.w),float(r.h)),seed=float((fr*7.13)%97),bloom=lk.get('bloom',.09),ca=lk.get('ca',.012),grain=lk.get('grain',.055),vig=lk.get('vig',.35),expo=lk.get('exp',1.),con=lk.get('con',1.),sat=lk.get('sat',1.),shd=tuple(map(float,lk.get('shd',(0,0,0)))),hil=tuple(map(float,lk.get('hil',(0,0,0)))),flash=tuple(map(float,lk.get('flash',(0,0,0)))),clip=clip); r.va[r.pF].render(moderngl.TRIANGLE_STRIP)
        a=np.frombuffer(r.fo.read(components=3,alignment=1),'u1').reshape(r.h,r.w,3); return a[::-1]
def polymask(p,w,h,blur=6):
    m=np.zeros((h,w),'f4')
    for q in (p if isinstance(p[0][0],(tuple,list)) else [p]): cv2.fillPoly(m,[np.int32([[x*w,y*h] for x,y in q])],1.)
    return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def _speed(f,t):
    T0,_,_,De,_=f.P2 if (t>=f.TE and f.K2) else f.P1; q=t if t>=f.TE else f.tau(t); rt=1. if t>=f.TE else max(1e-3,abs(f.tau(t+.01)-f.tau(t-.01))/.02); a=int(np.clip((q-T0)*f.HZ,0,len(De)-1)); m=0.
    for j in (max(0,a-1),a,min(len(De)-1,a+1)):
        l=sim3.slog(De[j]); w=math.sqrt((l[2,1]-l[1,2])**2+(l[0,2]-l[2,0])**2+(l[1,0]-l[0,1])**2)/2; k=abs(np.trace(l[:3,:3]))/3; v=np.linalg.norm(l[:2,3])/2.2+abs(l[2,3])/5; m=max(m,(w*.9+k*.5+v)*f.HZ*rt)
    return m
def _lookat(f,t):
    d={}
    for a,b,k in f.look:
        if a<=t<b:
            for q,v in k.items(): d[q]=ev(v,t)
    return d
Film.speed=_speed; Film.lookat=_lookat
