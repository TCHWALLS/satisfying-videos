"""python auto_check.py  -- checks every machine against the block grid, and the demo factory's connections. Needs no Blender window."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auto_set import *; import itertools
from factory_layout import LAYOUT
bad=[]; free=0
for n,d in MS.items():
    o=Mac(n,d['cells']); d['fn'](o); o.done(); S={c:p for p in('Body','Trim','Glow') for c in o.G.get(p,{})}; ALL={c for g in o.G.values() for c in g}
    lo=[min(c[a] for c in ALL if c in S) for a in range(3)]
    if lo[2]!=0 and not n.startswith('Pipe') and n!='FishTrap': bad.append((n,'floats',lo[2]))
    for k,q,dr in o.ports:
        # a port sits in the middle of a cell side at the shared height
        a=[i for i in range(3) if dr[i]]; ax=a[0]; edge=(o.W,o.D,o.Z)[ax] if dr[ax]>0 else 0
        if k!='cable' and q[ax]!=edge: bad.append((n,k,'not on the edge',q))
        if ax!=2:
            t=q[1-ax]; hgt=q[2]%U
            if t%U!=8 or hgt!={'in':BELT,'out':BELT}.get(k,8): bad.append((n,k,'off the shared line',q))
        if k in('in','out'):
            t=q[1-ax]; inward=lambda i:(i if dr[ax]<0 else edge-1-i)
            for i,w,z in itertools.product(range(3),range(-5,5),range(8)):
                c=[0,0,q[2]+z]; c[ax]=inward(i); c[1-ax]=t+w
                hit=[p for p,g in o.G.items() if tuple(c) in g and p!='Glass']
                if hit and not(n=='ConveyorRamp'): bad.append((n,k,'blocked by',hit,c)); break
            else: free+=1
            top=[0,0,q[2]-1]; top[ax]=inward(0); top[1-ax]=t
            if not any(tuple(top) in g for g in o.G.values()): bad.append((n,k,'no belt under the port'))
    # moving parts: the space they sweep
    for p,a in o.anim.items():
        g=o.G[p]; pv=o.piv[p]; ext=[[min(c[i] for c in g),max(c[i] for c in g)+1] for i in range(3)]
        if 'spin' in a or 'swing' in a:
            ax='xyz'.index((a.get('spin') or a['swing'])[0]); u,v=[i for i in range(3) if i!=ax]; r=max(math.hypot(max(abs(c[u]-pv[u]),abs(c[u]+1-pv[u])),max(abs(c[v]-pv[v]),abs(c[v]+1-pv[v]))) for c in g)
            if 'spin' in a: ext[u]=[pv[u]-r,pv[u]+r]; ext[v]=[pv[v]-r,pv[v]+r]
        if 'slide' in a: ax='xyz'.index(a['slide'][0]); m=a['slide'][1]/H; ext[ax]=[ext[ax][0]+min(0,m),ext[ax][1]+max(0,m)]
        for i,e in enumerate((o.W,o.D,o.Z)):
            over=max(-ext[i][0],ext[i][1]-e)
            if over>.8 and p not in('Platform','Arms'):    # the lift rides up its shaft, the harvester reaches over the crops
                bad.append((n,p,'sweeps past its cells by %.2f studs'%(over*H),'xyz'[i]))
print('CHECK',len(MS),'machines,',free,'item doors clear'); [print(' ',*b) for b in bad]
# ---- the demo factory
def place(n,x,y,z,t):
    """cells taken and ports, in cells / cubes seen from the front"""
    W,D,Z=MS[n]['cells']; w,d=(D,W) if t%2 else(W,D); C=[(x+i,y+j,z+k) for i in range(w) for j in range(d) for k in range(Z)]; o=Mac(n,MS[n]['cells']); MS[n]['fn'](o); P=[]
    for k,q,dr in o.ports:
        a,b=q[0]-W*8,q[1]-D*8; u,v=dr[0],dr[1]
        for _ in range(t%4): a,b,u,v=-b,a,-v,u
        P.append((k,(a+(x+w/2)*16,b+(y+d/2)*16,q[2]+z*16),(u,v,dr[2])))
    return C,P
if LAYOUT:
    took={}; port={}; links=0; PAIR=dict(out='in',power='powerOut',liquid='liquid',liftAbove='liftBelow'); PAIR.update({b:a for a,b in PAIR.items()})
    for i,(n,*a) in enumerate(LAYOUT):
        C,P=place(n,*a)
        for c in C:
            if c in took: print('  OVERLAP',n,a,LAYOUT[took[c]],c)
            took[c]=i
        for k,q,d in P: port.setdefault(q,[]).append((k,d,i))
    lone=[]
    for q,L in port.items():
        ok=len(L)==2 and PAIR.get(L[0][0])==L[1][0] and all(a==-b for a,b in zip(L[0][1],L[1][1])); links+=ok
        if not ok: lone+=[(LAYOUT[i][:4],k) for k,d,i in L if k in('in','out','liquid')]
    print('FACTORY',len(LAYOUT),'machines',links,'connections; open ends:',lone)
