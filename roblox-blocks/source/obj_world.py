from kit import *
from obj_home import flame,leg,STY,books,barrel,crate,chestbox,strands,bottle,sword
C_,S_=math.cos,math.sin
def around(n,r=1,o=0): return [(C_(i*math.tau/n+o)*r,S_(i*math.tau/n+o)*r) for i in range(n)]
# ---------- Lighting ----------
L=lambda n,l,**k:R(n,'Lighting',light=l,**k)
def torch(o,w,wrap,f1,f2): o.beam(w,(0,0,0),(0,0,2.2),.3,.42,6); o.lathe(wrap,(0,0,1.9),[(.26,0),(.36,.15),(.36,.45),(.2,.55)],7); flame(o,(0,0,2.35),1,f1,f2)
@L('Torch','ff9a2e')
def _(o): torch(o,'Oak','leather','fire','flame')
@L('FrostTorch','8fe6ff')
def _(o): torch(o,'Pine','Ice','frost','petW'); [o.beam('Ice',(x*.25,y*.25,2.2),(x*.55,y*.55,1.7),.16,.01) for x,y in around(4)]
@L('BlightTorch','b5d13a')
def _(o): torch(o,'BlightwoodD','bone','ooze','flame'); [o.beam('bone',(x*.25,y*.25,2.2),(x*.6,y*.6,2.9),.15,.01) for x,y in around(4,1,.6)]
@L('RadiantTorch','ffc3dd')
def _(o): torch(o,'Radiantwood','Gold','rad','flame'); [o.leaf('Gold',(x*.3,y*.3,2.1),(x*.65,y*.65,2.8),.35,.08,(x,y,0)) for x,y in around(5)]
def candle(o,p,h=.8,r=.18): o.c('wax',p,r*1.1,h,r,7); o.b('ink',(p[0],p[1],p[2]+h),(.04,.04,.1)); flame(o,(p[0],p[1],p[2]+h+.06),.42)
@L('Candle','ffd95a')
def _(o): o.lathe('brass',(0,0,0),[(.6,0),(.75,.18),(.68,.18),(.5,.08),(0,.08)],10); o.ring('brass',(.8,0,.25),.22,.05,(90,0,0),8,4); candle(o,(0,0,.08),1.1,.24)
@L('Candelabra','ffd95a')
def _(o):
    o.lathe('Gold',(0,0,0),[(.8,0),(.7,.2),(.2,.4),(.14,1),(.28,1.2),(.14,1.4),(.14,2.4),(.3,2.5)],8); candle(o,(0,0,2.5))
    for s in(-1,1): o.path('Gold',[(0,0,1.3),(s*.7,0,1.2),(s*1.1,0,1.6),(s*1.1,0,2.1)],.16); o.c('Gold',(s*1.1,0,2.05),.16,.15,.3); candle(o,(s*1.1,0,2.2))
def lantern(o,z,m='dark',s=1):
    o.b(m,(0,0,z),(1.2*s,1.2*s,.2*s)); [o.b(m,(x*s,y*s,z+.2*s),(.14*s,.14*s,1.2*s)) for x in(-.48,.48) for y in(-.48,.48)]; o.lathe(m,(0,0,z+1.4*s),[(.9*s,0),(.85*s,.12*s),(.2*s,.5*s),(.12*s,.6*s)],4); flame(o,(0,0,z+.25*s),.8*s); c=o.cur; o.part('Glass').b('glass',(0,0,z+.2*s),(.86*s,.86*s,1.2*s),ch=0); o.part(c)
@L('Lantern','ffd95a',anchor='ceiling')
def _(o): o.b('dark',(0,0,-.12),(.8,.8,.12)); [o.ring('dark',(0,0,-.3-i*.35),.2,.05,(90,0,90*(i%2)),8,4) for i in range(3)]; lantern(o,-3.1)
@L('Chandelier','ffd95a',anchor='ceiling')
def _(o):
    o.c('Gold',(0,0,-.2),.5,.2,n=8); o.beam('Gold',(0,0,-2.6),(0,0,-.1),.12); o.lathe('Gold',(0,0,-3),[(0,0),(.35,.25),(.2,.6),(.1,.7)],8); o.ring('Gold',(0,0,-2.5),1.7,.1,n=12)
    for x,y in around(6): o.beam('Gold',(0,0,-2.6),(x*1.7,y*1.7,-2.5),.12); candle(o,(x*1.7,y*1.7,-2.45),.55,.16); o.lathe('Diamond',(x*1.7,y*1.7,-3.05),[(0,0),(.12,.25),(0,.5)],5)
@L('FloorLamp','ffd95a')
def _(o): o.c('OakD',(0,0,0),.9,.25,.8,10); o.lathe('Oak',(0,0,.25),[(.2,0),(.12,.5),(.2,1.2),(.12,2),(.12,4.2)],7); o.lathe('cRed',(0,0,4),[(1.3,0),(.75,1.5),(.68,1.5),(1.2,.02)],10); o.ring('brass',(0,0,4.02),1.27,.06,n=10); o.part('Glow').ball('flame',(0,0,4.6),.4)
@L('Campfire','ff9a2e')
def _(o): [o.ball('Stone',(x,y,.25),.4,(o.rn.uniform(.35,.5),.38,.35)) for x,y in around(9,1.6)]; [o.beam('OakD',(x*1.1,y*1.1,.15),(-x*.15,-y*.15,1.2),.35,.3,6) for x,y in around(5)]; o.c('ash',(0,0,0),1.3,.12,n=9); flame(o,(0,0,.3),2.1)
@L('Brazier','ff9a2e')
def _(o): [o.path('dark',[(x*1.2,y*1.2,0),(x*.5,y*.5,1.4),(x*1.05,y*1.05,2.7)],.2) for x,y in around(3,1,.5)]; o.ring('brass',(0,0,1.4),.55,.09,n=9); o.lathe('dark',(0,0,2),[(.5,0),(1.2,.6),(1.35,1),(1.15,1),(.9,.6),(0,.6)],10); [o.ball('ash',(x*.6,y*.6,2.7),.3) for x,y in around(5)]; flame(o,(0,0,2.75),1.5)
@L('GlowcapLamp','6fc4ff')
def _(o): o.c('GlowcapD',(0,0,0),.8,.3,.65,8); o.path('wax',[(0,0,.3),(.15,0,1.2),(-.05,0,2.2),(.1,0,3)],.4,.3,7); o.part('Glow').lathe('cap',(.1,0,2.7),[(.9,0),(1.15,.25),(.9,.8),(.4,1.1),(0,1.2)],10).part('Body'); [o.ball('petW',(.1+x,y,3.35),.14) for x,y in around(5,.9)]
# ---------- Trees ----------
T_=lambda n,**k:R(n+'Tree','Trees',**k)
def clump(o,m,p,r,n=5):
    o.ball(m,p,r,(r,r,r*.8)); 
    for i in range(n): a=i*math.tau/n+o.rn.random(); q=r*.6; o.ball(m,(p[0]+C_(a)*q,p[1]+S_(a)*q,p[2]+o.rn.uniform(-.25,.3)*r),r*o.rn.uniform(.5,.7))
@T_('Oak')
def _(o):
    [o.beam('OakD',(x*2,y*2,0),(x*.3,y*.3,1.6),.6,.9) for x,y in around(5)]; o.path('OakD',[(0,0,0),(.2,0,5),(-.1,.2,10)],2.2,1.5,8); clump(o,'lfOak',(0,.2,15),4.4,6)
    for x,y in around(4,1,.5): h=7+o.rn.random()*2; o.path('OakD',[(0,0,h),(x*2.5,y*2.5,h+1.8),(x*4.2,y*4.2,h+3.5)],.9,.45); clump(o,'lfOak',(x*4.4,y*4.4,h+4.4),2.6,4)
@T_('Pine')
def _(o):
    o.beam('PineD',(0,0,0),(0,0,22),1.8,.4,8)
    for i in range(6):
        r=5.2-i*.8; z=4.5+i*3; n=9; vs=[(0,0,z+4.2)]+[(C_(j*math.tau/(2*n)+i*.3)*r*(1 if j%2 else .72),S_(j*math.tau/(2*n)+i*.3)*r*(1 if j%2 else .72),z-(.5 if j%2 else 0)) for j in range(2*n)]+[(0,0,z+.8)]
        o.raw('lfPine',vs,[(0,1+j,1+(j+1)%(2*n)) for j in range(2*n)]+[(2*n+1,1+(j+1)%(2*n),1+j) for j in range(2*n)])
def frond(o,m,p,a,ln,dr,w=1.3):
    pts=[V((p[0]+C_(a)*ln*t,p[1]+S_(a)*ln*t,p[2]+1.3*S_(t*2.2)-dr*t*t)) for t in(0,.25,.5,.75,1)]; o.path('PalmD',pts,.22,.06,4)
    for i in(1,1.5,2,2.5,3,3.5,4):
        for s in(-1,1): k=int(i); b_=pts[k].lerp(pts[min(4,k+1)],i-k); e=b_+V((C_(a+s*1)*w,S_(a+s*1)*w,-.6)); o.leaf(m,b_-(pts[k]-pts[k-1])*.5,e,.95)
    o.leaf(m,pts[3],pts[4]+(pts[4]-pts[3])*.6,.7)
@T_('Palm')
def _(o):
    ps=[(3*(i/9)**2,0,i*1.75) for i in range(10)]
    for i in range(9): o.beam('Palm' if i%2 else 'PalmL',ps[i],ps[i+1],1.0-.03*i,1.35-.04*i,8)
    [frond(o,'lfPalm',(3,0,15.7),i*math.tau/8,5.6,3.2 if i%2 else 1.6) for i in range(8)]; [o.ball('PalmD',(3+x,y,15.1),.5) for x,y in around(3,.75)]
