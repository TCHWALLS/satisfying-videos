from kit import *
# ---------- Building ----------
def tb(o,vs): o.raw('Stone',vs,None,None,True)
def bx(x0,x1,y0,y1,z0,z1): return [(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
SH={'HalfSlab':[bx(-2,2,-2,2,0,2)],'Slope':[[(x,y,z) for x in(-2,2) for y,z in((-2,0),(2,0),(2,4))]],'UpsideDownSlope':[[(x,y,z) for x in(-2,2) for y,z in((-2,4),(2,4),(2,0))]],
'CornerSlope':[[(-2,-2,0),(2,-2,0),(-2,2,0),(2,2,0),(2,2,4)]],'Fence':[bx(-.4,.4,-.4,.4,0,4),bx(-2,-.4,-.2,.2,2.7,3.3),bx(.4,2,-.2,.2,2.7,3.3),bx(-2,-.4,-.2,.2,1,1.6),bx(.4,2,-.2,.2,1,1.6)],
'Pillar':[bx(-1.6,1.6,-1.6,1.6,0,.6),[(math.cos(i*math.tau/8+.3927)*1.25,math.sin(i*math.tau/8+.3927)*1.25,z) for i in range(8) for z in(.6,3.4)],bx(-1.6,1.6,-1.6,1.6,3.4,4)],'Beam':[bx(-2,2,-.7,.7,2.6,4)]}
for n,h in SH.items():
    @R(n,'Building',tile=True)
    def _(o,h=h):
        for v in h: tb(o,v)
for w in WOODS:
    @R(w+'Platform','Building')
    def _(o,w=w):
        for i in range(3): o.b(w if i%2 else w+'L',(0,-1.33+i*1.33,3.55),(4,1.27,.45))
        for x in(-1.4,1.4): o.b(w+'D',(x,0,3.2),(.4,3.7,.36))
        STY[w]['orn'](o,0,-1.9,3.5,.3)
for w in('Stone','Iron','Gold','Glass'):
    @R(w+'Platform','Building')
    def _(o,w=w):
        if w=='Stone':
            for x in(-1,1):
                for y in(-1,1): o.b('Stone',(x,y,3.5),(1.95,1.95,.5))
            o.b('Basalt',(0,0,3.2),(3.4,3.4,.31))
        elif w=='Glass':
            for a in(-1.8,1.8): o.b('steel',(a,0,3.5),(.4,4,.5)); o.b('steel',(0,a,3.5),(3.2,.4,.5))
            o.part('Glass').b('glass',(0,0,3.65),(3.2,3.2,.25)).main()
        else:
            for a in(-1.8,1.8): o.b(w,(a,0,3.5),(.4,4,.5)); o.b(w,(0,a,3.5),(3.2,.4,.5))
            for i in range(5): o.b('steel' if w=='Iron' else 'brass',(-1.2+i*.6,0,3.6),(.25,3.2,.3))
def strands(o,m,z0,z1,r=.16):
    n=10
    for k in range(2): o.path(m,[(math.cos(i*1.05+k*math.pi)*r*.6,math.sin(i*1.05+k*math.pi)*r*.6,z0+(z1-z0)*i/n) for i in range(n+1)],r*1.5)
@R('Rope','Building')
def _(o): strands(o,'rope',0,4)
@R('VineRope','Building')
def _(o):
    strands(o,'fern',0,4)
    for i in range(6): a=i*2.2; z=.4+i*.6; o.leaf('lfJungle',(0,0,z),(math.cos(a)*.75,math.sin(a)*.75,z-.15),.4)
@R('Chain','Building')
def _(o):
    for i in range(5):
        r=(90,0,90*(i%2)); o.ring('steel',(0,0,.4+i*.8),.4,.1,r,8,4)
@R('Ladder','Building','wall')
def _(o):
    for x in(-1.4,1.4): o.b('Oak',(x,-.3,0),(.35,.35,4))
    for i in range(4): o.b('OakL',(0,-.32,.35+i),(2.7,.22,.3)); [o.b('rope',(x,-.3,.32+i),(.45,.45,.36)) for x in(-1.4,1.4)]
@R('Scaffold','Building')
def _(o):
    for x in(-1.8,1.8):
        for y in(-1.8,1.8): o.b('Pine',(x,y,0),(.3,.3,3.6))
    for y in(-1.8,1.8): o.beam('PineD',(-1.7,y,.3),(1.7,y,3.4),.2)
    for x in(-1.8,1.8): o.beam('PineD',(x,1.7,.3),(x,-1.7,3.4),.2)
    for i in range(4): o.b('PineL',(-1.5+i,0,3.6),(.94,4,.4))
@R('MinecartTrack','Building')
def _(o):
    for i in range(3): o.b('OakD',(-1.35+i*1.35,0,0),(.6,3.8,.3))
    for y in(-1.2,1.2): o.b('steel',(0,y,.3),(4,.4,.12)); o.b('steel',(0,y,.42),(4,.18,.25))
@R('TrackBumper','Building')
def _(o):
    for y in(-1.2,1.2): o.beam('steel',(1.5,y,0),(0,y,2),.3); o.b('steel',(0,y,0),(.35,.35,2))
    o.b('cRed',(-.3,0,1.3),(.5,3.4,1)); [o.b('petW',(-.57,y,1.32),(.08,.5,.95)) for y in(-1,0,1)]
@R('ZiplinePost','Building')
def _(o):
    o.b('OakD',(0,0,0),(1.6,1.6,.5)); o.b('Oak',(0,0,.5),(.7,.7,6.6)); o.beam('OakD',(0,0,5.6),(1.6,0,7.1),.35); o.b('Oak',(.6,0,7),(2.8,.5,.5)); o.ring('steel',(1.6,0,6.6),.4,.12,(90,0,0)); o.b('Copper',(0,0,3),(.85,.85,.35))
# ---------- Wood styles: every wood has its own legs, ornament, trim and cloth ----------
def leg(o,w,x,y,z,h,t=.45):
    k=STY[w]['leg']; sx,sy=(1 if x>0 else -1),(1 if y>0 else -1); W,D=w,w+'D'
    if k=='square': o.b(D,(x,y,z),(t,t,h))
    elif k=='notch': o.b(D,(x,y,z+h*.5),(t*1.2,t*1.2,h*.5)); o.b(W,(x,y,z),(t*.8,t*.8,h*.5))
    elif k=='splay': o.beam(D,(x+sx*.25,y+sy*.2,z),(x-sx*.1,y-sy*.1,z+h),t*.7,t); o.b('rope',(x,y,z+h*.45),(t*1.25,t*1.25,h*.16))
    elif k=='turned': o.lathe(D,(x,y,z),[(t*.4,0),(t*.55,h*.12),(t*.3,h*.25),(t*.62,h*.5),(t*.3,h*.75),(t*.55,h*.85),(t*.5,h)])
    elif k=='iron': o.b(D,(x,y,z+h*.2),(t,t,h*.8)); o.b('dark',(x,y,z),(t*1.3,t*1.3,h*.22))
    elif k=='thorn':
        o.beam(D,(x+sx*.12,y,z),(x-sx*.08,y,z+h*.55),t*.45,t*.8); o.beam(D,(x-sx*.08,y,z+h*.5),(x,y,z+h),t*.8,t); o.beam('bone',(x,y,z+h*.55),(x+sx*.5,y-.1,z+h*.75),.16,.01)
    elif k=='curve': o.path(D,[(x+sx*.22,y+sy*.1,z),(x-sx*.02,y,z+h*.3),(x+sx*.1,y,z+h*.7),(x,y,z+h)],t*.6,t); o.ball('Gold',(x+sx*.22,y+sy*.1,z+.14),.17)
    else: o.lathe('GlowcapL',(x,y,z),[(t*.75,0),(t*.38,h*.25),(t*.38,h*.75),(t*.8,h*.8),(t*.5,h)])
def oD(o,x,y,z,s): o.b('OakL',(x,y,z-s*.6),(s*1.2,.14,s*1.2),(0,45,0)); o.b('Iron',(x,y-.06,z-s*.25),(s*.5,.14,s*.5),(0,45,0))
def oP(o,x,y,z,s):
    for i in range(3): o.raw('lfPine',[(x+a,y+b,z-s+i*s*.6+c) for a,b,c in((-s*(1-.25*i),0,0),(s*(1-.25*i),0,0),(0,0,s*.9),(0,-.12,s*.2),(0,.05,s*.2))])
def oR(o,x,y,z,s): o.ring('rope',(x,y,z),s*.7,s*.2,(90,0,0),8,4); o.ball('cTeal',(x,y,z),s*.4)
def oL(o,x,y,z,s): [o.leaf('lfJungle',(x,y,z-s*.4),(x+math.sin(a)*s*1.4,y-.08,z-s*.4+math.cos(a)*s*1.4),s*.8,.08,(0,1,0)) for a in(-.9,0,.9)]
def oA(o,x,y,z,s): o.c('dark',(x,y+.05,z),s,.14,s*.9,6,(90,0,0)); o.ball('lava',(x,y-.08,z),s*.45)
def oB(o,x,y,z,s): o.ball('ink',(x,y,z),s*.55,(s*.7,.12,s*.45)); o.ball('ooze',(x,y-.08,z),s*.3); [o.beam('bone',(x+a*s*.6,y,z),(x+a*s*1.5,y-.05,z+s*.8),.14,.01) for a in(-1,1)]
def oG(o,x,y,z,s): o.ball('Gold',(x,y,z),s*.45); [o.leaf('lfRadiant',(x,y,z),(x+math.cos(i*1.257+.3)*s*1.2,y-.05,z+math.sin(i*1.257+.3)*s*1.2),s*.7,.07,(0,1,0)) for i in range(5)]
def oC(o,x,y,z,s): o.lathe('cap',(x,y,z),[(s*.95,0),(s*.8,s*.4),(s*.35,s*.75),(0,s*.85)]); o.c('wax',(x,y,z-s*.7),s*.25,s*.7,s*.2,6)
STY={w:dict(leg=l,orn=f,trim=t,cloth='c'+c,flat=fl) for w,l,f,t,c,fl in(('Oak','square',oD,'Iron','Red',0),('Pine','notch',oP,'steel','Green',1),('Palm','splay',oR,'Copper','Teal',0),('Jungle','turned',oL,'brass','Lime',0),('Ashwood','iron',oA,'dark','Orange',1),('Blightwood','thorn',oB,'Gloomsteel','Purple',0),('Radiantwood','curve',oG,'Gold','Pink',0),('Glowcap','stem',oC,'Silver','Blue',0))}
def door(o,w,s):
    W,D,L=w,w+'D',w+'L'; [o.b(D,(x,0,0),(.4,.7,7.6)) for x in(-1.8,1.8)]; o.b(D,(0,0,7.55),(4,.8,.45)); o.part('Panel',(-1.55,0,0))
    for i in range(3): o.b(W if i%2 else L,(-1.03+i*1.03,0,.05),(1,.3,7.45))
    k=s['leg']
    if k in('square','iron','notch'):
        for z in(1,5.8): o.b(s['trim'],(0,0,z),(3.05,.42,.4))
        if k=='notch': o.beam(D,(-1.3,-.2,1.4),(1.3,-.2,5.8),.35)
        if k=='iron': [o.ball('steel',(x,-.22,z+.2),.14) for x in(-1.2,0,1.2) for z in(1,5.8)]
    elif k in('splay','stem'): o.ring('rope' if k=='splay' else 'GlowcapL',(0,-.05,5.6),.85,.22,(90,0,0),12); o.b(D,(0,0,2),(3.05,.42,.35))
    else: [o.b(D,(x,0,.6),(.3,.44,6.4)) for x in(-1.35,1.35)]; [o.b(D,(0,0,z),(2.4,.44,.35)) for z in(.6,3.3,6.65)]
    s['orn'](o,0,-.25,5.6 if k!='notch' else 4.9,.5); [o.ball(s['trim'],(1.15,y,3.5),.2) for y in(-.3,.3)]
def trapdoor(o,w,s):
    D=w+'D'
    for a in(-1.8,1.8): o.b(D,(a,0,0),(.4,4,.6)); o.b(D,(0,a,0),(3.2,.4,.6))
    o.part('Lid',(0,1.55,.45)); [o.b(w if i%2 else w+'L',(-1.17+i*.78,0,.2),(.75,3.1,.3)) for i in range(4)]; [o.b(s['trim'],(0,y,.45),(3.1,.35,.14)) for y in(-1,1)]; o.ring(s['trim'],(0,-.1,.55),.35,.08)
def table(o,w,s):
    o.b(w,(0,0,2.7),(6,3.8,.4)); o.b(w+'D',(0,0,2.35),(5.2,3,.36)); [leg(o,w,x,y,0,2.4,.5) for x in(-2.4,2.4) for y in(-1.3,1.3)]; s['orn'](o,0,-1.6,2.5,.32)
    if s['leg'] in('splay','stem','curve'): o.b(s['cloth'],(0,0,3.08),(1.5,3.9,.08))
    else: o.b(w+'L',(0,0,3.05),(5,2.8,.1))
def chair(o,w,s):
    o.b(w,(0,0,1.7),(2.3,2.2,.3)); o.b(s['cloth'],(0,-.05,1.98),(1.9,1.8,.22)); [leg(o,w,x,y,0,1.72,.36) for x in(-.9,.9) for y in(-.85,.85)]
    [o.b(w+'D',(x,.95,2),(.3,.3,2.9)) for x in(-.95,.95)]; o.b(w,(0,.95,4),(2.3,.36,.9)); s['orn'](o,0,.72,4.45,.3)
    if s['flat']: o.b(w+'L',(0,.95,2.8),(1.7,.2,.5))
    else: [o.b(w+'L',(x,.95,2),(.2,.2,2.05)) for x in(-.45,0,.45)]
def bed(o,w,s):
    o.b(w+'D',(0,0,.8),(3.9,7.4,.5)); [leg(o,w,x,y,0,1,.5) for x in(-1.65,1.65) for y in(-3.4,3.4)]; o.b('petW',(0,0,1.28),(3.6,7,.6)); o.b(s['cloth'],(0,-1,1.35),(3.8,5,.68)); o.b('petW',(0,1.35,1.95),(3.72,.6,.16)); o.b('paper',(0,2.6,1.85),(2.6,1.3,.5),(8,0,0))
    o.b(w,(0,3.7,.8),(4,.4,3.4)); o.b(w+'L',(0,3.7,4.1),(3 if not s['flat'] else 4,.5,.4)); s['orn'](o,0,3.42,3.4,.45); o.b(w,(0,-3.7,.8),(4,.4,1.5)); s['orn'](o,0,-3.95,1.6,.35)
def chestbox(o,W,D,T,flat=0,z=.15,orn=None):
    o.b(D,(0,0,0),(3.7,2.7,.25)); o.b(W,(0,0,.2),(3.5,2.5,1.6)); [o.b(T,(x,0,.15),(.4,2.62,1.68)) for x in(-1.4,1.4)]; o.part('Lid',(0,1.25,1.8))
    if flat: o.b(W,(0,0,1.8),(3.6,2.6,.8)); [o.b(T,(x,0,1.8),(.4,2.72,.88)) for x in(-1.4,1.4)]
    else:
        for x,l,m,e in((0,3.6,W,0),(-1.4,.4,T,.07),(1.4,.4,T,.07)): o.raw(m,[(x+a*l/2,-math.cos(t)*(1.3+e),1.8+math.sin(t)*(1.05+e)) for a in(-1,1) for t in[i*math.pi/6 for i in range(7)]])
    o.b(T,(0,-1.33,1.55),(.7,.25,.7)); 
    if orn: orn(o,0,-1.5,1.92,.26)
def chest(o,w,s): chestbox(o,w,w+'D',s['trim'],s['flat'],orn=s['orn'])
def books(o,x0,x1,y,z,h=1.2):
    x=x0
    while x<x1-.3:
        t=o.rn.uniform(.2,.36); H=h*o.rn.uniform(.7,1); o.b(o.rn.choice(['cRed','cBlue','cGreen','cPurple','leather','cTeal','cOrange']),(x+t/2,y,z),(t-.03,1.05,H),ch=0); x+=t
def bookcase(o,w,s):
    [o.b(w+'D',(x,0,0),(.35,1.8,7.6)) for x in(-1.8,1.8)]; o.b(w+'D',(0,.8,.2),(3.4,.2,7.2)); o.b(w,(0,0,7.5),(4,2,.4)); s['orn'](o,0,-1.02,7.7,.3)
    for i in range(5): o.b(w+'L',(0,-.05,.1+i*1.8 if i<4 else 5.5),(3.3,1.6,.25)) if i<4 else 0
    for i in range(4): books(o,-1.6,1.1+o.rn.random()*.5,.05,.35+i*1.8)
def dresser(o,w,s):
    o.b(w,(0,.1,.7),(5,1.9,3)); o.b(w+'D',(0,0,3.65),(5.4,2.2,.35)); [leg(o,w,x,y,0,.75,.45) for x in(-2.1,2.1) for y in(-.7,.8)]
    for i in range(3):
        z=.85+i*.93; o.part(f'Drawer{i+1}',(0,-.9,z)); o.b(w+'L',(0,-.93,z),(4.5,.25,.82)); [o.ball(s['trim'],(x,-1.12,z+.42),.15) for x in(-1.2,1.2)]
    o.main(); s['orn'](o,0,-1.12,3.8,.28)
def bench(o,w,s):
    o.b(w,(0,-.45,1.5),(5.8,.8,.35)); o.b(w+'L',(0,.45,1.5),(5.8,.8,.35)); [leg(o,w,x,y,0,1.52,.42) for x in(-2.3,2.3) for y in(-.5,.5)]; o.b(w+'D',(0,0,.7),(4.6,.3,.3)); s['orn'](o,0,-.9,1.65,.26)
def sofa(o,w,s):
    o.b(w,(0,0,.6),(5.8,2.7,.6)); [leg(o,w,x,y,0,.65,.4) for x in(-2.5,2.5) for y in(-1,1)]; [o.b(s['cloth'],(x,-.2,1.15),(2.25,2.1,.65),ch=.15) for x in(-1.15,1.15)]; [o.b(s['cloth'],(x,.95,1.6),(2.25,.6,2),(-8,0,0),.15) for x in(-1.15,1.15)]
    o.b(w+'D',(0,1.35,.8),(5.8,.3,3.1)); [o.b(w,(x,0,1),(.6,2.7,1.6)) for x in(-2.65,2.65)]; [s['orn'](o,x,-1.42,1.9,.28) for x in(-2.65,2.65)]
def clock(o,w,s):
    o.b(w+'D',(0,0,0),(2.6,1.7,.7)); o.b(w,(0,.3,.7),(1.9,.8,4.3)); [o.b(w+'D',(x,-.1,.7),(.25,1.1,4.3)) for x in(-.95,.95)]; o.b(w,(0,0,5),(2.5,1.6,2.3)); o.b(w+'D',(0,0,7.25),(2.8,1.8,.3)); s['orn'](o,0,-.6,7.75,.4)
    o.c('paper',(0,-.78,6.1),.9,.1,n=12,r=(90,0,0)); o.ring(s['trim'],(0,-.86,6.1),.9,.1,(90,0,0),12); o.part('HourHand',(0,-.92,6.1)).b('dark',(0,-.92,6.05),(.12,.05,.5)); o.part('MinuteHand',(0,-.97,6.1)).b('dark',(0,-.97,6.05),(.08,.05,.75)); o.part('Pendulum',(0,-.3,4.8)).b(s['trim'],(0,-.3,2.2),(.1,.1,2.6)).c(s['trim'],(0,-.2,2),.42,.15,n=10,r=(90,0,0))
def bathtub(o,w,s):
    o.lathe(w,(0,0,.45),[(1.2,0),(1.6,.5),(1.75,1.9),(1.95,2),(1.95,2.15),(1.5,2.15),(1.35,.6),(0,.5)],12,sx=1.75); o.lathe(s['trim'],(0,0,1.2),[(1.7,0),(1.77,0),(1.79,.25),(1.72,.25)],12,sx=1.75); [leg(o,w,x,y,0,.7,.5) for x in(-1.7,1.7) for y in(-.8,.8)]
    o.path(s['trim'],[(3.1,0,2.2),(3.1,0,3.5),(2.6,0,3.8),(2.2,0,3.4)],.25); s['orn'](o,0,-1.98,1.9,.3); o.part('Glass').c('water',(0,0,1.9),.01,.1,n=12); o.lathe('water',(0,0,1.9),[(1.42,0),(1.45,.2)],12,sx=1.75)
FUR=dict(Door=door,Trapdoor=trapdoor,Table=table,Chair=chair,Bed=bed,Chest=chest,Bookcase=bookcase,Dresser=dresser,Bench=bench,Sofa=sofa,Clock=clock,Bathtub=bathtub)
for k,fn in FUR.items():
    for w in WOODS:
        @R(w+k,'Furniture')
        def _(o,w=w,fn=fn): fn(o,w,STY[w])
# ---------- Stations ----------
S=lambda n,**k:R(n,'Stations',**k)
def legs(o,m,x,y,h,t=.45): [o.b(m,(a*x,b*y,0),(t,t,h)) for a in(-1,1) for b in(-1,1)]
def flame(o,p,s=1,a='fire',b='flame'):
    c=o.cur; o.part('Glow')
    for i in range(4): t=i*1.57+.4; o.leaf(a,(p[0]+math.cos(t)*.22*s,p[1]+math.sin(t)*.22*s,p[2]),(p[0]+math.cos(t+.6)*.1*s,p[1]+math.sin(t+.6)*.1*s,p[2]+(.9+.25*(i%2))*s),.45*s,.2*s,(math.cos(t),math.sin(t),0))
    o.lathe(b,p,[(.12*s,0),(.22*s,.25*s),(0,.75*s)],6); o.part(c)
@S('Workbench')
def _(o):
    o.b('Oak',(0,0,2.4),(5.6,2.8,.5)); legs(o,'OakD',2.3,1,2.45,.6); o.b('OakL',(0,0,.7),(4.6,1.9,.25)); o.b('steel',(-2.2,-1.2,2.5),(.9,.6,.8)); o.beam('dark',(-2.2,-1.9,2.9),(-2.2,-1.2,2.9),.16)
    o.beam('OakD',(.2,.3,3),(1.6,-.3,3),.2); o.b('Iron',(1.6,-.3,2.9),(.4,.9,.35),(0,0,-23)); o.b('steel',(.9,.8,2.9),(1.7,.5,.06)); o.b('OakD',(-.2,.8,2.9),(.5,.4,.3)); o.b('PineL',(-1,.5,.95),(2.2,.5,.4))
@S('Furnace',light='ff9a2e')
def _(o):
    o.b('Basalt',(0,0,0),(4,3.6,.5)); [o.b('Stone',(x,-.1,.5),(1,3.2,2)) for x in(-1.4,1.4)]; o.b('Stone',(0,1,.5),(1.9,1.1,2)); o.b('Stone',(0,-.1,2.45),(3.8,3.2,.9)); o.b('Basalt',(0,.2,3.3),(2.8,2.4,.6)); o.b('brick',(0,.4,3.9),(1.5,1.5,2)); o.b('Basalt',(0,.4,5.8),(1.9,1.9,.35))
    [o.beam('OakD',(-.7,-.6+i*.4,.6),(.7,-.4+i*.3,.65),.3) for i in range(3)]; flame(o,(0,-.5,.7),1.5); [o.b('dark',(x,-1.65,.5),(.14,.14,2)) for x in(-.5,0,.5)]
@S('Anvil')
def _(o):
    o.c('OakD',(0,0,0),1.2,1.2,1.1,10); o.ring('Iron',(0,0,.7),1.16,.09,n=10); o.b('dark',(0,0,1.2),(1.7,1.3,.35)); o.b('steel',(0,0,1.5),(.9,.8,.55)); o.b('steel',(.15,0,2),(2.4,1.2,.65)); o.beam('steel',(-1,0,2.35),(-2.2,0,2.5),.75,.05,6); o.b('dark',(1.1,.2,2.63),(.2,.2,.04))
@S('Sawmill')
def _(o):
    o.b('Pine',(0,0,2),(6,3,.4)); legs(o,'PineD',2.5,1.1,2.05,.5); o.b('PineD',(0,0,.6),(5,.3,.3)); o.beam('Pine',(-2.6,.6,2.7),(-.2,.6,2.7),.75,n=8); [o.b('steel',(x,-1.1,2.4),(2.4,.2,.4)) for x in(-1.6,1.6)]; o.c('brass',(0,-.5,1.3),.6,.5,n=10,r=(90,0,0))
    o.part('Blade',(0,0,2.4)); o.c('steel',(0,.05,2.4),1.15,.1,n=16,r=(90,0,0)); [o.beam('Silver',(math.cos(i*.524)*1.1,0,2.4+math.sin(i*.524)*1.1),(math.cos(i*.524+.15)*1.4,0,2.4+math.sin(i*.524+.15)*1.4),.2,.02) for i in range(12)]
@S('Loom')
def _(o):
    [o.b('OakD',(x,0,0),(.4,.5,5)) for x in(-2,2)]; [o.b('Oak',(x,0,0),(.5,2.6,.35)) for x in(-2,2)]; [o.beam('OakL',(-2.3,0,z),(2.3,0,z),.5,n=8) for z in(4.7,1)]; [o.b('petW',(-1.6+i*.29,0,1),(.07,.07,3.7)) for i in range(12)]; o.b('cPurple',(0,-.03,1.2),(3.4,.14,1.5)); o.b('petY',(0,-.05,2),(3.42,.14,.25)); o.b('cTeal',(0,-.05,1.5),(3.42,.14,.2)); o.part('Shuttle',(0,-.2,2.9)).b('OakL',(0,-.2,2.75),(1.2,.3,.3))
@S('CookingPot',light='ff9a2e')
def _(o):
    for i in range(3): a=i*2.094+.5; o.beam('OakD',(math.cos(a)*1.8,math.sin(a)*1.8,0),(-math.cos(a)*.2,-math.sin(a)*.2,4.6),.25)
    o.b('dark',(0,0,2.9),(.1,.1,1.3)); o.lathe('dark',(0,0,1.1),[(.6,0),(1.15,.5),(1.15,1.2),(.95,1.5),(1.15,1.7),(1,1.75),(.85,1.45),(0,1.4)],10); o.c('pump',(0,0,2.45),.9,.1,n=10); [o.ball(m,(x,y,2.57),.17) for m,x,y in(('petR',.3,.2),('fern',-.4,.1),('petW',.1,-.4))]; [o.beam('OakD',(-math.cos(a),-math.sin(a),.12),(math.cos(a),math.sin(a),.12),.25) for a in(0,1,2)]; flame(o,(0,0,.15),.9)
@S('Keg')
def _(o):
    [o.b('OakD',(x,0,0),(.4,2.6,.8)) for x in(-1.1,1.1)]; [o.b('OakD',(x,y,.6),(.4,.6,.6)) for x in(-1.1,1.1) for y in(-1,1)]; o.lathe('Oak',(-1.8,0,2.2),[(1.2,0),(1.5,.9),(1.55,1.8),(1.5,2.7),(1.2,3.6)],12,(0,90,0)); [o.ring('Iron',(x,0,2.2),r,.09,(0,90,0),12) for x,r in((-1.3,1.37),(1.3,1.37),(-.5,1.52),(.5,1.52))]; o.beam('brass',(1.7,0,1.6),(2.4,0,1.6),.25); o.b('brass',(2.25,0,1.6),(.15,.15,.5)); o.b('brass',(2.25,0,2.05),(.15,.6,.12)); o.c('OakD',(0,0,3.7),.25,.2)
def bottle(o,m,p,s=1):
    o.lathe('glass',p,[(.3*s,0),(.36*s,.3*s),(.12*s,.6*s),(.12*s,.85*s)],7); o.c(m,(p[0],p[1],p[2]+.05),.38*s,.28*s,.36*s,7); o.c('leather',(p[0],p[1],p[2]+.85*s),.13*s,.15*s,n=6)
@S('AlchemyTable')
def _(o):
    o.c('AshwoodD',(0,0,0),1.2,.4,n=8); o.c('Ashwood',(0,0,.4),.4,2,n=8); o.c('Ashwood',(0,0,2.4),2.2,.4,n=10); [bottle(o,*a) for a in(('petR',(-1.3,-.5,2.8),1),('petB',(-.6,.9,2.8),1.3),('ooze',(1.4,.3,2.8),.9))]; o.lathe('steel',(.3,-.6,2.8),[(.3,0),(.15,.2),(.5,.5),(.42,.5),(0,.3)],8); o.beam('bone',(.3,-.6,3),(.8,-.4,3.7),.14); o.path('glass',[(-.6,.9,3.9),(0,.9,4.3),(.8,.7,4),(1.4,.3,3.7)],.1); o.b('paper',(-.3,-1.4,2.8),(.9,.7,.05),(0,0,15))
@S('TinkerBench')
def _(o):
    o.b('JungleD',(0,0,2.4),(5,2.6,.4)); [o.b('Jungle',(x,0,0),(1.3,2.2,2.4)) for x in(-1.7,1.7)]; [o.b('JungleL',(x,-1.12,z),(1,.14,.6)) for x in(-1.7,1.7) for z in(.4,1.4)]; o.b('Jungle',(0,1.15,2.8),(5,.25,2.2)); 
    for x,z,r in((-1.6,4,.6),(-.65,3.75,.42),(1.7,4.1,.5)): o.c('brass',(x,1,z),r,.18,n=10,r=(90,0,0)); [o.b('brass',(x+math.cos(i*.785)*r,.9,z-.1+math.sin(i*.785)*r),(.2,.16,.2),(0,-i*45,0)) for i in range(8)]
    o.beam('steel',(.6,.95,3.2),(.6,.95,4.6),.18); o.beam('dark',(-1,-.3,2.8),(-1,-.3,3.7),.14); o.ring('brass',(-1,-.4,4),.4,.07,(90,0,0)); o.b('Copper',(.8,-.3,2.8),(.9,.7,.5)); o.c('brass',(.8,-.3,3.3),.2,.4)
@S('GemCutter')
def _(o):
    o.b('Marble',(0,0,0),(3,2.6,.4)); o.b('Granite',(0,0,.4),(2.4,2,1.9)); o.b('Marble',(0,0,2.3),(3,2.6,.35)); o.b('steel',(.9,.7,2.65),(.4,.4,1.9)); o.b('steel',(.2,.7,4.3),(1.8,.5,.4)); o.beam('Silver',(-.4,.7,4.3),(-.4,.35,3.5),.25,.04); [o.lathe(m,(x,y,2.6),[(0,0),(r,.4*r/.35),(r*.7,.62*r/.35),(0,.63*r/.35)],6) for m,x,y,r in(('Ruby',-.4,.2,.4),('Emerald',-1.1,-.7,.28),('Sapphire',.3,-.8,.28))]; o.part('Wheel',(.9,-.2,3.1)).c('Sandstone',(.9,-.05,3.1),.5,.3,n=12,r=(90,0,0))
@S('Kiln',light='ff9a2e')
def _(o):
    o.lathe('brick',(0,0,0),[(1.9,0),(1.9,1),(1.6,2.4),(.8,3.4),(.6,3.5),(.6,4.6),(.75,4.7),(.75,4.95),(.4,4.95),(.4,4.4),(0,4.3)],12); o.b('Stone',(0,-1.6,0),(1.9,.8,.3)); [o.b('Stone',(x,-1.75,.3),(.35,.5,1.3)) for x in(-.75,.75)]; o.b('Stone',(0,-1.75,1.55),(1.9,.55,.4)); o.b('ink',(0,-1.72,.3),(1.2,.4,1.3)); flame(o,(0,-1.95,.35),.85); o.lathe('clay',(1.9,-1.2,0),[(.3,0),(.5,.4),(.3,.8),(.4,.95),(.25,.95),(0,.7)],8)
@S('DyeVat')
def _(o):
    for i,(m,x,y) in enumerate((('cRed',-1.5,-.5),('cBlue',1.5,-.5),('cYellow',0,1))): o.lathe('Pine',(x,y,0),[(1,0),(1.2,1.7),(1.02,1.7),(.9,.9),(0,.9)],10); o.ring('Copper',(x,y,.9),1.13,.08); o.c(m,(x,y,1.35),1,.12,n=10)
    [o.b('PineD',(x,1.9,0),(.25,.25,4.6)) for x in(-2.4,2.4)]; o.beam('PineD',(-2.6,1.9,4.4),(2.6,1.9,4.4),.2); [o.b(m,(x,1.85,2.6),(1.1,.1,1.9)) for m,x in(('cRed',-1.5),('cYellow',0),('cBlue',1.5))]; o.beam('PineL',(-1.5,-.5,1.3),(-1,-.9,2.9),.16)
@S('ArcaneDesk',light='a673ff')
def _(o):
    o.b('Blightwood',(0,0,2.5),(5,2.8,.35)); o.b('cPurple',(0,0,2.84),(3.6,2.86,.06)); legs(o,'BlightwoodD',2.1,1.1,2.5,.5); o.b('BlightwoodD',(0,1,1.4),(4,.2,1.1)); [o.b('paper',(x,-.3,2.95),(.9,1.2,.12),(0,-a,0)) for x,a in((-.45,8),(.45,-8))]; o.b('leather',(0,-.3,2.9),(2,1.35,.07)); books(o,-2.4,-1.1,.8,2.85,1); o.c('Gold',(1.7,.4,2.85),.4,.25,.25); o.c('wax',(-1.9,-.8,2.85),.15,.6); flame(o,(-1.9,-.8,3.45),.4,'magic','rad'); o.part('Glow').ball('magic',(1.7,.4,3.6),.55,d=2)
@S('CinderForge',light='ff5a1e')
def _(o):
    o.b('Basalt',(0,0,0),(5,3.8,.7)); o.b('Basalt',(0,.3,.7),(4.2,3,1.4)); [o.beam('Basalt',(x,y,.7),(x*.85,y*.8,5),.8,.3) for x in(-2,2) for y in(-1.2,1.6)]; o.lathe('dark',(0,.2,2.1),[(1,0),(1.6,.7),(1.7,.9),(1.4,.9),(1.2,.6),(0,.6)],10); [o.b('Cinderite',(x,-1.25,1.1),(.6,.2,.6),(0,45,0)) for x in(-1.2,0,1.2)]; o.part('Glow').c('lava',(0,.2,2.8),1.32,.1,n=10); o.part('Body'); flame(o,(0,.2,2.8),1.6)
@S('StormAnvil',light='4fc3e8')
def _(o):
    o.b('Granite',(0,0,0),(2.8,2,.5)); o.b('Granite',(0,0,.5),(1.6,1.2,.9)); o.b('Stormite',(.2,0,1.4),(3,1.5,.8)); o.beam('Stormite',(-1.2,0,1.85),(-2.7,0,2.3),.8,.05,6); [o.beam('Silver',(x,.5,2.1),(x*1.25,.7,3.6),.3,.04) for x in(.2,.9,1.6)]; o.part('Glow'); [o.path('frost',[(x-.1,-.77,1.5),(x+.15,-.78,1.75),(x-.05,-.78,1.85),(x+.2,-.77,2.15)],.1) for x in(-.7,.2,1.1)]; o.ball('frost',(1,.62,3.9),.25)
@S('VerdantForge',light='7dffc4')
def _(o):
    o.c('Stone',(0,0,0),2.2,.6,2,10); o.lathe('Verdanium',(0,0,.6),[(1.2,0),(.8,.6),(1.7,1.6),(1.8,1.9),(1.5,1.9),(1.2,1.5),(0,1.5)],10); [o.path('JungleD',[(math.cos(a)*2,math.sin(a)*2,0),(math.cos(a+.4)*2,math.sin(a+.4)*2,1.4),(math.cos(a+.6)*1.7,math.sin(a+.6)*1.7,2.8),(math.cos(a+.5)*1.1,math.sin(a+.5)*1.1,3.8)],.4,.12) for a in(0,2.09,4.19)]; [o.leaf('lfJungle',(math.cos(a)*1.7,math.sin(a)*1.7,2.6),(math.cos(a)*2.5,math.sin(a)*2.5,3),.6) for a in(.6,2.7,4.8)]; o.part('Glow').c('mint',(0,0,2.2),1.35,.12,n=10); o.part('Body'); flame(o,(0,0,2.3),1.1,'mint','ooze')
@S('VoidAltar',light='a673ff')
def _(o):
    o.b('Granite',(0,0,0),(5,3.4,.5)); o.b('Granite',(0,0,.5),(4,2.6,.5)); o.b('Voidglass',(0,0,1),(2.6,1.6,1.3)); o.b('Granite',(0,0,2.3),(3.8,2.4,.4)); [o.path('ink',[(x,.8,2.7),(x*1.3,.8,3.8),(x*1.1,.7,4.9),(x*.6,.6,5.6)],.5,.05) for x in(-1.6,1.6)]; o.part('Core',(0,.3,4.2)); o.lathe('magic',(0,.3,3.2),[(0,0),(.6,.9),(.6,1.1),(0,2)],6); o.part('Glow'); [o.b('magic',(x,-1.72,.12),(.5,.1,.2)) for x in(-1.6,-.5,.5,1.6)]
@S('HeavyPress')
def _(o):
    o.b('dark',(0,0,0),(4,3.2,.6)); o.b('steel',(0,0,.6),(2.2,2,.6)); [o.b('Iron',(x,0,.6),(.6,1,5)) for x in(-1.6,1.6)]; o.b('dark',(0,0,5.5),(4,1.6,.8)); [o.b('cYellow',(x,-.53,1+i*1.2),(.4,.1,.5)) for x in(-1.6,1.6) for i in range(4)]; o.b('Copper',(0,0,1.2),(1.2,1,.2)); o.part('Ram',(0,0,5.5)).c('Silver',(0,0,3.4),.4,2.2,n=10).b('steel',(0,0,2.7),(2.4,1.8,.8)); o.part('Wheel',(0,-1,5.9)).ring('cRed',(0,-1,5.9),.7,.12,(90,0,0),12).beam('dark',(0,-1,5.2),(0,-1,6.6),.14).beam('dark',(-.7,-1,5.9),(.7,-1,5.9),.14)
# ---------- Storage ----------
S2=lambda n,**k:R(n,'Storage',**k)
def barrel(o,W,T,h=3.4,k=1): o.lathe(W,(0,0,0),[(1.15*k,0),(1.45*k,h*.3),(1.45*k,h*.7),(1.15*k,h),(1*k,h),(1*k,h-.15),(0,h-.15)],12); [o.ring(T,(0,0,h*z),r*k,.1*k,n=12) for z,r in((.12,1.27),(.4,1.47),(.62,1.47),(.88,1.27))]
@S2('Barrel')
def _(o): barrel(o,'Oak','Iron')
def crate(o,W,D,s=3.4):
    o.b(W,(0,0,.1),(s-.3,s-.3,s-.2)); h=s/2-.2
    for a in(-h,h):
        for c in(-h,h): o.b(D,(a,c,0),(.42,.42,s)); [o.b(D,(0,a,z),(s-.8,.4,.4)) for z in((0,) if c<0 else(s-.4,))]; [o.b(D,(a,0,z),(.4,s-.8,.4)) for z in((0,) if c<0 else(s-.4,))]
    for y in(-1,1): o.beam(D,(-h+.2,y*(h+.02),.4),(h-.2,y*(h+.02),s-.4),.3)
@S2('Crate')
def _(o): crate(o,'PineL','PineD')
@S2('Safe')
def _(o):
    o.b('dark',(0,.1,.3),(3.4,3,3.4)); [o.b('steel',(x,y,0),(.6,.6,.35)) for x in(-1.3,1.3) for y in(-1,1.1)]; o.part('Door',(-1.4,-1.45,.6)).b('steel',(0,-1.5,.6),(2.8,.35,2.8)); o.c('Silver',(.1,-1.6,2),.55,.2,n=12,r=(90,0,0)); [o.beam('brass',(.1-math.cos(a)*.8,-1.85,2-math.sin(a)*.8),(.1+math.cos(a)*.8,-1.85,2+math.sin(a)*.8),.12) for a in(.5,1.55,2.6)]; [o.b('brass',(-1.35,-1.65,z),(.3,.3,.5)) for z in(.9,2.6)]
@S2('PersonalVault',light='a673ff')
def _(o):
    o.lathe('Granite',(0,0,0),[(1.6,0),(1.6,.4),(1.2,.6),(1.35,2.4),(1.6,2.6),(1.6,2.9)],8); [o.b('Gold',(math.cos(a)*1.3,math.sin(a)*1.3,.6),(.25,.25,2)) for a in[i*.785 for i in range(8)]]; o.part('Lid',(0,1.4,2.9)).lathe('Granite',(0,0,2.9),[(1.5,0),(1.3,.6),(.5,1),(0,1.05)],8).ball('Gold',(0,0,4),.25); o.part('Glow').ball('magic',(0,-1.3,1.6),.4)
def sword(o,x,y,z,s=1,m='Iron',down=False):
    d=-1 if down else 1; o.beam(m,(x,y,z),(x,y,z+d*2.1*s),.3*s,.22*s); o.beam(m,(x,y,z+d*2.1*s),(x,y,z+d*2.6*s),.22*s,.02); o.b('brass',(x,y,z-.1),(1*s,.25*s,.2)); o.beam('leather',(x,y,z),(x,y,z-d*.7*s),.18*s); o.ball('Ruby',(x,y,z-d*.75*s),.15*s)
@S2('WeaponRack')
def _(o):
    o.b('OakD',(0,0,0),(4,1.6,.4)); [o.b('Oak',(x,.4,.4),(.35,.35,4)) for x in(-1.8,1.8)]; [o.b('OakL',(0,.35,z),(3.6,.4,.35)) for z in(1.4,3.6)]; sword(o,-1,0,3.5,1.1,'Iron',True); o.beam('Oak',(.1,0,.5),(.1,0,4.8),.2); o.beam('Silver',(.1,0,4.7),(.1,0,5.5),.4,.02); o.beam('OakD',(1.1,0,.6),(1.1,0,4),.22); o.raw('Copper',[(1.1+a,y,z) for a,z in((0,3.3),(0,4),(.7,3),(.8,4.2)) for y in(-.08,.08)])
@S2('ArmorStand')
def _(o):
    o.c('OakD',(0,0,0),1.1,.35,n=8); o.b('Oak',(0,0,.35),(.35,.35,3.6)); o.b('OakL',(0,0,3.3),(2.6,.35,.35)); o.b('Iron',(0,0,2.1),(1.7,1,1.6),ch=.2); o.b('steel',(0,-.5,2.5),(.35,.2,1)); [o.ball('Iron',(x,0,3.55),.5,(.55,.55,.45)) for x in(-1.1,1.1)]; o.lathe('Iron',(0,0,3.9),[(.55,0),(.6,.6),(.4,1.05),(0,1.2)],8); o.b('ink',(0,-.5,4.25),(.7,.2,.18)); o.leaf('cRed',(0,.2,5),(0,1.1,5.2),.4,.2,(1,0,0)); o.b('leather',(0,0,1.6),(1.6,.95,.6))
@S2('ItemFrame',anchor='wall')
def _(o):
    o.b('PineL',(0,-.12,.5),(3,.15,3)); [o.b('PineD',(x,-.2,.2),(.4,.4,3.6)) for x in(-1.6,1.6)]; [o.b('PineD',(0,-.2,z),(2.8,.4,.4)) for z in(.2,3.4)]; [o.b('Gold',(x,-.38,z),(.35,.1,.35),(0,45,0)) for x in(-1.6,1.6) for z in(.22,3.42)]; o.b('dark',(0,-.3,2.3),(.12,.3,.12))
@S2('TrashBin')
def _(o):
    o.lathe('steel',(0,0,0),[(1,0),(1.3,2.8),(1.15,2.8),(.9,.3),(0,.3)],10); [o.beam('dark',(math.cos(a)*1.05,math.sin(a)*1.05,.2),(math.cos(a)*1.29,math.sin(a)*1.29,2.6),.12) for a in[i*.628+.314 for i in range(10)]]; o.part('Lid',(0,1.3,2.8)).lathe('steel',(0,0,2.8),[(1.4,0),(1.4,.2),(.6,.5),(0,.55)],10).b('dark',(0,0,3.3),(.8,.2,.25))
for m in METALS:
    @R(m+'Bar','Storage')
    def _(o,m=m):
        def ing(x,y,z,r):
            o.raw(m,[(a*(1.1 if c==0 else .95),b*(.45 if c==0 else .32),c) for a in(-1,1) for b in(-1,1) for c in(0,.55)],None,o.T((x,y,z),(0,0,r)))
        t=METALS[m][1]; ing(-.02,-.55,0,0); ing(.02,.55,0,0); ing(0,0,.55,90 if t%2 else 0)
        if t>=5: o.lathe(m,(0,0,1.1),[(.2,0),(.28,.3),(0,.8)],5)
