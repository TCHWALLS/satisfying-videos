"""Townsfolk outfits for Roblox's own R15 character. Only clothing, hair and props are modelled here, never the body.
Laid out on a nominal 5.2-stud R15: feet 0, hips 2-2.4, chest 2.4-4, head 4-5.2, arms x=+-1.5. Front = -y, character's left = +x."""
from rig import *
C_,S_=math.cos,math.sin
BODY=dict(Head=((0,0,4.6),(1.2,1.2,1.2)),UpperTorso=((0,0,3.2),(2,1,1.6)),LowerTorso=((0,0,2.2),(2,1,.4)))
for s_,n_ in((1,'Left'),(-1,'Right')):
    for q_,z_,h_ in(('UpperArm',3.45,1.1),('LowerArm',2.7,1),('Hand',2.1,.3)): BODY[n_+q_]=((s_*1.5,0,z_),(1,1,h_))
    for q_,z_,h_ in(('UpperLeg',1.5,1.1),('LowerLeg',.75,1),('Foot',.15,.3)): BODY[n_+q_]=((s_*.5,0,z_),(1,1,h_))
OCT=[V(d).normalized() for d in((1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,1,1))]
class Gear(Cr):
    def on(s,n): s.part(n,BODY[n][0]); s.par.setdefault(n,None); return s
    def b(s,mat,p,z,r=(0,0,0),ch=None):
        ch=min(.14,min(z)*.38) if ch is None else ch; h=[a/2-ch for a in z]
        return s.raw(mat,[[k[i]*(h[i]+d[i]*ch) for i in range(3)] for k in [(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)] for d in OCT],None,s.T((p[0],p[1],p[2]+z[2]/2),r))
    def lathe(s,mat,p,pr,n=20,r=(0,0,0),sx=1,sy=1): return super().lathe(mat,p,pr,n,r,sx,sy)
    def c(s,mat,p,rad,h,r2=None,n=20,r=(0,0,0)): return super().c(mat,p,rad,h,r2,n,r)
    def beam(s,mat,a,e,w,w2=None,n=10): return super().beam(mat,a,e,w,w2,n)
    def path(s,mat,ps,w,w2=None,n=10):
        super().path(mat,ps,w,w2,n); w2=w if w2 is None else w2; k=len(ps)-1
        for i in range(1,k): Cr.el(s,mat,ps[i],*(((w+(w2-w)*i/k)*.52,)*3))
        return s
    def ring(s,mat,p,R,t,r=(0,0,0),n=22,m=8): return super().ring(mat,p,R,t,r,n,m)
    def el(s,m,p,rx,ry,rz,d=None,r=(0,0,0)): return super().el(m,p,rx,ry,rz,d or(3 if max(rx,ry,rz)>.3 else 2),r)
    def ball(s,m,p,rad,z=None,d=None): return s.el(m,p,*(z or(rad,)*3))
    def done(s):
        out=super().done()
        for _,me,_ in out: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38))
        return out
FOLK={}
def F(name,disp,skin,shirt,pants,boots='leather',hands=None,cuffs=None):
    """body colours: skin, shirt (chest and arms), pants (hips and legs), boots (feet), hands, cuffs (lower arms)"""
    def d(fn): FOLK[name]=(disp,dict(skin=skin,shirt=shirt,pants=pants,boots=boots,hands=hands or skin,cuffs=cuffs or shirt),fn); return fn
    return d
def hair(o,m,fringe=True,back=True):
    o.on('Head').el(m,(0,.17,4.87),.69,.6,.5)
    if back: o.el(m,(0,.36,4.55),.63,.36,.6)
    if fringe: o.el(m,(.12,-.38,5.12),.5,.27,.17,r=(0,-8,0)); o.el(m,(-.32,-.3,5.06),.3,.3,.2)
def belt(o,m='leather',buckle='brass',z=2.3): o.on('LowerTorso').b(m,(0,0,z),(2.08,1.08,.22),ch=.08); buckle and o.b(buckle,(0,-.55,z-.01),(.32,.08,.24),ch=.03)
def cuffs(o,m):
    for s,n in((1,'Left'),(-1,'Right')): o.on(n+'LowerArm').b(m,(s*1.5,0,2.24),(1.1,1.1,.26),ch=.1)
