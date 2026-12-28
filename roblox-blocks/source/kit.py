"""Modelling kit: primitives in studs, z up, front = -y. All objects share one pixel-texture atlas."""
import bpy,bmesh,math,random,zlib
import numpy as np
from mathutils import Vector as V,Matrix,Euler
from PIL import Image
from textures import ramp,noise,q,X,Y
from catalog import WOODS,STONES,METALS,COLORS,GEMS
MATS={}
def mt(n,c,k='noise'): MATS[n]=(c,k)
def shade(h,f): return ''.join('%02x'%int(max(0,min(255,int(h[i:i+2],16)*f))) for i in(0,2,4))
for w,c in WOODS.items(): mt(w,c,'grain'); mt(w+'D',shade(c,.66),'grain'); mt(w+'L',shade(c,1.22),'grain')
for m,c in STONES.items(): mt(m,c,'noise')
for m,(c,_,_) in METALS.items(): mt(m,c,'metal')
for m,c in GEMS.items(): mt(m,c,'gem')
for m,c in COLORS.items(): mt('c'+m,shade(c,.9),'cloth')
for n,c in dict(lfOak='5fa53c',lfPine='2f6e4a',lfPalm='86b83e',lfJungle='3f9a35',lfAsh='8a5a48',lfBlight='8a8f35',lfRadiant='f2a7b5',lfCap='4a78d8',grass='6cb544',fern='3f8f4c',moss='6f9a3f',kelp='2f7f66',cactus='4f9a55',petY='f7cf3c',petR='e2504e',petW='f3efe4',petB='7fa8f0',petP='b77ae0',coral='f2785f').items(): mt(n,c,'leaf')
for n,c in dict(fire='ff9a2e',flame='ffd95a',frost='8fe6ff',ooze='b5d13a',rad='ffc3dd',cap='6fc4ff',lava='ff5a1e',magic='a673ff',mint='7dffc4').items(): mt(n,c,'glow')
for n,c in dict(dark='2f3038',steel='6d7480',brass='c99a45',brick='a8583f',crypt='4d6a7a',temple='3f8a78',bone='e6dcc0',rope='c2a26a',web='dfe2ea',leather='8a5636',paper='efe3c2',glass='cfeaf2',water='4f9be0',honey='eba52c',clay='b8694f',dirt='85593d',snow='e6eff7',ash='57525c',pump='e58a2b',egg='d9cfae',wax='f2e6c4',ink='2b2440').items(): mt(n,c,'metal' if n in('dark','steel','brass') else 'brick' if n in('brick','crypt','temple') else 'noise')
G=12; NAMES=list(MATS); assert len(NAMES)<=G*G,len(NAMES)
def atlas(path):
    A=np.zeros((G*32,G*32,3))
    for i,n in enumerate(NAMES):
        c,k=MATS[n]; r=np.random.default_rng(zlib.crc32(n.encode())); b=noise(r)
        if k=='grain': t=.36+.2*noise(r,(4,),(1,))+.17*np.sin(Y*1.6+4*noise(r,(4,),(1,)))+.1*r.random(32)[:,None]
        elif k=='metal': t=.42+.2*b+.12*r.random(32)[:,None]
        elif k=='cloth': t=.42+.16*((X//2+Y//2)%2)+.16*b
        elif k=='leaf': t=.12+.75*noise(r,(8,16),(1,.8))
        elif k=='glow': t=.55+.4*b
        elif k=='gem': t=.3+.6*(((X+2*Y)//7*5)%6)/6
        elif k=='brick': t=.35+.3*b; t[Y%8==0]=.05; t[((X+(Y//8%2)*8)%16==0)]=.05
        else: t=.25+.5*b
        gy,gx=divmod(i,G); A[gy*32:gy*32+32,gx*32:gx*32+32]=q(t,ramp(c))
    Image.fromarray((np.clip(A,0,1)*255).astype('uint8')).resize((G*64,G*64),Image.NEAREST).save(path,optimize=True)
class Ob:
    def __init__(s,name): s.name=name; s.parts={}; s.piv={}; s.rn=random.Random(name); s.main()
    def part(s,n,piv=(0,0,0)):
        if n not in s.parts:
            bm=bmesh.new(); bm.loops.layers.uv.new('UVMap'); s.parts[n]=bm; s.piv[n]=V(piv)
        s.cur=n; return s
    def main(s): return s.part('Body')
    def raw(s,mat,vs,fs=None,M=None,tile=False):
        bm=s.parts[s.cur]; uv=bm.loops.layers.uv.active; M=M or Matrix(); vs=[V(v) for v in vs]
        nv=[bm.verts.new(M@v) for v in vs]; L=dict(zip(nv,vs))
        if fs is None: bmesh.ops.convex_hull(bm,input=nv)
        else:
            for f in fs:
                g=list(dict.fromkeys(nv[i] for i in f))
                if len(g)>2: 
                    try: bm.faces.new(g)
                    except ValueError: pass
        fa={f for v in nv for f in v.link_faces}
        for v in nv:
            if not v.link_faces: bm.verts.remove(v); L.pop(v)
        lo=[min(v[i] for v in vs) for i in range(3)]; hi=[max(v[i] for v in vs) for i in range(3)]; ex=[max(1e-4,b-a) for a,b in zip(lo,hi)]
        sl=[s.rn.random() for _ in range(3)]
        gy,gx=divmod(NAMES.index(mat),G)
        for f in fa:
            p=[L[l.vert] for l in f.loops]; n=V()
            for i in range(len(p)): n+=p[i].cross(p[(i+1)%len(p)])
            ax=max(range(3),key=lambda i:abs(n[i])); a,b=[i for i in range(3) if i!=ax]
            if not tile and MATS[mat][1]!='brick' and ex[b]>ex[a]: a,b=b,a
            for l,pt in zip(f.loops,p):
                if tile: l[uv].uv=((pt[a]+2)/4,(pt[b]+(2 if ax==2 else 0))/4); continue
                c=[]
                for i in(a,b): sc=max(4,ex[i]); c.append(.03+.94*((pt[i]-lo[i])/sc+sl[i]*(1-ex[i]/sc)))
                l[uv].uv=((gx+c[0])/G,1-(gy+1-c[1])/G)
        return s
    def T(s,p,r=(0,0,0)): return Matrix.Translation(V(p))@Euler([math.radians(a) for a in r]).to_matrix().to_4x4()
    def b(s,mat,p,z,r=(0,0,0),ch=None):
        """box: p = bottom centre, z = size, r = degrees about its centre"""
        h=[a/2 for a in z]; m=min(z); ch=(.07 if m>=.4 else .03 if m>.2 else 0) if ch is None else ch; g=[(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
        vs=[[k[i]*h[i] for i in range(3)] for k in g] if not ch else [[k[i]*(h[i]-(0 if i==ax else ch)) for i in range(3)] for k in g for ax in range(3)]
        return s.raw(mat,vs,None,s.T((p[0],p[1],p[2]+h[2]),r))
    def lathe(s,mat,p,pr,n=8,r=(0,0,0),sx=1,sy=1):
        """revolve profile [(radius,z)...] about z"""
        vs=[(a*math.cos(i*math.tau/n+math.pi/n)*sx,a*math.sin(i*math.tau/n+math.pi/n)*sy,z) for a,z in pr for i in range(n)]
        fs=[(k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i) for k in range(len(pr)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(len(vs)-n,len(vs)))]
        keep={} ; idx=[]
        for i,v in enumerate(vs): idx.append(keep.setdefault(tuple(round(a,5) for a in v),i))
        return s.raw(mat,vs,[tuple(idx[i] for i in f) for f in fs],s.T(p,r))
    def c(s,mat,p,rad,h,r2=None,n=8,r=(0,0,0)): return s.lathe(mat,p,[(rad,0),(rad if r2 is None else r2,h)],n,r)
    def ball(s,mat,p,rad,z=None,d=1):
        t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=d,radius=1); t.verts.index_update(); z=z or(rad,)*3
        vs=[(v.co.x*z[0],v.co.y*z[1],v.co.z*z[2]) for v in t.verts]; fs=[[v.index for v in f.verts] for f in t.faces]; t.free(); return s.raw(mat,vs,fs,s.T(p,(0,0,s.rn.random()*90)))
    def beam(s,mat,a,e,w,w2=None,n=4):
        a,e=V(a),V(e); d=e-a; M=Matrix.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); w2=w if w2 is None else w2; k=.5/math.cos(math.pi/n)
        vs=[(t*k*math.cos(i*math.tau/n+math.pi/n),t*k*math.sin(i*math.tau/n+math.pi/n),z) for t,z in((w,0),(max(w2,.001),d.length)) for i in range(n)]
        return s.raw(mat,vs,None,M)
    def path(s,mat,ps,w,w2=None,n=5):
        w2=w if w2 is None else w2; k=len(ps)-1
        for i in range(k): s.beam(mat,ps[i],V(ps[i+1])+(V(ps[i+1])-V(ps[i]))*.04,w+(w2-w)*i/k,w+(w2-w)*(i+1)/k,n)
        return s
    def ring(s,mat,p,R,t,r=(0,0,0),n=10,m=5):
        vs=[((R+t*math.cos(j*math.tau/m))*math.cos((i+.5)*math.tau/n),(R+t*math.cos(j*math.tau/m))*math.sin((i+.5)*math.tau/n),t*math.sin(j*math.tau/m)) for i in range(n) for j in range(m)]
        return s.raw(mat,vs,[(i*m+j,(i+1)%n*m+j,(i+1)%n*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)],s.T(p,r))
    def leaf(s,mat,a,e,w,t=.06,up=(0,0,1)):
        """flat pointed blade from a to e"""
        a,e=V(a),V(e); d=e-a; x=d.cross(V(up)); x=x.normalized() if x.length>1e-3 else V((1,0,0)); nn=x.cross(d).normalized()*t; m=a+d*.45
        return s.raw(mat,[a+nn*.5,a-nn*.5,e,m+x*w/2,m-x*w/2,m+nn,m-nn])
    def done(s):
        out=[]
        for n,bm in s.parts.items():
            if not bm.faces: continue
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=bm.faces)
            for v in bm.verts: v.co-=s.piv[n]; v.co.x*=-1; v.co.y*=-1     # turn so the front is -Z in Roblox
            me=bpy.data.meshes.new(f'{s.name}_{n}'); bm.to_mesh(me); bm.free(); p=s.piv[n]; out.append((n,me,V((-p.x,-p.y,p.z))))
        return out
REG={}
def R(name,cat,anchor='floor',light=None,**k):
    def d(fn): assert name not in REG,name; REG[name]=(cat,anchor,light,fn,k); return fn
    return d
