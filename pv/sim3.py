"""Camera path on Sim(3): rotation, position and characteristic scale are interpolated on one geodesic,
so a dive through nested worlds keeps a constant perceived zoom rate and needs no cut."""
import numpy as np
from scipy.linalg import logm, expm
def look(p, target, roll=0.):
    f=np.asarray(target,float)-p; f/=np.linalg.norm(f); up=np.array([0,1.,0])
    if abs(f@up)>.999: up=np.array([0,0,-1.])
    r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); a=np.radians(roll); r2=r*np.cos(a)+u*np.sin(a); u2=-r*np.sin(a)+u*np.cos(a)
    return np.stack([r2,u2,-f],1)
def S(R,p,s): M=np.eye(4); M[:3,:3]=R*s; M[:3,3]=p; return M
def split(M): s=np.cbrt(np.linalg.det(M[:3,:3])); return M[:3,:3]/s, M[:3,3], s
def log(M): return np.real(logm(M))
def slog(D):
    """vectorised log for near-identity (N,4,4)"""
    I=np.eye(4); X=D-I; X2=X@X; return X-X2/2+X2@X/3-X2@X2/4
def ease(kind,u):
    u=np.clip(u,0,1)
    if kind=='lin': return u
    if kind=='io': return u*u*(3-2*u)
    if kind=='io5': return u**3*(10-15*u+6*u*u)
    if kind=='in': return u**2.2
    if kind=='in4': return u**4
    if kind=='out': return 1-(1-u)**2.2
    if kind=='out4': return 1-(1-u)**4
    if kind=='soft': return .5*u+.5*u*u*(3-2*u)
    if kind=='softin': return .45*u+.55*u**2.4
    if kind=='softout': v=1-u; return 1-(.45*v+.55*v**2.4)
    raise KeyError(kind)
