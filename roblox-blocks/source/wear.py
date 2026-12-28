"""Armor, wings, boots, packs, accessories and boss masks for the R15 character. Same layout as townsfolk.py: nominal 5.2-stud body, front = -y, left = +x."""
from townsfolk import Gear,BODY,R_,L_
from it import *
from items_b import graft,BOSS,BN
WEAR={}
def G_(name,cat,disp=None,slot=None):
    def d(fn): assert name not in WEAR and name not in ITEMS,name; WEAR[name]=(cat,slot or cat,disp or ''.join(' '+c if c.isupper() and i else c for i,c in enumerate(name)).replace('Miners','Miner\'s').replace('Seers','Seer\'s').replace('Warders','Warder\'s').replace(' Of ',' of '),fn); return fn
    return d
class Wr(Gear):
    def w(s,part,tag,piv): n=part+'_'+tag; s.part(n,piv); s.par[n]=None; return s      # moving piece with its own pivot
    def pl(s,m,pts,t=.1,x=0): return s.flat(m,[(x,y,z) for y,z in pts],(t,0,0))
    def fr(s,m,pts,t=.1,y=0): return s.flat(m,[(x,y,z) for x,z in pts],(0,t,0))
LR=((1,'Left'),(-1,'Right'))
# ------------------------------------------------ metal armor: trim, dark, glow, helm, crest, shoulder
AR=dict(Copper=('brass','leather',None,'cap','stud','round'),Iron=('steel','dark',None,'nasal','rim','round'),Silver=('cBlue','cBlue',None,'visor','plume','layer'),Gold=('petR','cRed',None,'crown','jewel','layer'),
 Starfall=('petY','cPurple','rad','open','star','star'),Gloomsteel=('cCyan','dark','frost','visor','horn','spike'),Cinderite=('dark','Basalt','lava','visor','flame','spike'),Stormite=('Silver','cBlue','frost','open','bolt','wing'),
 Verdanium=('lfPine','JungleD','mint','nasal','antler','leaf'),Voidglass=('Silver','ink','magic','visor','shard','shard'))
def dome(o,m,k=1.): o.on('Head').lathe(m,(0,.05,4.62),[(.74*k,0),(.76*k,.2),(.7*k,.48),(.48*k,.7),(0,.8)],24)
def helm(M):
    tr,dk,g,h,cr,_=AR[M]
    @G_(M+'Helmet','Armor',None,'Head')
    def _(o):
        o.on('Head')
        if h in('cap','open','nasal','crown'):
            o.lathe(M,(0,.12,4.78),[(.72,0),(.75,.12),(.68,.4),(.45,.62),(0,.7)],24); o.lathe(M,(0,.2,4.05),[(.62,0),(.7,.1),(.7,.75),(.6,.75)],24,(0,0,0),1.03,.86) if h!='cap' else o.lathe(M,(0,.12,4.72),[(.72,0),(1,-.06),(1,.02),(.72,.12)],24); o.lathe(tr,(0,.1,4.8),[(.745,0),(.775,.06),(.77,.17),(.7,.17)],24)
            if h!='cap': [o.b(M,(s*.64,-.2,4.12),(.16,.55,.72),ch=.06) for s in(-1,1)]
            if h=='nasal': o.b(tr,(0,-.66,4.46),(.16,.14,.5),ch=.05)
            if h=='crown': [o.leaf(tr if i%2 else M,(C_(a)*.74,.1+S_(a)*.74,4.9),(C_(a)*.86,.1+S_(a)*.86,5.5 if i%2==0 else 5.3),.34,.1,(C_(a),S_(a),0)) for i,a in enumerate(ang(10,-math.pi/2))]
        else:
            o.lathe(M,(0,0,4.0),[(.62,0),(.76,.12),(.78,.8),(.68,1.15),(.42,1.36),(0,1.42)],24); o.b('ink',(0,-.62,4.62),(1.08,.34,.2),ch=.05); o.b(tr,(0,-.68,4.82),(1.2,.32,.12),ch=.05); o.b(tr,(0,-.72,4.08),(.14,.2,.56),ch=.05); [o.b('ink',(s*(.2+.14*i),-.74+.05*i,4.2),(.05,.12,.28),ch=.02) for s in(-1,1) for i in(0,1)]
            if g: [o.glow(g,'el',(s*.24,-.79,4.72),.13,.04,.055,2) for s in(-1,1)]
        if cr=='stud': [o.ball(tr,(C_(a)*.86,.12+S_(a)*.86,4.76),.06) for a in ang(8)]; o.ball(tr,(0,.12,5.48),.12)
        elif cr=='rim': o.pl(tr,[(-.62,5.05),(-.3,5.42),(.1,5.56),(.5,5.42),(.8,5.05),(.5,5.25),(.1,5.38),(-.3,5.25)],.12)
        elif cr=='plume': [o.leaf(tr,(0,-.3+i*.2,5.3),(0,.1+i*.3,6-.1*i),.4,.16,(1,0,0)) for i in range(5)]
        elif cr=='jewel': o.lathe('Ruby',(0,-.68,5.12),[(0,-.16),(.13,0),(0,.2)],6)
        elif cr=='star': star(o,'rad',(0,-.72,5.1),.3,.1,5,'xz',.45,True); [star(o,tr,(s*.8,.1,4.75),.24,.08) for s in(-1,1)]
        elif cr=='horn': [o.path(tr,[(s*.66,.05,5),(s*1.05,.05,5.15),(s*1.2,-.05,5.7)],.26,.04) for s in(-1,1)]
        elif cr=='flame': [o.glow('fire' if i%2 else 'lava','leaf',(0,-.35+i*.22,5.25),(0,-.15+i*.26,6.05-.12*abs(i-1)),.34,.12,(1,0,0)) for i in range(5)]
        elif cr=='bolt': [bolt(o,'frost',(s*.88,.15,5.1),.75) for s in(-1,1)]
        elif cr=='antler': [(o.path('JungleL',[(s*.45,.1,5.3),(s*.8,.15,5.7),(s*.75,.1,6.3)],.16,.05),o.path('JungleL',[(s*.75,.15,5.65),(s*1.1,.05,5.9)],.11,.04),o.leaf('lfOak',(s*.75,.1,6),(s*1.05,.05,6.35),.24)) for s in(-1,1)]
        elif cr=='shard': [o.glow('magic','lathe',(C_(a)*.72,.1+S_(a)*.72,5.55+.12*(i%2)),[(0,-.2),(.09,0),(0,.28)],6) for i,a in enumerate(ang(6))]
