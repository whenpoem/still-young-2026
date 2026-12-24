"""Collect the photographs the film really uses -> pv/sources.json (machine readable) and CREDITS.md."""
import os,sys,json,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/pv'); os.environ.setdefault('TAIL','0'); os.environ.setdefault('ACTS','act1,act2,act3,act4,act5,act6')
from urllib.parse import quote
import film; from common import F,CAP,CAPS,_M,_N
from render import clean
use=[]
for q in F.st:
    for n in [q.spec.get('src',q.name) if q.spec else q.name]+[i['src'] for i in getattr(q,'insets',[]) if isinstance(i,dict)]:
        if n not in use: use.append(n)
src={}
for n in use:
    if n in _N: m=_N[n]; src[n]=dict(page='https://images.nasa.gov/details/'+m['id'],file=m['thumb'],id=m['id'],date=m['date'],author=clean(m.get('by') or 'NASA'),licence='NASA 影像使用准则',desc=m['desc'][:400])
    else: m=_M[n]; a=re.split(r'[(\n]|, Berria',m['author'])[0].strip(); src[n]=dict(page='https://commons.wikimedia.org/wiki/'+quote(m['file'].replace(' ','_'),safe=':_()-,.'),file=m['url'].split('?')[0],date=re.sub(r'^Taken on ','',m['date']),author='未署名' if a.startswith('Unknown') else clean(a),licence=m['lic'].strip().replace('Public domain','公有领域'),desc=m['desc'][:400])
json.dump(src,open(R+'/pv/sources.json','w'),ensure_ascii=False,indent=1)
# captions are registered right after their scene, so the scene on screen names the photograph
at={}
for t0,t1,s,c in CAP:
    n=max((k for k in F.K if k[0]<=t1),key=lambda k:k[0])[1] if hasattr(F,'K') else None
    n=getattr(n,'name',None) or (F.st[n].name if isinstance(n,int) else None); at.setdefault(n,(t0,s))
for n in src:      # a scene the camera only looks into, without entering it
    if n not in at and n in CAPS: at[n]=CAPS[n]
L=['# 影像来源与授权','',f'全片使用 {len(src)} 张真实照片，逐张列出如下。所有照片都经过裁剪、调色、深度重建和文字叠加；没有任何画面由图像生成模型绘制。被遮挡的背景由 LaMa 补全，多数只在镜头侧移时短暂露出。','','其中一部分照片采用 CC BY-SA 4.0，该授权要求改编作品以相同方式共享，所以公开发布影片时，画面部分需要采用 CC BY-SA 4.0。音乐版权归老王乐队及其权利人所有，公开发布前需取得授权。','','| 片中时间 | 内容 | 拍摄者 | 授权 | 来源 |','|---|---|---|---|---|']
def ts(t): return f'{int(t//60)}:{t%60:04.1f}'
rows=[(at[n][0] if n in at else 1e9,n) for n in src]
for t,n in sorted(rows):
    m=src[n]; L.append(f"| {ts(t) if t<1e9 else '灯窗'} | {at[n][1].rstrip('。') if n in at else m['date']} | {m['author'].replace('|','/')} | {m['licence']} | [{'NASA' if n in _N else 'Wikimedia Commons'}]({m['page']}) |")
open(R+'/CREDITS.md','w').write('\n'.join(L)+'\n'); print(len(src),'photos;',sum(n in at for n in src),'captioned; missing:',[n for n in src if n not in at])
