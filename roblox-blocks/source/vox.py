"""Voxel kit. Turns the shapes drawn with kit.Ob into real cubes on one shared grid, with clean stepped shading.
Later shapes win over earlier ones, thin shapes stay at least one cube thick, and every model is mirrored exactly about x = 0."""
import bpy,math,zlib
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from PIL import Image
import kit
LV=6                                     # shade steps per colour
CALM={}                                  # 0 = perfectly flat colour, 1 = normal
HUE={}                                   # colour overrides: brighter, cleaner than the pixel atlas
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
        bm=bmesh.new(); M=M or kit.Matrix(); nv=[bm.verts.new(M@V(v)) for v in vs]
        if fs is None: bmesh.ops.convex_hull(bm,input=nv)
        else:
            for f in fs:
                g=list(dict.fromkeys(nv[i] for i in f))
                if len(g)>2:
                    try: bm.faces.new(g)
                    except ValueError: pass
        bmesh.ops.triangulate(bm,faces=bm.faces); bm.verts.index_update(); P=[v.co.copy() for v in bm.verts]; T=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); s.__dict__.setdefault('prims',{}).setdefault(s.cur,[]).append((mat,P,T)); return s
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
    if not out: c=(P.min(0)+P.max(0))/2; out={tuple(np.floor(c/h).astype(int))}
    return out
def build(o,h,thin=.62,fills=None):
    """{part: {(x,y,z): material}}"""
    R={}
    for part,L in o.prims.items():
        g={}
        for mat,P,T in L:
            for c in fill(P,T,h,thin): g[c]=mat
        R[part]=g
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
