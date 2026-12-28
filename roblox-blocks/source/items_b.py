from it import *
from items_a import chunk
w=lambda n,d=None:I(n,'Weapons',d,'held')
# ---------------- swords with a story
@w('Moonreaver')
def _(o): o.grip('ink','Silver',-.65,.5); ribbon(o,'Silver','petB',lambda u:(-.9*S_(u*2.1)+.3*u,.6+3.6*u),.85,'taper',.2); o.ring('Silver',(0,0,.55),.38,.1,(0,90,0)); o.glow('frost','ball',(0,0,.55),.2)
@w('Tideblade')
def _(o): o.grip('leather','rope',-.65,.5); ribbon(o,'coral','fPink',lambda u:(.18*S_(u*9),.6+3.3*u),.7,'jag',.22); o.lathe('petW',(0,0,.3),[(.5,.3),(.3,.1),(.1,0)],8); o.glow('cap','ball',(0,0,-.75),.18)
@w('BellToll')
def _(o): o.grip('OakD','leather',-.75,.6,.24); o.b('brass',(0,0,.5),(.4,1.5,.28)); ribbon(o,'brass','Gold',lambda u:(0,.75+3.4*u),1.1,'broad',.3); o.lathe('brass',(0,0,-1.2),[(.3,0),(.2,.3),(0,.45)],8); o.glow('eyeB','b',(0,0,1.2),(.36,.2,1.6))
@w('Heartwood')
def _(o): o.grip('JungleD','fern',-.65,.5); ribbon(o,'Jungle','grass',lambda u:(0,.55+3.2*u),.8,'vine',.26); [o.leaf('lfOak',(0,0,.55),(0,s*.8,.9),.4,.1,(1,0,0)) for s in(-1,1)]; [o.leaf('lfRadiant',(0,.0,1.2+k),(0,(-1)**k*.6,1.7+k),.3,.08,(1,0,0)) for k in range(3)]; o.glow('mint','ball',(0,0,.6),.18)
# ---------------- spears
def spear(n,m,ed,wd,tr,sh='leaf',L=1.3,g=None,side=0,f=None):
    @w(n)
    def _(o):
        o.beam(wd,(0,0,-2.2),(0,0,2.6),.17,n=6); [o.c('leather',(0,0,-.3+i*.2),.13,.12,n=6) for i in range(4)]; o.lathe(tr,(0,0,2.4),[(.14,0),(.24,.15),(.12,.4)],8); ribbon(o,m,ed,lambda u:(0,2.7+L*u),.6,sh,.2); o.lathe(tr,(0,0,-2.5),[(0,0),(.14,.3)],6)
        for s in((-1,1) if side else ()): ribbon(o,m,ed,lambda u,s=s:(s*(.1+.6*S_(u*1.57)),2.6+.9*u*side),.28,'taper',.16)
        if g: o.glow(g,'ball',(0,0,2.68),.17)
        if f: f(o)
spear('MilitiaSpear','Iron','steel','Oak','cRed','leaf',1.1); spear('ReefTrident','brass','Gold','kelp','coral','taper',1.2,'cap',1); spear('ThornPike','lfJungle','petR','JungleD','fern','jag',1.5,None,0,lambda o:[o.beam('petR',(0,0,z),(0,s*.4,z+.2),.14,.01) for z in(1.2,1.8) for s in(-1,1)])
spear('GlacierLance','Ice','petW','Silver','cBlue','taper',2,'frost'); spear('CinderHalberd','Cinderite','flame','dark','Basalt','flame',1.3,'lava',0,lambda o:o.pl('Cinderite',[(-.1,2.5),(-.9,2.9),(-1.1,2.2),(-.8,1.6),(-.1,2)],.14)); spear('RiftGlaive','Voidglass','petP','ink','Silver','shard',2.1,'magic')
# ---------------- flails
def flail(n,hw,ch,fn):
    @w(n)
    def _(o): o.grip(hw,'leather',-.6,.9); o.c(ch,(0,0,.9),.16,.12,n=6); ps=[(0,-.7+.66*C_(a),1.02+.5*S_(a)) for a in[.0+i*.35 for i in range(10)]]; [o.ring(ch,p,.15,.045,(0,90,0) if i%2 else (90,0,0),7,4) for i,p in enumerate(ps)]; fn(o,V((0,-1.4,.3)))
DIR=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,-1),(.7,-.7,.5),(-.7,-.7,.5),(.7,.7,.5),(-.7,.7,.5)]
flail('SpikedFlail','Oak','steel',lambda o,p:(o.ball('dark',p,.45),[o.beam('steel',p+V(d)*.35,p+V(d)*.75,.2,.01) for d in DIR])); flail('PumpkinFlail','OakD','dark',lambda o,p:(o.el('pump',p,.6,.6,.5),o.beam('fern',p+V((0,0,.4)),p+V((0,0,.65)),.12),[o.glow('flame','b',p+V((s*.2,-.54,0)),(.16,.12,.16)) for s in(-1,1)],o.glow('flame','b',p+V((0,-.56,-.28)),(.4,.12,.12))))
flail('AnchorFlail','kelp','steel',lambda o,p:(o.beam('dark',p+V((0,0,.4)),p-V((0,0,.6)),.22),o.path('dark',[p+V((0,a,b)) for a,b in((-.75,-.1),(-.5,-.5),(0,-.65),(.5,-.5),(.75,-.1))],.22,.2))); flail('CometFlail','PineL','Silver',lambda o,p:(o.glow('rad','ball',p,.4),[o.glow('fire' if i%2 else 'rad','leaf',p,p+V((C_(a)*.2,1.2,S_(a)*.35)),.4,.1,(1,0,0)) for i,a in enumerate(ang(4))],[o.lathe('Starfall',p+V(d)*.3,[(.2,-.1),(0,.35)],4) for d in DIR[:3]])); flail('GraveFlail','bone','dark',lambda o,p:(o.el('bone',p,.45,.45,.45),o.b('bone',p+V((0,-.2,-.6)),(.5,.4,.3)),[o.glow('eyeP','ball',p+V((s*.18,-.4,.02)),.12) for s in(-1,1)]))
# ---------------- boomerangs
def boom(n,m,ed,sh,arms=2,g=None,k=1):
    @w(n)
    def _(o):
        A_=(.75,2.4) if arms==2 else ang(arms,.5)
        for a in A_: ribbon(o,m,ed,lambda u,a=a:(C_(a)*1.5*u*k,S_(a)*1.5*u*k+(-.3 if arms==2 else .8)),.5*k,sh,.18)
        o.ball(ed,(0,0,-.2 if arms==2 else .8),.24); g and o.glow(g,'ball',(0,0,-.2 if arms==2 else .8),.27)
