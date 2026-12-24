"""Download the photographs listed in pv/sources.json into $PV_WORK/src (longest side: Commons 3840 px wide, NASA 4096 px)."""
import os,sys,io,json,time,requests
from urllib.parse import quote,unquote
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wm
Image.MAX_IMAGE_PIXELS=None
W=os.environ.get('PV_WORK',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'media')); os.makedirs(W+'/src',exist_ok=True)
Q=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../pv/sources.json')))
def nasa(m):
    a=requests.get('https://images-api.nasa.gov/asset/'+quote(m['id']),timeout=40).json()['collection']['items']; h=[x['href'] for x in a if x['href'].lower().endswith(('.jpg','.jpeg','.png'))]
    h=[x for x in h if '~orig' in x] or [x for x in h if '~large' in x] or h
    im=Image.open(io.BytesIO(requests.get(h[0].replace('http:','https:').replace(' ','%20'),timeout=180).content)).convert('RGB'); im.thumbnail((4096,4096),Image.LANCZOS); return im
def commons(m):
    """ask for a scaled rendition first (lighter on the server), fall back to the original when the photograph is smaller than that"""
    n=m['file'].rsplit('/',1)[1]
    for w in (3840,1920,0):
        d=wm.get(m['file'].replace('/commons/','/commons/thumb/')+f'/{w}px-{n}' if w else m['file'],True,tries=5)
        if len(d)>20000: im=Image.open(io.BytesIO(d)).convert('RGB'); return im if im.width<=3840 else im.resize((3840,round(im.height*3840/im.width)),Image.LANCZOS)
    raise RuntimeError('no rendition available')
for k in sys.argv[1:] or Q:
    p=f'{W}/src/{k}.jpg'
    if os.path.exists(p): continue
    try: im=nasa(Q[k]) if 'id' in Q[k] else commons(Q[k]); im.save(p,quality=95,subsampling=0); print(k,im.size,flush=True)
    except Exception as e: print(k,'FAILED',type(e).__name__,e,flush=True)
