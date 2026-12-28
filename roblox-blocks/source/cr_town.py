from rig import *
def hair(o,m,back=.5,top=.28,side=True):
    z,h=o.H['z'],o.H['hd']; o.at('Head').b(m,(0,.04,z+h*.88),(h*1.1,h*1.06,top),ch=.1); o.b(m,(0,h*.42,z+h*(1-back)-.1),(h*1.08,h*.3,h*back+.1),ch=.06)
    if side: [o.b(m,(s*h*.5,.1,z+h*.45),(h*.14,h*.7,h*.5)) for s in(-1,1)]
def held(o,n='ArmR'): o.at(n); s=1 if n[-1]=='L' else -1; return s*o.H['hx'],-.1,o.H['hz']
# ---------------- Animals ----------------
W=lambda n,a,ai,d=None:A(n,'Animal',a,ai,d)
def ears(o,m,h,x,l,w,inner=None,lean=.1,y=0):
    for s in(-1,1): o.leaf(m,(s*x,h.y+y,h.z+.2),(s*(x+lean),h.y+y+.1,h.z+.2+l),w,.12,(0,1,0)); inner and o.leaf(inner,(s*x,h.y+y-.09,h.z+.28),(s*(x+lean),h.y+y+.0,h.z+.1+l),w*.55,.06,(0,1,0))
def bunny(o,m,b,l=1): h,z=quad(o,m,1.5,.95,1,.35,.24,b,.44,(0,-.2,.35),.16,nose='fPink'); o.ball('fWhite',(0,.8,z+.1),.26); o.at('Head'); ears(o,m,h,.17,l,.28,'fPink'); return h
@W('Rabbit','Forest','hopper')
def _(o): bunny(o,'fBrown','fTan')
@W('SnowHare','Snow','hopper','Snow Hare')
def _(o): h=bunny(o,'fWhite','snow',1.35); [o.b('fDark',(s*.28,h.y+.09,h.z+1.35),(.12,.1,.18)) for s in(-1,1)]; o.at('Body').lathe('cBlue',(0,-.62,1),[(.38,0),(.42,.16),(.3,.2)],8,(-40,0,0))
@W('Squirrel','Forest','walker')
def _(o): h,z=quad(o,'fOrange',1.1,.65,.7,.3,.16,'fWhite',.34,(0,-.18,.3),.13); o.path('fOrange',[(0,.45,z),(0,.95,z+.2),(0,1.05,z+.95),(0,.7,z+1.4),(0,.4,z+1.25)],.36,.5,7); o.at('Head'); ears(o,'fOrange',h,.17,.28,.2); o.ball('OakD',(0,h.y-.5,h.z-.25),.13)
@W('Fox','Forest','walker')
def _(o): h,z=quad(o,'fOrange',2.1,.8,.8,.9,.22,'fWhite',.46,(0,-.35,.4),.42,foot='fDark'); o.beam('fOrange',(0,.9,z),(0,1.8,z+.15),.3,.6,7); o.beam('fWhite',(0,1.75,z+.15),(0,2.5,z+.3),.58,.05,7); o.at('Head'); ears(o,'fOrange',h,.24,.5,.34,'fDark')
@W('Deer','Forest','walker')
def _(o):
    h,z=quad(o,'fTan',2.9,1.1,1.2,2,.24,'fWhite',.5,(0,-.75,1.35),.42,foot='fDark'); o.leaf('fWhite',(0,1.3,z+.1),(0,1.75,z+.35),.4,.14); o.at('Head'); [o.leaf('fTan',(s*.3,h.y+.05,h.z+.25),(s*.85,h.y+.15,h.z+.45),.28,.1) for s in(-1,1)]; [(o.path('bone',[(s*.18,h.y+.1,h.z+.35),(s*.5,h.y+.3,h.z+1),(s*.75,h.y+.1,h.z+1.8)],.15,.05,5),o.beam('bone',(s*.5,h.y+.3,h.z+1),(s*.95,h.y-.05,h.z+1.3),.11,.02),o.leaf('lfOak',(s*.7,h.y+.12,h.z+1.6),(s*1,h.y,h.z+1.75),.2)) for s in(-1,1)]