boom('HunterBoomerang','Oak','petR','plain'); boom('FrostRang','Ice','petW','taper',2,'frost'); boom('PetalDisc','lfRadiant','petY','leaf',5,'rad',.8); boom('CinderRang','Cinderite','flame','flame',2,'lava'); boom('VoidTriad','Voidglass','petP','jag',3,'magic')
# ---------------- yoyos
def yoyo(n,a,b,g=None,f=None):
    @w(n)
    def _(o):
        p=V((0,0,.6)); [o.lathe(a,(s*.07,0,.6),[(.16,0),(.5,.08),(.46,.24),(.2,.3)],14,(0,s*90,0)) for s in(-1,1)]; o.c(b,(-.09,0,.6),.18,.18,r=(0,90,0)); [o.ring(b,(s*.3,0,.6),.3,.05,(0,90,0),12) for s in(-1,1)]; o.path('petW',[(0,.05,1.05),(.0,.1,1.6),(.05,-.1,2)],.04); o.ring('petW',(.05,-.1,2.12),.13,.03,(90,0,0),8,4)
        if g: [o.glow(g,'ball',(s*.34,0,.6),.15) for s in(-1,1)]
        if f: f(o,p)
yoyo('WoodenYoyo','Oak','cRed'); yoyo('GelYoyo','water','petB','cap'); yoyo('ThornYoyo','lfJungle','petP',None,lambda o,p:[o.beam('petP',p+V((0,C_(a)*.4,S_(a)*.4)),p+V((0,C_(a)*.75,S_(a)*.75)),.16,.01) for a in ang(8)]); yoyo('EmberYoyo','Basalt','Cinderite','lava'); yoyo('EyeYoyo','petW','petR',None,lambda o,p:[(o.c('Sapphire',(s*.35-.03,0,.6),.22,.06,r=(0,90,0)),o.c('ink',(s*.39-.03,0,.6),.1,.06,r=(0,90,0))) for s in(-1,1)]); yoyo('CosmosYoyo','Voidglass','Silver','magic',lambda o,p:o.ring('Gold',p,.75,.04,(20,60,0),16))
# ---------------- whips
def whip(n,h,m,t,g=None,barb=None):
    @w(n)
    def _(o):
        o.grip(h,'leather',-.6,.5); P=[(0,-.02,.5),(0,-.5,1.3),(0,-1.3,1.6),(0,-1.9,1.1),(0,-1.8,.4),(0,-1.3,.2),(0,-1,.55),(0,-1.2,.85)]; o.path(m,P,.2,.07,6); t(o,V(P[-1]))
        if barb: [o.beam(barb,V(p),V(p)+V((0,.1,.3)),.14,.01) for p in P[1:-1]]
        if g: [o.glow(g,'ball',p,.13) for p in P[1:-1:2]]
whip('LeatherWhip','Oak','leather',lambda o,p:o.b('petR',p-V((0,0,.1)),(.12,.12,.25))); whip('ThornLash','JungleD','fern',lambda o,p:o.leaf('petR',p,p+V((0,-.4,.3)),.3),None,'petR'); whip('SpineWhip','dark','bone',lambda o,p:o.beam('bone',p,p+V((0,-.3,.5)),.22,.01),None,'bone'); whip('StormLash','Silver','Stormite',lambda o,p:bolt(o,'frost',p,.6),'frost'); whip('EmberChain','Basalt','dark',lambda o,p:fire(o,p,.5),'lava')
# ---------------- guns: grip down at origin, barrel along -y
def gun(n,L,body,met,r=.13,stock=1,bars=1,g=None,f=None,d=None):
    @w(n,d)
    def _(o):
        o.b(body,(0,.08,-.5),(.26,.36,.75),(-14,0,0)); o.b(body,(0,-.35,.2),(.34,1.2,.42),ch=.08); o.ring(met,(0,-.32,.05),.2,.04,(0,90,0),8,4); 
        for i in range(bars): x=(i-(bars-1)/2)*r*2.1; o.c(met,(x,-.7,.45),r,L,n=8,r=(90,0,0)); o.c('ink',(x,-.7-L+.02,.45),r*.6,.05,n=8,r=(90,0,0)); o.ring(met,(x,-.66-L,.45),r*1.1,r*.28,(90,0,0),8,4)
        if stock: o.raw(body,[(x,y,z) for x in(-.15,.15) for y,z in((.2,.55),(.2,.2),(1.5,.45),(1.5,-.35))]); o.b(met,(0,1.5,-.35),(.32,.1,.8))
        o.b(met,(0,-.2,.6),(.2,.6,.14)); g and o.glow(g,'b',(0,-.35,.3),(.38,.6,.16)); f and f(o)