@T_('Jungle')
def _(o):
    for x,y in around(5): o.raw('JungleD',[(x*3+y*.2,y*3-x*.2,0),(x*3-y*.2,y*3+x*.2,0),(x*.6+y*.35,y*.6-x*.35,0),(x*.6-y*.35,y*.6+x*.35,0),(x*.7,y*.7,4.5)])
    o.path('Jungle',[(0,0,0),(.4,.2,8),(-.2,0,16),(0,0,23)],2.2,1.3,9)
    for x,y,z,r in((0,0,24,5.6),(4,1.5,19,3.2),(-3.6,-2,17.5,3)): o.path('JungleD',[(0,0,z-4),(x*.6,y*.6,z-1.5),(x,y,z)],.8,.5); o.ball('lfJungle',(x,y,z),r,(r,r,r*.36),2); o.ball('lfJungle',(x+.5,y,z+.9),r*.6,(r*.65,r*.6,r*.32)); [o.path('fern',[(x+a*.8,y+b*.8,z),(x+a*.85,y+b*.82,z-3),(x+a*.8,y+b*.85,z-3-o.rn.random()*4)],.16,.08,4) for a,b in around(5,r)]
@T_('Ashwood',light='ff5a1e')
def _(o):
    def br(p,d,l,w,k):
        e=p+d*l; o.beam('AshwoodD',p,e,w,w*.65,6)
        if k==0: o.leaf('lfAsh',e,e+d*1.1+V((0,0,-.3)),.6); return
        for i in range(2+(k==3)): n=(d+V((o.rn.uniform(-.8,.8),o.rn.uniform(-.8,.8),o.rn.uniform(.0,.5)))).normalized(); br(e,n,l*.68,w*.62,k-1)
    br(V((0,0,0)),V((.08,0,1)).normalized(),7.5,1.9,3); br(V((0,0,3.6)),V((.8,.3,.6)).normalized(),3.4,.7,1); [o.beam('AshwoodD',(x*1.8,y*1.8,0),(x*.3,y*.3,1.4),.4,.8) for x,y in around(4)]
    o.part('Glow'); [o.b('lava',(.15*z/3,-.88+z*.03,z),(.16,.2,1.1),(0,a,0)) for z,a in((1.2,12),(2.8,-15),(4.6,10))]
@T_('Blightwood',light='b5d13a')
def _(o):
    ps=[(0,0,0),(1.3,.4,3.5),(-.6,.2,7),(1.2,-.3,10.5),(.2,0,14)]; o.path('BlightwoodD',ps,2,1,7); [o.beam('bone',(p[0]+x*.5,p[1]+y*.5,p[2]),(p[0]+x*1.7,p[1]+y*1.7,p[2]+.9),.35,.01) for p in ps[1:4] for x,y in around(3,1,p[2])]
    for i,(x,y) in enumerate(around(5)): o.path('BlightwoodD',[(.3,0,12.5+i*.3),(x*3,y*3,15.5),(x*4.8,y*4.8,13.5)],.7,.25); o.ball('lfBlight',(x*3.4,y*3.4,15.4),2,(2.2,2.2,1.1)); [o.beam('lfBlight',(x*k,y*k,15),(x*k,y*k,15-o.rn.uniform(3,6)),.4,.08) for k in(3,4.2,4.9)]
    o.ball('lfBlight',(.2,0,15.6),2.6,(2.8,2.8,1.5)); o.part('Glow'); [o.ball('ooze',p,.38) for p in((1.6,-.6,3.6),(-.8,-.7,7),(1.5,-.8,10.2))]
@T_('Radiantwood',light='ffc3dd')
def _(o):
    for k in(0,math.pi): o.path('Radiantwood',[(C_(k+i*.7)*.55,S_(k+i*.7)*.55,i*1.5) for i in range(8)],1.3,.8,7)
    for i,(x,y) in enumerate(around(5,1,.3)): z=10.5+i*.6; o.path('Radiantwood',[(0,0,9.5),(x*2,y*2,z),(x*3.6,y*3.6,z+1.6)],.6,.35); o.ball('lfRadiant',(x*4,y*4,z+2.4),2,d=2); o.ring('Gold',(x*4,y*4,z+2.4),2.15,.1,(20,15,0),14,4)
    o.ball('lfRadiant',(0,0,15.5),3.2,d=2); o.part('Glow'); [o.ball('rad',(x*3,y*3,12-(i%2)),.3) for i,(x,y) in enumerate(around(6))]
def shroom(o,p,h,r,m='lfCap',lean=.3):
    e=(p[0]+lean,p[1],p[2]+h); o.path('GlowcapL',[p,(p[0]-lean*.4,p[1],p[2]+h*.5),e],r*.42,r*.28,8); o.lathe(m,e,[(r*.3,-.1*r),(r,-.2*r),(r*1.05,0),(r*.85,.4*r),(r*.45,.65*r),(0,.72*r)],12); o.part('Glow').lathe('cap',(e[0],e[1],e[2]-.28*r),[(r*.25,.02*r),(r*.92,0),(r*.94,.07*r),(r*.25,.1*r)],12).part('Body')
@T_('Glowcap',light='6fc4ff')
def _(o): shroom(o,(0,0,0),15,5.2,lean=1); shroom(o,(2.4,.8,0),8.5,2.8,lean=1.4); shroom(o,(-2,-.8,0),6,2.1,lean=-1.2); [o.ball('petW',(1+x,y,17.4),.55,(.6,.6,.3)) for x,y in around(6,3.6)]
# ---------- Plants ----------
P=lambda n,**k:R(n,'Plants',**k)
def tuft(o,m,n,h,r=1.2,w=.35):
    for i in range(n): a=o.rn.random()*6.28; d=o.rn.random()**.5*r; x,y=C_(a)*d,S_(a)*d; H=h*o.rn.uniform(.65,1.1); o.leaf(m,(x,y,-.2),(x*1.4+o.rn.uniform(-.2,.2),y*1.4,H),w,.08,(C_(a+1),S_(a+1),.1))
@P('ShortGrass')
def _(o): tuft(o,'grass',16,1.1,1.5)
@P('TallGrass')
def _(o): tuft(o,'grass',20,3,1.3,.4); [o.ball('petY',(x,y,2.9),.15,(.12,.12,.35)) for x,y in around(3,.8)]
@P('Fern')
def _(o):
    for i in range(8):
        a=i*.785; p=[V((C_(a)*t*1.9,S_(a)*t*1.9,1.9*S_(t*2.4))) for t in(0,.3,.6,.85,1.05)]; o.path('fern',p,.12,.05,4); [o.leaf('fern',p[k],p[k]+V((C_(a+s*1.1)*(.85-.13*k),S_(a+s*1.1)*(.85-.13*k),.1)),.3) for k in(1,2,3) for s in(-1,1)]
@P('Bush')
def _(o): clump(o,'lfOak',(0,0,1.1),1.4,6)
def flower(o,p,h,m,n=6,r=.5,c='petY',lf='grass'):
    e=(p[0]+.1,p[1],h); o.path(lf,[p,(p[0]-.08,p[1],h*.5),e],.1,.08,4); [o.leaf(m,(e[0],e[1],h),(e[0]+x,e[1]+y,h+.18),r*.7,.07) for x,y in around(n,r)]; o.ball(c,(e[0],e[1],h+.08),r*.32); [o.leaf(lf,(p[0],p[1],h*.3),(p[0]+s*.5,p[1]+.1,h*.45),.25) for s in(-1,1)]
@P('Wildflower')
def _(o): flower(o,(0,0,0),1.7,'petR'); flower(o,(.7,.4,0),1.3,'petB'); flower(o,(-.6,.3,0),1.4,'petP',5,.45); tuft(o,'grass',6,.7,.9)
@P('Sunbloom')
def _(o):
    o.path('fern',[(0,0,0),(.15,0,2.5),(0,0,4.6)],.28,.22,6); [o.leaf('fern',(0,0,z),(s*1.4,-.2,z+.5),.8) for z,s in((1.2,1),(2,-1),(2.9,1))]; o.c('Oak',(0,-.15,4.8),.65,.2,.6,10,(75,0,0)); M=o.T((0,-.15,4.8),(75,0,0))
    for i in range(14): a=i*math.tau/14; o.leaf('petY',M@V((C_(a)*.55,S_(a)*.55,.05)),M@V((C_(a)*1.4,S_(a)*1.4,.15)),.45,.07,(0,-1,.25))
def hang(o,m,n,ln,w,thorn=None):
    for i in range(n):
        x,y=o.rn.uniform(-1.5,1.5),o.rn.uniform(-.8,.8); H=ln*o.rn.uniform(.6,1); k=int(H/.8)+2; ps=[(x+.15*S_(j*1.3+i),y+.15*C_(j+i),-H*j/k) for j in range(k+1)]; o.path(m,ps,w,w*.6,5)
        for j in range(1,k): a=j*2.4+i; q=ps[j]; o.beam(thorn,q,(q[0]+C_(a)*.5,q[1]+S_(a)*.5,q[2]+.15),.18,.01) if thorn else o.leaf(m,q,(q[0]+C_(a)*.5,q[1]+S_(a)*.5,q[2]-.2),.35)
@P('Vines',anchor='ceiling')
def _(o): hang(o,'lfJungle',6,4,.12)
@P('ThornVines',anchor='ceiling')
def _(o): hang(o,'BlightwoodD',5,4,.24,'petR')
@P('Cactus')
def _(o):
    def arm(p,h,r): o.lathe('cactus',p,[(r*.8,0),(r,.3),(r,h-.35),(r*.6,h),(0,h+.1)],8); [o.beam('bone',(p[0]+x*r,p[1]+y*r,p[2]+z),(p[0]+x*(r+.22),p[1]+y*(r+.22),p[2]+z+.05),.06,.01,3) for z in[i*.9+.5 for i in range(int(h/.9))] for x,y in around(4,1,.39)]
    arm((0,0,0),6,.85)
    for s,z,h in((1,2.2,2.2),(-1,3,1.8)): o.beam('cactus',(s*.5,0,z),(s*1.7,0,z),.9,.9,8); arm((s*1.7,0,z-.4),h,.5)
    flower(o,(0,0,6),6.15,'petP',7,.5)
