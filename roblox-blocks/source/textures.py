"""Original 32px tileable textures -> 2x2 atlas: side, top / bottom, detail."""
import numpy as np, colorsys, zlib
from PIL import Image
N=32; Y,X=np.mgrid[0:N,0:N]
def rgb(h): return np.array([int(h[i:i+2],16) for i in(0,2,4)])/255
def ramp(h):
    H,L,S=colorsys.rgb_to_hls(*rgb(h)); out=[]
    for d in(-.20,-.11,-.04,.02,.08,.15):   # shadows lean cool, lights lean warm
        out.append(colorsys.hls_to_rgb((H+(.02 if d<0 else -.01))%1,min(.97,max(.04,L+d*(.6+L*.6))),S))
    return np.array(out)
def noise(r,cells=(4,8,16),w=(1,.7,.5)):
    t=np.zeros((N,N))
    for c,k in zip(cells,w):
        g=r.random((c,c)); u=X*c/N; v=Y*c/N; i=u.astype(int); j=v.astype(int); f=u-i; h=v-j
        f=f*f*(3-2*f); h=h*h*(3-2*h)
        t+=k*((g[j,i]*(1-f)+g[j,(i+1)%c]*f)*(1-h)+(g[(j+1)%c,i]*(1-f)+g[(j+1)%c,(i+1)%c]*f)*h)
    return (t-t.min())/(t.max()-t.min())
def q(t,R): return R[np.clip((t*6).astype(int),0,5)]
def dist(cx,cy):
    dx=np.abs(X-cx); dy=np.abs(Y-cy); return np.minimum(dx,N-dx),np.minimum(dy,N-dy)
def cells(r,n):
    p=r.random((n,2))*N; d=np.stack([np.hypot(*dist(*c)) for c in p]); s=np.sort(d,0); return d.argmin(0),s[1]-s[0]
def edge(t,x0,y0,w,h):
    s=t[y0:y0+h,x0:x0+w]; s[0]+=.2; s[:,0]+=.1; s[-1]-=.3; s[:,-1]-=.22
def bricks(r,base):
    t=.32+base*.35
    for k in range(4):
        for x0,w in(((0,16),(16,16)) if k%2==0 else((0,32),)):
            t[k*8:k*8+8,x0:x0+w]+=r.uniform(-.08,.12); edge(t,x0,k*8,w,8)
    return t