gun('FlintlockPistol',1.1,'Oak','brass',.12,0,1,None,lambda o:o.beam('steel',(0,.05,.6),(0,.3,.95),.14,.1)); gun('MinersMusket',2.8,'OakD','steel',.12,d="Miner's Musket"); gun('Blunderbuss',1.4,'Pine','brass',.17,1,1,None,lambda o:o.lathe('brass',(0,-1.9,.45),[(.2,0),(.42,.5),(.36,.5),(.16,.1)],10,(90,0,0)))
gun('TwinBarrel',1.8,'Jungle','dark',.15,1,2); gun('HandGatling',1.6,'dark','steel',.1,0,1,None,lambda o:([o.c('steel',(C_(a)*.24,-.8,.45+S_(a)*.24),.09,1.7,n=6,r=(90,0,0)) for a in ang(5)],o.c('brass',(0,-1.5,.45),.36,.14,r=(90,0,0)),o.b('cYellow',(.4,-.3,.0),(.35,.6,.6)))); gun('HoneyBlaster',1.3,'honey','brass',.2,0,1,'flame',lambda o:(o.lathe('glass',(0,-.2,.65),[(.25,0),(.32,.2),(.25,.6)],8),o.c('honey',(0,-.2,.68),.27,.4)))
gun('FrostRepeater',1.7,'cBlue','Silver',.13,1,1,'frost',lambda o:[o.lathe('Ice',(0,-.9-i*.4,.55),[(.1,0),(0,.4)],5) for i in range(3)]); gun('StormRifle',2.6,'steel','Stormite',.13,1,1,'frost',lambda o:[o.glow('frost','ring',(0,-1.2-i*.6,.45),.24,.05,(90,0,0),10) for i in range(3)]); gun('RiftCarbine',2.2,'ink','Voidglass',.14,1,1,'magic',lambda o:[o.lathe('Voidglass',(0,-1.1-i*.5,.6),[(.12,0),(0,.5)],4,(-25,0,0)) for i in range(3)])
gun('RocketTube',2.2,'lfPine','dark',.34,0,1,None,lambda o:(o.c('dark',(0,1,.45),.36,1.8,r=(90,0,0)),o.b('steel',(0,-.8,.85),(.12,.4,.3)))); gun('BubbleCannon',1,'cTeal','fPink',.34,0,1,None,lambda o:(o.lathe('shell',(0,-1.5,.45),[(.36,0),(.6,.4),(.45,.4)],10,(90,0,0)),[o.glow('cap','ball',(x,-2.1-y,z),r_) for x,y,z,r_ in((0,.1,.5,.24),(.25,.45,.8,.16),(-.2,.6,.4,.13))])); gun('MeteorMortar',1.2,'Basalt','Starfall',.42,0,1,'lava',lambda o:[o.beam('dark',(s*.25,-.9,.2),(s*.5,-1.1,-.5),.12) for s in(-1,1)])
# ---------------- staffs and books
def staff(n,wd,tr,top,twist=0):
    @w(n)
    def _(o):
        if twist: o.path(wd,[(0,.05,-1.8),(0,-.08,-.6),(0,.08,.6),(0,-.05,1.8)],.22,.18,6)
        else: o.beam(wd,(0,0,-1.8),(0,0,1.8),.17,n=6)
        [o.c(tr,(0,0,z),.16,.12,n=6) for z in(-1.8,-.4,.35,1.7)]; top(o,V((0,0,2.3)))
def claw_(o,p,m,n=3,h=.75): [o.path(m,[p+V((0,0,-.55)),p+V((C_(a)*.42,S_(a)*.42,-.2)),p+V((C_(a)*.36,S_(a)*.36,.25)),p+V((C_(a)*.12,S_(a)*.12,h))],.15,.04,5) for a in ang(n,.5)]
staff('RubyStaff','OakD','Gold',lambda o,p:(claw_(o,p,'Gold'),o.lathe('Ruby',p,[(0,-.4),(.3,0),(0,.45)],6))); staff('SapphireStaff','Pine','Silver',lambda o,p:(claw_(o,p,'Silver',4),o.ball('Sapphire',p,.33))); staff('EmeraldStaff','Jungle','brass',lambda o,p:(o.ring('brass',p,.5,.09,(0,90,0)),o.b('Emerald',p-V((0,0,.3)),(.3,.4,.6))),1)
staff('FrostStaff','Ice','Silver',lambda o,p:(o.glow('frost','ball',p,.22),[ribbon(o,'Ice','petW',lambda u,a=a:(C_(a)*.75*u,2.3+S_(a)*.75*u),.22,'leaf',.12) for a in ang(6,.52)])); staff('EmberStaff','Basalt','dark',lambda o,p:(claw_(o,p,'dark'),fire(o,p-V((0,0,.3)),1))); staff('SporeStaff','BlightwoodD','bone',lambda o,p:(o.lathe('rot',p,[(.16,-.6),(.16,-.1),(.7,-.15),(.5,.3),(0,.5)],9),[o.glow('ooze','ball',p+V((C_(a)*.45,S_(a)*.45,.2)),.12) for a in ang(5)]),1)
staff('StormStaff','steel','Stormite',lambda o,p:([ribbon(o,'Stormite','petW',lambda u,s=s:(s*(.15+.5*S_(u*2.4)),1.8+1.4*u),.24,'taper',.14) for s in(-1,1)],bolt(o,'frost',p+V((0,0,.1)),.9))); staff('PetalStaff','PineL','Gold',lambda o,p:([o.leaf('lfRadiant',p-V((0,0,.3)),p+V((C_(a)*.75,S_(a)*.75,.35)),.5) for a in ang(6)],o.glow('rad','ball',p,.28)),1); staff('EclipseStaff','ink','Gold',lambda o,p:(o.pl('Gold',[(C_(a)*.75,2.4+S_(a)*.75) for a in[2.2+i*.42 for i in range(11)]]+[(C_(a)*.5+.12,2.4+S_(a)*.5+.12) for a in[2.4+i*.42 for i in range(10)][::-1]],.16),o.glow('magic','ball',p+V((0,.1,.15)),.28)))
def book(n,c,tr,sym):
    @w(n,n.replace('BookOf','Book of '))
    def _(o): o.b(c,(0,-.3,-.3),(.42,1.1,1.5),ch=.04); o.b('paper',(0,-.36,-.22),(.32,1.05,1.34),ch=.02); [o.b(tr,(0,-.3+y,z),(.46,.22,.22),ch=.03) for y in(-.46,) for z in(-.32,1)]; o.b(tr,(0,.24,-.31),(.46,.1,1.52),ch=.03); [sym(o,s*.24) for s in(-1,1)]