def robe(o,m,z0=.35,r=1.3,trim=None): o.on('LowerTorso').lathe(m,(0,0,0),[(r-.08,z0),(r,z0+.05),(1.12,1.3),(1.06,2.42),(.9,2.45)],24,sy=.86); trim and o.lathe(trim,(0,0,0),[(r+.0,z0-.02),(r+.05,z0+.02),(r+.0,z0+.2),(r-.06,z0+.2)],24,sy=.86)
R_=(-1.5,-.1,2.08); L_=(1.5,-.1,2.08)
def goggles(o,z,y=-.6,lens='glass',glow=None):
    o.on('Head').ring('leather',(0,.02,z),.63,.06)
    for s in(-1,1): o.c('brass',(s*.25,y+.03,z),.22,.17,r=(90,0,0)); (o.glow(glow,'c',(s*.25,y-.13,z),.16,.03,r=(90,0,0)) if glow else o.c(lens,(s*.25,y-.13,z),.16,.03,r=(90,0,0)))
@F('Wren','Wren, the Pathfinder','sk2','cGreen','fTan',cuffs='cGreen')
def _(o):
    hair(o,'hBrown'); o.lathe('lfPine',(0,.03,5.08),[(.6,0),(1.08,.02),(1.1,.08),(.66,.12),(.6,.42),(.38,.6),(0,.62)]); o.lathe('leather',(0,.03,5.2),[(.675,0),(.65,.13)]); o.leaf('cOrange',(.52,.1,5.3),(.85,.45,6.15),.26,.05,(0,1,0)); belt(o); cuffs(o,'leather')
    o.on('UpperTorso').b('leather',(0,0,3.12),(2.45,1.1,.2),(0,38,0),.08); o.b('fTan',(0,-.3,3.86),(1,.5,.2)); o.flat('lfPine',[(-.85,.62,3.95),(.85,.62,3.95),(1.05,.85,1.5),(.4,.92,1.25),(-.4,.92,1.25),(-1.05,.85,1.5)],(0,.1,0)); o.beam('paper',(-.6,.68,2.7),(.55,.68,3.8),.3,n=14); o.on('LowerTorso').b('leather',(1.06,-.05,1.75),(.3,.6,.55))
    x,y,z=R_; o.on('RightHand').beam('Oak',(x,y,.05),(x,y,5.3),.17,.14); o.ring('OakD',(x,y,5.5),.24,.06,(90,0,0)); o.glow('mint','ball',(x,y,5.5),.14)
@F('OddTobb','Odd Tobb','sk1','cYellow','cBlue')
def _(o):
    hair(o,'hGold',False); o.lathe('chit',(.05,.03,5.1),[(.6,0),(.95,.02),(.97,.09),(.6,.13),(.56,.6),(.7,1.15),(0,1.18)],r=(0,7,0)); o.lathe('petY',(.05,.03,5.23),[(.62,0),(.6,.2)],r=(0,7,0)); [o.path('hGold',[(s*.03,-.64,4.42),(s*.28,-.66,4.38),(s*.5,-.6,4.52)],.15,.05) for s in(-1,1)]
    o.on('UpperTorso').b('cRed',(0,-.3,2.44),(1.6,.52,1.3)); [o.ball('Gold',(0,-.58,2.75+i*.35),.07) for i in range(3)]; o.on('UpperTorso').b('leather',(0,.95,2.3),(1.6,.9,1.7),ch=.2); o.b('OakD',(0,1.45,2.5),(1.1,.2,.8)); o.beam('cTeal',(-1,.95,4.25),(1,.95,4.25),.5,n=16); [o.ring('leather',(x,.95,4.25),.26,.04,(0,90,0)) for x in(-.6,.6)]; o.lathe('petB',(1,.95,2.5),[(.16,0),(.24,.25),(.09,.5),(.13,.6)]); o.ball('Copper',(-.9,1.0,2.9),.24); o.beam('Oak',(.55,1.2,3.8),(.7,1.25,5),.11); o.b('Iron',(.7,1.25,4.9),(.55,.16,.2)); [o.b('leather',(s*.62,-.02,2.5),(.22,1.12,1.56),ch=.07) for s in(-1,1)]; belt(o,'OakD','Gold')
