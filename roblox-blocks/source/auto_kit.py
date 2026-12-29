"""Grid kit for the automation set. 1 cube = 0.25 stud, 16 cubes = one 4-stud block, so machines share the block grid and texel size.
Cubes are whole numbers from the front-left-bottom corner seen from the front: x right, y back, z up."""
import vox,math,random
from mathutils import Vector as V
H=.25; U=16; TIERS=dict(Copper='Copper',Iron='Silver',Gold='Gold',Starfall='Starfall',Cinderite='Cinderite',Voidglass='Voidglass')
vox.CALM.update({k:.3 for k in('Copper','brick','kelp','petP','petR','petY','petB','crypt','Pine','PineL','Oak','OakL','Jungle','Stone','brass','pump','steel')})
BELT=6                       # belt surface, in cubes above the floor of a cell
MS={}
def M(name,cat,cells,desc,reach=0,**k):
    """secs = length of one job; such a machine only moves while it has work"""
    def d(fn): assert name not in MS,name; MS[name]=dict(cat=cat,cells=cells,desc=desc,reach=reach,fn=fn,**k); return fn
    return d
class Mac:
    def __init__(s,name,cells):
        s.name=name; s.W,s.D,s.Z=[c*U for c in cells]; s.cells=cells; s.G={'Body':{}}; s.piv={'Body':(s.W/2,s.D/2,0)}; s.par={}; s.anim={}; s.ports=[]; s.cur='Body'; s.rn=random.Random(name)
    def at(s,n='Body'): s.cur=n; s.G.setdefault(n,{}); s.piv.setdefault(n,s.piv['Body']); return s
    def mv(s,n,piv,**a): s.piv[n]=piv; s.at(n); a and s.anim.__setitem__(n,a); return s
    def put(s,m,C):
        n='Trim' if m=='TRIM' else s.cur; g=s.at(n).G[n] if m=='TRIM' else s.G[s.cur]; mm='Copper' if m=='TRIM' else m
        for c in C:
            if m is None: [q.pop(c,None) for q in (s.G['Body'],s.G.get('Trim',{}),s.G.get('Glass',{}),s.G.get('Glow',{}))]
            else:
                g[c]=mm
                if n in('Body','Trim'): s.G.get('Trim' if n=='Body' else 'Body',{}).pop(c,None)
        if m=='TRIM': s.cur=s.cur if n!='Trim' else s._c
        return s
    def b(s,m,x,y,z,cut=0):
        s._c=s.cur; C=[]
        for i in range(*x):
            for j in range(*y):
                for k in range(*z):
                    if cut:
                        d=sorted((min(i-x[0],x[1]-1-i),min(j-y[0],y[1]-1-j),min(k-z[0],z[1]-1-k)))
                        if d[0]+d[1]<cut: continue
                    C.append((i,j,k))
        return s.put(m,C)
    def cyl(s,m,ax,c,r,l,hole=0,if_=None):
        """round bar along an axis; c = centre on the two other axes (in x,y,z order), l = (from, to)"""
        s._c=s.cur; C=[]; R=int(r)+2
        for i in range(int(c[0])-R,int(c[0])+R):
            for j in range(int(c[1])-R,int(c[1])+R):
                d=math.hypot(i+.5-c[0],j+.5-c[1])
                if d<=r and d>=hole and(not if_ or if_(i+.5-c[0],j+.5-c[1])):
                    for k in range(*l): C.append({'x':(k,i,j),'y':(i,k,j),'z':(i,j,k)}[ax])
        return s.put(m,C)
    def ball(s,m,c,r,f=None):
        s._c=s.cur; r=(r,)*3 if not isinstance(r,tuple) else r
        return s.put(m,[(i,j,k) for i in range(int(c[0]-r[0])-1,int(c[0]+r[0])+2) for j in range(int(c[1]-r[1])-1,int(c[1]+r[1])+2) for k in range(int(c[2]-r[2])-1,int(c[2]+r[2])+2) if sum(((a+.5-b)/q)**2 for a,b,q in zip((i,j,k),c,r))<=1 and(not f or f(i,j,k))])
    def art(s,rows,pal,x,z,y):
        """pixel art on the front; z = top row"""
        s._c=s.cur
        for r,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch in pal: s.put(pal[ch],[(x+i,y,z-r)])
        return s
    # ---- shared look
    def base(s): s.at(); s.b('dark',(0,s.W),(0,s.D),(0,2)); return s.b('TRIM',(0,s.W),(0,s.D),(2,3))
    def bolts(s,m='brass',z=5,y=0): return [s.b(m,(x,x+1),(y,y+1),(z,z+1)) for x in(1,s.W-2)] and s
    def face(s,side,t,z,dep):
        """box on a side: t = range along the side, dep = range inward"""
        a,b=dep; return {'L':((a,b),t,z),'R':((s.W-b,s.W-a),t,z),'F':(t,(a,b),z),'B':(t,(s.D-b,s.D-a),z)}[side]
    def port(s,kind,side,cell=0,level=0,open_=False,through=False):
        """item door: opening 10 wide and 8 tall right above the belt line. blue = in, orange = out"""
        s.at(); o=cell*U+8; z=level*U; dr={'L':(-1,0,0),'R':(1,0,0),'F':(0,-1,0),'B':(0,1,0)}[side]; q={'L':(0,o,z+BELT),'R':(s.W,o,z+BELT),'F':(o,0,z+BELT),'B':(o,s.D,z+BELT)}[side]; s.ports.append((kind,q,dr))
        if open_: return s
        c='lfCap' if kind=='in' else 'pump'
        if through: s.b(c,*s.face(side,(o-6,o+6),(z+3,z+15),(0,2))); s.b(None,*s.face(side,(o-5,o+5),(z+6,z+14),(0,3))); s.b('cBlack',*s.face(side,(o-5,o+5),(z+3,z+6),(0,3))); return s
        s.b(c,*s.face(side,(o-6,o+6),(z+3,z+15),(0,2))); s.b(None,*s.face(side,(o-5,o+5),(z+6,z+14),(0,6))); s.b('cBlack',*s.face(side,(o-5,o+5),(z+3,z+6),(0,6))); s.b('ink',*s.face(side,(o-6,o+6),(z+5,z+15),(6,7)))
        for i in range(3): s.b('petY',*s.face(side,(o-1-i,o-i),(z+5,z+6),(2+i if kind=='out' else 4-i,)*1+((3+i) if kind=='out' else 5-i,))); s.b('petY',*s.face(side,(o+i,o+1+i),(z+5,z+6),(2+i if kind=='out' else 4-i,)*1+((3+i) if kind=='out' else 5-i,)))
        return s
    def plug(s,side,cell=0,level=0,out=False):
        s.at(); o=cell*U+8; z=level*U; dr={'L':(-1,0,0),'R':(1,0,0),'F':(0,-1,0),'B':(0,1,0)}[side]; q={'L':(0,o,z+8),'R':(s.W,o,z+8),'F':(o,0,z+8),'B':(o,s.D,z+8)}[side]; s.ports.append(('powerOut' if out else 'power',q,dr))
        s.b('petY',*s.face(side,(o-3,o+3),(z+5,z+11),(0,2))); s.b('ink',*s.face(side,(o-2,o+2),(z+6,z+10),(0,1))); [s.b('brass',*s.face(side,(o+a,o+a+1),(z+7,z+9),(0,1))) for a in(-2,1)]; return s
    def pipe(s,side,cell=0,level=0,kind='liquid'):
        """round pipe mouth in the middle of a cell face"""
        s.at(); o=cell*U+8; z=level*U+8; dr={'L':(-1,0,0),'R':(1,0,0),'F':(0,-1,0),'B':(0,1,0)}[side]; q={'L':(0,o,z),'R':(s.W,o,z),'F':(o,0,z),'B':(o,s.D,z)}[side]; s.ports.append((kind,q,dr)); ax='x' if side in'LR' else 'y'; s.b(None,*s.face(side,(o-6,o+6),(max(0,z-6),z+6),(0,1))); f=(0,2) if side in'LF' else ((s.W if side=='R' else s.D)-2,)*1+(s.W if side=='R' else s.D,)
        s.cyl('steel',ax,(o,z),5.6,f); return s.cyl('ink',ax,(o,z),3.2,f)
    def done(s):
        """[(part, mesh, position)] with the origin at the bottom centre of the footprint, front = -Z in Roblox"""
        ox,oy=s.W//2,s.D//2; R={k:{(x-ox,y-oy,z):m for (x,y,z),m in g.items()} for k,g in s.G.items() if g}; piv={k:V(((p[0]-ox)*H,(p[1]-oy)*H,p[2]*H)) for k,p in s.piv.items()}
        for k,g in R.items():
            if k not in s.anim:
                for x,y,z in g: assert -ox<=x<ox and -oy<=y<oy and 0<=z<s.Z,(s.name,k,'outside its cells',(x+ox,y+oy,z))
        # moving parts keep their own cubes and the fixed parts keep theirs, so nothing leaves a hole when it moves
        fix={k:g for k,g in R.items() if k not in s.anim}; s.R=vox.split(fix); s.R.update({k:dict(g) for k,g in R.items() if k in s.anim}); return vox.finish(s,R,H,piv)