def pauld(o,M,kind,tr,g):
    for s,n in LR:
        o.on(n+'UpperArm'); x=s*1.55
        o.el(M,(x,0,3.82),.68,.66,.42)
        if kind=='layer': o.el(tr,(x+s*.02,0,3.68),.7,.68,.3); o.el(M,(x+s*.03,0,3.52),.68,.66,.28)
        elif kind=='star': star(o,tr,(x+s*.05,-.0,4.22),.34,.12,5,'xz')
        elif kind=='spike': [o.beam(tr,(x+s*.1*k,0,4.05-.1*k),(x+s*(.25+.4*k),0,4.75-.3*k),.24,.02) for k in(0,1)]
        elif kind=='wing': [o.leaf(tr,(x,.1,4),(x+s*(.8-.15*k),.35,4.5-.3*k),.34,.1,(0,1,0)) for k in range(3)]
        elif kind=='leaf': [o.leaf('lfOak' if k%2 else 'grass',(x-s*.2,0,4.15),(x+s*.75*C_(a),.75*S_(a),3.75),.45,.1) for k,a in enumerate((-1.2,-.6,0,.6,1.2))]
        elif kind=='shard': [o.lathe('Voidglass',(x+s*(.1+.2*k),0,4.05-.08*k),[(.14,0),(.16,.2),(0,.6-.12*k)],6,(0,s*(12+22*k),0)) for k in range(3)]
        else: o.ring(tr,(x,0,3.62),.64,.06)
        if g and kind!='shard': o.glow(g,'ball',(x+s*.62,-.05,3.86),.1)
def chest(M):
    tr,dk,g,h,cr,sh=AR[M]
    @G_(M+'Chestplate','Armor',None,'Torso')
    def _(o):
        o.on('UpperTorso').b(dk,(0,0,2.4),(2.06,1.08,1.66),ch=.12); o.b(M,(0,-.03,3.02),(2.0,1.24,.98),ch=.24); [o.b(M,(0,-.02,2.42+i*.22),(1.72-.0*i,1.2,.2),ch=.07) for i in range(3)]; o.lathe(tr,(0,.02,3.86),[(.6,0),(.76,.03),(.76,.2),(.6,.2)],24,sy=.84); o.b(tr,(0,-.65,2.98),(1.5,.08,.1),ch=.03); [o.ball(tr,(s*.82,-.6,3.75),.07) for s in(-1,1)]
        p=(0,-.7,3.42)
        if M=='Copper': o.lathe('brass',p,[(.24,0),(.2,.08),(0,.1)],16,(90,0,0))
        elif M=='Iron': o.b('steel',(0,-.68,3.15),(.12,.1,.6),ch=.04); o.b('steel',(0,-.68,3.4),(.5,.1,.12),ch=.04)
        elif M=='Silver': o.lathe('Sapphire',p,[(.2,0),(.13,.1),(0,.12)],6,(90,0,0)); [o.leaf('petW',(s*.15,-.68,3.42),(s*.75,-.62,3.7),.3,.07,(0,1,0)) for s in(-1,1)]
        elif M=='Gold': o.ring('petR',p,.24,.05,(90,0,0)); o.ball('Ruby',p,.15); [o.beam('petY',(C_(a)*.28,-.68,3.42+S_(a)*.28),(C_(a)*.46,-.66,3.42+S_(a)*.46),.1,.02) for a in ang(8)]
        elif M=='Starfall': star(o,'rad',p,.34,.1,5,'xz',.45,True)
        elif M=='Stormite': o.glow('frost','flat',[(a,-.7,3.42+b) for a,b in((.08,.4),(-.2,0),(-.02,.02),(-.1,-.4),(.2,.08),(.04,.06))],(0,.1,0))
        elif M=='Verdanium': o.glow('mint','ball',p,.13); [o.leaf('lfOak',p,(C_(a)*.45,-.68,3.42+S_(a)*.4),.24,.06,(0,1,0)) for a in(.5,1.57,2.6,-1.57)]
        elif M=='Cinderite': o.glow('lava','path',[(-.6,-.66,3.75),(-.2,-.67,3.4),(0,-.67,3.1),(.2,-.67,3.4),(.6,-.66,3.75)],.12)
        elif M=='Gloomsteel': o.glow('frost','path',[(-.4,-.67,3.7),(0,-.68,3.2),(.4,-.67,3.7)],.1)
        else: o.glow('magic','lathe',(0,-.68,3.4),[(0,-.35),(.15,0),(0,.35)],6)
        [o.on(n+'UpperArm').b(dk,(s*1.5,0,2.88),(1.07,1.07,1.18),ch=.2) for s,n in LR]; pauld(o,M,sh,tr,g)
        for s,n in LR: o.on(n+'LowerArm').b(M,(s*1.5,0,2.28),(1.1,1.1,.72),ch=.18); [o.b(tr,(s*1.5,0,z),(1.15,1.15,.12),ch=.05) for z in(2.26,2.92)]; g and o.glow(g,'b',(s*1.5,-.56,2.5),(.12,.04,.32),(0,0,0),.015)