@F('SisterYarrow','Sister Yarrow','sk3','cWhite','cWhite',cuffs='cWhite')
def _(o):
    hair(o,'hBlack',False,False); o.el('petW',(0,.2,4.85),.78,.68,.62); o.el('petW',(0,.4,4.35),.72,.45,.72); o.el('petW',(0,.15,3.98),.75,.62,.2); [o.leaf('lfPine',(s*.05,-.5,5.16),(s*.6,-.36,5.32),.24,.06,(0,1,0)) for s in(-1,1)]; o.ball('petY',(0,-.53,5.2),.12); robe(o,'cWhite',trim='cTeal'); belt(o,'cTeal','Gold'); cuffs(o,'cTeal'); o.on('LowerTorso').flat('cTeal',[(-.25,-1.15,.5),(.25,-1.15,.5),(.25,-1,1.3),(.25,-.95,2.2),(-.25,-.95,2.2),(-.25,-1,1.3)],(0,.12,0)); o.on('UpperTorso').b('cTeal',(0,-.5,2.45),(.5,.1,1.4),ch=.04)
    x,y,z=R_; o.on('RightHand').path('Pine',[(x,y,.05),(x,y,4.6),(x-.2,y,5.05),(x-.1,y,5.4)],.16,.11); [o.leaf('petY',(x-.1,y,5.5),(x-.1+C_(a)*.48,y,5.5+S_(a)*.48),.26,.09,(0,1,0)) for a in[i*math.tau/8 for i in range(8)]]; o.glow('mint','ball',(x-.1,y-.06,5.5),.15); x,y,z=L_; o.on('LeftHand').lathe('glass',(x,y-.45,z-.15),[(.2,0),(.26,.18),(.08,.45),(.1,.58)]); o.c('petR',(x,y-.45,z-.12),.265,.17)
@F('Brakka','Brakka','sk4','fTan','dark',boots='leather')
def _(o):
    hair(o,'hRed'); [o.path('hRed',[(s*.58,.05,4.6),(s*.72,-.25,4.1),(s*.68,-.58,3.5)],.26,.16) for s in(-1,1)]; [o.ring('brass',(s*.68,-.56,3.55),.1,.04) for s in(-1,1)]; goggles(o,5.1,-.62,'Topaz'); cuffs(o,'Iron'); o.on('UpperTorso').b('leather',(0,-.47,2.3),(1.45,.18,1.45),ch=.07); [o.path('leather',[(s*.6,-.5,3.6),(s*.62,-.3,4.02),(s*.62,.3,4.02),(s*.62,.52,3.5)],.17) for s in(-1,1)]; [o.ball('brass',(s*.6,-.58,3.62),.09) for s in(-1,1)]; o.on('LowerTorso').b('leather',(0,-.5,1.2),(1.55,.14,1.2),ch=.06); belt(o,'OakD','Iron')
    for s,n in((1,'Left'),(-1,'Right')): o.on(n+'UpperArm').el('steel',(s*1.55,0,3.85),.66,.64,.4); [o.ball('brass',(s*1.55+C_(a)*.45,S_(a)*.45,4.1),.06) for a in(.8,2.35,3.9,5.5)]
    x,y,z=R_; o.on('RightHand').beam('OakD',(x,.7,z),(x,-1.7,z),.2); o.b('steel',(x,-1.7,z-.5),(.7,.65,1)); [o.b('Copper',(x,-1.7,z+k),(.76,.7,.16),ch=.05) for k in(-.36,.2)]