book('BookOfEmbers','cRed','Gold',lambda o,x:o.glow('fire','flat',[(x,-.3+a,.4+b) for a,b in((0,-.35),(-.25,-.1),(-.1,.05),(-.12,.4),(.12,.15),(.25,-.1))],(.05,0,0))); book('BookOfTides','cBlue','Silver',lambda o,x:[o.glow('cap','path',[(x,-.65,z),(x,-.45,z+.12),(x,-.25,z),(x,-.05,z+.12)],.07) for z in(.2,.5,.8)]); book('BookOfThorns','lfPine','fern',lambda o,x:[o.leaf('petR' if a>0 else 'grass',(x,-.3,.45),(x,-.3+C_(a)*.35,.45+S_(a)*.35),.2,.05,(1,0,0)) for a in ang(5,-1)]); book('BookOfStorms','steel','Stormite',lambda o,x:bolt(o,'frost',(x,-.3,.45),.75)); book('BookOfHollows','ink','bone',lambda o,x:(o.glow('eyeP','ball',(x*.9,-.3,.45),.16),o.ring('bone',(x,-.3,.45),.3,.05,(0,90,0),10)))
# ------------------------------------------------ projectiles (fly along -y)
p_=lambda n,d=None:I(n,'Projectiles',d,'projectile')
def bolt_(n,m,m2,L=1.4,r=.24):
    @p_(n)
    def _(o): o.glow(m,'lathe',(0,L*.5,0),[(0,0),(r*.7,L*.45),(r,L*.72),(0,L)],7,(90,0,0)); [o.glow(m,'leaf',(C_(a)*r*.6,0,S_(a)*r*.6),(C_(a)*r*1.4,L*.65,S_(a)*r*1.4),.14,.05) for a in ang(4,.7)]; o.lathe(m2,(0,-L*.25,0),[(0,-.1),(r*.6,.1),(0,.45)],6,(90,0,0))
for a in(('RubyBolt','eyeR','Ruby'),('SapphireBolt','cap','Sapphire'),('EmeraldBolt','mint','Emerald'),('FrostBolt','frost','Ice'),('SporeBolt','ooze','rot'),('RadiantBolt','rad','fWhite'),('VoidBolt','magic','Voidglass'),('StormBolt','eyeB','Stormite')): bolt_(*a)
@p_('Fireball')
def _(o): o.glow('lava','ball',(0,0,0),.4); [o.glow('fire' if i%2 else 'flame','leaf',(C_(a)*.2,0,S_(a)*.2),(C_(a)*.3,1.2+.3*(i%2),S_(a)*.3),.4,.12) for i,a in enumerate(ang(6))]
def orb(n,g,m,k=.45):
    @p_(n)
    def _(o): o.glow(g,'ball',(0,0,0),k); o.ring(m,(0,0,0),k*1.5,.06,(25,20,0),14); o.ring(m,(0,0,0),k*1.3,.05,(80,30,0),14)
orb('ArcaneOrb','magic','Gold'); orb('TideOrb','cap','Silver'); orb('EclipseOrb','eyeP','ink',.6)
def wave(n,m,g,k=1.):
    @p_(n)
    def _(o): 
        P=[(C_(a)*1.4*k,-S_(a)*.8*k,0) for a in[math.pi*i/8 for i in range(9)]]+[(C_(a)*1.15*k,-S_(a)*.35*k,0) for a in[math.pi*i/8 for i in range(8,-1,-1)][1:-1]]; o.glow(g,'flat',P,(0,0,.1)); o.flat(m,[V(p)*.93+V((0,.1,0)) for p in P],(0,0,.2))