def legs(M):
    tr,dk,g,h,cr,sh=AR[M]
    @G_(M+'Greaves','Armor',None,'Legs')
    def _(o):
        o.on('LowerTorso').b(dk,(0,0,1.98),(2.08,1.1,.42),ch=.1); o.b(tr,(0,-.57,2.04),(.42,.1,.3),ch=.04); [o.fr(M,[(s*.12,2.1),(s*.72,2.1),(s*.66,1.5),(s*.4,1.36),(s*.16,1.5)],.12,-.58) for s in(-1,1)]; [o.pl(M,[(-.42,2.1),(.42,2.1),(.36,1.45),(-.36,1.45)],.12,s*1.06) for s in(-1,1)]; o.fr(M,[(-.6,2.1),(.6,2.1),(.5,1.45),(-.5,1.45)],.12,.58)
        for s,n in LR:
            x=s*.505; o.on(n+'UpperLeg').b(dk,(x,0,1.02),(1.0,1.05,.95),ch=.12); o.on(n+'LowerLeg').b(M,(x,-.01,.32),(1.0,1.14,.86),ch=.2); o.b(tr,(x,0,.3),(1.0,1.18,.12),ch=.05); o.el(tr,(x,-.5,1.12),.3,.16,.24); g and o.glow(g,'ball',(x,-.66,1.14),.07); o.on(n+'Foot').b(M,(x,-.06,-.02),(1.0,1.2,.36),ch=.12); o.b(tr,(x,-.6,.0),(.7,.16,.24),ch=.05)
for M in ST: helm(M); chest(M); legs(M)
# ------------------------------------------------ class sets
SETS=[]
def cloth(key,disp,names,main,tr,dk,g,hood,emb,robe=True):
    SETS.append((key,disp,[key+n for n in names]))
    @G_(key+names[0],'Armor',disp+' '+names[0],'Head')
    def _(o): hood(o)
    @G_(key+names[1],'Armor',disp+' '+names[1],'Torso')
    def _(o):
        o.on('UpperTorso').b(main,(0,0,2.38),(2.08,1.12,1.68),ch=.14); o.b(dk,(0,-.05,2.42),(.62,1.12,1.5),ch=.1); o.lathe(tr,(0,.04,3.84),[(.62,0),(.92,.05),(.9,.14),(.62,.2)],24,sy=.8); emb(o)
        for s,n in LR: o.on(n+'UpperArm').b(main,(s*1.5,0,2.88),(1.07,1.07,1.18),ch=.2); o.el(main,(s*1.53,0,3.78),.64,.62,.36); o.on(n+'LowerArm').lathe(main,(s*1.5,0,2.2),[(.72,0),(.74,.06),(.6,.85),(.5,.85)],20); o.ring(tr,(s*1.5,0,2.26),.72,.06)
    @G_(key+names[2],'Armor',disp+' '+names[2],'Legs')
    def _(o):
        o.on('LowerTorso').b(tr,(0,0,2.14),(2.14,1.16,.24),ch=.08); o.glow(g,'ball',(0,-.6,2.26),.11)
        if robe: o.lathe(main,(0,0,0),[(1.2,.42),(1.27,.47),(1.1,1.4),(1.05,2.2),(.9,2.2)],24,sy=.86); o.lathe(tr,(0,0,0),[(1.25,.4),(1.31,.45),(1.27,.62),(1.18,.62)],24,sy=.86); o.flat(dk,[(-.24,-1.12,.55),(.24,-1.12,.55),(.24,-1,1.4),(.24,-.95,2.15),(-.24,-.95,2.15),(-.24,-1,1.4)],(0,.1,0))
        else: [o.fr(main,[(s*.1,2.2),(s*1,2.2),(s*.9,1.2),(s*.5,1),(s*.2,1.25)],.1,y) for s in(-1,1) for y in(-.6,.6)]
        for s,n in LR:
            x=s*.505
            if not robe: o.on(n+'UpperLeg').b(dk,(x,0,1.02),(1.0,1.05,.95),ch=.12); o.on(n+'LowerLeg').b('leather',(x,0,.3),(1.0,1.1,.75),ch=.14); [o.b(tr,(x,0,z),(1.01,1.15,.1),ch=.04) for z in(.45,.8)]
            o.on(n+'Foot').b('leather' if not robe else dk,(x,-.06,-.02),(1.0,1.18,.36),ch=.13)
def hoodie(o,m,tr,tip=0): o.on('Head').lathe(m,(0,.2,4.0),[(.72,0),(.8,.25),(.8,.8),(.6,1.28),(.2,1.55+tip),(0,1.6+tip)],24,(-5,0,0)); o.ring(tr,(0,-.42,4.62),.58,.09,(84,0,0),24)
def wizhat(o,m,tr,g):
    o.on('Head').lathe(m,(0,.03,5.02),[(.6,.02),(1.35,-.08),(1.38,0),(.72,.14),(.55,.7),(.3,1.3)],24); o.lathe(m,(0,.03,6.22),[(.2,-.12),(.33,.02),(.31,.12),(.18,.45),(0,.8)],20,(-20,12,0)); o.lathe(tr,(0,.03,5.14),[(.74,0),(.69,.2)],24); star(o,g,(0,-.76,5.28),.22,.08,5,'xz',.45,True)
