import sys, os, importlib
from common import *
ACTS=os.environ.get('ACTS','act1').split(',')
LAST=os.environ.get("LAST")
for a in ACTS: importlib.import_module(a)
def tail():
    s=F.st[-1]; t=F.K[-1][0]; cam(t+1.6,s,.7,.3,.3,ease='in')
if LAST:
    n=[s.name for s in F.st].index(LAST)+1; keep=set(id(s) for s in F.st[:n]); F.st=F.st[:n]; F.K=[k for k in F.K if id(k[1]) in keep]
if os.environ.get('TAIL','1')=='1': tail()
F.look=[(-5,400,dict(bloom=.085,grain=.05,vig=.40,ca=.010))]
if hasattr(F,'look_ar'): F.look.append((179.,241.,dict(ar=lambda t: float(F.look_ar(t)))))
F.look.append((348.2,400.,dict(exp=lambda t:1-ss(349.1,349.6,t))))