@P('Reeds')
def _(o): [(o.beam('fern',(x,y,0),(x*1.1,y*1.1,h),.14,.1),o.c('OakD',(x*1.1,y*1.1,h-.2),.17,.9,.15,6)) for x,y,h in((0,0,4.4),(.6,.3,3.6),(-.5,.4,3.9),(.2,-.5,3.1))]; tuft(o,'fern',9,3,.8,.25)
@P('LilyPad')
def _(o):
    def pad(x,y,r): vs=[(x,y,z) for z in(0,.12)]+[(x+C_(i*.5+.4)*r,y+S_(i*.5+.4)*r,z) for i in range(12) for z in(.02,.14)]; o.raw('lfOak',vs,[(0,2+2*i,4+2*i) for i in range(11)]+[(1,3+2*i,5+2*i) for i in range(11)]+[(2+2*i,3+2*i,5+2*i,4+2*i) for i in range(11)]+[(0,1,3,2),(0,1,25,24)])
    pad(0,0,1.6); pad(1.6,1.3,.8); pad(-1.4,1.2,.7)
    for r,z,n in((.75,.3,8),(.5,.6,6)): [o.leaf('petW',(-.2,.1,.15),(-.2+x,.1+y,z+.12),.36,.08) for x,y in around(n,r,z)]
    o.ball('petY',(-.2,.1,.4),.2)
@P('Seaweed')
def _(o):
    for x,y,h in((0,0,5),(.8,.4,3.8),(-.7,.3,4.3),(.1,-.7,3)): k=6; ps=[V((x+.35*S_(i*1.2+x),y,h*i/k)) for i in range(k+1)]; o.path('kelp',ps,.16,.08,4); [o.leaf('kelp',ps[i],ps[i]+V(((1 if i%2 else -1)*.8,.1,.7)),.42,.07,(0,1,0)) for i in range(1,k)]
@P('Coral')
def _(o):
    def br(p,d,l,w,k):
        e=p+d*l; o.beam('coral',p,e,w,w*.8,6)
        if not k: o.ball('coral',e,w*.55); return
        for s in(-1,1): br(e,(d+V((s*.6,o.rn.uniform(-.5,.5),.2))).normalized(),l*.75,w*.75,k-1)
    [br(V((x,y,0)),V((x*.4,y*.4,1)).normalized(),1.1,.45,2) for x,y in((0,0),(.8,.4),(-.8,.2))]; o.ball('petP',(.9,-.7,.3),.6,(.7,.6,.5)); o.ball('petY',(-.9,-.7,.2),.45)
def mush(o,p,h,r,m,st='wax'): o.lathe(st,p,[(r*.4,0),(r*.27,h*.5),(r*.3,h)],7); o.lathe(m,(p[0],p[1],p[2]+h-.05),[(r*.3,0),(r,-.05),(r*.95,r*.3),(r*.5,r*.7),(0,r*.8)],9)
@P('SmallMushroom')
def _(o): mush(o,(0,0,0),.9,.65,'petR'); mush(o,(.75,.3,0),.6,.42,'petR'); mush(o,(-.6,.35,0),.5,.36,'petR'); [o.ball('petW',(x,y,1.2),.11) for x,y in around(4,.45)]
@P('GiantGlowcap',light='6fc4ff')
def _(o): shroom(o,(0,0,0),5.5,2.4,lean=.4); mush(o,(1.5,-.6,0),1.6,.7,'lfCap'); mush(o,(-1.3,.4,0),1.1,.5,'lfCap')
@P('BerryBush')
def _(o): clump(o,'fern',(0,0,1.1),1.35,6); [o.ball('petR',(C_(a)*1.35*C_(e),S_(a)*1.35*C_(e)-.2,1.15+S_(e)*1.1),.2) for a,e in((-1.6,.2),(-1.1,.7),(-2.2,.6),(-.6,.1),(-2.7,.1),(.5,.6),(1.6,.5),(-1.7,1.1))]
@P('Pumpkin')
def _(o): [o.ball('pump',(x*.6,y*.6,.95),.9,(.75,.75,.95),2) for x,y in around(7)]; o.path('fern',[(0,0,1.7),(.1,0,2.1),(.35,0,2.3)],.35,.2); o.path('fern',[(.1,0,1.85),(1,.5,1.6),(1.6,.4,.6),(2,.2,.1)],.1); o.leaf('fern',(1.5,.4,.8),(2.4,.9,.8),.8)
@P('Sapling')
def _(o): o.ball('dirt',(0,0,0),.6,(.8,.8,.25)); o.path('Oak',[(0,0,0),(.1,0,.9),(0,0,1.9)],.18,.1); [o.leaf('lfOak',(0,0,z),(x,y,z+.45),.45) for z,(x,y) in zip((1,1.2,1.5,1.7,1.9),around(5,.8))]
@P('Dayleaf')
def _(o): [o.leaf('petY' if i%2 else 'grass',(0,0,.1),(x,y,1.2+.4*(i%2)),.55,.1) for i,(x,y) in enumerate(around(8,1.1))]; o.path('grass',[(0,0,0),(0,0,1.7)],.15); o.ball('petY',(0,0,1.85),.35)
@P('Moonpetal',light='8fe6ff')
def _(o): o.path('kelp',[(0,0,0),(.4,0,1),(.3,0,2),(-.3,0,2.5),(-.6,0,2.2)],.16,.1); [o.leaf('petB',(-.6,0,2.25),(-.6+x,y,1.35),.5,.08,(x,y,0)) for x,y in around(6,.45)]; o.part('Glow').ball('frost',(-.6,0,1.75),.2).part('Body'); tuft(o,'kelp',6,1,.6)
@P('Emberroot',light='ff5a1e')
def _(o): [o.path('AshwoodD',[(0,0,.5),(x*.7,y*.7,.6),(x*1.3,y*1.3,0)],.3,.1) for x,y in around(5)]; o.beam('AshwoodD',(0,0,.3),(0,0,1.2),.5,.3,6); [o.leaf('petR',(0,0,1),(x,y,1.9),.45,.1) for x,y in around(5,.6,.4)]; o.part('Glow').lathe('lava',(0,0,1.1),[(.2,0),(.3,.3),(0,.9)],6)
@P('Frostmint')
def _(o):
    for x,y in((0,0),(.7,.3),(-.6,.4)):
        o.beam('kelp',(x,y,0),(x*1.1,y,1.7),.12); [o.leaf('Ice',(x*1.05,y,z),(x*1.05+C_(a)*.6,y+S_(a)*.6,z+.2),.4,.08) for z in(.4,.9,1.4) for a in(z*2,z*2+3.14)]; o.lathe('Ice',(x*1.1,y,1.65),[(0,0),(.16,.2),(0,.6)],5)
@P('Blightcap',light='b5d13a')
def _(o):
    for p,h,r in(((0,0,0),1.5,.85),((.9,.3,0),.9,.55),((-.8,.3,0),1.1,.5)): mush(o,p,h,r,'lfBlight','bone'); [o.part('Glow').ball('ooze',(p[0]+x,p[1]+y,p[2]+h+r*.42),r*.17).part('Body') for x,y in around(4,r*.72)]
@P('Tidebloom')
def _(o): [o.leaf('kelp',(0,0,0),(x,y,.7),.6,.1) for x,y in around(6,1.3)]; o.lathe('petB',(0,0,.2),[(.25,0),(.3,.6),(.75,1.3),(.95,1.4),(.65,1.35),(.2,.7),(0,.7)],8); o.ball('petW',(0,0,1.2),.28); [o.beam('petY',(0,0,1),(x,y,1.7),.06) for x,y in around(4,.25)]
# ---------- Cave ----------
K=lambda n,**k:R(n,'Cave',**k)
def spikes(o,m,L_,s):
    for i,(x,y,r,h) in enumerate(L_): o.lathe(m,(x,y,-s*.04*i),[(r,0),(r*.7,s*h*.25),(r*.42,s*h*.55),(r*.2,s*h*.8),(0,s*h)],7)
@K('Stalactite',anchor='ceiling')
def _(o): spikes(o,'Stone',[(0,0,1,4.5),(1.2,.4,.55,2.4),(-1,.5,.6,3)],-1)
@K('Stalagmite')
def _(o): spikes(o,'Stone',[(0,0,1.1,4),(1.2,-.3,.6,2),(-1.1,.4,.65,2.6)],1)
@K('Icicle',anchor='ceiling')
def _(o): spikes(o,'Ice',[(0,0,.4,3.6),(.7,.1,.3,2.2),(-.65,.1,.33,2.8),(1.3,0,.22,1.4),(-1.3,0,.24,1.6)],-1)
def rock(o,m,p,r):
    for _ in range(1): o.raw(m,[(o.rn.gauss(0,1),o.rn.gauss(0,1),o.rn.gauss(0,1)) for _ in range(1)] and [tuple(V((o.rn.gauss(0,1),o.rn.gauss(0,1),o.rn.gauss(0,1))).normalized()*r) for _ in range(22)],None,o.T(p))