cloth('Starweaver','Starweaver',('Hat','Robe','Skirt'),'cPurple','petY','chit','rad',lambda o:wizhat(o,'cPurple','petY','rad'),lambda o:star(o,'rad',(0,-.64,3.3),.3,.08,5,'xz',.45,True))
cloth('Cindersage','Cindersage',('Hood','Robe','Skirt'),'cRed','Cinderite','Basalt','lava',lambda o:(hoodie(o,'cRed','Cinderite',.3),[o.glow('fire','leaf',(x,-.1,5.35),(x*1.4,0,6.05-abs(x)*.5),.26,.1,(0,1,0)) for x in(-.4,0,.4)]),lambda o:o.glow('lava','lathe',(0,-.62,3.25),[(0,-.3),(.18,0),(0,.4)],6))
cloth('Spiritcaller','Spiritcaller',('Mask','Vest','Wraps'),'cTeal','bone','leather','mint',lambda o:(o.on('Head').b('bone',(0,-.55,4.1),(.95,.3,.95),ch=.14),[o.glow('mint','el',(s*.22,-.72,4.72),.12,.04,.08,2) for s in(-1,1)],o.b('cTeal',(0,-.69,4.2),(.12,.06,.3),ch=.02),o.lathe('cTeal',(0,.12,4.3),[(.74,0),(.77,.3),(.7,.75),(.4,1.05),(0,1.12)],24),[o.path('bone',[(s*.6,.05,5.05),(s*1.05,.1,5.2),(s*1.15,.0,5.75),(s*.85,-.1,6.05)],.24,.05) for s in(-1,1)],[o.glow('mint','lathe',(x,.05,5.75+.15*(x==0)),[(0,-.15),(.1,0),(0,.35)],8) for x in(-.4,0,.4)]),lambda o:[o.beam('bone',(x,-.62,3.7),(x,-.68,3.35),.12,.02) for x in(-.4,-.2,0,.2,.4)],False)
cloth('Hivekeeper','Hivekeeper',('Veil','Coat','Leggings'),'honey','ink','leather','flame',lambda o:(o.on('Head').lathe('honey',(0,.0,5),[(.6,0),(1.25,-.05),(1.27,.02),(.7,.12),(.62,.5),(0,.62)],24),[o.path('dark',[(C_(a)*1.05,S_(a)*1.05,4.98),(C_(a)*.95,S_(a)*.95,4.4),(C_(a)*.75,S_(a)*.75,4.02)],.05) for a in ang(12)],o.ring('dark',(0,0,4.5),.98,.03),[o.path('ink',[(s*.3,-.3,5.5),(s*.5,-.6,6),(s*.75,-.75,6.1)],.07) for s in(-1,1)]),lambda o:[o.glow('flame','c',(x,-.56,z),.17,.08,None,6,(90,0,0)) for x,z in((0,3.4),(-.3,3.22),(.3,3.22),(0,3.04))],False)
cloth('Trailwarden','Trailwarden',('Hood','Jerkin','Leggings'),'lfPine','leather','fTan','mint',lambda o:(hoodie(o,'lfPine','leather'),o.leaf('petR',(.7,.1,4.9),(1.05,.4,5.9),.28,.06,(0,1,0))),lambda o:(o.b('leather',(0,0,3.1),(2.5,1.18,.2),(0,38,0),.08),[o.leaf('lfOak',(s*.7,-.55,3.8),(s*1.1,-.5,3.3),.35,.08,(0,1,0)) for s in(-1,1)]),False)
cloth('Deadeye','Deadeye',('Hat','Duster','Chaps'),'fBrown','brass','cBlack','flame',lambda o:(o.on('Head').lathe('fBrown',(0,.03,5.04),[(.6,0),(1.2,.1),(1.23,.18),(.7,.14),(.62,.56),(.36,.62),(0,.5)],24,sy=1.1),o.lathe('dark',(0,.03,5.18),[(.71,0),(.68,.13)],24,sy=1.1),o.ring('brass',(.24,-.66,4.7),.2,.05,(90,0,0)),o.glow('eyeR','c',(.24,-.64,4.7),.15,.05,None,16,(90,0,0)),o.b('cBlack',(0,-.55,4.02),(1.05,.3,.4),ch=.1)),lambda o:(o.b('leather',(0,0,3.1),(2.5,1.18,.2),(0,-38,0),.08),[o.c('brass',(-.55+i*.22,-.64,2.6+i*.172),.05,.2,n=10) for i in range(6)]),False)
MSETS=[(M,M,[M+'Helmet',M+'Chestplate',M+'Greaves']) for M in ST]
# ------------------------------------------------ wings (attached to the back, WingL and WingR flap)
def wings(n,fn,disp=None):
    @G_(n,'Movement',disp,'Back')
    def _(o):
        for s,t in((1,'L'),(-1,'R')): o.w('UpperTorso','Wing'+t,(s*.25,.55,3.4)); fn(o,s,lambda x,z,y=0:(s*(.25+x),.62+.16*x+y,3.4+z))
def feath(a,b,c,g=None):
    def f(o,s,P):
        o.path(a,[P(0,0),P(.9,.75),P(2,1.1),P(3,.8)],.26,.1); [o.leaf(b if i%2 else c,P(.35+i*.4,.35+.6*S_(i*.42)),P(.7+i*.52,-1.5+.24*i+.0*i),.55,.08,(0,1,0)) for i in range(7)]; [o.leaf(a,P(.3+i*.5,.45+.55*S_(i*.5),-.08),P(.5+i*.6,-.35+.16*i,-.08),.5,.08,(0,1,0)) for i in range(5)]; g and [o.glow(g,'ball',P(.9+k*1.1,.75+.3*k,-.12),.1) for k in(0,1)]
    return f
