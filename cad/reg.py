"""Registry of printed parts and bought parts. A part = solid in PRINT pose + list of placements into the machine at rest."""
from solid import *
PARTS={}   # name -> dict(solid, place=[(group,3x4)], color, note, print_n)
STEEL={}   # name -> dict(d, len, place=[(group,3x4)])   axis = local z, starting at 0
COL=dict(frame='#efe6cf',yellow='#ffc91f',blue='#2456e6',red='#e63b16',dark='#2b2a27',grey='#2b2a27',white='#efe6cf',green='#2456e6')          # five filaments: cream, yellow, blue, red, black
def part(name,solid,place,color='frame',extra=0,note='',layer=.2,infill=None,brim=False):
    assert solid.status()==m3.Error.NoError,(name,solid.status()); assert not solid.is_empty(),name
    nb=len(solid.decompose())
    if nb!=1: print('WARNING',name,'is',nb,'separate bodies')
    z=solid.bounding_box()[2]
    if abs(z)>.02: solid=solid.translate((0,0,-z)); place=[(g,comp(F,tr(0,0,z))) for g,F in place]
    PARTS[name]=dict(solid=solid,place=place,color=COL.get(color,color),n=len(place)+extra,note=note,infill=infill,brim=brim)
def steel(name,d,length,place): STEEL[name]=dict(d=d,len=length,place=place)
AX_X=frame((0,1,0),(0,0,1),(1,0,0))      # local z -> machine x
AX_Y=frame((0,0,1),(1,0,0),(0,1,0))      # local z -> machine y
def at(F,x=0,y=0,z=0): G=F.copy(); G[:,3]+=[x,y,z]; return G
