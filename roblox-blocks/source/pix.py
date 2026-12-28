"""Voxel-style blocks: 16-pixel textures and grid-aligned relief (1 pixel = 0.25 stud)."""
import numpy as np,colorsys,zlib,random
from PIL import Image
N=16; Y,X=np.mgrid[0:N,0:N]
def pal(h):
    """dark -> light, 6 tones: shadows cooler, lights warmer, a bit more saturated than the base"""
    H,L,S=colorsys.rgb_to_hls(*[int(h[i:i+2],16)/255 for i in(0,2,4)]); S=min(1,S*1.2+.02 if S>.06 else S); o=[]
    cool=lambda t:(H+(.62-H)*t if .3<H<.95 else H-.02*t*8 if H>.1 else H)%1
    for i,d in enumerate((-.23,-.13,-.055,0,.065,.14)): o.append(colorsys.hls_to_rgb(cool((2-i)*.03) if i<2 else (H-.004*(i-3))%1,min(.985,max(.05,L+d*(.5+L*.6))),S))
    return np.array(o)
T=lambda v:np.full((N,N),v,int)
def cl(r,n,w=(1,3),h=(1,2),lo=-1,hi=1,t=None):
    """scatter n small rectangles that shift the tone"""
    t=T(3) if t is None else t.copy(); base=t.copy()
    for _ in range(n):
        a,b=r.integers(w[0],w[1]+1),r.integers(h[0],h[1]+1); x,y=r.integers(0,N,2); d=r.choice([k for k in range(lo,hi+1) if k])
        for i in range(a):
            for j in range(b): yy,xx=(y+j)%N,(x+i)%N; t[yy,xx]=base[yy,xx]+d
    return t
def bev(t,x,y,w,h,top=1,bot=-1):
    for i in range(w): t[y,(x+i)%N]+=top; t[y+h-1,(x+i)%N]+=bot
def brick(r,rough=False):
    t=T(1)
    for k in range(4):
        for x,w in(((0,7),(8,7)) if k%2==0 else((4,7),(12,7))):
            c=int(r.choice([2,3,3,3])); y=k*4
            for i in range(w):
                for j in range(3): t[y+j,(x+i)%N]=c+(1 if j==0 else 0)-(1 if j==2 else 0)+(r.random()<.1)-(r.random()<.08)
            if rough and r.random()<.75:
                a=int(r.integers(1,w-2))
                for j in range(3): t[y+j,(x+a)%N]=0; a=max(0,min(w-1,a+int(r.integers(-1,2))))
    return t
def moss(r,s,m):
    M=pal(m); s=s.copy(); d=[int(v) for v in np.clip(3+np.cumsum(r.integers(-2,3,N)),1,8)]
    for x in range(N):
        for y in range(d[x]): s[y,x]=M[3+(1 if y==0 else -1 if y==d[x]-1 else int(r.random()<.25))]
    for _ in range(5):
        x,y=r.integers(0,14),r.integers(7,14)
        for a,b,c in((0,0,4),(1,0,3),(0,1,3),(1,1,2)): s[y+b,x+a]=M[c]
    return s