@K('SmallRocks')
def _(o): [rock(o,'Stone',(x,y,r*.6),r) for x,y,r in((0,0,.7),(1,.4,.45),(-.9,.3,.5),(.3,-.9,.35),(-.6,-.7,.25))]
@K('Boulder')
def _(o): o.ball('Stone',(0,0,1.9),1.9,(1.95,1.85,1.9),2); [rock(o,'Stone',(x*1.2,y*1.2,1.9+z),1) for x,y,z in((1,0,.3),(-.9,.4,-.3),(0,-1,.5),(.1,.9,.2),(-.2,-.2,.9))]
@K('CrystalCluster',light='a673ff')
def _(o): rock(o,'Stone',(0,0,.1),1.3); o.part('Glow'); [o.beam('Amethyst' if i%2 else 'magic',(x*.4,y*.4,.3),(x*(1.3+.3*(i%2)),y*1.4,h-.5),.5,.7,6).beam('Amethyst' if i%2 else 'magic',(x*(1.3+.3*(i%2)),y*1.4,h-.5),(x*(1.5+.35*(i%2)),y*1.6,h),.7,.01,6) for i,((x,y),h) in enumerate(zip(around(6,1,.3)+[(0,0)],(2.4,3,2,2.7,1.9,2.5,4)))]
def bone(o,a,b,w=.2): o.beam('bone',a,b,w); [o.ball('bone',p,w*.85) for p in(a,b)]
def skull(o,p,s=1): o.ball('bone',(p[0],p[1],p[2]+.5*s),.5*s,(.5*s,.58*s,.48*s),2); o.b('bone',(p[0],p[1]-.3*s,p[2]),(.5*s,.45*s,.35*s)); [o.ball('ink',(p[0]+a*.2*s,p[1]-.5*s,p[2]+.48*s),.13*s) for a in(-1,1)]
@K('BonePile')
def _(o): [bone(o,(x*1.2,y*1.2,.2+i*.07),(-x*.8,-y*.9,.35+i*.08)) for i,(x,y) in enumerate(around(7,1,.2))]; skull(o,(.1,-.3,.7),1.2); [o.ring('bone',(-1+i*.3,.7,.3),.5,.07,(80,0,70),9,4) for i in range(3)]
@K('HangingMoss',anchor='ceiling')
def _(o): [o.leaf('moss',(x,y,0),(x+o.rn.uniform(-.2,.2),y,-o.rn.uniform(1.4,3.6)),.5,.14,(0,1,0)) for x,y in[(o.rn.uniform(-1.7,1.7),o.rn.uniform(-.8,.8)) for _ in range(16)]]; [o.ball('moss',(x,0,0),.5,(.7,.8,.2)) for x in(-1.2,0,1.2)]
@K('WebStrand',anchor='wall')
def _(o):
    P_=[(C_(a)*r,-.15,2+S_(a)*r) for a,r in[(i*math.tau/8+.2,2+.4*(i%2)) for i in range(8)]]
    [o.beam('web',(0,-.15,2),p,.07,.05,3) for p in P_]; [o.beam('web',V((0,-.15,2)).lerp(V(P_[i]),t),V((0,-.15,2)).lerp(V(P_[(i+1)%8]),t),.05,n=3) for t in(.28,.52,.76) for i in range(8)]
@K('EggSac')
def _(o): [o.ball('egg',p,r,(r,r,r*1.25),2) for p,r in(((0,0,1),.85),((1,.3,.7),.6),((-.9,.2,.65),.55),((.3,-.8,.5),.45))]; [o.beam('web',(0,0,1.4),(x*2,y*2,0),.08,n=3) for x,y in around(9)]; [o.beam('web',(x*2,y*2,.02),(x*1.1,y*1.1,1.2),.06,n=3) for x,y in around(6,1,.3)]
@K('Geyser')
def _(o): o.lathe('Sandstone',(0,0,0),[(2,0),(1.6,.5),(1,1.2),(.8,1.4),(.5,1.4),(.45,.9),(0,.9)],10); [rock(o,'Sandstone',(x,y,.2),.45) for x,y in around(6,1.7)]; o.part('Glass').c('water',(0,0,.95),.46,.2,n=10)
@K('LavaVent',light='ff5a1e')
def _(o): o.lathe('Basalt',(0,0,0),[(2,0),(1.5,1),(.95,2.2),(.6,2.2),(.55,1.6),(0,1.6)],8); [rock(o,'Basalt',(x,y,.3),.6) for x,y in around(5,1.7)]; o.part('Glow').c('lava',(0,0,1.65),.56,.2,n=8); [o.path('lava',[(x*.8,y*.8,2.25),(x*1.32,y*1.32,1.25),(x*1.75,y*1.75,.45)],.22,.12) for x,y in around(3,1,-1.9)]
@K('Fossil',anchor='wall')
def _(o): o.raw('Sandstone',[(C_(a)*r,y,2+S_(a)*r*.95) for a,r in[(i*.7,1.95-.25*(i%3)) for i in range(9)] for y in(0,-.4)]); [o.beam('bone',(C_(t)*(.15+t*.16),-.45,2+S_(t)*(.15+t*.16)),(C_(t+.5)*(.15+(t+.5)*.16),-.45,2+S_(t+.5)*(.15+(t+.5)*.16)),.16+t*.03,.18+t*.03,5) for t in[i*.5 for i in range(17)]]
@K('RootTangle')
def _(o): [o.path('JungleD',[(x*1.8,y*1.8,0),(x*1.1+y*.6,y*1.1-x*.6,1.3),(-x*.5+y*.4,-y*.5-x*.4,1.8+i*.12),(-x*1.6,-y*1.6,0)],.45,.16,6) for i,(x,y) in enumerate(around(7,1,.2))]; [o.leaf('moss',(x,y,1.3),(x*1.5,y*1.5,1.5),.4) for x,y in around(4,.8)]
# ---------- Liquids ----------
for n,m,l in(('Water','water',None),('Lava','lava','ff5a1e'),('Honey','honey',None),('BlightOoze','ooze','b5d13a')):
    @R(n,'Liquids',light=l)
    def _(o,m=m,n=n):
        o.part('Glow' if n in('Lava','BlightOoze') else 'Glass'); k=8; H=lambda x,y:3.45+.14*S_(x*math.tau/k*2)+.12*C_(y*math.tau/k)
        vs=[(-2+4*x/k,-2+4*y/k,H(x,y)) for x in range(k+1) for y in range(k+1)]; N=len(vs); ed=[i*(k+1) for i in range(k+1)]+[k*(k+1)+i for i in range(1,k+1)]+[i*(k+1)+k for i in range(k-1,-1,-1)]+[i for i in range(k-1,0,-1)]
        vs+=[(vs[i][0],vs[i][1],0) for i in ed]; f=[(x*(k+1)+y,(x+1)*(k+1)+y,(x+1)*(k+1)+y+1,x*(k+1)+y+1) for x in range(k) for y in range(k)]; E=len(ed); f+=[(ed[i],ed[(i+1)%E],N+(i+1)%E,N+i) for i in range(E)]+[tuple(range(N,N+E))]; o.raw(m,vs,f)
        if n!='Water': [o.ball(m,(x,y,3.45),r,(r,r,r*.7)) for x,y,r in((-.9,-.6,.42),(.8,.5,.3),(.4,-1.1,.24),(-.7,1,.28))]