@F('Fizzwick','Fizzwick','sk1','cOrange','cBlack',boots='dark',hands='dark')
def _(o):
    hair(o,'hRed',False); [o.beam('hRed',(C_(a)*.35,S_(a)*.3+.12,5.1),(C_(a)*.85,S_(a)*.7+.2,5.75+.3*(i%2)),.42,.03) for i,a in enumerate([k*math.tau/9 for k in range(9)])]; o.beam('hRed',(0,.12,5.2),(.05,.1,6.2),.45,.03); goggles(o,4.72,-.6,glow='eyeG'); belt(o); o.on('UpperTorso').b('leather',(0,0,3.12),(2.45,1.1,.2),(0,-38,0),.08); [(o.ball('dark',(-.5+i*.5,-.68,3.5-i*.4),.18),o.beam('rope',(-.5+i*.5,-.68,3.6-i*.4),(-.45+i*.5,-.72,3.8-i*.4),.05)) for i in range(3)]
    for s,h in((-1,3.9),(1,4.15)): o.c('cRed',(s*.42,.75,2.5),.24,h-2.5); o.c('petW',(s*.42,.75,2.9),.25,.14); o.lathe('steel',(s*.42,.75,h),[(.29,0),(0,.45)])
    x,y,z=R_; o.on('RightHand').ball('dark',(x,y-.45,z),.42); o.c('steel',(x,y-.45,z+.36),.13,.12); o.path('rope',[(x,y-.45,z+.45),(x+.08,y-.5,z+.65),(x-.05,y-.55,z+.8)],.06); o.glow('fire','ball',(x-.05,y-.55,z+.86),.11)
def twin(o,m,buns):
    hair(o,'hBlack'); 
    if buns: [(o.ball('hBlack',(s*.52,.15,5.42),.32),o.ring(m,(s*.44,.14,5.27),.22,.06,(0,s*30,0))) for s in(-1,1)]
    else: o.lathe(m,(0,.04,5.1),[(.7,0),(.74,.1),(.82,.3),(.6,.46),(0,.5)],r=(0,10,0)); o.ball(m,(-.08,.04,5.6),.09)
    o.on('UpperTorso').b('paper',(0,-.47,2.42),(1.3,.16,1.25),ch=.06); [o.path('paper',[(s*.5,-.5,3.6),(s*.52,0,4.03),(s*.5,.5,3.6)],.14) for s in(-1,1)]; [o.el(c,(x,-.555,h),.13,.03,.13) for c,x,h in((m,-.35,3.1),('petP',.3,3.3),('petR',.1,2.75))]; o.on('LowerTorso').b('paper',(0,-.5,1.35),(1.4,.13,1.05),ch=.05); o.el(m,(-.35,-.575,1.8),.15,.03,.13); belt(o,'leather',None)
