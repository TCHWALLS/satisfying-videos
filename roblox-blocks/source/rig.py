"""Creature kit: jointed body parts on top of kit.Ob. Front = -y, character's left = +x."""
from kit import *
import kit
for n,c in dict(sk1='f2c9a5',sk2='d99f73',sk3='a9714b',sk4='6f4630',sk5='c9d2c4',hBlack='2d2a33',hBrown='6b4128',hRed='c4532b',hGold='e0b04c',hWhite='e4e4ea').items(): MATS[n]=(c,'grain' if n[0]=='h' else 'flat')
for n,c in dict(fBrown='8f6242',fGrey='8d8f99',fWhite='f0eee8',fOrange='d97a35',fDark='423b46',fTan='cfa873',fPink='eda7a0').items(): MATS[n]=(c,'leaf')
for n,c in dict(scG='5fa66a',scT='3f9d98',shell='d9593f',chit='54415f',chitB='3f5f7d',slime='58b6c9',mud='6f5140',sand='dcbf80',ghost='a9cfe0',rot='7d8748',ivory='efe6cf',sea='3d7fa8').items(): MATS[n]=(c,'noise')
for n,c in dict(eyeR='ff4f4f',eyeY='ffe36b',eyeB='7fdcff',eyeG='b8ff6b',eyeP='d59bff').items(): MATS[n]=(c,'glow')
NAMES.extend([n for n in MATS if n not in NAMES]); assert len(NAMES)<=G*G
SD=((1,'L'),(-1,'R'))
class Cr(Ob):
    def __init__(s,name): s.par={}; s.gm={}; super().__init__(name); s.parts['Body'].free(); s.parts.clear(); s.piv.clear()
    def j(s,n,piv,parent=None): s.part(n,piv); s.par.setdefault(n,parent); return s
    def at(s,n): assert n in s.parts,n; s.cur=n; return s
    def glow(s,m,f,*a,**k):
        """add one glowing primitive to the current part"""
        c=s.cur; g=c+'Glow'; s.part(g,s.piv[c]); s.par[g]=c; s.gm.setdefault(g,m); getattr(s,f)(m,*a,**k); s.cur=c; return s
    def glass(s,m,f,*a,**k): c=s.cur; g=c+'Glass'; s.part(g,s.piv[c]); s.par[g]=c; getattr(s,f)(m,*a,**k); s.cur=c; return s
    def el(s,m,p,rx,ry,rz,d=2,r=(0,0,0)):
        t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=d,radius=1); t.verts.index_update()
        vs=[(v.co.x*rx,v.co.y*ry,v.co.z*rz) for v in t.verts]; fs=[[v.index for v in f.verts] for f in t.faces]; t.free(); return s.raw(m,vs,fs,s.T(p,r))
    def flat(s,m,pts,e):
        """polygon (may be concave) extruded by e"""
        n=len(pts); e=V(e); a=[V(p)-e/2 for p in pts]; b=[p+e for p in a]; return s.raw(m,a+b,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    def limb(s,m,n,parent,ps,w,w2=None,k=6): s.j(n,ps[0],parent); return s.path(m,ps,w,w2,k)
def eyes(o,x,y,z,r=.12,m='ink',spark=True):
    if hasattr(o,'E') and o.name not in('MoonMother','CorsairFlagship'): o.E.append((o.cur,m,x,y,z,r,spark)); return
    for s in(-1,1):
        if m.startswith('eye'): o.glow(m,'el',(s*x,y,z),r,r*.5,r*1.15,1)
        else:
            o.el(m,(s*x,y,z),r,r*.5,r*1.2,1)
            if spark: o.b('petW',(s*x-r*.3,y-r*.5,z+r*.3),(r*.45,r*.2,r*.45))
def hum(o,sk,sh,pa,lh=1.9,th=1.8,w=1.7,d=.95,hd=1.25,aw=.5,al=1.65,boots='leather',cuff=None,face=True,eye='ink'):
    z=lh+th; o.j('Torso',(0,0,lh)); o.b(sh,(0,0,lh-.05),(w,d,th),ch=.14)
    for s,n in SD:
        x=s*w*.26; o.j('Leg'+n,(x,0,lh),'Torso'); o.b(pa,(x,0,.3),(w*.43,d*.72,lh-.25)); o.b(boots,(x,-.1,0),(w*.47,d*.98,.5))
        x=s*(w/2+aw/2+.02); o.j('Arm'+n,(x,0,z-.25),'Torso'); o.b(sh,(x,0,z-al+.25),(aw,aw*1.1,al-.25)); o.el(sk,(x,0,z-al+.1),aw*.52,aw*.55,aw*.5,1)
        if cuff: o.b(cuff,(x,0,z-al+.25),(aw*1.18,aw*1.28,.25))
    o.j('Head',(0,0,z),'Torso'); o.b(sk,(0,0,z+.02),(hd,hd*.95,hd),ch=.2)
    if face: eyes(o,.24*hd,-.48*hd,z+.52*hd,.1*hd,eye); o.b(sk,(0,-.52*hd,z+.3*hd),(.2*hd,.16*hd,.2*hd))
    o.H=dict(z=z,hd=hd,hx=w/2+aw/2+.02,hz=z-al+.1,w=w,d=d,lh=lh); return o.H
def quad(o,m,L=2.2,W=1.1,H=1.0,leg=.9,lw=.32,belly=None,head=.55,neck=(0,-.25,.45),snout=.35,tail=None,foot=None,nose='ink'):
    z=leg+H/2; o.j('Body',(0,0,z)); o.el(m,(0,0,z),W/2,L/2,H/2)
    if belly: o.el(belly,(0,-.05,z-H*.12),W*.44,L*.44,H*.42)
    for i,y in enumerate((-L*.3,L*.3)):
        for s,n in SD: x=s*W*.3; o.j('Leg'+('F' if i==0 else 'B')+n,(x,y,leg+.1),'Body'); o.beam(m,(x,y,leg+H*.25),(x,y,0),lw*1.3,lw,6); o.b(foot or m,(x,y-.06,0),(lw*1.15,lw*1.4,.16))
    n0=V((0,-L*.4,z+H*.15)); h=n0+V(neck); o.j('Head',n0,'Body'); o.beam(m,n0+V((0,.2,-.1)),h,H*.55,head*1.1,7); o.el(m,h,head*.85,head,head*.85)
    if snout: o.el(belly or m,h+V((0,-head*.75,-head*.2)),head*.45,snout,head*.4); o.el(nose,h+V((0,-head*.75-snout,-head*.08)),.09,.07,.07,1)
    eyes(o,head*.5,h.y-head*.72,h.z+head*.22,.09*max(1,head*1.6)); o.j('Tail',(0,L*.45,z+H*.1),'Body'); return h,z
def crawl(o,m,k,x,ys,h,reach,up,w,par='Body',tip=None):
    for i in range(k):
        y=ys[0]+(ys[1]-ys[0])*i/max(1,k-1); a=(i/(max(1,k-1))-.5)*1.2
        for s,n in SD: o.limb(m,f'Leg{n}{i+1}',par,[(s*x,y,h),(s*(x+reach*.5),y+a*reach*.4,h+up),(s*(x+reach),y+a*reach*.8,0)],w,w*.35)
def bird(o,m,b,L=1.1,leg=.5,wing=None,beak='pump',hd=.36,up=.55,bl=.3,tail=None,span=1.2):
    z=leg+L*.42; o.j('Body',(0,0,z)); o.el(m,(0,0,z),L*.36,L*.5,L*.42,r=(20,0,0)); o.el(b,(0,-L*.12,z-L*.05),L*.3,L*.42,L*.35,r=(20,0,0))
    hp=V((0,-L*.35,z+up)); o.j('Head',(0,-L*.28,z+L*.25),'Body'); o.beam(m,(0,-L*.2,z+L*.1),hp,L*.45,hd*1.3,7); o.el(m,hp,hd,hd,hd); o.beam(beak,hp+V((0,-hd*.8,-.03)),hp+V((0,-hd-bl,-.08)),hd*.5,.02,5); eyes(o,hd*.55,hp.y-hd*.75,hp.z+hd*.25,.08)
    for s,n in SD:
        o.j('Wing'+n,(s*L*.33,-L*.1,z+L*.18),'Body'); o.flat(wing or m,[(s*L*.32,-L*.3,z+L*.2),(s*(L*.42),L*.0,z+L*.22),(s*L*.4,L*.75,z-L*.2),(s*L*.36,L*.35,z-L*.3),(s*L*.34,-L*.2,z-L*.15)],(s*.1,0,.02))
        o.j('Leg'+n,(s*L*.15,0,leg+.05),'Body'); o.beam(beak,(s*L*.15,0,leg+.15),(s*L*.15,0,.05),.09,.08,5); o.b(beak,(s*L*.15,-.12,0),(.22,.36,.07))
    o.j('Tail',(0,L*.4,z),'Body'); o.leaf(tail or wing or m,(0,L*.35,z),(0,L*1.05,z-L*.1),L*.45,.08); return hp,z
def fish(o,m,b,L=1.6,H=.8,W=.45,z=1.2,fin=None,tail=.6):
    fin=fin or m; o.j('Body',(0,0,z)); o.el(m,(0,0,z),W/2,L/2,H/2); o.el(b,(0,-L*.05,z-H*.1),W*.46,L*.42,H*.4); eyes(o,W*.36,-L*.33,z+H*.12,.1); o.flat(fin,[(0,-L*.15,z+H*.4),(0,L*.1,z+H*.85),(0,L*.35,z+H*.3)],(.08,0,0))
    o.j('Tail',(0,L*.42,z),'Body'); o.flat(fin,[(0,L*.38,z),(0,L*.5+tail*.7,z+H*.55),(0,L*.5+tail*.35,z),(0,L*.5+tail*.7,z-H*.55)],(.1,0,0))
    for s,n in SD: o.j('Fin'+n,(s*W*.4,-L*.1,z-H*.1),'Body'); o.leaf(fin,(s*W*.4,-L*.12,z-H*.1),(s*(W*.4+H*.5),L*.12,z-H*.3),H*.35)
def fire(o,p,s=1,a='fire',b='flame'):
    for i in range(4): t=i*1.57+.4; o.glow(a,'leaf',(p[0]+math.cos(t)*.22*s,p[1]+math.sin(t)*.22*s,p[2]),(p[0]+math.cos(t+.6)*.1*s,p[1]+math.sin(t+.6)*.1*s,p[2]+(.9+.25*(i%2))*s),.45*s,.2*s,(math.cos(t),math.sin(t),0))
CREG={}
def A(name,cat,area,ai,disp=None):
    def d(fn): assert name not in CREG,name; CREG[name]=(cat,area,ai,disp or name,fn); return fn
    return d