SPOT=[(2,2),(9,1),(12,7),(4,8),(9,11),(1,13)]          # where ore clusters sit (pixels)
CLUS=[(0,0,2,2),(2,1,1,2),(1,2,1,1)]
def make(b):
    r=np.random.default_rng(zlib.crc32(b['name'].encode())); P=pal(b['color']); A=pal(b['accent']); v=b['variant']; m=b['material']; g=lambda t,p=P:p[np.clip(t,0,5)]
    top=bot=det=None
    if v=='Log':
        t=T(3)
        for x in range(N): t[:,x]=[1,3,4,3,2,3,4,2][x%8]
        for x in range(0,N,4): y=int(r.integers(0,N)); [t.__setitem__(((y+j)%N,x),3) for j in range(3)]
        for _ in range(9): x,y=r.integers(0,N,2); t[y,x]-=1; t[(y+1)%N,x]-=1
        s=g(t,pal(b['color'])*.86); d=np.maximum(abs(X-7.5),abs(Y-7.5)).astype(int); k=np.array([4,3,5,4,3,5,4,1])[d]; top=g(k); top[d==7]=s[0,0]*.9; bot=top
        if m=='Glowcap':
            for _ in range(5): x,y=r.integers(0,15,2); s[y:y+2,x:x+2]=pal('7fe3ff')[4]
    elif v=='Planks':
        t=T(3)
        for k in range(4):
            c=[3,2,3,4][(k+int(r.integers(4)))%4]; t[k*4:k*4+4]=c; t[k*4]=c+1; t[k*4+3]=0
            for _ in range(3): x,w=int(r.integers(0,N)),int(r.integers(2,6)); y=k*4+int(r.integers(1,3)); [t.__setitem__((y,(x+i)%N),c-1) for i in range(w)]
            e=(3,11)[k%2]; t[k*4:k*4+3,e]=1; t[k*4+1,(e-2)%N]=0; t[k*4+1,(e+2)%N]=0
        s=g(t)
    elif v=='Polished':
        t=T(3); t[(X+Y)%16<3]=4; t[(X+Y)%16==5]=4; t[0]=5; t[:,0]=5; t[15]=1; t[:,15]=2; s=g(t)
    elif v=='GemBlock':
        t=T(3); u=np.minimum.reduce([X,Y,15-X,15-Y]); t[(Y<X)&(X+Y<15)]=5; t[(Y>X)&(X+Y<15)]=4; t[(Y<X)&(X+Y>=15)]=2; t[(Y>=X)&(X+Y>=15)]=1; t[(X>3)&(X<12)&(Y>3)&(Y<12)]=3; t[4,4:12]=5; t[4:12,4]=4; t[11,4:12]=2; t[5:7,5:7]=5; t[u==0]-=1; s=g(t)
    elif v=='Carved':
        d=abs(X-7.5)+abs(Y-7.5); t=T(3); t[(d>=6)&(d<7)]=1; t[(d>=7)&(d<8)]=4; t[d<3]=5; t[d<2]=4; e=np.minimum.reduce([X,Y,15-X,15-Y]); t[e==0]=4; t[e==1]=1; s=g(t)
    elif v in('Brick','PaintedBrick','CryptBrick','SunkenTempleBrick'):
        s=g(brick(r))
        if v=='CryptBrick': [s.__setitem__((y,x),A[4 if (x+y)%2 else 3]) for y in range(5,10) for x in range(5,11) if abs(x-7.5)+abs(y-7)<3]
        if v=='SunkenTempleBrick': [s.__setitem__((y,x),A[5 if y==6 else 3 if y==7 else 2]) for x in range(N) for y in(6,7,8) if (x%4) in((1,2) if y!=7 else(0,1,2,3))]
        det=g(cl(r,8),A)
    elif v=='Cracked': s=g(brick(r,True))
    elif v=='Mossy': s=moss(r,g(brick(r)),'5fae3e'); det=g(cl(r,30,lo=-1,hi=2),pal('5fae3e'))
    elif v=='Tile':
        t=T(3)
        for i in(0,8):
            for j in(0,8): c=3+((i+j)//8%2); t[j:j+8,i:i+8]=c; t[j,i:i+8]=c+1; t[j:j+8,i]=c+1; t[j+7,i:i+8]=1; t[j:j+8,i+7]=1
        s=g(t)
    elif v in('Ore','GemOre'):
        s=g(cl(r,16,(2,4),(1,2)),pal('7b8092'))
        for x,y in SPOT:
            for a,b_,w,h in CLUS:
                for i in range(w):
                    for j in range(h): s[(y+b_+j)%N,(x+a+i)%N]=P[3]
            s[(y+3)%N,(x+1)%N]=pal('7b8092')[1]
        t=T(3); t[(X*3+Y*5)%7==0]=4; t[(X*5+Y*3)%11==0]=5; t[(X+Y*4)%9==0]=2; det=g(t)
    elif v=='Plating':
        t=T(3); e=np.minimum.reduce([X,Y,15-X,15-Y]); t[(e>1)&((X-Y)%8==0)]=4; t[(e>1)&((X-Y)%8==1)]=4; t[0]=5; t[:,0]=4; t[15]=1; t[:,15]=1; t[e==2]=2; t[2,2:14]=1; t[13,2:14]=4
        for x in(3,11):
            for y in(3,11): t[y:y+2,x:x+2]=[[5,3],[3,1]]
        s=g(t)
    elif v in('GlowGlass','StainedGlass','ClearGlass'):
        t=T(3); e=np.minimum.reduce([X,Y,15-X,15-Y]); t[(X+Y==9)|(X+Y==10)|(X+Y==13)]=5; t[(X+Y==20)|(X+Y==21)]=4; t[e==0]=1; t[0]=2; s=g(t); det=g(T(1))
    elif v=='Neon': e=np.minimum.reduce([X,Y,15-X,15-Y]); s=g(np.minimum(5,2+e//2+(e>5))); det=g(cl(r,8),pal('3a3c48'))
    elif v=='Loose':
        t=cl(r,22,(1,2),(1,2),-1,1)
        for _ in range(5): x,y=r.integers(0,15,2); t[y,x]=5; t[(y+1)%N,x]=1
        s=g(t)
    elif v=='Packed':
        t=T(3)
        for k in range(4): t[k*4:k*4+4]=3-(k%2); t[k*4+3]=1; t[k*4]+=1
        s=g(cl(r,10,(1,3),(1,1),-1,1,t))
    elif v=='Grass':
        s=g(cl(r,20,(1,2),(1,2))); G=cl(r,34,(1,2),(1,2),-1,2,T(3)); top=g(G,A); bot=s.copy(); h=[int(r.choice([3,4,4,5,6])) for _ in range(N)]
        for x in range(N):
            for y in range(h[x]): s[y,x]=A[4 if y==0 else 2 if y==h[x]-1 else 3+int(r.random()<.2)]
        det=g(cl(r,20,t=T(4)),A)
    elif v in('Cloud','RainCloud'): s=g(cl(r,12,(3,5),(2,3),-1,1,T(4)))
    elif v=='Hive':
        t=T(3); s=None
        for y in range(N):
            for x in range(N): k=(x+(4 if (y//4)%2 else 0))%8; t[y,x]=1 if k==0 or y%4==3 and k not in(3,4,5) or y%4==0 and k in(1,7) else 5 if y%4==1 and k in(2,3) else 3+(k<4)
        s=g(t)
        for x,y in((3,4),(11,8)): s[y:y+4,x:x+4]=A[1]; s[y+1:y+3,x+1:x+3]=pal('ffcf3a')[4]
        det=g(cl(r,20),pal('ffb52e'))
    elif v=='Cobweb':
        d=np.maximum(abs(X-7.5),abs(Y-7.5)).astype(int); t=T(2); t[(d%3==2)]=4; t[(X==Y)|(X+Y==15)|((X>6)&(X<9))|((Y>6)&(Y<9))]=5; s=g(t)
    elif v=='Thatch':
        t=np.array([[int(r.choice([2,3,3,4,5])) for _ in range(N)] for _ in range(4)]).repeat(4,0); t[3::4]=1; t[0::4]+=1; s=g(t)
    elif v in('Gravel','Crumbling'):
        t=T(1)
        for k,(x,y,w,h) in enumerate(((0,0,5,4),(6,0,4,3),(11,0,4,5),(0,5,3,4),(4,5,6,4),(11,6,4,4),(6,4,3,0),(0,10,5,5),(6,10,4,3),(11,11,4,4),(6,14,4,2))):
            if not h: continue
            c=int(r.choice([2,3,3,4])); t[y:y+h,x:x+w]=c; t[y,x:x+w]=c+1; t[y+h-1,x:x+w]=c-1
        s=g(t)
        if v=='Crumbling':
            for _ in range(3):
                x,y=r.integers(2,14),0
                while y<14: s[y,x]=A[0]; y+=1; x=(x+int(r.integers(-1,2)))%N
    elif v=='Trap': e=np.minimum.reduce([X,Y,15-X,15-Y]); t=T(3); t[e==2]=1; t[(X+Y)%4==0]=2; s=g(t); s[5:11,5:11]=A[3]; s[5,5:11]=A[5]; s[10,5:11]=A[1]; det=g(cl(r,10),A)
    elif v=='Conveyor':
        t=T(2); t[(Y<2)|(Y>13)]=4; t[2]=0; t[13]=0; s=g(t)
        for x in range(N):
            for y in range(4,12): s[y,x]=A[3+(y<6)] if (x+min(y-4,11-y))%8<4 else P[1]
        top=g(T(2)); [top.__setitem__((y,x),A[4]) for y in range(N) for x in range(N) if (y+min(x,15-x)//2)%8<2]; bot=s; det=g(T(4))
    elif v=='Bouncy': t=T(3); t[((X//4+Y//4)%2)==0]=4; t[(X%8==1)&(Y%8==1)]=5; t[15]=1; s=g(t); det=g(cl(r,8,t=T(4)),A)
    elif v=='Spike': e=np.minimum.reduce([X,Y,15-X,15-Y]); t=T(3); t[e==0]=1; t[e==1]=4; s=g(t); det=g(np.clip(5-Y//4,1,5)); 
    elif v=='Bedrock': s=g(cl(r,22,(2,5),(1,3),-2,2,T(2)))
    else:                                                # raw stone
        t=T(3)
        for _ in range(9): x,y,w=int(r.integers(0,N)),int(r.integers(0,N)),int(r.integers(2,6)); [(t.__setitem__((y,(x+i)%N),1),t.__setitem__(((y+1)%N,(x+i)%N),4)) for i in range(w)]
        s=g(cl(r,9,(1,3),(1,2),-1,1,t))
        if m=='Ice': s=g(np.where((X+Y)%16<2,5,np.where((X+Y)%16==4,5,cl(r,6,(2,4),(1,2)))))
    top=s if top is None else top; bot=s if bot is None else bot; det=s if det is None else det
    im=lambda a,k:Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8')).resize((k,k),Image.NEAREST)
    return im(np.concatenate([np.concatenate([s,top],1),np.concatenate([bot,det],1)],0),512),im(s,256),im(top,256)
# ---------------------------------------------------------------- shapes
P_=.25
def shape(b,M,AX):
    m=M(); v=b['variant']; r=random.Random(b['name'])
    def B(lo,hi,d=0): m.box([-2+a*P_ for a in lo],[-2+a*P_ for a in hi],0,d)           # pixel units, 0..16
    cnt=[0]
    core=lambda i=0:B((i,i,i),(16-i,16-i,16-i))
    def face(f,u,w,a,h,o,d=1,i=.4):                                                    # plate on face f: pixels u,w from top-left, a x h, sticking out o
        a,h=min(u+a,15.55)-max(u,.45),min(w+h,15.55)-max(w,.45); u,w=max(u,.45),max(w,.45); cnt[0]+=1; o+=(cnt[0]%7)*.03
        n,U,V=AX[f]; c0=n*(2-i*P_)+U*(-2+u*P_)+V*(2-w*P_); c1=n*(2+o*P_)+U*(-2+(u+a)*P_)+V*(2-(w+h)*P_); m.box([min(p,q) for p,q in zip(c0,c1)],[max(p,q) for p,q in zip(c0,c1)],0,d)
    if v=='Log': B((1,0,0),(15,16,16)); B((0,1,0),(1,15,16)); B((15,1,0),(16,15,16))
    elif v=='Planks': core(1) if 0 else core(.5); [B((0,0,12-4*k+1),(16,16,16-4*k)) for k in range(4)]
    elif v in('Brick','PaintedBrick','CryptBrick','SunkenTempleBrick','Cracked','Mossy'):
        core(.5)
        for k in range(4):
            z=(13-4*k,16-4*k)
            for x in(((0,7),(8,15)) if k%2==0 else((0,3),(4,11),(12,16))): B((x[0],0,z[0]),(x[1],16,z[1]))
        if v=='Mossy':
            for f in range(4):
                for u,w,a,h in((1,0,4,2),(9,0,3,3),(3,9,2,2),(11,7,2,2)): face(f,(u+f*3)%13,w,a,h,.6)
            for i,(x,y) in enumerate(((1,2),(9,1),(5,6),(11,9),(2,11),(8,13))): B((x,y,15.6),(x+3+i%2,y+2,16.5+.04*i),1)
        elif v=='CryptBrick': [(face(f,5,6,6,2,.7),face(f,7,4,2,6,.7)) for f in range(4)]
        elif v=='SunkenTempleBrick': [face(f,u,6,2,3,.6) for f in range(4) for u in(1,5,9,13)]
    elif v=='Tile': core(.5); [B((x,y,z),(x+7.5,y+7.5,z+7.5)) for x in(0,8.5) for y in(0,8.5) for z in(0,8.5)]
    elif v in('Ore','GemOre'):
        core()
        for f in range(6):
            for i,(x,y) in enumerate(SPOT[:5]):
                for j,(a,b_,w,h) in enumerate(CLUS[:2]): face(f,x+a,y+b_,w,h,(1.4,.7)[j] if v=='Ore' else (2.2,1.1)[j])
    elif v=='Plating': core(.5); [B(*e,0) for e in(((0,0,0),(16,16,2)),((0,0,14),(16,16,16)),((0,0,2),(2,2,14)),((14,0,2),(16,2,14)),((0,14,2),(2,16,14)),((14,14,2),(16,16,14)))]; [face(f,u,w,2,2,-.0+.05) for f in range(4) for u in(3,11) for w in(3,11)] and None
    elif v=='GemBlock': B((1,1,0),(15,15,16)); B((0,1,1),(16,15,15)); B((1,0,1),(15,16,15))
    elif v=='Carved': core(.6); frame(B,2)
    elif v in('GlowGlass','StainedGlass','ClearGlass','Neon'): core(.3); frame(B,1,1)
    elif v=='Grass':
        core()
        for i in range(9): x,y=(i%3)*5+r.randrange(0,4),(i//3)*5+r.randrange(0,5); h=r.choice((1,2,2,3)); B((x,y,15.6),(x+1,y+1,16+h),1); B((x+1,y,15.6),(x+2,y+1,16+max(1,h-1)),1)
    elif v in('Cloud','RainCloud'): core(1); [face(f,u,w,a,h,0,0,2) for f in range(6) for u,w,a,h in((3,2,7,5),(7,8,7,5))]
    elif v=='Thatch': [B((k%1,)*2+(12-4*k,),(16,16,16-4*k)) for k in range(0)]; [(B((0,0,12-4*k),(16,16,14-4*k)),B((.6,.6,14-4*k),(15.4,15.4,16-4*k))) for k in range(4)]
    elif v=='Hive': core(); [face(f,u,w,4,1,.8) or face(f,u,w+3,4,1,.8) or face(f,u,w+1,1,2,.8) or face(f,u+3,w+1,1,2,.8) for f in range(6) for u,w in((3,4),(11,8))]
    elif v=='Cobweb': core(.6); [(face(f,7,0,2,16,.0,0),face(f,0,7,16,2,.0,0)) for f in range(6)]
    elif v in('Gravel','Crumbling'): core(.6); [face(f,x,y,w,h,0,0) for f in range(6) for x,y,w,h in((0,0,5,4),(11,0,4,5),(4,5,6,4),(0,10,5,5),(11,11,4,4))]
    elif v=='Trap': core(.6); frame(B,2); [face(f,5,5,6,6,.6) for f in range(4)]
    elif v=='Conveyor': core(); [B((1,1+k*3,15.6),(15,2+k*3,16.6),1) for k in range(5)]
    elif v=='Bouncy': B((1,1,0),(15,15,16)); B((0,1,1),(16,15,15)); B((1,0,1),(15,16,15)); [face(f,4,4,8,8,.5) for f in range(6)]
    elif v=='Spike': B((0,0,0),(16,16,9)); [B((x-s,y-s,z),(x+s,y+s,z+2),1) for x in(3,8,13) for y in(3,8,13) for s,z in((1.5,8.8),(1,10.8),(.5,12.8),(.25,14))]
    elif v=='Bedrock': core(.6); [face(f,x,y,w,h,(0,.6)[k%2],0) for f in range(6) for k,(x,y,w,h) in enumerate(((0,0,7,6),(8,1,7,5),(1,8,5,7),(7,8,8,6)))]
    elif v=='Raw': core(.4); [face(f,x,y,w,h,0,0) for f in range(6) for x,y,w,h in((0,0,8,5),(9,2,7,6),(1,7,7,8),(9,10,7,5))]
    else: core()
    return m
def frame(B,w,d=0):
    for a in((0,w),(16-w,16)):
        for b in((0,w),(16-w,16)): B((a[0],b[0],0),(a[1],b[1],16),d); B((w,a[0],b[0]),(16-w,a[1],b[1]),d); B((a[0],w,b[0]),(a[1],16-w,b[1]),d)