@F('Pim','Pim','sk2','cPink','cTeal')
def _(o): twin(o,'cTeal',True); x,y,z=R_; o.on('RightHand').beam('Pine',(x,y+.1,z-.9),(x,y-.3,z+2),.13); o.c('steel',(x,y-.3,z+1.9),.14,.3); o.lathe('cTeal',(x,y-.3,z+2.15),[(.15,0),(.22,.2),(.12,.5),(0,.7)]); x,y,z=L_; o.on('LeftHand').lathe('steel',(x,y,z-1.05),[(.32,0),(.42,.7),(.37,.7),(.34,.58),(0,.58)]); o.c('cPink',(x,y,z-.5),.36,.05); o.path('dark',[(x-.4,y,z-.4),(x-.2,y,z-.1),(x+.2,y,z-.1),(x+.4,y,z-.4)],.05)
@F('Pom','Pom','sk2','cTeal','cPink')
def _(o): twin(o,'cPink',False); x,y,z=R_; o.on('RightHand').b('Oak',(x,y-.1,z-.22),(.18,.5,.45)); o.flat('Silver',[(x,y-.3,z-.2),(x,y-.3,z+.3),(x,y-1.95,z+.05),(x,y-1.95,z-.12)],(.05,0,0)); x,y,z=L_; o.on('LeftHand'); [o.b(('PineL','Pine','PineL')[i],(x,y-.1+.06*i,z-.32+i*.18),(.42,2.1,.16),ch=.03) for i in range(3)]
@F('Marrow','Marrow','ivory','cPurple','cPurple',boots='ink',hands='ivory')
def _(o):
    robe(o,'cPurple',.2,1.32,'chit'); belt(o,'bone','magic'); o.on('Head').lathe('cPurple',(0,.17,3.98),[(.72,0),(.8,.3),(.8,.85),(.62,1.35),(.25,1.8),(0,1.95)],24,(-6,0,0)); o.el('ink',(0,-.4,4.62),.6,.28,.62); o.el('ivory',(0,-.5,4.72),.46,.26,.45); o.b('ivory',(0,-.6,4.2),(.5,.25,.3)); [o.el('ink',(s*.18,-.72,4.72),.13,.07,.16) for s in(-1,1)]; [o.glow('eyeP','ball',(s*.18,-.78,4.72),.06) for s in(-1,1)]; [o.b('ink',(-.15+i*.1,-.73,4.24),(.03,.03,.2),ch=.01) for i in range(4)]; [o.path('bone',[(s*.6,.05,5.1),(s*1,.1,5.35),(s*1.05,0,5.9)],.2,.05) for s in(-1,1)]
    o.on('UpperTorso').ring('bone',(0,-.08,3.75),.52,.05,(24,0,0)); [o.beam('bone',(x,-.6,3.55-.1*(2-abs(i-2))),(x,-.66,3.2-.1*(2-abs(i-2))),.13,.02) for i,x in enumerate((-.4,-.2,0,.2,.4))]; x,y,z=R_; o.on('RightHand').beam('bone',(x,y,.05),(x,y,5),.16,.13); o.path('bone',[(x,y,4.9),(x+.4,y,5.35),(x+.1,y,5.9),(x-.3,y,5.6)],.15,.05); x,y,z=L_; o.on('LeftHand').lathe('Granite',(x,y-.4,z-.2),[(.2,0),(.42,.4),(.24,.75),(.32,.85),(0,.9)]); o.glow('magic','ball',(x,y-.4,z+.95),.18)
@F('Juniper','Juniper','sk3','petY','cBlue',boots='cGreen')
def _(o):
    hair(o,'hBrown'); o.path('hBrown',[(.1,.68,4.5),(.2,.85,3.9),(.1,.75,3.1)],.34,.16); o.ring('petR',(.12,.78,3.3),.13,.05); o.lathe('Pine',(0,.03,5.08),[(.6,.02),(1.5,-.06),(1.52,0),(.68,.12),(.6,.45),(0,.6)],28); o.lathe('cRed',(0,.03,5.2),[(.69,0),(.665,.14)]); [o.leaf('petW',(.42,-.52,5.3),(.42+C_(a)*.24,-.58,5.3+S_(a)*.24),.16,.05,(0,1,0)) for a in[i*math.tau/6 for i in range(6)]]; o.ball('petY',(.42,-.6,5.3),.07)
    o.on('UpperTorso').b('cBlue',(0,-.42,2.4),(1.25,.25,.95)); o.b('cBlue',(0,.42,2.4),(1.25,.25,.95)); [o.path('cBlue',[(s*.5,-.5,3.25),(s*.52,-.35,4.02),(s*.52,.35,4.02),(s*.5,.5,3.25)],.19) for s in(-1,1)]; [o.ball('Gold',(s*.5,-.57,3.22),.08) for s in(-1,1)]; o.b('cBlue',(0,-.57,2.55),(.6,.08,.42),ch=.03); cuffs(o,'petW')
    x,y,z=R_; o.on('RightHand').lathe('Copper',(x,y-.1,z-1.15),[(.45,0),(.42,.75),(.32,.8),(0,.8)]); o.beam('Copper',(x,y-.4,z-1),(x,y-1.2,z-.3),.15); o.lathe('Copper',(x,y-1.15,z-.35),[(.08,0),(.22,.18),(0,.2)],r=(50,0,0)); o.ring('Copper',(x,y-.1,z-.25),.28,.05,(0,90,0)); x,y,z=L_; o.on('LeftHand').lathe('rope',(x,y-.1,z-.95),[(.38,0),(.55,.5),(.5,.5),(0,.38)]); o.ring('rope',(x,y-.1,z-.42),.48,.05,(0,90,0)); [o.ball(m,(x+a,y-.1+b,z-.42),.19) for m,a,b in(('petR',.2,0),('pump',-.2,.1),('fern',0,-.25))]