# ---------- Machines ----------
Q=lambda n,**k:R(n,'Machines',**k)
def plate(o,m='steel',z=1.6): o.b('dark',(0,-.12,2-z/2),(z,.24,z)); [o.ball('brass',(a*(z/2-.18),-.26,2+b*(z/2-.18)),.08) for a in(-1,1) for b in(-1,1)]
@Q('Wire')
def _(o): [o.beam(m,(-2,y,.12),(2,y,.12),.17,n=6) for m,y in(('cRed',-.25),('cYellow',0),('cBlue',.25))]; [o.b('dark',(x,0,0),(.3,.9,.28)) for x in(-1.2,1.2)]
@Q('Lever',anchor='wall')
def _(o): plate(o); o.b('steel',(0,-.35,1.6),(.5,.3,.8)); o.part('Handle',(0,-.45,2)).beam('Oak',(0,-.45,2),(0,-1.3,3),.2).ball('cRed',(0,-1.35,3.06),.26)
@Q('Button',anchor='wall')
def _(o): plate(o); o.ring('steel',(0,-.28,2),.48,.1,(90,0,0),12); o.part('Press',(0,-.25,2)).c('cRed',(0,-.2,2),.42,.35,.36,12,(90,0,0))
@Q('PressurePlate')
def _(o): o.b('Basalt',(0,0,0),(3.6,3.6,.15)); o.part('Press',(0,0,.15)).b('Stone',(0,0,.15),(3,3,.18)).b('brass',(0,0,.3),(1,1,.06),(0,0,45))
@Q('Timer')
def _(o): o.b('dark',(0,0,0),(2,1.3,.3)); o.b('Copper',(0,0,.3),(1.8,1.1,1.9)); o.c('paper',(0,-.52,1.25),.7,.1,n=12,r=(90,0,0)); o.ring('brass',(0,-.6,1.25),.72,.08,(90,0,0),12); [o.b('dark',(x*.55,-.63,1.2+y*.55),(.08,.04,.1)) for x,y in around(4)]; o.part('Hand',(0,-.66,1.25)).b('cRed',(0,-.67,1.2),(.09,.05,.6)); o.part('Body'); [o.c('brass',(x,0,2.2),.25,.3,.15) for x in(-.5,.5)]
@Q('MotionSensor',anchor='wall',light='7dffc4')
def _(o): plate(o); o.beam('steel',(0,-.2,2),(0,-.7,2.1),.3); o.part('Head',(0,-.7,2.1)).ball('steel',(0,-1,2.1),.62,d=2).ring('dark',(0,-1.45,2.1),.38,.1,(90,0,0),10); o.part('Glow').ball('mint',(0,-1.45,2.1),.32)
@Q('LogicGate')
def _(o): o.b('dark',(0,0,0),(2.6,2,.35)); o.raw('Emerald',[(x,y,z) for x,y in((-.8,-.7),(-.8,.7),(.4,.7),(.9,.25),(.9,-.25),(.4,-.7)) for z in(.35,.75)]); [o.b('brass',(-1.1,y,.35),(.7,.18,.18)) for y in(-.4,.4)]; o.b('brass',(1.1,0,.35),(.5,.18,.18)); o.ball('cRed',(0,0,.8),.2)
@Q('DartTrap')
def _(o): o.b('Stone',(0,.1,0),(4,3.8,4)); o.b('Basalt',(0,-1.8,.8),(2.6,.35,2.4)); [o.ring('Iron',(x,-2,z),.3,.09,(90,0,0),8) for x in(-.65,.65) for z in(1.4,2.6)]; [o.ball('ink',(x,-1.98,z),.25,(.27,.05,.27)) for x in(-.65,.65) for z in(1.4,2.6)]; o.beam('Copper',(-.65,-1.9,2.6),(-.65,-2.7,2.6),.2,.01)
@Q('FlameTrap',light='ff9a2e')
def _(o): o.b('Basalt',(0,0,0),(4,4,2.8)); [o.b('dark',(x,y,2.7),(.7,.7,.35)) for x in(-1.6,1.6) for y in(-1.6,1.6)]; o.lathe('dark',(0,0,2.8),[(1.3,0),(.9,.7),(1.1,.95),(.75,.95),(.6,.3),(0,.3)],8); [o.b('cOrange',(x,-2.02,.9),(.35,.08,1.2),(0,25,0)) for x in(-1.2,-.4,.4,1.2)]; flame(o,(0,0,3.2),1.2)
@Q('SwingingBlade',anchor='ceiling')
def _(o): o.b('dark',(0,0,-.4),(1.8,1.6,.4)); [o.b('steel',(0,y,-1),(.7,.25,.7)) for y in(-.45,.45)]; o.part('Blade',(0,0,-.7)).beam('steel',(0,0,-.7),(0,0,-6),.28).c('brass',(0,.35,-.7),.25,.7,r=(90,0,0)); o.raw('Silver',[(C_(a)*2.1,0,-5.4+S_(a)*1.9) for a in[math.pi+i*math.pi/8 for i in range(9)]]+[(x,y,-5.5) for x in(-1.4,1.4) for y in(-.15,.15)]+[(0,y,-5) for y in(-.15,.15)])
@Q('FallingBoulderTrap',anchor='ceiling')
def _(o): o.b('Stone',(0,0,-.5),(4,4,.5)); [o.beam('OakD',(x,y,-.4),(x,y,-2.4),.35) for x in(-1.7,1.7) for y in(-1.7,1.7)]; [o.part(n,(s*1.7,0,-2.5)).b('Oak',(s*.87,0,-2.6),(1.65,3.4,.25)).b('Iron',(s*.87,-1,-2.65),(1.66,.3,.35)).b('Iron',(s*.87,1,-2.65),(1.66,.3,.35)) for n,s in(('TrapdoorL',-1),('TrapdoorR',1))]; o.part('Boulder',(0,0,-1.45)).ball('Stone',(0,0,-1.45),1.1,(1.25,1.25,.9),2)
@Q('Pump')
def _(o): o.b('dark',(0,0,0),(3.2,2,.4)); o.c('Copper',(-.6,0,.4),.8,2.2,n=10); o.ring('brass',(-.6,0,1),.82,.09); o.ring('brass',(-.6,0,2.1),.82,.09); o.ball('Copper',(-.6,0,2.6),.78,(.78,.78,.4)); o.path('steel',[(0,0,1),(1.1,0,1),(1.1,0,2.4),(1.1,-1.2,2.4)],.5,n=8); o.ring('brass',(1.1,-1.15,2.4),.32,.09,(90,0,0)); o.part('Wheel',(-.6,-.95,1.55)).ring('cRed',(-.6,-1,1.55),.45,.08,(90,0,0)).beam('dark',(-.6,-.7,1.55),(-.6,-1.05,1.55),.15).beam('cRed',(-1,-1,1.55),(-.2,-1,1.55),.1)
@Q('Teleporter',light='6fc4ff')
def _(o): o.lathe('dark',(0,0,0),[(2,0),(2,.3),(1.7,.5),(0,.5)],12); o.part('Glow').c('cap',(0,0,.48),1.3,.1,n=12); o.part('Body'); o.ring('Silver',(0,0,.52),1.4,.12,n=12); [(o.path('steel',[(x*1.7,y*1.7,.3),(x*2.1,y*2.1,2),(x*1.6,y*1.6,3.6)],.4,.2),o.part('Glow').ball('cap',(x*1.5,y*1.5,3.7),.25).part('Body')) for x,y in around(3,1,.52)]
@Q('Cannon')
def _(o):
    [o.b('OakD',(x,.2,.7),(.4,3,.9)) for x in(-.75,.75)]; o.b('Oak',(0,.4,.7),(1.2,2,.4)); [(o.c('Oak',(x-.15,y,.75),.75,.3,n=10,r=(0,90,0)),o.ring('Iron',(x,y,.75),.75,.1,(0,90,0),12),o.ball('Iron',(x,y,.75),.25)) for x in(-1.15,1.15) for y in(-.7,1.1)]
    o.part('Barrel',(0,.3,1.9)).lathe('dark',(0,1.5,1.7),[(0,-.3),(.6,0),(.75,.3),(.55,2.8),(.75,3.1),(.7,3.4),(.4,3.4),(.4,2),(0,2)],10,(75,0,0)); [o.ring('brass',(0,1.5-S_(1.31)*t,1.7+C_(1.31)*t),r,.07,(75,0,0)) for t,r in((.6,.74),(2,.63))]
@Q('ExplosiveBarrel')
def _(o): barrel(o,'cRed','dark'); o.b('paper',(0,-1.42,1.2),(1.1,.12,1.1),(0,45,0)); flame(o,(0,-1.5,1.4),.5,'fire','flame') if 0 else o.leaf('cOrange',(0,-1.53,1.35),(0,-1.53,2.2),.5,.05,(0,1,0)); o.path('rope',[(0,0,3.2),(.1,0,3.8),(.4,0,4),(.6,.1,4.3)],.12)
@Q('Fan')
def _(o): o.b('dark',(0,0,0),(2.4,1.6,.3)); o.b('steel',(0,.3,.3),(.4,.4,1.4)); [o.ring('steel',(0,y,2.8),1.6,.09,(90,0,0),14) for y in(-.45,.35)]; [o.beam('steel',(x*1.6,-.45,2.8+y*1.6),(x*1.6,.35,2.8+y*1.6),.1) for x,y in around(6)]; [o.beam('steel',(0,-.5,2.8),(x*1.6,-.45,2.8+y*1.6),.06) for x,y in around(8)]; o.b('dark',(0,.35,2.45),(.8,.6,.7)); o.part('Blades',(0,0,2.8)); [o.raw('Copper',[(x*.2,0,y*.2),(x*1.35-y*.4,.18,y*1.35+x*.4),(x*1.35+y*.4,-.18,y*1.35-x*.4),(x*.2,.06,y*.2),(x*1.3-y*.4,.24,y*1.3+x*.4),(x*1.3+y*.4,-.12,y*1.3-x*.4)],None,o.T((0,0,2.8))) for x,y in around(4)]; o.ball('brass',(0,-.1,2.8),.3)
# ---------- Decor ----------
D=lambda n,**k:R(n,'Decor',**k)
@D('Painting',anchor='wall')
def _(o): o.b('cBlue',(0,-.1,.4),(5.2,.14,3.2)); [o.b('Gold',(0,-.18,z),(5.8,.36,.4)) for z in(.1,3.5)]; [o.b('Gold',(x,-.18,.5),(.4,.36,3)) for x in(-2.7,2.7)]; o.raw('Granite',[(x,y,z) for x,z in((-2.4,.5),(1,.5),(-.9,2.9)) for y in(-.15,-.21)]); o.raw('Amethyst',[(x,y,z) for x,z in((-.5,.5),(2.5,.5),(1.2,2.3)) for y in(-.15,-.25)]); o.c('petY',(1.7,-.15,2.9),.35,.08,n=10,r=(90,0,0)); o.b('lfOak',(0,-.22,.5),(5,.12,.5)); o.beam('OakD',(1.9,-.28,.8),(1.9,-.28,1.4),.12); o.ball('lfOak',(1.9,-.28,1.6),.35,(.4,.06,.4))
@D('Banner',anchor='wall')
def _(o): o.beam('OakD',(-1.5,-.3,6),(1.5,-.3,6),.25,n=6); [o.ball('Gold',(x,-.3,6),.24) for x in(-1.55,1.55)]; o.raw('cPurple',[(x,y,z) for x,z in((-1.2,6),(1.2,6),(1.2,1.2),(-1.2,1.2),(0,.4)) for y in(-.26,-.34)]); [o.b('Gold',(x,-.3,1.2),(.14,.12,4.7)) for x in(-1.05,1.05)]; [o.leaf('petY',(0,-.36,3.6),(x,-.36,3.6+y),.35,.05,(0,1,0)) for x,y in around(8,.85)]; o.ball('Gold',(0,-.36,3.6),.3,(.3,.1,.3))
@D('TrophyMount',anchor='wall')
def _(o): o.raw('OakD',[(x,y,z) for x,z in((-1.3,3.4),(1.3,3.4),(1.4,1.8),(0,.3),(-1.4,1.8)) for y in(0,-.3)]); o.b('brass',(0,-.35,.9),(1,.12,.35)); skull(o,(0,-.75,1.6),1.4); [o.path('bone',[(s*.5,-.6,2.6),(s*1.3,-.8,3),(s*1.5,-1,3.9)],.35,.04,6) for s in(-1,1)]
@D('Statue')
def _(o):
    o.b('Granite',(0,0,0),(2.8,2.8,.6)); o.b('Marble',(0,0,.6),(2.2,2.2,.9)); o.ball('Marble',(0,0,2.9),1,(.95,.8,1.4),2); o.ball('Marble',(0,-.1,4.5),.75,(.85,.75,.7),2); [o.beam('Marble',(s*.45,-.1,4.9),(s*.75,-.1,5.6),.4,.02) for s in(-1,1)]; [o.c('Granite',(s*.33,-.7,4.6),.26,.12,n=8,r=(90,0,0)) for s in(-1,1)]; o.beam('Gold',(0,-.75,4.35),(0,-1.05,4.1),.22,.02); [o.leaf('Marble',(s*.7,0,3.8),(s*1.15,.3,1.7),.9,.3,(s,0,0)) for s in(-1,1)]; [o.b('Granite',(s*.35,-.5,1.5),(.4,.6,.25)) for s in(-1,1)]