def memb(m,b,g=None,pts=None):
    Q=pts or [(0,.1),(1,1.3),(3,1.5),(2.7,.4),(2.3,.6),(1.9,-.5),(1.5,-.1),(1,-1),(.7,-.4),(0,-.5)]
    def f(o,s,P): o.flat(m,[P(*q_) for q_ in Q],(0,.07,0)); [o.path(b,[P(0,0,-.05),P(1,1.3,-.05),P(*e,-.05)],.14,.04) for e in((3,1.5),(1.9,-.5),(1,-1))]; g and o.glow(g,'path',[P(.3,.1,-.08),P(1.1,.7,-.08),P(2.2,1,-.08)],.08)
    return f
wings('FledglingWings',feath('fTan','petW','fTan')); wings('StormFeatherWings',feath('cBlue','Stormite','petW','frost')); wings('GloombatWings',memb('chit','fDark')); wings('CinderWings',memb('Cinderite','dark','lava'))
wings('MothWings',lambda o,s,P:(o.flat('lfRadiant',[P(*q_) for q_ in((0,.1),(1,1.6),(2.4,1.8),(2.6,.9),(1.6,.1),(0,-.1))],(0,.08,0)),o.flat('fWhite',[P(*q_) for q_ in((0,-.1),(1.5,0),(1.9,-.8),(1.1,-1.6),(.3,-.9))],(0,.08,0)),o.flat('Diamond',[P(*q_) for q_ in((.7,.7),(1.4,1.4),(2.1,1.4),(1.5,.6))],(0,.13,0)),o.glow('rad','el',P(1.1,-.75),.22,.08,.25)))
wings('LeafWings',lambda o,s,P:[o.leaf(m,P(0,0),P(a,b),w_,.1,(0,1,0)) for m,a,b,w_ in(('lfOak',2.6,1.6,1.1),('grass',2.8,.3,1),('fern',1.9,-1.1,.9))],'Leaf Wings'); wings('ClockworkWings',lambda o,s,P:(o.path('brass',[P(0,0),P(1,.9),P(2.8,1.1)],.2,.1),[o.flat('Copper' if i%2 else 'brass',[P(.4+i*.45,.55+.09*i),P(.8+i*.45,.62+.09*i),P(1+i*.5,-1+.25*i),P(.6+i*.5,-1.1+.25*i)],(0,.07,0)) for i in range(5)],o.c('Gold',P(.35,.2,-.1),.32,.16,None,12,(90,0,0)),o.glow('fire','ball',P(.35,.2,-.28),.12)))
wings('RiftWings',lambda o,s,P:[(o.lathe('Voidglass',P(.5+i*.55,.35+.22*i),[(0,-1.3+.12*i),(.17,-.3),(.12,.4),(0,.9)],6,(0,s*(28+9*i),0)),o.glow('magic','ball',P(.3+i*.55,.05+.24*i),.09)) for i in range(5)])
# ------------------------------------------------ boots
def boots(n,m,tr,sole,fn=None):
    @G_(n,'Movement',None,'Feet')
    def _(o):
        for s,t in LR: x=s*.505; o.on(t+'LowerLeg').b(m,(x,0,.3),(1.0,1.1,.62),ch=.16); o.b(tr,(x,0,.8),(1.0,1.16,.16),ch=.06); o.on(t+'Foot').b(m,(x,-.08,.02),(1.0,1.24,.34),ch=.14); o.b(sole,(x,-.08,-.06),(1.01,1.3,.12),ch=.04); fn and fn(o,s,x,t)