@F('CaptainSorrel','Captain Sorrel','sk1','cYellow','cBlue',boots='cYellow')
def _(o):
    hair(o,'hWhite',False); o.lathe('cYellow',(0,.1,5.12),[(.6,.05),(1.08,-.02),(1.1,.05),(.72,.16),(.6,.5),(0,.64)],24,(-4,0,0),1,1.08); o.el('hWhite',(0,-.42,4.1),.52,.3,.42); [o.el('hWhite',(s*.46,-.25,4.4),.2,.3,.3) for s in(-1,1)]; [o.el('hWhite',(s*.17,-.65,4.4),.22,.1,.1,r=(0,s*14,0)) for s in(-1,1)]; o.on('UpperTorso').b('cYellow',(0,-.02,3.75),(1.5,1.12,.3)); [o.ball('ink',(0,-.53,2.65+i*.42),.08) for i in range(3)]; o.on('LowerTorso').lathe('cYellow',(0,0,1.35),[(1.27,0),(1.32,.05),(1.12,1.05),(.9,1.08)],24,sy=.82)
    x,y,z=R_; o.on('RightHand').path('Oak',[(x,y+.5,z-.2),(x,y-1,z+1),(x,y-2.1,z+2.7)],.15,.05); o.c('brass',(x+.08,y-.3,z+.5),.18,.16,r=(0,90,0)); o.beam('web',(x,y-2.1,z+2.7),(x,y-2.25,z+.2),.03,n=4); o.ball('cRed',(x,y-2.25,z+.1),.13); x,y,z=L_; o.on('LeftHand').el('sea',(x,y,z-.65),.14,.27,.55); o.leaf('sea',(x,y,z-1.1),(x,y,z-1.55),.5,.09,(1,0,0)); o.ball('petW',(x+.12,y-.1,z-.35),.05)
@F('CopperNell','Copper Nell','sk4','petW','cBlue')
def _(o):
    hair(o,'hBlack'); o.ball('hBlack',(0,.42,5.45),.36); o.ring('cRed',(0,.36,5.25),.24,.06,(-25,0,0)); goggles(o,5.08,-.62,'Copper'); belt(o); o.on('LowerTorso').b('leather',(-1.05,-.1,1.7),(.28,.6,.6)); o.beam('steel',(-1.1,-.2,2),(-1.1,-.2,2.6),.1); o.on('UpperTorso').b('cBlue',(0,-.44,2.4),(1.3,.22,1)); [o.path('cBlue',[(s*.5,-.5,3.3),(s*.52,-.35,4.02),(s*.52,.35,4.02),(s*.5,.5,2.7)],.18) for s in(-1,1)]; [o.b('brass',(s*.5,-.56,3.2),(.18,.08,.18),ch=.03) for s in(-1,1)]
    o.on('LeftUpperArm').el('Copper',(1.55,0,3.85),.64,.62,.36); o.on('LeftLowerArm').b('Copper',(1.5,0,2.28),(1.12,1.12,.85),ch=.2); [o.ring('brass',(1.5,0,z),.57,.07) for z in(2.38,3.02)]; o.glow('fire','b',(1.5,-.55,2.55),(.35,.08,.32),(0,0,0),.03); o.on('LeftHand').b('Copper',(1.5,0,1.92),(1.08,1.08,.36),ch=.12)
    x,y,z=R_; o.on('RightHand').beam('steel',(x,y+.4,z),(x,y-1.2,z),.2); [o.path('steel',[(x,y-1.1,z),(x,y-1.45,z+s*.28),(x,y-1.85,z+s*.22)],.22,.16) for s in(-1,1)]; o.on('UpperTorso').ball('Copper',(1.55,.45,5.3),.32); o.ring('brass',(1.55,.45,5.3),.34,.05); o.glow('eyeB','ball',(1.55,.17,5.33),.13); o.beam('brass',(1.55,.45,5.6),(1.55,.45,5.85),.06); [o.leaf('Silver',(1.55,.45,5.85),(1.55+a,.45,5.88),.17,.04) for a in(-.55,.55)]
