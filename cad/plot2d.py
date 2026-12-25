import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
import numpy as np
def add(ax,g,fc='#88a',ec='k',a=.6,lw=.6):
    if g is None or g.is_empty: return
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon': continue
        v=[];c=[]
        for r in [q.exterior]+list(q.interiors):
            p=np.array(r.coords); v+=list(p); c+=[Path.MOVETO]+[Path.LINETO]*(len(p)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(v,c),fc=fc,ec=ec,alpha=a,lw=lw))
def fig(w=12,h=8,n=1,m=1): f,ax=plt.subplots(n,m,figsize=(w,h)); return f,ax
def done(f,ax,name,lim=None):
    for x in np.atleast_1d(ax).ravel():
        x.set_aspect('equal'); x.autoscale_view(); x.grid(alpha=.3)
    f.tight_layout(); f.savefig(name,dpi=110); plt.close(f)