boots('SprintBoots','petR','petW','dark',lambda o,s,x,t:[o.leaf('petW',(x+s*.52,.1,.2+k*.12),(x+s*.6,.9-.15*k,.35+k*.25),.2,.06,(1,0,0)) for k in range(3)]); boots('EmberTreads','Basalt','Cinderite','dark',lambda o,s,x,t:(o.glow('lava','b',(x,-.06,-.1),(.9,1.15,.08),(0,0,0),.03),[o.glow('fire','leaf',(x+s*.4*k,.5,.05),(x+s*.4*k,1.05,.35),.22,.08) for k in(-1,0,1)]))
boots('WaveWalkers','cTeal','petW','cBlue',lambda o,s,x,t:[o.leaf('cap',(x+s*.5,0,.15),(x+s*.95,.35+.2*k,.3+.2*k),.3,.06) for k in(0,1)]); boots('RocketBoots','steel','cRed','dark',lambda o,s,x,t:(o.lathe('dark',(x,.62,.0),[(.24,0),(.16,.3),(.2,.6),(0,.7)],14),o.glow('fire','lathe',(x,.62,-.4),[(0,0),(.16,.3),(.12,.42)],10)))
# ------------------------------------------------ jump packs and air gear
def strap(o,m='leather'): o.on('UpperTorso'); [o.path(m,[(s*.6,-.52,2.6),(s*.62,-.54,3.7),(s*.62,-.2,4.04),(s*.62,.3,4.04),(s*.5,.6,3.7),(s*.34,.85,3.3)],.15) for s in(-1,1)]
mv=lambda n,d=None,sl='Back':G_(n,'Movement',d,sl)
@mv('CloudJar')
def _(o): strap(o); o.lathe('glass',(0,1.0,2.5),[(.45,0),(.55,.15),(.55,.9),(.35,1.15),(.35,1.3)],20); o.c('Oak',(0,1,3.78),.32,.2); [o.ball('petW',(C_(a)*.32,1+S_(a)*.32,2.95+.3*(i%2)),.3) for i,a in enumerate(ang(5))]
@mv('BlizzardJar')
def _(o): strap(o,'cBlue'); o.lathe('Ice',(0,1.0,2.5),[(.4,0),(.6,.3),(.5,1),(.3,1.2)],6); o.c('Silver',(0,1,3.68),.3,.2); [o.glow('frost','lathe',(C_(a)*.6,1+S_(a)*.6,3),[(0,-.25),(.1,0),(0,.25)],6) for a in ang(6)]
@mv('PartyBalloon')
def _(o): o.on('UpperTorso').path('petW',[(.4,.55,3.6),(.7,.9,4.8),(.6,1,5.9)],.04); o.lathe('petR',(.6,1,5.9),[(.05,0),(.3,.25),(.6,.65),(.74,1.05),(.7,1.4),(.45,1.72),(0,1.85)],22); o.el('petW',(.35,.4,7.2),.12,.06,.2); o.b('leather',(.4,.55,3.5),(.3,.15,.2),ch=.04)
@mv('SpringPack')
def _(o): strap(o); o.b('steel',(0,.8,2.6),(1.3,.55,1.3),ch=.12); [[o.ring('brass',(s*.35,.85,2.5-i*.14),.22,.04,(0,0,0),12,4) for i in range(6)] for s in(-1,1)]; [o.c('cRed',(s*.35,.85,1.62),.28,.12) for s in(-1,1)]; o.glow('eyeG','c',(0,1.06,3.2),.16,.08,None,14,(90,0,0))
@mv('RocketPack')
def _(o): strap(o,'dark'); [(o.lathe('cRed',(s*.42,.95,2.2),[(.3,0),(.36,.2),(.36,1.3),(.2,1.65),(0,1.8)],20),o.lathe('dark',(s*.42,.95,1.95),[(.36,0),(.2,.28)],20),o.glow('fire','lathe',(s*.42,.95,1.35),[(0,0),(.22,.4),(.18,.62)],14),o.fr('petW',[(s*.75,2.3),(s*1.2,2),(s*.78,2.9)],.08,.95)) for s in(-1,1)]; o.b('steel',(0,.85,2.8),(.5,.3,.5),ch=.08)
@mv('GliderKite')
def _(o): o.on('UpperTorso').flat('petR',[(-3.2,1.6,3.9),(-1.4,.5,4.5),(0,.2,4.65),(0,2.6,4.2),(-1.5,2.2,4)],(0,0,.06)); o.flat('petY',[(3.2,1.6,3.9),(1.4,.5,4.5),(0,.2,4.65),(0,2.6,4.2),(1.5,2.2,4)],(0,0,.06)); [o.path('Oak',[(0,.2,4.72),(s*1.5,.55,4.55),(s*3.2,1.6,3.95)],.09) for s in(-1,1)]; o.beam('Oak',(0,.1,4.74),(0,2.6,4.26),.1); [o.beam('Oak',(s*.5,.55,3.6),(s*.7,.7,4.5),.08) for s in(-1,1)]
@mv('CanopyParachute')
def _(o): strap(o); o.lathe('cOrange',(0,.3,8),[(2.6,0),(2.3,.7),(1.4,1.3),(0,1.55),(0,1.45),(1.36,1.2),(2.24,.62)],12); [o.lathe('petW',(0,.3,8),[(2.63,0),(2.33,.72),(2.0,.95),(1.98,.88),(2.3,.6)],12)]; [o.beam('rope',(C_(a)*2.5,.3+S_(a)*2.5,8.02),(.6*(1 if C_(a)>0 else -1),.3,4),.04,n=4) for a in ang(8,.4)]
# ------------------------------------------------ accessories
ac=lambda n,sl,d=None:G_(n,'Accessories',d,sl)
def shield(n,m,tr,shape,emb,g=None):
    @ac(n,'Shield')
    def _(o):
        o.on('LeftLowerArm'); c=V((1.5,-.72,2.7)); P=dict(round=[(C_(a)*1.05,S_(a)*1.05) for a in ang(20)],heater=[(-.85,.95),(0,1.1),(.85,.95),(.85,.1),(.5,-.75),(0,-1.25),(-.5,-.75),(-.85,.1)],hex=[(C_(a)*1.05,S_(a)*1.2) for a in ang(6,.52)],leaf=[(0,1.3),(.6,.7),(.85,0),(.5,-.8),(0,-1.4),(-.5,-.8),(-.85,0),(-.6,.7)],jag=[(-.9,.9),(-.4,.75),(0,1.2),(.4,.75),(.9,.9),(.7,.1),(.95,-.5),(.3,-.7),(0,-1.4),(-.3,-.7),(-.95,-.5),(-.7,.1)])[shape]
        o.flat(tr,[c+V((x,0,z)) for x,z in P],(0,.14,0)); o.flat(m,[c+V((x*.84,-.06,z*.84)) for x,z in P],(0,.16,0)); emb(o,c+V((0,-.2,0))); g and [o.glow(g,'ball',c+V((x*.92,-.09,z*.92)),.07) for x,z in P[::max(1,len(P)//6)]]
shield('PlankShield','Oak','steel','round',lambda o,c:(o.el('steel',c,.3,.16,.3),[o.b('OakD',c+V((x,.1,-.8)),(.05,.06,1.6),ch=.01) for x in(-.45,.45)])); shield('MoleclawShield','fDark','brass','heater',lambda o,c:[o.path('bone',[c+V((x,0,.5)),c+V((x*1.1,-.15,0)),c+V((x*.8,0,-.6))],.18,.03) for x in(-.4,0,.4)]); shield('HiveShield','honey','leather','hex',lambda o,c:[o.glow('flame','c',c+V((x,.02,z)),.2,.08,None,6,(90,0,0)) for x,z in((0,0),(.36,.2),(-.36,.2),(0,.42),(0,-.42),(.36,-.22),(-.36,-.22))])
shield('ThornShield','lfJungle','JungleD','leaf',lambda o,c:[o.beam('petR',c+V((x,.05,z)),c+V((x*1.3,-.45,z*1.2)),.18,.01) for x,z in((0,0),(.3,.5),(-.3,.5),(.35,-.3),(-.35,-.3),(0,-.8))]); shield('RiftAegis','Voidglass','Silver','jag',lambda o,c:(o.glow('magic','ball',c,.24),o.ring('Silver',c,.4,.06,(90,0,0))),'magic')
def ring(n,m,gem,g=None):
    @ac(n,'Ring')
    def _(o): o.on('RightHand').b(m,(-1.5,0,2.02),(1.1,1.1,.2),ch=.08); o.lathe(gem,(-1.5,-.62,2.12),[(.24,0),(.2,.12),(0,.2)],8,(90,0,0)); g and o.glow(g,'ball',(-1.5,-.8,2.12),.09)
ring('RegrowthBand','Copper','Ruby'); ring('ManaBand','Silver','Sapphire','cap'); ring('LuckyRing','Gold','Emerald','mint'); ring('EclipseRing','ink','Amethyst','magic')
def amulet(n,ch,fn):
    @ac(n,'Neck')
    def _(o): o.on('UpperTorso').path(ch,[(-.55,.1,4.0),(-.5,-.52,3.82),(0,-.6,3.4),(.5,-.52,3.82),(.55,.1,4.0)],.07); fn(o,V((0,-.66,3.25)))
amulet('BoneTalisman','leather',lambda o,p:[o.beam('bone',p+V((x,0,.25)),p+V((x*1.3,-.05,-.25)),.15,.02) for x in(-.3,-.1,.1,.3)]); amulet('StarPendant','petY',lambda o,p:star(o,'rad',p,.32,.12,5,'xz',.45,True)); amulet('CrossOfMending','Silver',lambda o,p:(o.b('petW',p-V((0,0,.35)),(.16,.12,.65),ch=.04),o.b('petW',p+V((0,0,-.02)),(.5,.12,.16),ch=.04),o.glow('eyeR','ball',p+V((0,-.08,.06)),.08)),); amulet('EyeAmulet','Gold',lambda o,p:(o.el('petW',p,.34,.12,.22),o.glow('eyeG','ball',p-V((0,.1,0)),.12),o.ring('Gold',p,.34,.05,(90,0,0)))); amulet('SharktoothChain','rope',lambda o,p:[o.beam('petW',p+V((x,0,.3-abs(x)*-.3)),p+V((x,-.04,-.15+abs(x)*.5)),.16,.02) for x in(-.4,-.2,0,.2,.4)])
def glove(n,m,tr,fn=None):
    @ac(n,'Hands')
    def _(o):
        for s,t in LR: x=s*1.5; o.on(t+'LowerArm').b(m,(x,0,2.24),(1.08,1.08,.5),ch=.14); o.b(tr,(x,0,2.68),(1.14,1.14,.14),ch=.05); o.on(t+'Hand').b(m,(x,0,1.93),(1.06,1.06,.34),ch=.13); fn and fn(o,s,x)
glove("MinersGloves",'fTan','leather',lambda o,s,x:[o.ball('brass',(x+k*.28,-.54,2.12),.07) for k in(-1,0,1)]); glove('BrawlerGauntlets','steel','cRed',lambda o,s,x:[o.beam('steel',(x+k*.3,-.45,2.1),(x+k*.32,-.85,2.1),.2,.01) for k in(-1,0,1)]); glove('EmberGauntlets','Basalt','Cinderite',lambda o,s,x:[o.glow('fire','leaf',(x+k*.3,-.45,2.15),(x+k*.34,-.6,2.75),.22,.08,(0,1,0)) for k in(-1,0,1)]); glove('ClimbingClaws','leather','dark',lambda o,s,x:[o.path('steel',[(x+k*.3,-.5,2.1),(x+k*.32,-.85,2.0),(x+k*.32,-.95,1.65)],.12,.02) for k in(-1,0,1)])
@ac('ArrowQuiver','Back')
def _(o): o.on('UpperTorso').b('leather',(0,0,3.1),(2.45,1.12,.16),(0,38,0),.06); o.beam('leather',(-.5,.85,2.4),(.45,.85,3.9),.6,.68,16); o.ring('brass',(.45,.85,3.9),.34,.05,(0,32,0)); [(o.beam('Pine',(.4+x,.85+y,3.8),(.75+x,.85+y,4.4),.05),o.leaf('petR',(.65+x,.85+y,4.2),(.85+x,.85+y,4.6),.22,.05,(0,1,0))) for x,y in((0,0),(.15,.12),(-.12,-.1),(.05,.2))]
@ac('BandolierBelt','Waist')
def _(o): o.on('UpperTorso').b('leather',(0,0,3.1),(2.45,1.14,.2),(0,-38,0),.07); [o.c('brass',(-.66+i*.22,-.62,2.52+i*.172),.06,.24,n=12) for i in range(7)]
@ac('ToolBelt','Waist')
def _(o): o.on('LowerTorso').b('leather',(0,0,2.14),(2.12,1.14,.26),ch=.08); o.b('brass',(0,-.58,2.14),(.34,.1,.28),ch=.03); [o.b('fBrown',(x,-.6,1.75),(.4,.22,.42),ch=.07) for x in(-.7,.7)]; o.beam('Oak',(1.12,-.1,1.5),(1.12,-.1,2.2),.1); o.b('steel',(1.12,-.1,1.4),(.16,.45,.2),ch=.04)
@ac('LuckyClover','Waist')
def _(o): o.on('LowerTorso').b('fern',(0,0,2.18),(2.1,1.12,.16),ch=.05); [o.el('grass',(.6+C_(a)*.2,-.62,2.25+S_(a)*.2),.18,.05,.18) for a in ang(4,.78)]; o.path('fern',[(.6,-.62,2.2),(.65,-.64,1.8)],.05)
@ac('WardingScarf','Neck')
def _(o): o.on('UpperTorso').ring('cCyan',(0,0,3.98),.58,.17); o.flat('cCyan',[(.2,.55,3.95),(.65,.55,3.95),(.95,1.0,2.4),(.75,1,2.2),(.5,.95,2.4)],(0,.1,0)); [o.b('petW',(.76+k*.05,.99,2.3+k*.35),(.4,.14,.1),(0,-10,0),.03) for k in(0,1)]
@ac('SpelunkerGoggles','Face')
def _(o): o.on('Head').ring('leather',(0,.02,4.75),.65,.08); [(o.c('Copper',(s*.27,-.55,4.75),.27,.22,None,20,(90,0,0)),o.glow('flame','c',(s*.27,-.76,4.75),.2,.04,None,20,(90,0,0))) for s in(-1,1)]
@ac('MinersHeadlamp','Face')
def _(o): o.on('Head').ring('dark',(0,.02,5),.64,.08); o.c('steel',(0,-.6,5),.26,.2,None,20,(90,0,0)); o.glow('flame','c',(0,-.8,5),.2,.04,None,20,(90,0,0))
@ac('SeersLens','Face')
def _(o): o.on('Head').ring('Gold',(.27,-.66,4.72),.25,.05,(90,0,0)); o.glow('eyeP','c',(.27,-.63,4.72),.2,.04,None,20,(90,0,0)); o.path('Gold',[(.5,-.6,4.7),(.64,-.1,4.8),(.62,.2,4.7)],.05)
@ac('GhostlyLantern','Waist')
def _(o): o.on('LowerTorso').path('dark',[(-1.05,-.2,2.2),(-1.3,-.3,2.15),(-1.3,-.3,1.85)],.06); o.b('dark',(-1.3,-.3,1.05),(.5,.5,.1),ch=.03); o.glow('frost','b',(-1.3,-.3,1.15),(.34,.34,.5),(0,0,0),.05); [o.b('dark',(-1.3+x,-.3+y,1.1),(.06,.06,.6),ch=.01) for x in(-.2,.2) for y in(-.2,.2)]; o.lathe('dark',(-1.3,-.3,1.68),[(.36,0),(.08,.22),(0,.24)],8)
@ac('WardersCape','Back')
def _(o): o.on('UpperTorso').flat('cRed',[(-.9,.62,3.98),(.9,.62,3.98),(1.15,.95,1.2),(.6,1.02,.9),(0,1,1.1),(-.6,1.02,.9),(-1.15,.95,1.2)],(0,.12,0)); o.lathe('Gold',(0,.04,3.86),[(.64,0),(.86,.04),(.84,.14),(.64,.18)],24,sy=.8); [o.ball('Ruby',(s*.55,-.55,3.95),.1) for s in(-1,1)]
@ac('FrogCharm','Waist')
def _(o): o.on('LowerTorso').path('rope',[(.8,-.55,2.2),(.8,-.68,1.9)],.05); o.el('grass',(.8,-.75,1.72),.24,.18,.18); [(o.ball('grass',(.8+s*.12,-.82,1.88),.09),o.ball('ink',(.8+s*.12,-.9,1.9),.05)) for s in(-1,1)]
# ------------------------------------------------ boss masks
MK={'LanternMole':['Head'],'Wreckback':['Body','ArmL','ArmR','HullL','HullR'],'Rotwright':['Head'],'Bellkeeper':['Bell'],'Slagfather':['Head','Jaw'],'Skysunder':['Head'],'GlassChoir':['MaskMid'],'DrownedIdol':['Head'],'HollowCartographer':['Head','Needle']}
def shell(o,b):
    H=lambda m,k=1.:o.lathe(m,(0,.02,3.98),[(.6,0),(.72*k,.12),(.74*k,.9),(.62*k,1.2),(.35,1.33),(0,1.36)],24)
    if b=='Wreckback': H('cRed'); [(o.beam('cRed',(s*.28,-.5,4.9),(s*.34,-.75,5.3),.12),o.ball('petW',(s*.34,-.78,5.36),.17),o.ball('ink',(s*.34,-.93,5.36),.09)) for s in(-1,1)]; [o.beam('bone',(x,-.7,4.45),(x*.8,-.78,4.2),.12,.02) for x in(-.3,-.1,.1,.3)]
    elif b=='Slagfather': H('dark'); o.glow('lava','c',(0,.02,5.3),.55,.12)
    elif b=='Skysunder': H('chitB'); [o.glow('frost','el',(s*.3,-.74,4.72),.15,.05,.1,2) for s in(-1,1)]
    elif b=='DrownedIdol': H('temple')
    elif b=='GlassChoir': H('Gold',.96)
    elif b=='LanternMole': H('fDark',.98)
def mask(b):
    @G_(b+'Mask','BossMasks',BN[b]+' Mask','Head')
    def _(o): o.on('Head'); shell(o,b); k={'Wreckback':(3.2,4.05),'GlassChoir':(2.5,3.75),'DrownedIdol':(3.4,4.0),'Skysunder':(2.9,3.95),'LanternMole':(2.5,3.9),'HollowCartographer':(2.5,3.95),'Rotwright':(2.9,3.6),'Bellkeeper':(2.5,3.95),'Slagfather':(2.1,3.9)}[b]; graft(o,CREG[b][4],MK[b],k[0],(0,-.12 if b!='GlassChoir' else -.75,k[1]))
for b in BOSS: mask(b)