def make(b):
    r=np.random.default_rng(zlib.crc32(b['name'].encode())); R=ramp(b['color']); A=ramp(b['accent']); v=b['variant']
    n=noise(r); fine=noise(r,(8,16,32),(.5,.7,1)); top=bot=None; det=q(.35+fine*.5,A)
    if v=='Log':
        t=noise(r,(16,),(1,)); t=t*.45+.25*np.sin(X*np.pi/4+2*n)+.3; s=q(t,R)
        d=np.maximum(abs(X-15.5),abs(Y-15.5))*.5+np.hypot(X-15.5,Y-15.5)*.5+n*2; top=q(.6+.22*np.sin(d*1.7),ramp(b['color'])); top[d>14.5]=R[1]; bot=top
    elif v=='Planks':
        t=.4+.22*noise(r,(4,),(1,))+.14*np.sin(Y*1.9+3*noise(r,(4,),(1,)))
        for k in range(4): t[k*8:k*8+8]+=r.uniform(-.1,.12); edge(t,0,k*8,32,8)
        s=q(t,R)
        for k in range(4): s[k*8+3:k*8+5,2]=R[0]; s[k*8+3:k*8+5,29]=R[0]
    elif v in('Polished','GemBlock'):
        t=.5+.18*np.sin((X+Y)*np.pi/16)+.12*n; 
        if v=='GemBlock': i,e=cells(r,9); t=.2+(i*37%9)/10.; t[e<1]=.95
        edge(t,0,0,32,32); s=q(t,R)
    elif v=='Carved':
        d=abs(X-15.5)+abs(Y-15.5); t=.5+.2*n; t[(d>10)&(d<13)]=.12; t[d<5]=.85; edge(t,0,0,32,32); s=q(t,R)
    elif v in('Brick','PaintedBrick','CryptBrick','SunkenTempleBrick'): s=q(bricks(r,n),R)
    elif v=='Cracked':
        t=bricks(r,n); _,e=cells(r,6); t[e<.9]=.02; s=q(t,R)
    elif v=='Mossy':
        s=q(bricks(r,n),R); M=ramp('5f9a45'); m=noise(r,(4,8),(1,.6))-Y/70>.38; s[m]=q(fine,M)[m]; det=q(.2+fine*.7,M)
    elif v=='Tile':
        t=.45+.25*n
        for i in(0,16):
            for j in(0,16): t[j:j+16,i:i+16]+=.1*((i+j)//16%2); edge(t,i,j,16,16)
        s=q(t,R)
    elif v in('Ore','GemOre'):
        s=q(.2+.6*n,ramp('747a88')); A=ramp(b['color']); det=q(.4+fine*.6,A)
    elif v=='Plating':
        t=.5+.1*np.sin(Y*2.2)*(n>.5)+.1*n; edge(t,0,0,32,32); edge(t,5,5,22,22); s=q(t,R)
    elif v in('GlowGlass','StainedGlass','ClearGlass'):
        t=.55+.12*n; t[((X+Y)%32<5)]=.85; t[((X+Y)%32==8)]=.8; s=q(t,R); f=np.minimum.reduce([X,Y,31-X,31-Y])<2; s[f]=R[1]; det=np.broadcast_to(R[1],(N,N,3))
    elif v=='Neon':
        d=np.maximum(abs(X-15.5),abs(Y-15.5)); s=q(1-d/24,R); det=np.broadcast_to(ramp('3a3c48')[2],(N,N,3))
    elif v=='Loose':
        t=.25+.5*n; 
        for _ in range(14): dx,dy=dist(*r.integers(0,32,2)); t[(dx<=1)&(dy<=0)]=r.choice([.02,.95])
        s=q(t,R)
    elif v=='Packed':
        t=.35+.3*n+.18*np.sin(Y*np.pi/4+3*noise(r,(4,),(1,))); s=q(t,R)
    elif v=='Grass':
        s=q(.25+.5*n,R); top=q(.15+.75*fine,A); bot=s.copy(); h=4+(noise(r,(16,),(1,))[0]*7).astype(int); m=Y<h[X[0]]; s[m]=q(.2+.7*fine,A)[m]; det=top
    elif v in('Cloud','RainCloud'): s=q(.35+.6*noise(r,(4,8),(1,.4)),R)
    elif v=='Hive':
        i,e=cells(r,13); s=q(.45+.4*np.clip(e/7,0,1),R); s[e<1.3]=A[1]; det=q(.5+.3*fine,A)
    elif v=='Cobweb':
        d=np.hypot(X-15.5,Y-15.5); a=np.arctan2(Y-15.5,X-15.5); m=(abs(np.sin(a*4))<.13)|((d+1.5*abs(np.sin(a*4)))%5<1); s=q(.2+.2*n,A); s[m]=R[5]
    elif v=='Thatch': s=q(.45*noise(r,(32,),(1,))+.25*(Y%8)/8+.2,R)
    elif v in('Gravel','Crumbling'):
        i,e=cells(r,18); s=q(.25+(i*29%18)/30,R); s[e<1]=A[1]
    elif v in('Trap','Spike'):
        t=.4+.2*n; edge(t,0,0,32,32); edge(t,4,4,24,24); s=q(t,R)
    elif v=='Conveyor':
        t=.35+.2*n; t[Y%8==0]=.05; s=q(t,R); m=(X+Y)%16<8; s[13:19][m[13:19]]=A[3]; top=q(t,R); top[(abs(X-15.5)+Y)%16<4]=A[3]
    elif v=='Bouncy': s=q(.4+.25*np.sin(X*np.pi/8)*np.sin(Y*np.pi/8)+.2*n,R)
    elif v=='Bedrock': i,e=cells(r,10); s=q((i*7%10)/14+.2*n,R); s[e<1]=A[2]
    else: s=q(.2+.6*n,R)                         # Raw stone
    if v=='Raw': i,e=cells(r,8); s=s.copy(); s[e<.8]=R[0]
    top=s if top is None else top; bot=s if bot is None else bot
    at=np.concatenate([np.concatenate([s,top],1),np.concatenate([bot,det],1)],0)
    im=lambda a,k:Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8')).resize((k,k),Image.NEAREST)
    return im(at,512),im(s,256),im(top,256)
