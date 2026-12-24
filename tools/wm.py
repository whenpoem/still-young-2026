"""Polite cached fetcher for Wikimedia Commons HTML pages (low rate, honours Retry-After)."""
import requests, time, os, hashlib, sys, json, re, fcntl
from urllib.parse import quote, unquote
from bs4 import BeautifulSoup as B
ROOT=os.environ.get('PV_WORK',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'media'))
C=ROOT+'/web/cache'; os.makedirs(C,exist_ok=True)
UA={'User-Agent':'KineticPV/1.0 (non-commercial art film; low-rate generic client)'}
GAP=float(os.environ.get('WM_GAP','3.0'))
def _slot(static=False):
    p=C+('/.slot_s' if static else '/.slot')
    with open(p,'a+') as f:
        fcntl.flock(f,fcntl.LOCK_EX); f.seek(0); s=f.read() or '0'
        w=float(s)+(0.2 if static else GAP)-time.time()
        if w>0: time.sleep(w)
        f.seek(0); f.truncate(); f.write(str(time.time()))
def get(url,binary=False,tries=8):
    k=C+'/'+hashlib.md5(url.encode()).hexdigest()
    if os.path.exists(k): return open(k,'rb').read() if binary else open(k,errors='ignore').read()
    b=1.5 if '/thumb/' in url else 6
    for i in range(tries):
        _slot('/thumb/' in url)
        try: r=requests.get(url,headers=UA,timeout=60)
        except Exception as e: time.sleep(b); continue
        if r.status_code==200:
            open(k,'wb').write(r.content); return r.content if binary else r.text
        if r.status_code==404: return b'' if binary else ''
        ra=r.headers.get('retry-after'); w=max(b,float(ra) if ra and ra.isdigit() else 0); time.sleep(w); b=min(b*1.7,60)
    print('FAIL',url,file=sys.stderr); return b'' if binary else ''
def gallery(html):
    s=B(html,'lxml'); o=[]
    for g in s.select('.gallerybox'):
        a=g.select_one('a[href*="/wiki/File:"]'); im=g.select_one('img')
        if a and im: o.append((unquote(a['href'].split('/wiki/')[1]),im.get('src'),g.get_text(' ',strip=True)[:300]))
    return o
def cat(name): return get('https://commons.wikimedia.org/wiki/'+quote(name.replace(' ','_'),safe=":/(),'"))
def subcats(html):
    s=B(html,'lxml'); return [unquote(a['href'].split('/wiki/')[1]) for a in s.select('#mw-subcategories a[href^="/wiki/Category:"]')]
def sheet(items,out,w=300,cols=6,maxn=48):
    """items: list of (label, url|path). build contact sheet"""
    from PIL import Image, ImageDraw
    import io
    ims=[]
    from concurrent.futures import ThreadPoolExecutor as T
    with T(3) as ex: list(ex.map(lambda x: None if os.path.exists(x[1]) else get(x[1],True),items[:maxn]))
    for lab,u in items[:maxn]:
        try:
            d=open(u,'rb').read() if os.path.exists(u) else get(u,True)
            im=Image.open(io.BytesIO(d)).convert('RGB'); im.thumbnail((w,w*0.75)); ims.append((lab,im))
        except Exception as e: print('x',lab[:60],e)
    rows=(len(ims)+cols-1)//cols; H=int(w*0.75)+16
    S=Image.new('RGB',(cols*w,rows*H),(20,20,20)); D=ImageDraw.Draw(S)
    for i,(l,im) in enumerate(ims):
        x,y=(i%cols)*w,(i//cols)*H; S.paste(im,(x+(w-im.width)//2,y)); D.text((x+3,y+H-14),l[:48].encode('ascii','replace').decode(),fill=(230,230,230))
    S.save(out,quality=85); print(out,len(ims),S.size)