for a in(('SilverWave','Silver','eyeB'),('StarWave','Starfall','rad'),('EmberWave','Cinderite','fire'),('StormWave','Stormite','frost'),('VerdantWave','Verdanium','mint'),('VoidWave','Voidglass','magic',1.3)): wave(*a)
@p_('WebShot')
def _(o): [o.beam('web',(0,.3,0),(C_(a)*.6,-.2,S_(a)*.6),.06,n=3) for a in ang(8)]; [o.ring('web',(0,y,0),r,.03,(90,0,0),8,3) for y,r in((.05,.3),(-.15,.55))]
@p_('SnowballShot')
def _(o): o.ball('snow',(0,0,0),.4); [o.ball('snow',(C_(a)*.2,.5+.2*i,S_(a)*.2),.12) for i,a in enumerate(ang(3))]
@p_('DartShot')
def _(o): o.beam('Pine',(0,.6,0),(0,-.4,0),.07); o.lathe('dark',(0,-.4,0),[(.07,0),(0,.4)],5,(90,0,0)); [o.leaf('petR',(0,.5,0),(C_(a)*.2,.8,S_(a)*.2),.15) for a in ang(4)]
@p_('BoneShot')
def _(o): o.beam('bone',(-.5,0,0),(.5,0,0),.16); [o.ball('bone',(s*.55,0,t*.11),.15) for s in(-1,1) for t in(-1,1)]
@p_('IcicleShot')
def _(o): o.lathe('Ice',(0,.6,0),[(.05,0),(.22,.25),(0,1.5)],6,(90,0,0))
@p_('MudShot')
def _(o): chunk(o,'mud',(0,0,0),.42); [o.ball('mud',(.2*s,.5,.1*s),.15) for s in(-1,1)]
@p_('SeedShot')
def _(o): o.el('fBrown',(0,0,0),.2,.35,.2); o.leaf('fern',(0,.25,0),(.2,.7,.2),.25)
@p_('PoisonGlob')
def _(o): o.glow('ooze','ball',(0,0,0),.34); [o.glow('ooze','ball',(.1*s,.4+.12*s,.05),.15) for s in(-1,1)]
@p_('IdolBeam')
def _(o): o.glow('mint','c',(0,1.5,0),.2,3,n=8,r=(90,0,0)); [o.ring('Gold',(0,y,0),.32,.05,(90,0,0)) for y in(-1,0,1)]
@p_('CandleFlame')
def _(o): fire(o,(0,0,-.3),.7,'magic','rad')
@p_('AnchorShot')
def _(o): o.beam('dark',(0,1,0),(0,-.7,0),.2); o.path('dark',[(-.8,0,0),(-.55,-.5,0),(0,-.75,0),(.55,-.5,0),(.8,0,0)],.2,.18); o.ring('steel',(0,1.15,0),.18,.05,n=8)
# boss attacks
@p_('FallingRubble')
def _(o): [chunk(o,m,p,r) for m,p,r in(('Stone',(0,0,0),.9),('Granite',(.7,.4,.3),.5),('Stone',(-.6,.5,-.3),.45))]; o.lathe('Amethyst',(0,0,.7),[(.2,0),(0,.7)],5)
@p_('ClawShockwave')
def _(o): [o.beam('dirt',(x,.5,0),(x*1.2,-.4,1.4-abs(x)*.4),.7,.05) for x in(-1.4,-.7,0,.7,1.4)]; o.flat('Stone',[(-2,.6,.1),(2,.6,.1),(1.6,-.6,.1),(-1.6,-.6,.1)],(0,0,.25))
@p_('CannonballShot')
def _(o): o.ball('dark',(0,0,0),.7,None,2); fire(o,(0,.5,.1),.6)
@p_('PuppetNeedle')
def _(o): o.beam('steel',(0,1.2,0),(0,-1.6,0),.2,.01,6); o.ring('steel',(0,1.4,0),.22,.06,(0,90,0),8); o.path('petP',[(0,1.4,.1),(.2,2,.2),(-.1,2.6,0)],.06)
@p_('BellShockwave')
def _(o): [o.glow('eyeB','ring',(0,y,0),r,.12,(90,0,0),20) for y,r in((0,1.8),(.6,1.4),(1.1,1))]
@p_('MoltenLadleSplash')
def _(o): o.glow('lava','ball',(0,0,0),.8); [o.glow('fire','ball',(C_(a)*.8,.4,S_(a)*.8),.3) for a in ang(6)]; chunk(o,'dark',(0,.4,0),.65)
@p_('LightningStrike')
def _(o): P=[(0,0,0),(.6,0,2),(-.4,0,3.6),(.5,0,5.6),(-.1,0,7.5)]; o.glow('frost','path',P,.35,.2); [o.glow('frost','path',[a,b],.2,.04) for a,b in(((.6,0,2),(1.6,0,1)),((-.4,0,3.6),(-1.5,0,2.8)))]
@p_('SungNote')
def _(o): o.el('Diamond',(-.3,0,-.5),.34,.16,.26); o.beam('Diamond',(-.02,0,-.45),(-.02,0,.8),.12); o.flat('Diamond',[(-.02,0,.85),(.6,0,.45),(.55,0,.1),(-.02,0,.45)],(0,.12,0)); o.glow('rad','ball',(-.3,-.12,-.5),.14)
@p_('GlassSpear')
def _(o): o.lathe('Diamond',(0,1.6,0),[(0,0),(.22,.8),(.32,2.2),(0,3.6)],6,(90,0,0)); o.ring('Gold',(0,-.2,0),.34,.07,(90,0,0))
@p_('TidalWall')
def _(o): [o.path('water',[(x,.8,-1),(x,.2,.4),(x,-.3,1.3),(x,-1.1,1.5+.2*(i%2)),(x,-1.4,1.1)],.95,.3) for i,x in enumerate((-2,-1.2,-.4,.4,1.2,2))]; [o.ball('petW',(x,-1.3,1.5),.25) for x in(-2,-.9,.2,1.3)]
@p_('InkComet')
def _(o): o.ball('ink',(0,0,0),.6); o.glow('eyeP','ring',(0,-.1,0),.65,.08,(90,0,0),14); [o.leaf('ink',(C_(a)*.3,0,S_(a)*.3),(C_(a)*.5,2+.4*(i%2),S_(a)*.5),.5,.12) for i,a in enumerate(ang(6))]
@p_('CompassRay')
def _(o): [o.glow('eyeR' if i==0 else 'eyeP','leaf',(0,0,0),(S_(a)*(2 if i%2==0 else 1),-C_(a)*(2 if i%2==0 else 1),0),.5,.12) for i,a in enumerate(ang(8))]; o.ring('Gold',(0,0,0),1.2,.08,n=20)
# ------------------------------------------------ boss items
import cr_foes
def graft(o,fn,parts,size,at,gold=None,axis='max',mid=False):
    """copy a boss model (or some of its parts) into this item, scaled to fit"""
    c=Cr(o.name)
    if gold: r0=c.raw; c.raw=lambda m,*a,**k:r0(gold,*a,**k)
    fn(c); P=[p for p in c.parts if (parts is None or p in parts or p.removesuffix('Glow') in parts) and len(c.parts[p].verts)]; vs=[v.co.copy() for p in P for v in c.parts[p].verts]; lo=V([min(v[i] for v in vs) for i in range(3)]); hi=V([max(v[i] for v in vs) for i in range(3)]); d=hi-lo; k=size/(max(d) if axis=='max' else d[axis]); cen=V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2 if mid else lo.z)); cur=o.cur
    for p in P:
        g=p.endswith('Glow') and not gold; tgt=cur+'Glow' if g else cur
        if g: o.part(tgt,o.piv[cur]); o.par[tgt]=cur; o.gm.setdefault(tgt,c.gm[p])
        s=c.parts[p]; b=o.parts[tgt]; u0=s.loops.layers.uv.active; u1=b.loops.layers.uv.active; m={v:b.verts.new((v.co-cen)*k+V(at)) for v in s.verts}
        for f in s.faces:
            n=b.faces.new([m[v] for v in f.verts])
            for l0,l1 in zip(f.loops,n.loops): l1[u1].uv=l0[u0].uv
    o.cur=cur; [b.free() for b in c.parts.values()]