@F('Ilex','Ilex','sk4','cBlue','cBlue',boots='Silver')
def _(o):
    hair(o,'hWhite'); o.path('hWhite',[(.15,.7,4.5),(.25,.9,3.7),(.1,.85,2.8)],.5,.2); o.lathe('Silver',(0,.04,5),[(.68,0),(.68,.1),(.62,.1)],24); o.glow('cap','lathe',(0,-.66,4.95),[(0,0),(.1,.14),(0,.32)],8); o.ring('Silver',(0,.75,5.1),1,.05,(90,0,0),32); [o.b('petY',(C_(a),.75,5+S_(a)),(.2,.12,.2),(0,45,0),.03) for a in[i*math.pi/4 for i in range(5)]]
    robe(o,'cBlue',.2,1.36,'Silver'); belt(o,'Silver','cap'); cuffs(o,'Silver'); o.on('LowerTorso'); [o.ball('petY',(x,-1.03-(1.5-h)*.08,h),.07) for x,h in((-.5,.9),(.4,1.3),(.05,.7),(-.2,1.6),(.6,.75))]; o.on('UpperTorso').lathe('Silver',(0,.05,3.78),[(.62,0),(1.05,.12),(1.08,.18),(.66,.3)],24,sy=.8)
    x,y,z=R_; o.on('RightHand').lathe('Granite',(x,y-.35,z-.05),[(0,0),(.42,.15),(.5,.4),(.36,.4),(0,.25)]); [o.glow('cap','lathe',(x+a,y-.35+b,z+.2),[(.1,0),(.12,h*.7),(0,h)],6,(b*-40,a*60,0)) for a,b,h in((0,0,.85),(.2,.08,.55),(-.2,.08,.6),(0,-.2,.5))]
@F('Tamsin','Tamsin','sk2','fWhite','fBrown')
def _(o):
    hair(o,'hRed'); [o.path('hRed',[(s*.58,.2,4.5),(s*.72,.0,4),(s*.66,-.25,3.4)],.24,.12) for s in(-1,1)]; o.lathe('leather',(0,.03,5.08),[(.6,0),(1.15,.1),(1.18,.17),(.68,.13),(.6,.55),(.35,.62),(0,.52)],24,sy=1.1); o.lathe('petY',(0,.03,5.22),[(.69,0),(.67,.12)],24,sy=1.1); belt(o); cuffs(o,'leather'); o.on('UpperTorso').ring('cRed',(0,-.02,3.95),.5,.14); o.flat('cRed',[(-.55,-.56,3.95),(.55,-.56,3.95),(0,-.66,3.2)],(0,.1,0))
    x,y,z=R_; o.on('RightHand'); [o.ring('rope',(x-.06+.07*i,y,z-.4),.42+.03*i,.05,(0,90,0)) for i in range(3)]; o.on('LeftUpperArm').el('petB',(1.5,0,4.3),.23,.34,.27); o.ball('petB',(1.5,-.22,4.6),.2); o.beam('pump',(1.5,-.38,4.6),(1.5,-.6,4.56),.11,.01); o.leaf('cBlue',(1.5,.22,4.25),(1.5,.8,4.1),.24); [o.ball('ink',(1.5+s*.11,-.37,4.66),.04) for s in(-1,1)]; [o.beam('pump',(1.5+s*.08,0,3.98),(1.5+s*.08,0,4.1),.05) for s in(-1,1)]