@W('Songbird','Forest','flyer')
def _(o): p,z=bird(o,'petB','petY',.9,.35,'cBlue','pump',.29,.42,.2); o.at('Head').leaf('cBlue',p+V((0,.05,.2)),p+V((0,.3,.6)),.22,.1,(1,0,0))
@W('Penguin','Snow','walker')
def _(o):
    o.j('Body',(0,0,.5)); o.el('fDark',(0,0,1.25),.72,.65,1.1); o.el('fWhite',(0,-.17,1.15),.58,.55,.95); o.j('Head',(0,0,2.05),'Body').el('fDark',(0,-.03,2.4),.5,.5,.48); [o.el('fWhite',(s*.2,-.33,2.4),.2,.16,.24,1) for s in(-1,1)]; eyes(o,.2,-.47,2.45,.08); o.beam('pump',(0,-.42,2.28),(0,-.85,2.2),.24,.03,5); o.b('petY',(0,-.05,1.93),(.75,.7,.12))
    for s,n in SD: o.j('Wing'+n,(s*.62,0,1.85),'Body').leaf('fDark',(s*.6,0,1.95),(s*1.05,.1,.75),.5,.13,(s,0,0)); o.j('Leg'+n,(s*.3,0,.3),'Body').b('pump',(s*.3,-.2,0),(.4,.7,.16)).b('pump',(s*.3,0,.1),(.18,.2,.25))
@W('Lizard','Desert','walker')
def _(o): h,z=quad(o,'scG',1.9,.7,.5,.3,.16,'sand',.34,(0,-.3,.12),.26,nose='scG'); o.path('scG',[(0,.8,z),(.3,1.5,z-.1),(0,2.2,z-.2),(-.35,2.8,z-.25)],.36,.04,7); o.at('Body'); [o.beam('cOrange',(0,y,z+.18),(0,y+.12,z+.5),.18,.02) for y in(-.6,-.3,0,.3,.6)]; o.at('Head').leaf('petR',(0,h.y-.55,h.z-.12),(0,h.y-.95,h.z-.15),.1,.03)
@W('Tortoise','Desert','walker')
def _(o):
    h,z=quad(o,'moss',2.1,1.4,.7,.35,.42,'sand',.38,(0,-.5,.2),.18,nose='moss'); o.beam('moss',(0,.9,z-.1),(0,1.35,z-.2),.2,.03); o.at('Body').lathe('Oak',(0,.05,z-.05),[(1.02,0),(1.1,.15),(.95,.6),(.5,.95),(0,1.05)],10,sy=1.1); [o.c('OakD',(math.cos(a)*.62,.05+math.sin(a)*.68,z+.58),.27,.14,.2,6,(-math.sin(a)*40,math.cos(a)*40,0)) for a in[i*1.047 for i in range(6)]]; o.c('OakD',(0,.05,z+.92),.32,.14,.24,6); o.lathe('cactus',(.3,.3,z+.9),[(.14,0),(.18,.3),(0,.55)],6)
@W('Frog','Jungle','hopper')
def _(o):
    o.j('Body',(0,0,.5)); o.el('grass',(0,.05,.55),.6,.7,.45,r=(15,0,0)); o.el('petY',(0,-.12,.42),.5,.56,.34); o.j('Head',(0,-.35,.75),'Body').el('grass',(0,-.5,.85),.52,.45,.32); o.b('ink',(0,-.93,.76),(.5,.05,.04)); [(o.el('grass',(s*.3,-.5,1.12),.2,.2,.2,1),o.el('ink',(s*.32,-.66,1.15),.11,.07,.13,1)) for s in(-1,1)]
    for s,n in SD: o.limb('grass','LegB'+n,'Body',[(s*.4,.4,.5),(s*.95,.1,.65),(s*.85,.75,.1)],.3,.16); o.b('petY',(s*.9,.5,0),(.36,.6,.1)); o.limb('grass','LegF'+n,'Body',[(s*.4,-.4,.45),(s*.6,-.6,.05)],.2,.14); o.b('petY',(s*.62,-.7,0),(.26,.34,.08))
