"""Item kit. Held items: origin = where the hand grips, up = +z, business side = -y (Roblox: +Y up, -Z forward). Drops: origin = bottom centre. Projectiles: fly along -y."""
from rig import *
import kit
C_,S_=math.cos,math.sin
ITEMS={}
def I(name,cat,disp=None,use='drop'):
    def d(fn): assert name not in ITEMS,name; ITEMS[name]=(cat,use,disp or ''.join(' '+c if c.isupper() and i else c for i,c in enumerate(name)),fn); return fn
    return d
def ang(n,o=0): return [i*math.tau/n+o for i in range(n)]
class It(Cr):
    """everything is merged into Body / BodyGlow / BodyGlass"""
    gold=None
    def __init__(s,n): super().__init__(n); s.part('Body'); s.par['Body']=None
    def j(s,n,piv,parent=None): return s.at('Body')
    def at(s,n): s.cur='Body'; return s
    def raw(s,m,*a,**k): return super().raw(s.gold or m,*a,**k)
    def pl(s,m,pts,t=.1,x=0): return s.flat(m,[(x,y,z) for y,z in pts],(t,0,0))
    def fr(s,m,pts,t=.1,y=0): return s.flat(m,[(x,y,z) for x,z in pts],(0,t,0))
    def grip(s,wood,wrap,z0,z1,w=.2):
        s.beam(wood,(0,0,z0),(0,0,z1),w,w,6)
        for i in range(4): s.c(wrap,(0,0,-.34+i*.19),w*.66,.1,n=6)
SH=dict(plain=[(0,1),(.86,.92),(1,0)],taper=[(0,1),(.6,.72),(1,0)],leaf=[(0,.55),(.22,.7),(.6,1.2),(.84,.8),(1,0)],broad=[(0,.75),(.1,1),(.78,1.15),(.9,.7),(1,0)],
 star=[(0,.8),(.68,.7),(.76,1.7),(.83,.75),(1,0)],jag=[(0,1),(.2,1.15),(.23,.72),(.45,1.08),(.48,.66),(.7,.98),(.73,.55),(1,0)],flame=[(0,.8),(.14,1.15),(.3,.75),(.46,1.15),(.62,.7),(.76,.95),(.88,.5),(1,0)],
 zig=[(0,.9),(.2,.9),(.27,.8),(.5,.85),(.57,.75),(.8,.7),(1,0)],vine=[(0,.6),(.2,1.1),(.3,.7),(.52,1.2),(.62,.7),(.82,.85),(1,0)],shard=[(0,.9),(.3,1.1),(.31,1.1),(.65,1),(.66,1),(1,0)])
OFF=dict(zig=[0,.16,-.16,.1,-.16,0,0])
def ribbon(o,m,edge,cen,w,shape='plain',th=.2):
    """bladed strip in the y-z plane along cen(t); thick core in m, thin wider edge in edge"""
    S=SH[shape]; of=OFF.get(shape,[0]*len(S)); cen_=lambda t:V((0,*cen(t)))
    def side(k,lo,hi):
        a=[];b=[]
        for (t,q_),f in zip(S,of):
            if t<lo or t>hi: continue
            c=cen_(t); d=(cen_(min(1,t+.02))-cen_(max(0,t-.02))).normalized(); n=V((0,-d.z,d.y)); c=c+n*f*w
            if q_==0: a.append(c-d*(0 if k==1 else .16)); continue
            a.append(c+n*q_*w*k/2); b.append(c-n*q_*w*k/2)
        return a+b[::-1]
    seg=[(0,.305),(.306,.655),(.656,1)] if shape=='shard' else [(0,1)]
    for lo,hi in seg: o.flat(edge,side(1,lo,hi),(th*.35,0,0)); o.flat(m,side(.56,lo,hi),(th,0,0))
    if shape=='shard': [o.glow('magic','ball',cen_(t),w*.2) for t in(.305,.655)]
def star(o,m,p,r,t=.12,n=5,plane='yz',k=.45,glow=False):
    pts=[]
    for i in range(2*n): a=math.pi/2+i*math.pi/n; q_=r if i%2==0 else r*k; pts.append((q_*C_(a),q_*S_(a)))
    P=[(p[0],p[1]+a,p[2]+b) if plane=='yz' else (p[0]+a,p[1],p[2]+b) if plane=='xz' else (p[0]+a,p[1]+b,p[2]) for a,b in pts]; e={'yz':(t,0,0),'xz':(0,t,0),'xy':(0,0,t)}[plane]
    o.glow(m,'flat',P,e) if glow else o.flat(m,P,e)
def bolt(o,m,p,s=1,glow=True):
    P=[(p[0],p[1]+a*s,p[2]+b*s) for a,b in((.1,.6),(-.25,0),(-.03,.02),(-.12,-.6),(.27,.1),(.05,.08))]; o.glow(m,'flat',P,(.14*s,0,0)) if glow else o.flat(m,P,(.14*s,0,0))
# metal: blade shape, edge colour, handle, trim, wrap, glow
ST=dict(Copper=('plain','brass','Oak','brass','leather',None),Iron=('taper','steel','OakD','steel','leather',None),Silver=('leaf','petW','Pine','cBlue','cBlue',None),Gold=('broad','petY','cRed','petR','petW',None),
 Starfall=('star','lfRadiant','PineL','petY','cPurple','rad'),Gloomsteel=('jag','cCyan','BlightwoodD','dark','chit','frost'),Cinderite=('flame','flame','Basalt','dark','leather','lava'),Stormite=('zig','petW','steel','Silver','cBlue','frost'),
 Verdanium=('vine','grass','JungleD','lfPine','fern','mint'),Voidglass=('shard','petP','ink','chit','cPurple','magic'))
def acc(o,M,p,k=1.,d=(0,0,1)):
    """the metal's signature ornament"""
    x,y,z=p; g=ST[M][5]
    if M=='Copper': o.ball('brass',p,.14*k)
    elif M=='Iron': o.b('steel',(x,y,z-.12*k),(.3*k,.3*k,.24*k),(45,0,0))
    elif M=='Silver': o.ball('Sapphire',p,.17*k)
    elif M=='Gold': o.ball('Ruby',p,.18*k); o.ring('Gold',p,.2*k,.05*k,(0,90,0),8)
    elif M=='Starfall': star(o,'rad',p,.34*k,.32*k,glow=True)
    elif M=='Gloomsteel': [o.beam('Gloomsteel',p,(x,y+a*.4*k,z+b*.4*k),.2*k,.02) for a,b in((-1,.4),(1,.4),(0,1))]; o.glow(g,'ball',p,.13*k)
    elif M=='Cinderite': o.glow('lava','ball',p,.15*k); [o.glow('fire','leaf',(x,y+a*.05,z),(x,y+a*.3*k,z+.5*k),.22*k,.1*k,(1,0,0)) for a in(-1,0,1)]
    elif M=='Stormite': bolt(o,'frost',p,.6*k)
    elif M=='Verdanium': o.glow('mint','ball',p,.13*k); [o.leaf('lfOak',p,(x,y+a*.45*k,z+.3*k),.26*k,.07,(1,0,0)) for a in(-1,1)]
    else: [o.glow('magic' if i==0 else 'magic','lathe',(x,y+a*k,z+b*k),[(0,-.2*k),(.11*k,0),(0,.24*k)],5) for i,(a,b) in enumerate(((0,0),(-.32,.2),(.3,.3)))]