@D('Vase')
def _(o): o.lathe('petB',(0,0,0),[(.5,0),(.95,.9),(.9,1.5),(.4,2.3),(.6,2.7),(.45,2.7),(.25,2.3),(0,2.2)],12); [o.ring('Gold',(0,0,z),r,.06,n=12) for z,r in((.5,.76),(1.7,.77))]
@D('FlowerPot')
def _(o): o.lathe('clay',(0,0,0),[(.55,0),(.8,1),(.95,1),(.95,1.3),(.78,1.3),(.75,1.1),(0,1.1)],9); o.c('dirt',(0,0,1),.76,.15,n=9); [flower(o,(x,y,1.1),h,m,5,.42) for x,y,h,m in((0,0,2.5,'petR'),(.4,.2,2.1,'petW'),(-.4,.1,2.2,'petP'))]
@D('Rug')
def _(o): o.b('cRed',(0,0,0),(7.6,4.8,.1),ch=0); o.b('cYellow',(0,0,.02),(7,4.2,.1),ch=0); o.b('cBlue',(0,0,.04),(6.6,3.8,.1),ch=0); [o.b('cYellow',(x,0,.06),(1.3,1.3,.1),(0,0,45),0) for x in(-2,0,2)]; [o.b('cRed',(x,0,.08),(.7,.7,.1),(0,0,45),0) for x in(-2,0,2)]; [o.b('petW',(s*3.95,-2.2+i*.49,0),(.35,.18,.06),ch=0) for s in(-1,1) for i in range(10)]
@D('Curtain',anchor='wall')
def _(o): o.beam('brass',(-2.4,-.4,7),(2.4,-.4,7),.18,n=6); [o.ball('brass',(x,-.4,7),.22) for x in(-2.45,2.45)]; [o.part('Curtain'+n,(s*2.1,-.4,7)).beam('cRed' if i%2 else 'cPink',(s*(2-i*.33),-.4-.1*(i%2),6.95),(s*(2.1-i*.24),-.4-.1*(i%2),.1),.4,.45,6) for n,s in(('L',-1),('R',1)) for i in range(5)]; [o.part('Curtain'+n).b('Gold',(s*1.55,-.42,2.8),(1.5,.7,.25)) for n,s in(('L',-1),('R',1))]
@D('Mirror')
def _(o): [o.path('RadiantwoodD',[(s*1.4,-.6,0),(s*1.25,0,.8),(s*1.25,0,3.2)],.25) for s in(-1,1)]; [o.b('RadiantwoodD',(s*1.25,.4,0),(.25,1,.25)) for s in(-1,1)]; o.part('Mirror',(0,0,3.2)).lathe('Gold',(0,.15,3.2),[(1.1,0),(1.1,.25),(.9,.32),(0,.32)],16,(90,0,0),1,1.75); o.lathe('Diamond',(0,-.16,3.2),[(.9,0),(.88,.06)],16,(90,0,0),1,1.8)
@D('Sign')
def _(o): o.b('OakD',(0,.15,0),(.35,.35,2.6)); o.b('OakL',(0,-.05,1.5),(3.4,.25,1.8)); [o.b('OakD',(0,-.1,z),(3.6,.3,.2)) for z in(1.4,3.2)]; [o.b('ink',(0,-.19,z),(w,.04,.14),ch=0) for z,w in((2.75,2.4),(2.4,2),(2.05,2.2))]
@D('Mannequin')
def _(o): o.c('OakD',(0,0,0),1,.3,n=10); o.b('dark',(0,.3,.3),(.2,.2,2)); [o.b('PineL',(x,0,.3),(.8,.8,1.9),ch=.15) for x in(-.45,.45)]; o.b('PineL',(0,0,2.25),(1.8,.95,1.9),ch=.2); [(o.ball('Pine',(x,0,3.85),.42),o.b('PineL',(x*1.05,0,2),(.65,.7,1.7),ch=.15)) for x in(-1.25,1.25)]; o.b('Pine',(0,0,4.1),(.4,.4,.3)); o.ball('PineL',(0,0,4.95),.65,(.6,.6,.7),2)
@D('Fireplace',light='ff9a2e')
def _(o): o.b('Stone',(0,-.2,0),(6,3,.4)); [o.b('brick',(x,0,.4),(1.4,2.4,3)) for x in(-2.1,2.1)]; o.b('brick',(0,.9,.4),(2.8,.6,3)); o.b('Stone',(0,0,3.4),(5.6,2.4,.5)); o.b('OakD',(0,-.15,3.9),(6.2,2.9,.35)); o.b('brick',(0,.4,4.25),(3,1.6,3.7)); [o.beam('Oak',(-1,-.3+i*.35,.55+i*.12),(1,-.1+i*.2,.6+i*.1),.35,n=6) for i in range(3)]; flame(o,(0,-.1,.7),1.8); candle(o,(-2.4,-.5,4.25),.5); o.lathe('petB',(2.3,-.3,4.25),[(.25,0),(.4,.4),(.15,.8),(.25,.95),(0,.9)],8); [o.b('dark',(x,-1.3,.4),(.12,.12,1)) for x in(-1.2,-.6,0,.6,1.2)]; o.b('dark',(0,-1.3,1.4),(2.7,.14,.12))
@D('Fountain')
def _(o): o.lathe('Marble',(0,0,0),[(3,0),(3,.5),(2.8,.6),(2.8,1.3),(3.05,1.4),(3.05,1.65),(2.5,1.65),(2.5,.6),(0,.6)],16); o.lathe('Marble',(0,0,.6),[(.8,0),(.45,.5),(.4,2),(.6,2.3),(1.6,2.9),(1.6,3.1),(1.35,3.1),(.5,2.7),(0,2.7)],12); o.lathe('Marble',(0,0,3.2),[(.3,0),(.2,.6),(.4,1),(0,1.4)],8); o.part('Glass').c('water',(0,0,1.2),2.52,.15,n=16).c('water',(0,0,3.4),1.35,.12,n=12); [o.path('water',[(x*1.4,y*1.4,3.6),(x*1.9,y*1.9,3.3),(x*2.1,y*2.1,1.3)],.22,.28) for x,y in around(6)]
def fish(o,m,p,s,d): o.ball(m,p,.3*s,(.42*s,.12*s,.26*s)); o.leaf(m,(p[0]-d*.7*s,p[1],p[2]),(p[0]-d*.2*s,p[1],p[2]),.45*s,.05,(0,1,0)); o.ball('ink',(p[0]+d*.27*s,p[1]-.08*s,p[2]+.06*s),.05*s)
@D('FishTank')
def _(o): o.b('OakD',(0,0,0),(4.2,2.2,.4)); o.b('Sand' if 0 else 'Sandstone',(0,0,.4),(3.9,1.9,.35)); [o.b('dark',(x,y,.4),(.15,.15,2.6)) for x in(-1.98,1.98) for y in(-.98,.98)]; [o.b('dark',(0,y,2.95),(4.2,.18,.18)) for y in(-1,1)]; [o.b('dark',(x,0,2.95),(.18,1.9,.18)) for x in(-2,2)]; [o.leaf('kelp',(x,.4,.7),(x+.2,.4,h),.35,.06,(0,1,0)) for x,h in((-1.5,2.2),(-1.2,1.8),(1.4,2),(1.6,1.5))]; o.ball('coral',(.6,.3,.9),.35); fish(o,'pump',(-.4,-.1,1.7),1.3,1); fish(o,'petB',(.9,-.2,2.1),1,-1); o.part('Glass').b('glass',(0,0,.76),(3.8,1.8,1.95),ch=0)
@D('Birdcage',anchor='ceiling')
def _(o): [o.ring('brass',(0,0,-.3-i*.35),.18,.05,(90,0,90*(i%2)),8,4) for i in range(3)]; [o.path('brass',[(x,y,-4),(x,y,-2.2),(x*.7,y*.7,-1.5),(0,0,-1.15)],.08,n=4) for x,y in around(10)]; [o.ring('brass',(0,0,z),1,.07,n=12) for z in(-3.2,-2.2)]; o.lathe('brass',(0,0,-4.2),[(1.1,0),(1.15,.25),(0,.25)],12); o.beam('Oak',(-.9,0,-3),(.9,0,-3),.12); o.ball('petY',(0,0,-2.6),.35,(.32,.42,.36)); o.ball('petY',(0,-.25,-2.2),.24); o.beam('pump',(0,-.45,-2.2),(0,-.68,-2.24),.12,.01); o.leaf('cBlue',(0,.3,-2.6),(0,1,-2.9),.28); [o.ball('ink',(s*.12,-.43,-2.13),.045) for s in(-1,1)]
@D('Piano')
def _(o): o.b('OakD',(0,.5,0),(6,1.6,5)); o.b('Oak',(0,.4,5),(6.4,2,.3)); o.b('OakD',(0,-.9,2.3),(6,1.6,.4)); [leg(o,'Oak',x,-1.4,0,2.35,.5) for x in(-2.6,2.6)]; [o.b('petW',(-2.6+i*.4,-1.05,2.7),(.37,1.1,.14),ch=0) for i in range(14)]; [o.b('ink',(-2.4+i*.4,-.8,2.82),(.2,.65,.14),ch=0) for i in range(13) if i%7 not in(2,6)]; [o.b('OakD',(x,-1,2.7),(.3,1.5,.35)) for x in(-2.9,2.9)]; o.b('paper',(0,-.45,3.3),(1.8,.08,1.2),(-10,0,0)); [o.b('Oak',(x,-.32,.6),(2.2,.1,1.4)) for x in(-1.5,1.5)]; [o.b('Gold',(x,-.6,.1),(.2,.6,.12)) for x in(-.3,.3)]
@D('Sink')
def _(o): o.b('Pine',(0,.1,0),(3.4,2.4,2.5)); [o.b('PineL',(x,-1.12,.3),(1.4,.12,1.9)) for x in(-.8,.8)]; [o.ball('brass',(x,-1.25,1.4),.12) for x in(-.25,.25)]; o.lathe('Marble',(0,0,2.5),[(1.75,0),(1.85,.5),(1.4,.5),(1.1,.15),(0,.12)],8,sy=.72); o.path('Silver',[(0,1,2.9),(0,1,3.9),(0,.5,4.1),(0,.1,3.7)],.22); [o.ball(m,(x,1,3.2),.2) for m,x in(('cRed',-.6),('cBlue',.6))]; o.part('Glass').c('water',(0,0,2.7),.85,.08,n=8)
@D('Throne')
def _(o): o.b('Granite',(0,0,0),(4.4,3.8,.6)); o.b('Gold',(0,.1,.6),(3.2,2.8,1.4)); o.b('cRed',(0,-.1,2),(2.5,2.4,.35),ch=.12); o.b('Gold',(0,1.3,2),(3.2,.5,4.4)); o.b('cRed',(0,1,2.5),(2.3,.2,3.2),ch=.08); [(o.b('Gold',(x,-.1,2),(.45,2.6,1.4)),o.ball('Gold',(x,-1.3,3.5),.38),o.b('Gold',(x,1.3,2),(.5,.7,5)),o.lathe('Ruby',(x,1.3,7),[(.2,0),(.3,.3),(0,.8)],6)) for x in(-1.6,1.6)]; [o.leaf('Gold',(0,1.3,6.2),(x,1.3,6.2+h),.6,.15,(0,1,0)) for x,h in((-1,1),(-.5,1.5),(0,1.9),(.5,1.5),(1,1))]; o.ball('Ruby',(0,1,6.3),.3)
@D('Bell')
def _(o): o.b('OakD',(0,0,0),(4.4,1.8,.4)); [(o.b('Oak',(x,0,.4),(.4,.5,4.8)),o.beam('OakD',(x*1.05,-.7,.4),(x,0,2),.25),o.beam('OakD',(x*1.05,.7,.4),(x,0,2),.25)) for x in(-1.9,1.9)]; o.b('Oak',(0,0,5.1),(4.8,.6,.45)); o.part('Bell',(0,0,5.1)).lathe('brass',(0,0,2.4),[(1.35,0),(1.2,.25),(.9,1),(.8,1.8),(.4,2.2),(.15,2.7),(0,2.7),(0,2),(.65,1.7),(1.1,0)],12).ring('Gold',(0,0,2.75),1.17,.07,n=12); o.part('Clapper',(0,0,4.4)).beam('dark',(0,0,4.4),(0,0,2.4),.12).ball('dark',(0,0,2.3),.28)
@D('MusicPlayer')
def _(o): o.b('JungleD',(0,0,0),(2.8,2.8,.3)); o.b('Jungle',(0,0,.3),(2.5,2.5,1.1)); o.b('Gold',(0,-1.27,.55),(1.4,.1,.5)); o.part('Disc',(0,-.2,1.45)).c('ink',(0,-.2,1.42),1,.1,n=14).c('cRed',(0,-.2,1.5),.35,.05,n=10); o.part('Body').path('brass',[(.9,.9,1.4),(.9,.9,2.6),(.5,.5,3)],.25,.3,6).lathe('brass',(.5,.5,2.9),[(.2,0),(.35,.7),(.8,1.4),(1.5,1.9),(1.3,1.85),(.6,1.3),(0,.6)],10,(40,-12,0)); o.beam('Silver',(.9,.8,1.75),(.35,-.1,1.6),.1); o.part('Crank',(1.25,0,.9)).path('steel',[(1.2,0,.9),(1.7,0,.9),(1.7,0,1.4),(2.1,0,1.4)],.12)
# ---------- Loot ----------
O=lambda n,**k:R(n,'Loot',**k)
@O('ClayPot')
def _(o): o.lathe('clay',(0,0,0),[(.6,0),(1.15,.8),(1.1,1.5),(.65,2),(.85,2.3),(.65,2.3),(.5,2),(0,1.9)],10); [o.ring('OakD',(0,0,z),r,.06) for z,r in((1.05,1.14),(1.4,1.1))]; [o.beam('OakD',(x*1.14,y*1.14,1.05),(x*1.1,y*1.1,1.4),.09) for x,y in around(10)]
@O('CryptUrn')
def _(o): o.lathe('Granite',(0,0,0),[(.8,0),(.8,.25),(.4,.45),(1.05,1.5),(1,2),(.6,2.3)],8); o.part('Lid',(0,0,2.3)).lathe('Granite',(0,0,2.3),[(.8,0),(.75,.2),(.25,.5),(.3,.75),(0,.95)],8); o.part('Body'); skull(o,(0,-.85,1.2),.65); [o.path('Silver',[(s*.95,0,1.9),(s*1.45,0,1.8),(s*1.3,0,1.2),(s*.85,0,1.1)],.14) for s in(-1,1)]
def deco(n,W,D_,T,fn,**k):
    @O(n,**k)
    def _(o): chestbox(o,W,D_,T,k.get('flat',0)); o.part('Body'); fn(o)
