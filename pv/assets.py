"""Pre-build every photo asset of the listed acts."""
import sys,time
from film import F
sel=sys.argv[1:]
for s in F.st:
    import os,prep
    if any(c['m']=='bi' for c in s.spec.get('cuts',[])) and not os.path.exists(f"{prep.W}/matte/{s.spec.get('src',s.name)}.png"): print('wait',s.name,flush=True); continue
    if sel and s.name not in sel: continue
    t=time.time(); 
    try: s.load_meta(); print(s.name,s.n,s.px,round(time.time()-t,1),flush=True)
    except Exception as e: print('ERR',s.name,repr(e),flush=True)
print('ALL',flush=True)