@W('Parrot','Jungle','flyer')
def _(o): p,z=bird(o,'petR','petY',1.3,.4,'cBlue','ink',.38,.62,.22,'cGreen'); o.at('Tail').leaf('petR',(0,.5,z),(0,2,z-.5),.35,.08); o.at('Head'); [o.leaf('petY',p+V((x,.05,.28)),p+V((x*2,.3,.75)),.18,.08,(1,0,0)) for x in(-.12,0,.12)]; [o.el('fWhite',p+V((s*.22,-.2,.05)),.17,.14,.18,1) for s in(-1,1)]
@W('Sloth','Jungle','climber')
def _(o):
    o.j('Body',(0,0,1.4)); o.el('fTan',(0,0,1.4),.75,.65,.95); o.el('fWhite',(0,-.2,1.3),.55,.5,.7); o.j('Head',(0,-.1,2.2),'Body').el('fTan',(0,-.2,2.55),.52,.48,.46); o.el('fWhite',(0,-.42,2.52),.42,.3,.36); [o.el('fBrown',(s*.22,-.67,2.58),.17,.07,.11,1,(0,-s*25,0)) for s in(-1,1)]; eyes(o,.2,-.73,2.6,.06); o.el('ink',(0,-.73,2.46),.09,.05,.06,1); o.leaf('lfJungle',(.1,-.1,2.95),(.6,0,3.15),.25)
    for s,n in SD:
        for nm,z0,z1,y in(('Arm',1.9,.75,-.6),('Leg',.95,.2,-.5)): o.limb('fTan',nm+n,'Body',[(s*.6,0,z0),(s*1.05,-.2,(z0+z1)/2),(s*.95,y,z1)],.36,.28); [o.beam('bone',(s*.95+k*.1,y-.05,z1),(s*.95+k*.1,y-.35,z1-.15),.08,.02) for k in(-1,0,1)]
def claws(o,m,z,s1=1,y=-1.1,x=1.1):
    for s,n in SD:
        o.limb(m,'Claw'+n,'Body',[(s*x*.6,y*.45,z),(s*x*1.2,y*.8,z+.1*s1),(s*x*1.1,y*1.25,z+.15*s1)],.3*s1,.3*s1); o.el(m,(s*x*1.05,y*1.5,z+.15*s1),.3*s1,.42*s1,.24*s1); [o.beam(m,(s*x*1.05+k*.14*s1,y*1.5-.3*s1,z+.15*s1),(s*x*1.05+k*.08*s1,y*1.5-.85*s1,z+.15*s1),.22*s1,.04) for k in(-1,1)]
@W('Crab','Ocean','walker')
def _(o): o.j('Body',(0,0,.6)); o.el('shell',(0,0,.65),.85,.62,.38); o.el('sand',(0,0,.52),.72,.52,.28); [(o.beam('shell',(s*.22,-.45,.85),(s*.28,-.6,1.25),.1),o.el('ink',(s*.28,-.62,1.32),.11,.1,.13,1)) for s in(-1,1)]; crawl(o,'shell',3,.65,(-.1,.45),.55,.75,.3,.2); claws(o,'shell',.6,.8,-.75,1)
@W('Turtle','Ocean','swimmer')
def _(o):
    o.j('Body',(0,0,.8)); o.el('scT',(0,0,.7),.85,1.05,.25); o.lathe('kelp',(0,.05,.7),[(.95,0),(.98,.12),(.7,.45),(0,.62)],10,sy=1.2); [o.c('lfPalm',(x,y,1.02),.22,.12,.16,6) for x,y in((0,.05),(.45,.35),(-.45,.35),(.45,-.4),(-.45,-.4))]; o.j('Head',(0,-1,.8),'Body').beam('scT',(0,-.9,.75),(0,-1.35,.95),.35,.35,7).el('scT',(0,-1.5,1),.3,.4,.27); eyes(o,.2,-1.73,1.07,.08)
    for s,n in SD: o.j('LegF'+n,(s*.7,-.6,.75),'Body').leaf('scT',(s*.65,-.65,.75),(s*2,.1,.6),.65,.1); o.j('LegB'+n,(s*.6,.8,.75),'Body').leaf('scT',(s*.5,.8,.75),(s*1.15,1.5,.65),.4,.08)