BOSS={'LanternMole':['Head','Lantern'],'Wreckback':None,'Rotwright':['Head'],'Bellkeeper':['Bell'],'Slagfather':['Head','Jaw'],'Skysunder':['Head'],'GlassChoir':['MaskMid'],'DrownedIdol':['Head'],'HollowCartographer':['Head','Needle']}
BN={'LanternMole':'Lantern Mole','Wreckback':'Wreckback','Rotwright':'Rotwright','Bellkeeper':'Bellkeeper','Slagfather':'Slagfather','Skysunder':'Skysunder','GlassChoir':'Glass Choir','DrownedIdol':'Drowned Idol','HollowCartographer':'Hollow Cartographer'}
def bossitems(b,parts):
    fn=CREG[b][4]
    @I(b+'Trophy','BossItems',BN[b]+' Trophy','place')
    def _(o): o.fr('OakD',[(-1.5,.4),(-1.1,0),(1.1,0),(1.5,.4),(1.5,3),(1.1,3.5),(-1.1,3.5),(-1.5,3)],.3,.35); o.fr('Oak',[(-1.2,.5),(1.2,.5),(1.2,3),(-1.2,3)],.36,.35); [o.ball('Gold',(x,.18,z),.12) for x in(-1.25,1.25) for z in(.45,3.05)]; graft(o,fn,parts,2.6,(0,-.6,1.75),None,'max',True); o.b('Gold',(0,.12,.12),(1.1,.12,.26))
    @I(b+'Relic','BossItems',BN[b]+' Relic','place')
    def _(o): o.lathe('ink',(0,0,0),[(1.5,0),(1.5,.25),(1.2,.4)],8); o.lathe('Gold',(0,0,.4),[(1.15,0),(.95,.2),(1.15,.45)],8); graft(o,fn,None,3,(0,0,.85),'Gold'); o.glow('flame','ring',(0,0,.62),1.03,.05,n=16)
