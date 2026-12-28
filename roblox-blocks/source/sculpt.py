"""Hand-placed cubes. Whole-number grid: x = character's left, front = -y, z up. Ranges are (low, high) with high excluded. x = 0 is the centre line."""
import vox
from math import floor
class Sc:
    def __init__(s,name,h=.2): s.name=name; s.h=h; s.G={}; s.piv={}; s.par={}
    def j(s,n,piv,parent=None): s.G.setdefault(n,{}); s.piv[n]=tuple(a*s.h for a in piv); s.par[n]=parent; s.cur=n; return s
    def at(s,n): s.cur=n; return s
    def put(s,m,cells):
        g=s.G[s.cur]
        for c in cells:
            if m is None: g.pop(c,None)
            else: g[c]=m
        return s
    def b(s,m,x,y,z,cut=0,sym=False):
        """box; a single number for x means -x..x; cut trims the edges by that many cubes"""
        x=(-x,x) if isinstance(x,int) else x; C=set()
        for i in range(*x):
            for j in range(*y):
                for k in range(*z):
                    d=sorted((min(i-x[0],x[1]-1-i),min(j-y[0],y[1]-1-j),min(k-z[0],z[1]-1-k)))
                    if cut and d[0]+d[1]<cut: continue
                    C.add((i,j,k)); sym and C.add((-1-i,j,k))
        return s.put(m,C)
    def s(s,m,x,y,z,cut=0): return s.b(m,x,y,z,cut,True)
    def el(s,m,c,r,sym=False,only=None):
        C=set()
        for i in range(int(c[0]-r[0])-1,int(c[0]+r[0])+2):
            for j in range(int(c[1]-r[1])-1,int(c[1]+r[1])+2):
                for k in range(int(c[2]-r[2])-1,int(c[2]+r[2])+2):
                    if sum(((a+.5-b)/q)**2 for a,b,q in zip((i,j,k),c,r))<=1 and(not only or only(i,j,k)): C.add((i,j,k)); sym and C.add((-1-i,j,k))
        return s.put(m,C)
    def line(s,m,ps,w=1,sym=False,w2=None):
        n=0; T=sum(max(abs(b-a) for a,b in zip(p,q)) for p,q in zip(ps,ps[1:])); w2=w if w2 is None else w2; C=set()
        for p,q in zip(ps,ps[1:]):
            k=int(max(abs(b-a) for a,b in zip(p,q)))
            for i in range(k+1):
                t=i/max(1,k); c=[a+(b-a)*t for a,b in zip(p,q)]; e=max(1,round(w+(w2-w)*min(1,(n+i)/max(1,T))))
                for a in range(e):
                    for b_ in range(e):
                        for d in range(e): u=tuple(floor(q-(e-1)/2+w_+.5) for q,w_ in zip(c,(a,b_,d))); C.add(u); sym and C.add((-1-u[0],u[1],u[2]))
            n+=k
        return s.put(m,C)
    def art(s,rows,pal,x,z,y,sym=True):
        """pixel art on a front face: rows run top to bottom from the centre line outwards; z = top row"""
        for r,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch in pal: s.put(pal[ch],{(x+i,y,z-r)}|({(-1-x-i,y,z-r)} if sym else set()))
        return s
    def glow(s,m,cells):
        """glowing cubes become their own part so they can use Neon"""
        c=s.cur; g=c+'Glow'
        if g not in s.G: s.G[g]={}; s.piv[g]=s.piv[c]; s.par[g]=c
        for q in cells: s.G[c].pop(q,None); s.G[g][q]=m
        return s
def paint(o,m,test,part=None):
    for p in([part] if part else [o.cur]):
        for c in o.G[p]:
            if test(*c): o.G[p][c]=m
def quadruped(o,m,leg=5,bw=4,by=(-6,7),bh=7,lw=3,foot=None,belly=None,chest=None,fl=None):
    """chunky body with thighs, shins and paws"""
    z=leg; o.j('Body',(0,0,z+bh//2)); o.b(m,bw,by,(z,z+bh),2)
    if belly: paint(o,belly,lambda x,y,k:k<z+2 and by[0]+1<y<by[1]-2)
    if chest: o.b(chest,bw-1,(by[0]-1,by[0]+2),(z,z+bh-1),1)
    for n,s in(('L',1),('R',-1)):
        for f,y in(('F',by[0]+1),('B',by[1]-lw-1)):
            x=(bw-lw,bw) if s>0 else (-bw,-bw+lw); o.j('Leg'+f+n,(s*(bw-lw/2),y+lw/2,z+2),'Body'); o.b(m,x,(y,y+lw),(1,z+2))
            if f=='B': X=(x[0],x[1]+1) if s>0 else (x[0]-1,x[1]); o.b(m,X,(y-1,y+lw+1),(z-1,z+bh-2),1)
            o.b(foot or m,x,(y-1,y+lw),(0,2 if foot else 1))
    return z