@F('Dray','Dray','fTan','cBlack','chit',boots='dark')
def _(o):
    hair(o,'hWhite',False); o.el('hWhite',(0,-.32,5.14),.4,.26,.2); [o.path('bone',[(s*.45,.15,5.15),(s*.85,.35,5.4),(s*1.12,.3,5),(s*1,.0,4.65),(s*.82,-.2,4.75)],.32,.08) for s in(-1,1)]; [o.leaf('fTan',(s*.56,.1,4.75),(s*1.05,.05,4.5),.28,.12) for s in(-1,1)]; o.lathe('hWhite',(0,-.5,3.62),[(0,0),(.12,.2),(.18,.5),(0,.55)]); o.ring('Gold',(.24,-.62,4.72),.18,.03,(90,0,0)); o.path('Gold',[(.42,-.6,4.66),(.5,-.5,4.2),(.4,-.5,3.8)],.025)
    o.on('UpperTorso').b('cPurple',(0,-.42,2.42),(1,.22,1.5)); [o.flat('cBlack',[(s*.1,-.56,3.95),(s*.55,-.56,3.95),(s*.62,-.56,3.3),(s*.42,-.58,2.9)],(0,.08,0)) for s in(-1,1)]; [o.ball('Gold',(0,-.55,2.6+i*.3),.05) for i in range(3)]; belt(o,'leather',None); cuffs(o,'Gold'); o.on('LowerTorso'); [o.lathe(m,(-.6+i*.4,-.56,2.32),[(0,0),(.1,.1),(0,.2)],6) for i,m in enumerate(('Ruby','Emerald','Topaz','Sapphire'))]; [o.flat('cBlack',[(s*.12,.56,2.3),(s*.9,.56,2.3),(s*.8,.75,1),(s*.3,.75,.9)],(0,.1,0)) for s in(-1,1)]
    x,y,z=R_; o.on('RightHand').lathe('Ruby',(x,y-.5,z-.15),[(0,0),(.26,.3),(.17,.46),(0,.46)],8); o.ring('Gold',(x,y-.3,z),.16,.04,(90,0,0)); x,y,z=L_; o.on('LeftHand').b('dark',(x,y-.35,z-.3),(.85,.7,.32)); o.b('Gold',(x,y-.35,z+.0),(.9,.75,.09),ch=.03)
@F('NamelessGuest','The Nameless Guest','ivory','chit','chit',boots='dark',hands='petW')
def _(o):
    robe(o,'chit',.6,1.22); cuffs(o,'petW'); belt(o,'ink','Gold'); o.on('UpperTorso'); [o.ball('Gold',(0,-.54,2.6+i*.38),.07) for i in range(4)]; [o.flat('cRed',[(0,-.58,3.95),(s*.4,-.58,4.12),(s*.4,-.58,3.75)],(0,.12,0)) for s in(-1,1)]; [o.leaf('ink',(s*.2,-.45,3.85),(s*.75,-.35,4.4),.45,.08,(0,1,0)) for s in(-1,1)]
    hair(o,'ink',False); o.el('ivory',(0,-.3,4.6),.5,.42,.58); [o.glow('eyeB','el',(s*.2,-.69,4.68),.13,.04,.05,2) for s in(-1,1)]; [o.leaf('Gold',(0,-.63,4.98),(C_(a)*.22,-.62,4.98+S_(a)*.22),.1,.04,(0,1,0)) for a in[i*math.pi/2 for i in range(4)]]; o.lathe('ink',(0,.03,5.1),[(.6,0),(1.02,.02),(1.04,.09),(.62,.12),(.62,.65),(0,.7)],24); o.lathe('cRed',(0,.03,5.22),[(.635,0),(.635,.14)],24)
    x,y,z=R_; o.on('RightHand').path('OakD',[(x,y-.2,z-.45),(x,y,z-.5),(x,y,z+4.6)],.11); o.lathe('cRed',(x,y,z+3.6),[(1.9,0),(1.5,.55),(.75,.95),(0,1.1),(0,1.02),(.75,.87),(1.5,.45)],10); x,y,z=L_; o.on('LeftHand').b('leather',(x,y,z-1.35),(.6,1.6,1.1)); [o.b('brass',(x,y+k,z-1.37),(.66,.16,1.14),ch=.04) for k in(-.5,.5)]; o.ring('dark',(x,y,z-.22),.2,.05,(0,90,0))