for b,p in BOSS.items(): bossitems(b,p)
s_=lambda n,d=None:I(n,'BossItems',d,'summon')
@s_('GrubLantern')
def _(o): o.b('dark',(0,0,0),(.9,.9,.12)); o.glow('flame','b',(0,0,.12),(.6,.6,.8)); [o.b('dark',(x,y,.1),(.1,.1,.85)) for x in(-.36,.36) for y in(-.36,.36)]; o.lathe('dark',(0,0,.95),[(.65,0),(0,.4)],4); o.ring('brass',(0,0,1.45),.16,.04,(90,0,0),8); o.path('fPink',[(-.2,-.35,.2),(0,-.42,.45),(.2,-.35,.3)],.16,.12)
@s_('BarnacledBottle')
def _(o): o.lathe('cGreen',(0,0,0),[(.4,0),(.45,.15),(.42,.9),(.14,1.2),(.14,1.6)],8); o.c('Oak',(0,0,1.55),.12,.2); o.beam('paper',(0,-.42,.3),(.1,-.42,.9),.2); [o.lathe('petW',(C_(a)*.4,S_(a)*.4,.3+.2*i),[(.14,0),(.06,.16),(0,.1)],6) for i,a in enumerate(ang(3,.5))]
@s_('CrackedPuppet')
def _(o): o.b('Pine',(0,0,.6),(.5,.35,.6)); o.b('PineL',(0,0,1.25),(.5,.48,.5),ch=.1); [o.glow('ooze','ball',(s*.12,-.25,1.52),.06) for s in(-1,1)]; [(o.beam('PineD',(s*.3,0,1.1),(s*.6,-.1,.6),.14),o.beam('PineD',(s*.14,0,.6),(s*.18,-.1,.03),.16)) for s in(-1,1)]; [o.beam('petP',(x,0,1.2),(x*.5,0,2.2),.03,n=3) for x in(-.4,0,.4)]
@s_('HandBell')
def _(o): o.lathe('brass',(0,0,0),[(.6,0),(.45,.25),(.36,.7),(0,.85)],10); o.beam('OakD',(0,0,.8),(0,0,1.6),.18,n=6); o.ball('brass',(0,0,1.65),.15); o.glow('eyeB','ball',(0,0,.05),.16)
@s_('MoltenEffigy')
def _(o): o.lathe('dark',(0,0,0),[(.35,0),(.5,.4),(.45,.8),(.2,1)],8); o.lathe('steel',(0,0,1),[(.2,0),(.34,.2),(.36,.5)],8); o.glow('lava','c',(0,0,1.45),.28,.08); [o.glow('eyeY','ball',(s*.13,-.3,1.25),.06) for s in(-1,1)]; o.glow('lava','b',(0,-.46,.4),(.4,.1,.3)); [o.path('steel',[(s*.4,0,.7),(s*.75,-.1,.6),(s*.7,-.2,.2)],.14) for s in(-1,1)]
@s_('StormWhistle')
def _(o): o.c('Stormite',(-.5,0,.4),.2,.9,n=8,r=(0,90,0)); o.c('Stormite',(.45,.2,.4),.38,.4,n=10,r=(90,0,0)); o.b('ink',(0,0,.52),(.2,.2,.12)); o.ring('Silver',(.9,0,.5),.14,.04,(90,0,0),8); bolt(o,'frost',(.45,-.25,.4),.4)
@s_('TuningForkOfGlass','Tuning Fork of Glass')
def _(o): o.beam('Diamond',(0,0,0),(0,0,.8),.2); o.path('Diamond',[(-.3,0,2),(-.3,0,1.1),(0,0,.8),(.3,0,1.1),(.3,0,2)],.18); o.ball('Gold',(0,0,.8),.17); o.glow('rad','ball',(0,0,1.6),.14)
@s_('SunkenOffering')
def _(o): o.lathe('Gold',(0,0,0),[(.35,0),(.15,.2),(.7,.6),(.62,.6),(0,.4)],10); o.c('water',(0,0,.48),.58,.05,n=10); o.ball('petW',(.1,0,.62),.2); o.leaf('kelp',(-.2,.1,.5),(-.6,.2,1.1),.3); o.glow('mint','ball',(-.2,-.15,.58),.1)
@s_('BlankMap')
def _(o): o.flat('paper',[(-.8,-.5,.12),(.8,-.5,.12),(.8,.5,.12),(-.8,.5,.12)],(0,0,.05)); [o.beam('OakD',(s*.85,-.6,.15),(s*.85,.6,.15),.2,n=8) for s in(-1,1)]; o.glow('eyeP','ring',(0,0,.17),.28,.03,(0,0,0),14,4); o.glow('eyeR','leaf',(0,0,.18),(.12,.3,.18),.1,.03)
# ------------------------------------------------ grappling hooks (movement gear held in the hand)
def hook(n,m,rope,k=3,g=None,f=None):
    @I(n,'Hooks',None,'held')
    def _(o):
        o.b('leather',(0,.1,-.3),(.3,.35,.6),ch=.07); o.c('dark',(-.2,-.1,.4),.42,.4,n=10,r=(0,90,0)); o.c(rope,(-.14,-.1,.4),.46,.28,n=10,r=(0,90,0)); o.path(rope,[(0,-.45,.5),(0,-.9,.6)],.1); o.lathe(m,(0,-.85,.6),[(.12,0),(.2,.2),(.12,.5)],8,(90,0,0)); [o.path(m,[(C_(a)*.1,-1.3,.6+S_(a)*.1),(C_(a)*.45,-1.65,.6+S_(a)*.45),(C_(a)*.62,-1.35,.6+S_(a)*.62),(C_(a)*.6,-1.1,.6+S_(a)*.6)],.17,.03,5) for a in ang(k,1.57)]; g and o.glow(g,'ball',(0,-1.4,.6),.18); f and f(o)
hook('IronGrapple','Iron','rope'); hook('VineGrapple','fern','lfJungle',3,None,lambda o:[o.leaf('lfOak',(0,-.8,.6),(s*.4,-1,.9),.25) for s in(-1,1)]); hook('GemGrapple','Amethyst','Silver',4,'magic'); hook('BoneGrapple','bone','dark',5); hook('WebGrapple','chit','web',8); hook('RiftGrapple','Voidglass','petP',3,'magic')
# ------------------------------------------------ fishing
def rod(n,m,tr,line,bob,g=None):
    @I(n,'Fishing',None,'held')
    def _(o): o.beam('leather',(0,.35,-.7),(0,-.1,.4),.2,n=6); o.path(m,[(0,-.1,.4),(0,-.8,1.7),(0,-1.7,2.8),(0,-2.7,3.5)],.15,.05,6); o.c(tr,(-.12,-.12,.75),.2,.3,n=8,r=(0,90,0)); o.beam(tr,(.2,-.12,.75),(.35,-.12,.95),.07); [o.ring(tr,p,.09,.025,(50,0,0),7,4) for p in((0,-.8,1.75),(0,-1.7,2.85),(0,-2.7,3.55))]; o.beam(line,(0,-2.72,3.5),(0,-2.75,1.2),.025,n=3); o.ball(bob,(0,-2.75,1.1),.15); o.ball('petW',(0,-2.75,1),.12); g and o.glow(g,'ball',(0,-2.75,1.22),.09)
