"""Voxel kit. Turns the shapes drawn with kit.Ob into real cubes on one shared grid, with clean stepped shading.
Later shapes win over earlier ones, thin shapes stay at least one cube thick, and every model is mirrored exactly about x = 0."""
import bpy,math,zlib
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from PIL import Image
import kit
LV=6                                     # shade steps per colour
CALM=dict(fWhite=.25,snow=.35,Ice=.6,fDark=.5,fOrange=.5,water=.5,bone=.35,ink=0,chit=.4,cPurple=.5,petW=0,petY=.3,petR=.3,petP=.3,sk1=.3,sk2=.3,sk3=.3,sk4=.3,sk5=.3,paper=.4,dark=.4,steel=.6)                                  # 0 = perfectly flat colour, 1 = normal
HUE=dict(fOrange='f07a26',fDark='3c3650',fGrey='8f93ad',fWhite='f6f3ee',snow='cfe4f7',Ice='74c4f5',water='3d9bff',chit='5d4590',bone='efe4c6',grass='5fc23a',moss='63b03a',lfOak='4fb03a',lfPine='2a8058',petR='ee4444',petY='ffd02e',brass='e0a63a',leather='96552f',rope='d0a660',dark='34364a',steel='7785a0')                                   # colour overrides: brighter, cleaner than the pixel atlas
def rgb(h): return np.array([int(h[i:i+2],16) for i in(0,2,4)])/255
def punch(c,s=1.18):
    g=c.mean(); return np.clip(g+(c-g)*s,0,1)
def shades(name):
    c=punch(rgb(HUE.get(name,kit.MATS[name][0]))); k=kit.MATS[name][1]; f=[.62,.76,.89,1,1.1,1.22] if k!='glow' else [.9,.95,1,1.03,1.06,1.1]; cool=np.array([.93,.96,1.07]); warm=np.array([1.04,1.01,.95])
    return [np.clip(c*a*(cool if a<.9 else warm if a>1.05 else 1),0,1) for a in f]