deco('GoldChest','Gold','brass','Ruby',lambda o:[o.b('Emerald',(x,-1.3,.8),(.4,.2,.4),(0,45,0)) for x in(-.75,.75)])
deco('FrostChest','Ice','Sapphire','Silver',lambda o:[o.beam('Ice',(x,y,.1),(x*1.25,y*1.3,1.4),.45,.02,5) for x in(-1.7,1.7) for y in(-1.1,1.1)])
deco('OvergrownChest','JungleD','Jungle','moss',lambda o:([o.path('fern',[(x,-1.35,0),(x+.3,-1.4,.8),(x-.1,-1.38,1.6)],.14) for x in(-.9,.8)],[o.leaf('lfJungle',(x,-1.35,.9),(x+.5,-1.6,1.2),.45) for x in(-.9,.6)],flower(o,(1.5,-1.5,0),1,'petP',5,.4)))
deco('SunkenChest','AshwoodD','kelp','Copper',lambda o:([o.lathe('petW',(x,y,z),[(.25,0),(.12,.25),(0,.2)],6,(90,0,0)) for x,y,z in((-.8,-1.25,.6),(.9,-1.25,1),(.6,-1.25,.4))],o.beam('coral',(1.6,-1.2,0),(2,-1.4,1.2),.3,.15,6),o.beam('coral',(1.8,-1.3,.6),(1.6,-1.6,1.1),.2,.1,6),[o.leaf('kelp',(-1.7,-1.2,0),(-1.9+i*.3,-1.4,1.6-i*.3),.35,.06,(0,1,0)) for i in range(3)]))
deco('CinderChest','Basalt','dark','Cinderite',lambda o:(o.part('Glow'),[o.path('lava',[(x-.2,-1.27,.4),(x+.1,-1.27,.8),(x-.1,-1.27,1.1),(x+.2,-1.27,1.5)],.12) for x in(-.7,.8)]),light='ff5a1e')
deco('SkyChest','Marble','petB','Gold',lambda o:([o.leaf('petW',(s*1.75,.2,1.2),(s*(3.2-i*.4),.5,2.6-i*.6),.6,.12,(0,1,0)) for s in(-1,1) for i in range(3)],[o.ball('petW',(x,y,.1),.5) for x in(-1.6,0,1.6) for y in(-1.3,1.3)]))
deco('LockedCryptChest','crypt','Granite','dark',lambda o:([o.ring('steel',(-1.6+i*.4,-1.42,1.05),.24,.06,(90 if i%2 else 20,0,0),8,4) for i in range(9)],o.b('brass',(0,-1.6,.55),(.8,.35,.8)),o.ring('steel',(0,-1.6,1.4),.28,.08,(90,0,0)),o.b('ink',(0,-1.79,.8),(.14,.05,.32))))
@O('CoinPile')
def _(o):
    o.lathe('Gold',(0,0,0),[(1.6,0),(1.1,.5),(.4,.95),(0,1.05)],10)
    for i in range(34): a=o.rn.random()*6.3; r=1.75*o.rn.random()**.5; o.c(o.rn.choice(['Gold','Gold','Silver','Copper']),(C_(a)*r,S_(a)*r,max(.02,1-r*.62)),.26,.09,n=8,r=(o.rn.uniform(-35,35),o.rn.uniform(-35,35),0))