@W('ReefFish','Ocean','swimmer','Reef Fish')
def _(o): fish(o,'cOrange','petY',1.6,1.05,.42,1.1,'cTeal'); o.at('Body'); [o.el('petW',(0,y,1.1),.235,.1,h) for y,h in((-.25,.5),(.25,.44))]
@W('GlowSnail','Caves','crawler','Glow Snail')
def _(o): o.j('Body',(0,0,.2)); o.el('fTan',(0,0,.2),.35,1.05,.22); o.j('Head',(0,-.75,.3),'Body').beam('fTan',(0,-.7,.2),(0,-1.05,.7),.4,.3,7).el('fTan',(0,-1.08,.75),.24,.24,.22,1); [(o.beam('fTan',(s*.1,-1.1,.85),(s*.25,-1.25,1.35),.07),o.glow('cap','ball',(s*.25,-1.25,1.4),.1)) for s in(-1,1)]; o.j('Shell',(0,.1,.4),'Body'); o.el('chitB',(0,.2,.98),.46,.82,.82); [o.el('sea',(s*.3,.2,.98),.3,.45,.45) for s in(-1,1)]; [o.glow('cap','ring',(s*x,.2,.98),r,.06,(0,90,0),10,4) for s in(-1,1) for x,r in((.35,.56),(.55,.22))]
@W('CaveMouse','Caves','walker','Cave Mouse')
def _(o): h,z=quad(o,'fGrey',1.1,.7,.65,.2,.14,'fPink',.33,(0,-.2,.12),.2,nose='fPink'); o.path('fPink',[(0,.5,z-.1),(.2,1,z-.15),(-.1,1.5,z),(.05,1.9,z+.15)],.1,.03,5); o.at('Head'); [(o.el('fGrey',(s*.3,h.y+.1,h.z+.35),.25,.07,.25,1),o.el('fPink',(s*.3,h.y+.04,h.z+.35),.17,.05,.17,1)) for s in(-1,1)]
@W('Firefly','Night','flyer')
def _(o):
    o.j('Body',(0,0,1)); o.el('chit',(0,-.1,1),.18,.3,.18); o.glow('eyeG','el',(0,.35,.92),.22,.36,.22); o.j('Head',(0,-.35,1.02),'Body').el('fDark',(0,-.45,1.05),.17,.16,.16,1); eyes(o,.1,-.57,1.08,.05,'petW',False); [o.path('fDark',[(s*.06,-.5,1.18),(s*.2,-.7,1.4)],.04,.02,4) for s in(-1,1)]
    for s,n in SD: o.j('Wing'+n,(s*.1,-.05,1.15),'Body').leaf('petW',(s*.08,-.05,1.15),(s*.9,.35,1.4),.42,.04)
@W('Owl','Night','flyer')
def _(o): p,z=bird(o,'fBrown','fTan',1.4,.35,'fDark','petY',.48,.72,.1); o.at('Head'); [(o.c('fWhite',p+V((s*.22,-.3,.05)),.25,.14,.22,9,(90,0,0)),o.glow('eyeY','c',p+V((s*.22,-.43,.05)),.15,.05,n=8,r=(90,0,0)),o.el('ink',p+V((s*.22,-.49,.05)),.07,.03,.08,1),o.leaf('fBrown',p+V((s*.25,0,.3)),p+V((s*.5,.05,.85)),.25,.12,(0,1,0))) for s in(-1,1)]
def moth(o,b,w1,w2,sp,z=1.6,eye='ink',k=1):
    o.j('Body',(0,0,z)); o.el(b,(0,0,z),.3*k,.5*k,.32*k); o.el(b,(0,.75*k,z-.1*k),.26*k,.65*k,.25*k); o.j('Head',(0,-.4*k,z),'Body').el(b,(0,-.6*k,z+.08*k),.27*k,.25*k,.25*k); eyes(o,.17*k,-.8*k,z+.12*k,.1*k,eye); [o.path(w2,[(s*.1*k,-.7*k,z+.3*k),(s*.4*k,-1*k,z+.7*k),(s*.7*k,-1.1*k,z+.75*k)],.09*k,.03*k,4) for s in(-1,1)]
    for s,n in SD:
        P=lambda L:[(s*x*k*sp,y*k*sp,z+.12*k+x*.12*k*sp) for x,y in L]; o.j('Wing'+n,(s*.2*k,0,z+.12*k),'Body'); o.flat(w1,P([(.15,-.15),(1,-.85),(1.65,-.75),(1.5,-.1),(1.0,.2),(1.25,.7),(.85,1.15),(.35,.75),(.12,.25)]),(0,0,.08*k)); o.flat(w2,P([(.4,-.15),(1,-.6),(1.4,-.55),(1.3,-.15),(.8,.0)]),(0,0,.12*k)); o.flat(w2,P([(.4,.3),(.85,.4),(1,.7),(.8,.9),(.5,.65)]),(0,0,.12*k))
@W('PrismMoth','Radiant','flyer','Prism Moth')
def _(o): moth(o,'fWhite','lfRadiant','Diamond',1.1); [o.at('Wing'+n).glow('rad','el',(s*1.25,-.45,1.9),.13,.13,.1,1) for s,n in SD]
