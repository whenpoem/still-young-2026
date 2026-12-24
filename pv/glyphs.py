"""Glyph geometry: outlines -> triangulated, extrudable meshes, plus signed distance fields for soft light, shadow and reflection."""
import freetype, numpy as np, mapbox_earcut as earcut, hashlib, os
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from scipy.ndimage import distance_transform_edt as edt
W=os.environ.get('PV_WORK',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'media')); N='/usr/share/fonts/opentype/noto/'; G=W+'/fonts/'
import glob
def _g(k): return sorted(glob.glob(G+k+'*'))[0]
FONTS={'serifX':(N+'NotoSerifCJK-Black.ttc',2),'serifB':(N+'NotoSerifCJK-Bold.ttc',2),'serifM':(N+'NotoSerifCJK-Medium.ttc',2),'serifR':(N+'NotoSerifCJK-Regular.ttc',2),
 'serifL':(N+'NotoSerifCJK-Light.ttc',2),'serifXL':(N+'NotoSerifCJK-ExtraLight.ttc',2),'sansX':(N+'NotoSansCJK-Black.ttc',2),'sansB':(N+'NotoSansCJK-Bold.ttc',2),
 'sansM':(N+'NotoSansCJK-Medium.ttc',2),'sansR':(N+'NotoSansCJK-Regular.ttc',2),'sansL':(N+'NotoSansCJK-Light.ttc',2),'sansT':(N+'NotoSansCJK-Thin.ttc',2)}
for k,p in dict(brush='MaShanZheng',run='ZhiMangXing',grass='LiuJianMaoCao',long='LongCang',kai='LXGWWenKaiTC',wei='ZCOOLXiaoWei',cool='ZCOOLQingKe',marker='LXGWMarker',lub='WDXLLubri').items():
    try: FONTS[k]=(_g(p),0)
    except IndexError: pass
_faces={}
def face(f):
    if f not in _faces: p,i=FONTS[f]; _faces[f]=freetype.Face(p,index=i); _faces[f].set_char_size(1000*64)
    return _faces[f]
def outline(f,ch,tol=10):
    fc=face(f); fc.load_char(ch,freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_NO_BITMAP); o=fc.glyph.outline; rings=[];cur=[]
    def mv(a,_):
        if cur: rings.append(cur[:]); cur.clear()
        cur.append((a.x,a.y))
    def ln(a,_): cur.append((a.x,a.y))
    def q(c,a,_):
        x0,y0=cur[-1]
        for i in range(1,tol+1): t=i/tol; cur.append(((1-t)**2*x0+2*t*(1-t)*c.x+t*t*a.x,(1-t)**2*y0+2*t*(1-t)*c.y+t*t*a.y))
    def cb(c,d,a,_):
        x0,y0=cur[-1]
        for i in range(1,tol+1): t=i/tol; m=1-t; cur.append((m**3*x0+3*m*m*t*c.x+3*m*t*t*d.x+t**3*a.x,m**3*y0+3*m*m*t*c.y+3*m*t*t*d.y+t**3*a.y))
    o.decompose(None,mv,ln,q,cb)
    if cur: rings.append(cur[:])
    return [np.array(r)/64000. for r in rings if len(r)>3], fc.glyph.advance.x/64000.
_cache={}
def glyph(f,ch):
    """returns dict(vb float32 [x,y,z,nx,ny,nz], adv, box); em-normalised, CJK cell centred on (0,0)"""
    if (f,ch) in _cache: return _cache[f,ch]
    rings,adv=outline(f,ch); 
    area=lambda r: .5*np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1])
    if not rings: _cache[f,ch]=dict(vb=None,adv=adv); return _cache[f,ch]
    s=np.sign(area(max(rings,key=lambda r:abs(area(r))))); P=[Polygon(r).buffer(0) for r in rings if np.sign(area(r))==s]; H=[Polygon(r).buffer(0) for r in rings if np.sign(area(r))!=s]
    g=unary_union(P); 
    if H: g=g.difference(unary_union(H))
    geoms=[x for x in (g.geoms if hasattr(g,'geoms') else [g]) if isinstance(x,Polygon) and x.area>1e-7]
    off=np.array([adv/2 if adv>.7 else adv/2, .38 if ord(ch)>0x2e80 else .35]); v=[]
    for p in geoms:
        rs=[np.array(p.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in p.interiors]; pts=np.concatenate(rs); ends=np.cumsum([len(r) for r in rs]).astype('u4')
        idx=earcut.triangulate_float64(pts,ends); f3=np.c_[pts[idx]-off,np.zeros(len(idx)),np.zeros((len(idx),2)),np.ones(len(idx))]; v.append(f3)
        for j,r in enumerate(rs):
            a=r-off;b=np.roll(r,-1,0)-off; e=b-a; n=np.c_[e[:,1],-e[:,0]]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            if (area(r)<0)!=(j>0): n=-n
            z=np.zeros(len(a)); q=lambda p,zz:np.c_[p,zz,n,z]
            v.append(np.stack([q(a,z),q(b,z),q(b,z-1),q(a,z),q(b,z-1),q(a,z-1)],1).reshape(-1,6))
    vb=np.concatenate(v).astype('f4'); _cache[f,ch]=dict(vb=vb,adv=adv,box=(vb[:,0].min(),vb[:,1].min(),vb[:,0].max(),vb[:,1].max()),geoms=geoms,off=off)
    return _cache[f,ch]
def raster(f,text_rows,px=256,pad=0.):
    """mono-spaced grid raster for decals -> uint8 HxW"""
    from PIL import Image,ImageDraw,ImageFont
    p,i=FONTS[f]; ft=ImageFont.truetype(p,px,index=i); R=len(text_rows);C=max(map(len,text_rows)); cell=int(px*(1+pad)); im=Image.new('L',(C*cell,R*cell)); d=ImageDraw.Draw(im)
    for r,row in enumerate(text_rows):
        for c,ch in enumerate(row): d.text(((c+.5)*cell,(r+.5)*cell),ch,font=ft,fill=255,anchor='mm')
    return np.array(im)
def sdf(f,ch,size=256,spread=.22):
    """field on cell [-.75,.75]^2, value .5 at edge"""
    os.makedirs(W+'/sdf',exist_ok=True); p=f"{W}/sdf/{f}_{ord(ch):x}_{size}.npy"
    if os.path.exists(p): return np.load(p)
    import cv2
    g=glyph(f,ch); up=4; n=size*up; im=np.zeros((n,n),'u1'); to=lambda r: np.int32(((r-g['off'])*[1,-1]/1.5+.5)*n*16)
    for q in g['geoms']: cv2.fillPoly(im,[to(np.array(q.exterior.coords))]+[to(np.array(i.coords)) for i in q.interiors],1,cv2.LINE_8,4)
    d=(edt(im)-edt(1-im))/n*1.5; d=d.reshape(size,up,size,up).mean((1,3)); a=(np.clip(d/spread*.5+.5,0,1)*255).astype('u1'); np.save(p,a); return a