@O('AbandonedBackpack')
def _(o): o.b('leather',(0,0,0),(2,1.3,2.2),ch=.25); o.b('cGreen',(0,-.1,1.5),(2.1,1.5,.9),ch=.2); o.b('leather',(0,-.8,.25),(1.3,.5,.9),ch=.12); [(o.b('OakD',(x,-.87,.9),(.2,.1,1.1)),o.b('brass',(x,-.93,1.2),(.3,.1,.3))) for x in(-.6,.6)]; o.beam('cBlue',(-1.2,0,2.6),(1.2,0,2.6),.7,n=8); [o.b('leather',(x,0,2.2),(.18,.85,.8)) for x in(-.6,.6)]; o.beam('Oak',(1.2,.1,0),(1.25,.1,2.5),.15); o.b('Iron',(1.25,.1,2.4),(.25,1,.25)); o.b('paper',(-1.5,-.8,0),(.8,1,.06),(0,0,20))
@O('MiningCart')
def _(o): o.raw('steel',[(x*(1.9 if z>1 else 1.4),y*(1.3 if z>1 else 1),z) for x in(-1,1) for y in(-1,1) for z in(.8,2.2)]); [o.b('dark',(0,y,2.1),(4.1,.25,.35)) for y in(-1.3,1.3)]; [o.b('dark',(x,0,2.1),(.25,2.5,.35)) for x in(-1.93,1.93)]; [o.beam('dark',(x,-1.08,.8),(x*1.3,-1.36,2.2),.25) for x in(-1,0,1)]; o.b('dark',(0,0,.55),(3,1.6,.3)); [o.part('Wheel%d'%(i+1),(x,y,.5)).c('Iron',(x,y+.12,.5),.5,.24,n=10,r=(90,0,0)).c('brass',(x,y+.18,.5),.18,.36,n=6,r=(90,0,0)) for i,(x,y) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1)))]; o.part('Body'); [rock(o,m,(x,y,2.3),r) for m,x,y,r in(('Stone',-1,.2,.7),('Gold',0,-.3,.55),('Stone',.9,.3,.7),('Copper',.3,.6,.5),('Ruby',-.3,.6,.35))]
# ---------- Progression ----------
Z=lambda n,**k:R(n,'Progression',**k)
@Z('VitalityBloom',light='ffc3dd')
def _(o): [o.leaf('lfJungle',(0,0,.1),(x,y,.6),.9,.1) for x,y in around(7,1.8)]; [o.leaf('petR',(0,0,.5),(x*r,y*r,h),.95,.16) for n,r,h,k in((6,1.35,1.5,0),(5,.85,2.1,.5)) for x,y in around(n,1,k)]; o.part('Glow').lathe('rad',(0,0,.8),[(.2,0),(.5,.6),(.3,1.2),(0,1.7)],8)
@Z('ManaGeode',light='6fc4ff')
def _(o): o.lathe('Granite',(0,.2,1.5),[(0,-1.3),(1,-1),(1.6,-.2),(1.5,.1),(1.2,.1),(.9,-.5),(0,-.7)],10,(65,0,0)); [rock(o,'Granite',(x,y,.2),.5) for x,y in around(5,1.3)]; o.part('Glow'); M=o.T((0,.2,1.5),(65,0,0)); [o.beam('cap',M@V((x*.5,y*.5,-.6)),M@V((x*.9,y*.9,h)),.42,.02,6) for (x,y),h in zip(around(7)+[(0,0)],(.7,.4,.8,.5,.7,.4,.8,1.2))]
@Z('BlightHeart',light='b5d13a')
def _(o): o.part('Heart',(0,0,2.4)).lathe('lfBlight',(0,0,1),[(0,0),(.8,.6),(1.3,1.5),(1.1,2.3),(.5,2.7),(0,2.75)],8); o.part('Body'); [o.path('BlightwoodD',[(x*2,y*2,0),(x*1.6,y*1.6,1.4),(x*1.35,y*1.35,2.6),(x*.6,y*.6,4.1)],.5,.12,6) for x,y in around(5)]; [o.beam('bone',(x*1.6,y*1.6,1.4),(x*2.3,y*2.3,1.9),.25,.01) for x,y in around(5)]; o.part('Glow'); [o.path('ooze',[(x*.95,y*.95,1.8),(x*1.34,y*1.34,2.5),(x*1.1,y*1.1,3.3)],.14) for x,y in around(5,1,.63)]
@Z('BossAltar',light='ff5a1e')
def _(o): o.lathe('Basalt',(0,0,0),[(3.4,0),(3.4,.4),(2.8,.4),(2.8,.8),(2.2,.8),(2.2,1.2),(0,1.2)],8); o.b('Granite',(0,0,1.2),(1.6,1.6,1.3)); o.b('Basalt',(0,0,2.5),(2.4,2.4,.35)); [(o.beam('Basalt',(x*2.9,y*2.9,.4),(x*2.6,y*2.6,4.6),.8,.45),o.beam('bone',(x*2.6,y*2.6,4.5),(x*1.7,y*1.7,5.8),.4,.02,5)) for x,y in around(4,1,.785)]; o.lathe('Gold',(0,0,2.85),[(.3,0),(.2,.2),(.7,.6),(.6,.6),(0,.35)],8); flame(o,(0,0,3.3),1.1); o.part('Glow'); [o.b('lava',(x*2.5,y*2.5,.78),(.5,.5,.08),(0,0,45)) for x,y in around(4)]
@Z('CryptGate')
def _(o): [(o.b('crypt',(x,0,0),(1.4,1.6,8)),o.b('Granite',(x,0,8),(1.8,2,.5))) for x in(-3.3,3.3)]; o.b('crypt',(0,0,8),(5.2,1.4,1.4)); skull(o,(0,-.9,8),1.3); o.part('Gate',(0,0,0)); [o.b('dark',(-2.2+i*.88,0,.3),(.25,.25,7.7)) for i in range(6)]; [o.b('dark',(0,0,z),(5.1,.32,.3)) for z in(1,4,6.8)]; [o.beam('dark',(-2.2+i*.88,0,.35),(-2.2+i*.88,0,0),.25,.02) for i in range(6)]; o.b('brass',(0,-.3,3.6),(1.1,.4,1.1)); o.b('ink',(0,-.52,3.9),(.2,.05,.5))
@Z('TempleDoor')
def _(o):
    [o.b('temple',(x,0,0),(1.2,1.8,8)) for x in(-3.4,3.4)]; o.raw('temple',[(x,y,z) for x,z in((-4.2,8),(4.2,8),(-2.8,9.5),(2.8,9.5)) for y in(-1,1)])
    for n,s in(('DoorL',-1),('DoorR',1)): o.part(n,(s*2.8,0,0)).b('Verdanium' if 0 else 'temple',(s*1.4,0,0),(2.76,.7,8)); [o.b('Gold',(s*1.4,-.38,z),(2.4,.14,.3)) for z in(.6,7)]; [o.b('Gold',(s*(1.4+k),-.4,z),(.55,.14,.55),(0,45,0)) for k,z in((-.6,2),(.6,2),(0,1.3),(0,2.7))]; o.raw('Gold',[(s*C_(a)*1.5 if abs(C_(a))>.01 else s*.02,y,4.9+S_(a)*1.5) for a in[-math.pi/2+i*math.pi/6 for i in range(7)] for y in(-.36,-.48)])
    o.part('Body'); o.part('Key',(0,-.6,4.9)).c('Emerald',(0,-.4,4.9),.6,.3,.45,6,(90,0,0))
@Z('FallenStar',light='ffd95a')
def _(o): o.part('Glow').raw('flame',[(0,-.4,1.3),(0,.4,1.3)]+[(C_(math.pi/2+i*math.pi/5)*(1.25 if i%2==0 else .55),0,1.3+S_(math.pi/2+i*math.pi/5)*(1.25 if i%2==0 else .55)) for i in range(10)],[(k,2+i,2+(i+1)%10) for i in range(10) for k in(0,1)]); o.part('Body'); [rock(o,'Basalt',(x,y,.1),.35) for x,y in around(7,1.2)]
@Z('Waystone',light='7dffc4')
def _(o): o.lathe('Stone',(0,0,0),[(2,0),(2,.4),(1.5,.6),(0,.6)],8); o.raw('Stone',[(x,y,.5) for x in(-1,1) for y in(-.6,.6)]+[(x,y,5.4) for x in(-.7,.7) for y in(-.45,.45)]+[(.2,0,6.3)]); o.part('Glow'); [o.b('mint',(0,-.6+z*.025,z),(w,.12,.16),(0,a,0)) for z,w,a in((1.6,.8,0),(2.4,.7,35),(2.4,.7,-35),(3.3,.16,0),(3.9,.8,0))]; o.ring('mint',(0,-.5,4.6),.35,.08,(90,0,0)); o.part('Ring',(0,0,3.6)).ring('brass',(0,0,3.6),1.7,.1,(12,8,0),16)
@Z('AncientTablet',light='ffd95a')
def _(o): o.b('Sandstone',(0,0,0),(3.8,2,.6)); o.raw('Sandstone',[(x,y,.6) for x in(-1.5,1.5) for y in(-.3,.35)]+[(x,y,z) for x,z in((-1.4,4),(-.7,4.8),(.5,4.6),(1.4,3.6)) for y in(-.2,.3)]); [rock(o,'Sandstone',(x,y,.7),.35) for x,y in((1.5,-.6),(-1.5,-.7),(1.1,.7))]; o.part('Glow'); [o.b('flame',(-.9+i*.6,-.3+z*.02,z),(.35,.12,.14 if (i+int(z*2))%3 else .4),(0,45*((i+int(z*2))%2),0),0) for i in range(4) for z in(1.2,1.9,2.6,3.3)]
@Z('RiftPortal',light='a673ff')
def _(o): o.b('Granite',(0,0,0),(7,3,.6)); n=14; [o.b('Voidglass' if i%3==0 else 'Granite',(C_(a)*3,0,4+S_(a)*3.5-.6),(1.1,1.2,1.2),(0,-math.degrees(a),0)) for i,a in[(i,i*math.tau/n) for i in range(n)]]; o.part('Glow').lathe('magic',(0,.1,4),[(0,0),(2.5,.1),(2.5,.14),(0,.24)],14,(90,0,0),1,1.18); [o.leaf('rad',(C_(a)*.5,-.2,4+S_(a)*.5),(C_(a+1.1)*2.1,-.2,4+S_(a+1.1)*2.4),.5,.04,(0,1,0)) for a in[i*1.257 for i in range(5)]]