def atlas(path):
    n=len(kit.NAMES); W=16; H=math.ceil(n*LV/ W/ 1); H=max(H,1); A=np.zeros((64,W*LV//LV*LV,3)); cols=16; rows=math.ceil(n/cols); A=np.zeros((rows,cols*LV,3))
    for i,m in enumerate(kit.NAMES): r,c=divmod(i,cols); A[r,c*LV:c*LV+LV]=shades(m)
    Image.fromarray((A*255).round().astype('uint8')).resize((cols*LV*8,rows*8),Image.NEAREST).save(path); return cols*LV,rows
def uvof(mi,s): r,c=divmod(mi,16); rows=math.ceil(len(kit.NAMES)/16); return ((c*LV+s+.5)/(16*LV),1-(r+.5)/rows)
class Rec:
    """mix-in: remember every primitive instead of meshing it"""
    def raw(s,mat,vs,fs=None,M=None,tile=False):
        import bmesh
        mat=getattr(s,'gold',None) or mat
        bm=bmesh.new(); M=M or kit.Matrix(); nv=[bm.verts.new(M@V(v)) for v in vs]
        if fs is None: bmesh.ops.convex_hull(bm,input=nv)
        else:
            for f in fs:
                g=list(dict.fromkeys(nv[i] for i in f))
                if len(g)>2:
                    try: bm.faces.new(g)
                    except ValueError: pass
        bmesh.ops.triangulate(bm,faces=bm.faces); bm.verts.index_update(); P=[v.co.copy() for v in bm.verts]; T=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); s.__dict__.setdefault('prims',{}).setdefault(s.cur,[]).append((mat,P,T)); s.__dict__.setdefault('seq',{}).setdefault(s.cur,[]).append(sum(map(len,s.prims.values()))); return s
D=V((.0131,.0217,1)).normalized()
def fill(P,T,h,thin=.5):
    """cubes covered by one shape"""
    P=np.array([tuple(p) for p in P]); lo=np.floor(P.min(0)/h-.5).astype(int); hi=np.ceil(P.max(0)/h+.5).astype(int); t=BVHTree.FromPolygons([V(p) for p in P],T); out=set(); diag=h*thin
    for x in range(lo[0],hi[0]+1):
        for y in range(lo[1],hi[1]+1):
            o=V(((x+.5)*h,(y+.5)*h,(lo[2]-1)*h)); zs=[]; q=o.copy()
            for _ in range(40):
                hit=t.ray_cast(q,D)
                if hit[0] is None: break
                zs.append(hit[0].z); q=hit[0]+D*1e-4
            for z in range(lo[2],hi[2]+1):
                c=(z+.5)*h
                if sum(a<c for a in zs)%2: out.add((x,y,z)); continue
                n=t.find_nearest(V((o.x,o.y,c)),diag)
                if n[0] is not None and max(abs(n[0][i]-(o.x,o.y,c)[i]) for i in range(3))<=h*.5*thin*1.0: out.add((x,y,z))
    # a rod or string thinner than a cube: draw it as a line of cubes along its length
    m=P.mean(0); U=np.linalg.svd(P-m,full_matrices=False)[2]; Q=(P-m)@U.T; e=Q.max(0)-Q.min(0)
    if e[1]<h*.75 and e[2]<h*.75 and e[0]>h:
        c=m+((Q.max(0)+Q.min(0))/2)[1:]@U[1:]; n=int(e[0]/h*3)+2
        for i in range(n): out.add(tuple(np.floor((c+U[0]*(Q[:,0].min()+e[0]*(.5+i*(n-1)/(n-1))/n))/h+1e-4).astype(int).tolist()))
    if not out: c=(P.min(0)+P.max(0))/2; out={tuple(np.floor(c/h).astype(int))}
    return out
def build(o,h,thin=.62,fills=None):
    """{part: {(x,y,z): material}}"""
    R={}; o.late={}
    for part,L in o.prims.items():
        g={}; W=o.late[part]={}
        for (mat,P,T),q in zip(L,o.seq[part]):
            mx=sum(p[0] for p in P)/len(P); pair=mat.startswith('eye') and abs(mx)>h*.6
            for c in fill(P,T,h,thin):
                if pair and c[0] in(-1,0): continue       # two eyes never melt into one bar
                g[c]=mat; W[c]=q
        R[part]=g
    for part in list(R):
        if part.endswith('Glow') and part[:-4] in R:
            for c,m in list(R[part[:-4]].items()):
                if c in R[part] and m in('ink','petW') and o.late.get(part[:-4],{}).get(c,0)>o.late[part].get(c,0): del R[part][c]
    return R
def sh(c,mat,g,seed,zr):
    """stepped shade: light from above, dark underneath, small clustered variation"""
    x,y,z=c; k=kit.MATS[mat][1]; up=(x,y,z+1) in g; t=(z-zr[0])/max(1,zr[1]-zr[0]); q=2.35+1.0*t+(.55 if not up else 0)
    r=(zlib.crc32(b'%d,%d,%d,%d'%(abs(2*x+1)//2,y,z,seed))%1000)/1000; r2=(zlib.crc32(b'%d,%d,%d,%d'%((abs(2*x+1)//2)//2,y//2,z//2,seed+7))%1000)/1000
    if k=='grain': r2=(zlib.crc32(b'%d,%d,%d'%(abs(2*x+1)//2,y,seed+3))%1000)/1000
    w=CALM.get(mat,1.); q=2.6+.7*t+(.45 if not up else 0)+((r2-.5)*(1.5 if k in('leaf','grain','brick') else .7)+(.6 if r>.95 else -.6 if r<.04 else 0))*w
    return int(min(LV-1,max(0,round(q))))
F=[((1,0,0),1,2),((-1,0,0),1,2),((0,1,0),2,0),((0,-1,0),2,0),((0,0,1),0,1),((0,0,-1),0,1)]
def mesh(name,g,h,piv=(0,0,0),flip=True,zr=None,hide=None):
    """greedy-merged cube mesh; hide = cubes of neighbours fixed to this part"""
    if not g: return None
    seed=zlib.crc32(name.encode())%9999; zs=[c[2] for c in g]; zr=zr or(min(zs),max(zs)); col={c:(kit.NAMES.index(m),sh(c,m,g,seed,zr)) for c,m in g.items()}; vs=[];fs=[];uv=[]; hide=hide or()
    for d,a,b in F:
        ax=[i for i in range(3) if d[i]][0]; pl={}
        for c,k in col.items():
            n=(c[0]+d[0],c[1]+d[1],c[2]+d[2])
            if n in g or n in hide: continue
            pl.setdefault(c[ax],{})[(c[a],c[b])]=k
        for lay,M in pl.items():
            while M:
                (u,v),k=min(M.items()); w=1
                while M.get((u+w,v))==k: w+=1
                e=1
                while all(M.get((u+i,v+e))==k for i in range(w)): e+=1
                for i in range(w):
                    for j in range(e): del M[(u+i,v+j)]
                p=lay+(1 if d[ax]>0 else 0); q=[]
                for i,j in((0,0),(w,0),(w,e),(0,e)): t=[0,0,0]; t[ax]=p; t[a]=u+i; t[b]=v+j; q.append(tuple(t))
                if d[ax]<0: q=q[::-1]
                fs.append(tuple(range(len(vs),len(vs)+4))); vs+=q; uv.append(uvof(*k))
    f=-1 if flip else 1; me=bpy.data.meshes.new(name); me.from_pydata([(f*(x*h-piv[0]),f*(y*h-piv[1]),z*h-piv[2]) for x,y,z in vs],[],fs); L=me.uv_layers.new(name='UVMap')
    for p,t in zip(me.polygons,uv):
        for i in p.loop_indices: L.data[i].uv=t
    me.validate(); return me

def split(R):
    """a cube belongs to one part only: glow beats glass beats moving parts beats the first (fixed) part"""
    L=list(R); rank=lambda p:3 if p.endswith('Glow') else 2 if p.endswith('Glass') else 0 if p==L[0] or p=='Body' else 1; own={}
    for p in sorted(L,key=rank,reverse=True):
        for c in list(R[p]):
            if c in own: del R[p][c]
            else: own[c]=p
    return R
def finish(o,R,h,piv,flip=True):
    """[(part, mesh, position)] in the same form as Ob.done()"""
    zs=[c[2] for g in R.values() for c in g]; out=[]
    for p,g in R.items():
        if not g: continue
        v=V(piv[p]); me=mesh(f'{o.name}_{p}',g,h,v,flip,(min(zs),max(zs))); tri(me); out.append((p,me,V((-v.x,-v.y,v.z)) if flip else v))
    return out
def tri(me):
    import bmesh
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b,faces=b.faces); b.to_mesh(me); b.free()
def span(o):
    P=[p for L in o.prims.values() for _,Q,_ in L for p in Q]; return [max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]
class Vox(Rec):
    """put in front of any Ob class: draws the same shapes, comes out as cubes"""
    cells=22; hmin=.06; hmax=.125; thin=.62; touch=None
    def size(s): return round(min(s.hmax,max(s.hmin,max(span(s))/s.cells)),4)
    def done(s):
        h=s.h=s.size(); R=split(build(s,h,s.thin)); s.touch and s.touch(R,h); return finish(s,R,h,s.piv)

class Creature(Vox):
    """bigger heads, crisp stamped eyes, legs that stay apart"""
    cells=26; hmin=.1; hmax=.45; big=1.25; angry=False
    def __init__(s,n): s.E=[]; super().__init__(n)
    def kids(s,p): L=[p]; [L.extend(s.kids(k)) for k,q in s.par.items() if q==p and k!=p]; return L
    def done(s):
        if 'Head' in s.piv and s.big!=1:
            K=s.kids('Head'); c=V(s.piv['Head']); f=lambda p:c+(V(p)-c)*s.big
            for k in K:
                s.prims[k]=[(m,[f(p) for p in P],T) for m,P,T in s.prims.get(k,[])]; s.piv[k]=f(s.piv[k])
            s.E=[(k,m,*((c.x+(x-c.x)*s.big,)+tuple(f((0,y,z)))[1:]),r*s.big,w) if k in K else (k,m,x,y,z,r,w) for k,m,x,y,z,r,w in s.E]
        lo=min(p[2] for L in s.prims.values() for _,P,_ in L for p in P)
        if -.6<lo<0:                                               # stand on the ground
            up=V((0,0,-lo)); s.prims={k:[(m,[p+up for p in P],T) for m,P,T in L] for k,L in s.prims.items()}; s.piv={k:V(p)+up for k,p in s.piv.items()}; s.E=[(k,m,x,y,z-lo,r,w) for k,m,x,y,z,r,w in s.E]
        h=s.h=s.size(); R=build(s,h,s.thin)
        for p in list(R):
            q=p[:-1]+'R'
            if p.startswith('Leg') and p.endswith('L') and q in R:
                for a,xs in((p,(0,-1)),(q,(0,-1))):
                    if len({c[0] for c in R[a]}-set(xs))>=2: R[a]={c:m for c,m in R[a].items() if c[0] not in xs}
        split(R)
        for k,m,x,y,z,r,w in s.E: s.stamp(R,h,k,m,x,y,z,r,w)
        return finish(s,R,h,s.piv)
    def stamp(s,R,h,k,m,x,y,z,r,w):
        g=R.setdefault(k,{}); n=max(2,round(r*2/h)); t=n+(1 if n>2 or m=='ink' and n==2 and r*2.4/h>2.2 else 0); x0=max(1,round(abs(x)/h-n/2)); z0=round(z/h-t/2); Y=y/h; gl=m.startswith('eye'); G=k+'Glow'
        L=[c for c in g if c[0]>=0 and (c[0],c[1]-1,c[2]) not in g]
        at={}
        for i in range(n):
            for j in range(t):
                a,b=x0+i,z0+j; C=[c for c in L if c[0]==a and c[2]==b]
                at[i,j]=min((c[1] for c in C),key=lambda q:abs(q-Y)) if C else None
        ok=[q for q in at.values() if q is not None]; f=min(ok) if ok else round(Y)
        for i in range(n):
            for j in range(t):
                q=at[i,j]; q=f if q is None or q>f+2 else q
                mat=m
                if not gl and w and n>=2 and i==n-1 and j==t-1: mat='petW'
                if gl and s.angry and i==0 and j==t-1: mat='ink'
                for sx in(1,-1):
                    a=x0+i if sx>0 else -1-x0-i; c=(a,q,z0+j)
                    if gl and mat==m:
                        if G not in R: R[G]={}; s.piv[G]=V(s.piv[k]); s.par[G]=k; s.gm.setdefault(G,m)
                        g.pop(c,None); R[G][c]=m
                    else: g[c]=mat; G in R and R[G].pop(c,None)

def sculpted(f,name,like):
    """run a hand sculpt (sculpt.Sc) and size it like the original model"""
    from sculpt import Sc
    o=Sc(name,1.); f(o); C=[c for g in o.G.values() for c in g]; lo=[min(c[i] for c in C) for i in range(3)]; e=[max(c[i] for c in C)+1-lo[i] for i in range(3)]
    h=(like[0]*like[1]*like[2]/(e[0]*e[1]*e[2]))**(1/3)*.5+max(like)/max(e)*.5; o.h=h; o.piv={k:V((p[0]*h,p[1]*h,(p[2]-lo[2])*h)) for k,p in o.piv.items()}; o.G={k:{(x,y,z-lo[2]):m for (x,y,z),m in g.items()} for k,g in o.G.items()}
    o.gm={k:next(iter(g.values())) for k,g in o.G.items() if k.endswith('Glow') and g}; R={k:dict(g) for k,g in o.G.items()}; split(R); o.done=lambda:finish(o,R,h,o.piv); return o