rod('WoodenRod','Oak','steel','web','petR'); rod('ReinforcedRod','PineL','brass','web','cBlue'); rod('GlowcapRod','Glowcap','Silver','cCyan','cap','cap'); rod('CoralRod','coral','petY','petW','cTeal'); rod('CinderRod','Basalt','Cinderite','cOrange','cRed','lava'); rod('RiftRod','ink','Voidglass','petP','magic','magic')
b_=lambda n:I(n,'Fishing',None,'bait')
@b_('Worm')
def _(o): o.path('fPink',[(-.5,0,.1),(-.2,.1,.35),(.15,0,.12),(.45,-.1,.3)],.18,.12,6)
@b_('Grub')
def _(o): [o.ball('petW',(-.3+i*.2,0,.22+.05*S_(i)),.2) for i in range(4)]; o.ball('leather',(.45,0,.22),.15)
@b_('GlowWorm')
def _(o): o.path('grass',[(-.5,0,.12),(-.1,.1,.3),(.2,0,.15)],.2,.18,6); o.glow('ooze','ball',(.38,0,.2),.17)
@b_('Cricket')
def _(o): o.el('lfPine',(0,0,.35),.42,.16,.16); o.ball('fern',(-.42,0,.4),.15); [o.path('fern',[(.1,s*.12,.35),(.35,s*.25,.7),(.5,s*.25,.05)],.09,.04) for s in(-1,1)]; [o.path('fern',[(-.5,s*.05,.5),(-.75,s*.1,.8)],.04) for s in(-1,1)]
@b_('CaveBeetle')
def _(o): o.el('chitB',(0,0,.22),.4,.28,.2); o.ball('ink',(-.38,0,.2),.14); [o.beam('ink',(x,s*.2,.2),(x,s*.45,.03),.05) for x in(-.2,0,.2) for s in(-1,1)]
@b_('PrismMothBait')
def _(o): moth_=[o.leaf(m,(0,0,.25),(x,s*y,.45),.4) for s in(-1,1) for m,x,y in(('lfRadiant',-.3,.6),('fWhite',.3,.45))]; o.el('fWhite',(0,0,.25),.3,.1,.1); o.glow('rad','ball',(-.28,0,.27),.09)
def fsh(n,m,b,L=1.6,H=.8,W=.45,fin=None,tail=.6,f=None,d=None):
    @I(n,'Fishing',d,'catch')
    def _(o): z=H/2+.25; fish(o,m,b,L,H,W,z,fin,tail); f and f(o,z)
strp=lambda m,ys,r=.42:lambda o,z:[o.ring(m,(0,y,z),r*.62,.04,(90,0,0),10,4) for y in ys]
fsh('Mudgill','mud','fTan',1.6,.7); fsh('Copperfin','Copper','petY',1.7,.8,.45,'brass'); fsh('SilverDart','Silver','petW',2.1,.45,.3,'petB',.5); fsh('PondPerch','fern','petY',1.5,.8,.4,'petR'); fsh('Snowtrout','snow','fPink',1.9,.65,.4,'cap'); fsh('IceEel','Ice','petW',2.8,.4,.35,'cBlue',.4)
fsh('DuneFlounder','sand','petW',1.5,1.1,.22,'cOrange'); fsh('JungleSnapper','petR','petY',1.8,.95,.5,'lfJungle',.7,lambda o,z:[o.beam('bone',(x,-.75,z-.1),(x,-.85,z+.12),.07,.01) for x in(-.1,.1)]); fsh('Leaftail','lfOak','grass',1.5,.8,.35,'fern',1); fsh('ReefStar','petP','petY',1.2,1.1,.35,'coral',.7); fsh('Clowncap','cOrange','petW',1.2,.8,.45,'ink',.5); fsh('Balloonfish','petY','petW',1.2,1.15,1.1,'pump',.35,lambda o,z:[o.beam('OakD',(C_(a)*.5,S_(a)*.4,z+.2),(C_(a)*.72,S_(a)*.6,z+.32),.08,.01) for a in ang(8)])
fsh('Lanternjaw','chit','rot',1.5,1.05,.7,'chitB',.5,lambda o,z:(o.path('chit',[(0,-.4,z+.5),(0,-.8,z+.85),(0,-1.1,z+.6)],.06),o.glow('cap','ball',(0,-1.12,z+.52),.12))); fsh('CrystalCarp','Amethyst','petP',1.7,.9,.45,'Diamond',.7); fsh('Blindfish','fPink','petW',1.7,.6,.4,'fPink',.5); fsh('RotCod','rot','lfBlight',1.7,.85,.5,'BlightwoodD',.6,lambda o,z:[o.glow('ooze','ball',(.18,y,z+.15),.09) for y in(-.2,.15,.4)])
fsh('PetalKoi','fWhite','lfRadiant',1.9,.75,.5,'lfRadiant',1.1,lambda o,z:[o.el('petR',(0,y,z+.25),.2,.22,.14) for y in(-.25,.35)]); fsh('EmberPike','Basalt','Cinderite',2.4,.5,.4,'cOrange',.6,lambda o,z:o.glow('lava','path',[(0,-.7,z+.24),(0,0,z+.28),(0,.7,z+.22)],.09)); fsh('Cloudray','petW','petB',1.3,.35,1.8,'petB',.8); fsh('RiftAngler','ink','Voidglass',1.8,1.1,.5,'petP',.8,lambda o,z:[o.glow('magic','ball',(s*.22,-.05,z+.1),.12) for s in(-1,1)])
