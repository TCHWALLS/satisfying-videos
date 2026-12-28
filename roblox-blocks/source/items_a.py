from it import *
# ------------------------------------------------ metal tools and weapons
def tools(M):
    sh,ed,wood,tr,wr,g=ST[M]; t=lambda s:I(M+s,'Tools',f'{M} {s}','held')
    @t('Pickaxe')
    def _(o):
        o.grip(wood,wr,-.7,2.6); o.c(tr,(0,0,-.8),.17,.16,n=6)
        for s in(-1,1): ribbon(o,M,ed,lambda u,s=s:(s*(.1+1.65*u),2.5-.95*u*u),.52,{'plain':'taper','broad':'leaf'}.get(sh,sh),.24)
        o.b(tr,(0,0,2.18),(.46,.5,.6),ch=.08); acc(o,M,(0,0,2.95),.9)
    @t('Axe')
    def _(o):
        o.grip(wood,wr,-.7,2.8); o.c(tr,(0,0,-.8),.17,.16,n=6); k={'jag':.16,'flame':.13,'zig':.12,'shard':.1,'star':.08,'vine':.09}.get(sh,0); n=9
        cur=[(-1.35-.28*S_(math.pi*i/(n-1))-(k if i%2 else 0),3.05-1.75*i/(n-1)) for i in range(n)]
        o.pl(ed,[(-1.0,2.86)]+cur+[(-1.0,1.55)],.09); o.pl(M,[(.05,2.55),(-.45,2.62),(-1.15,3)]+[(y+.3,z) for y,z in cur[1:-1]]+[(-1.15,1.42),(-.45,1.85),(.05,1.9)],.24)
        o.b(tr,(0,.02,1.86),(.42,.42,.74),ch=.07)
        if g: ribbon(o,M,ed,lambda u:(.12+1.05*u,2.25+.15*u),.6,sh,.2)
        else: o.b(M,(0,.32,2),(.34,.4,.46),ch=.08)
        acc(o,M,(0,0,2.95),.85)
    @t('Hammer')
    def _(o):
        o.grip(wood,wr,-.7,2.3); o.c(tr,(0,0,-.8),.17,.16,n=6); o.b(M,(0,0,2),(.86,1.7,.86),ch=.12); [o.b(tr,(0,s*.55,1.95),(.96,.2,.96),ch=.06) for s in(-1,1)]; [o.b(ed,(0,s*.92,2.06),(.7,.16,.74),ch=.05) for s in(-1,1)]
        if g: [o.glow(g,'b',(s*.42,0,2.28),(.06,.5,.3)) for s in(-1,1)]
        if sh in('jag','star','shard'): [o.beam(ed,(0,-1,2.43+b),(0,-1.42,2.43+b),.24,.02) for b in(-.22,.22)]
        acc(o,M,(0,0,3.02),1)
    def sword(L,w,gw):
        def f(o):
            o.grip(wood,wr,-.62,.5,.19); acc(o,M,(0,0,-.75),.75)
            if sh in('flame','vine','jag','zig'): [ribbon(o,tr,M,lambda u,s=s:(s*gw*u,.5+.28*u),.32,'taper',.24) for s in(-1,1)]
            elif sh=='star': [o.beam(tr,(0,0,.52),(0,s*gw,.7),.26,.06) for s in(-1,1)]
            else: o.b(tr,(0,0,.42),(.28,gw*1.9,.22),ch=.06); [o.ball(tr,(0,s*gw*.95,.53),.17) for s in(-1,1)]
            ribbon(o,M,ed,lambda u:(0,.6+L*u),w,sh,.2)
            if g: o.glow(g,'b',(0,0,.62),(.25,w*.2,.3),(0,0,0),.03)
        return f
    t('Broadsword')(sword(3.5,.72,.62)); t('Shortsword')(sword(1.75,.46,.42))
    @t('Bow')
    def _(o):
        o.b(wr,(0,-.05,-.35),(.26,.28,.7),ch=.07); [ribbon(o,M if M not in('Copper','Iron') else wood,ed if g or M in('Silver','Gold') else M,lambda u,s=s:(-.05+.95*u*u-.22*S_(u*math.pi),s*(.3+2*u)),.34,sh,.2) for s in(-1,1)]; [o.b(tr,(0,-.05,s*.38-.07),(.32,.36,.14),ch=.04) for s in(-1,1)]; [o.beam('web',(0,.86,s*2.18),(0,.86,0),.045,n=3) for s in(-1,1)]; acc(o,M,(0,-.22,.0),.6)
for M in ST: tools(M)
# ------------------------------------------------ materials
m_=lambda n,d=None:I(n,'Materials',d)
GEM=('Ruby','Sapphire','Emerald','Topaz','Amethyst','Diamond')
def chunk(o,m,p,r,n=16): o.raw(m,[V(p)+V([o.rn.gauss(0,1) for _ in range(3)]).normalized()*r*o.rn.uniform(.85,1.05) for _ in range(n)])
def orec(M):
    @m_(M+'OreChunk',M+' Ore Chunk')
    def _(o):
        chunk(o,'Stone' if not ST[M][5] else 'Granite',(0,0,.55),.58,34); [chunk(o,M,(C_(a)*.42*k,S_(a)*.42*k,z),.25,14) for i,a in enumerate(ang(6)) for z,k in [((.4,.85,.65)[i%3],(1,.75,1)[i%3])]]; ST[M][5] and [o.glow(ST[M][5],'ball',(C_(a)*.46,S_(a)*.46,.62),.1) for a in ang(3,.4)]
def gem(G_,i):
    pr=[[(0,0),(.55,.6),(.38,.95),(0,.95)],[(0,0),(.4,.35),(.4,.95),(0,1.3)],[(.25,0),(.45,.2),(.45,1),(.25,1.2)],[(0,0),(.5,.5),(0,1)],[(.1,0),(.36,.3),(.3,1),(0,1.5)],[(0,0),(.62,.62),(.45,.95),(.2,1),(0,1)]][i]
    m_('Cut'+G_,'Cut '+G_)(lambda o:o.lathe(G_,(0,0,.02),pr,[8,6,4,4,6,10][i]))
for M in ST: orec(M)
for i,g in enumerate(GEM): gem(g,i)
def glob(m,g=None):
    def f(o): o.lathe(m,(0,0,0),[(.55,0),(.62,.18),(.45,.55),(.16,.85),(0,1)],10); o.ball(m,(.55,.25,.14),.2); g and o.glow(g,'ball',(-.15,-.4,.5),.12)
    return f
m_('Gel')(glob('water')); m_('BlightGel')(glob('ooze','ooze'))
@m_('Leather','Cured Leather')
def _(o): [o.flat('leather',[(-.7,-.4,z),(-.5,-.6,z),(.55,-.55,z),(.75,-.3,z),(.6,.1,z),(.75,.5,z),(-.6,.55,z),(-.75,.2,z)],(0,0,.1)) for z in(.06,.2)]; o.c('fTan',(-.5,0,.42),.18,1,n=8,r=(0,90,0)); o.ring('rope',(0,0,.42),.2,.04,(0,90,0))
@m_('BoneShard')
def _(o): o.beam('bone',(-.6,0,.2),(.5,0,.35),.24); [o.ball('bone',(-.65,s*.13,.2),.18) for s in(-1,1)]; o.beam('bone',(.45,0,.34),(.85,0,.45),.24,.02)
def feather(a,b,g=None):
    def f(o): o.beam('petW',(-.8,0,.1),(.9,0,.16),.07,.03); [o.leaf(a if i%2 else b,(-.5+i*.2,0,.13),(-.15+i*.2,s*(.42-.03*abs(i-2)),.13),.26,.05) for i in range(6) for s in(-1,1)]; g and o.glow(g,'leaf',(.6,0,.14),(1.05,0,.16),.22,.05)
    return f
m_('Feather')(feather('petW','fGrey')); m_('StormFeather')(feather('Stormite','cBlue','frost'))
@m_('WebSilk')
def _(o): o.c('PineL',(0,0,0),.4,.1,n=8); o.c('PineL',(0,0,.8),.4,.1,n=8); o.lathe('web',(0,0,.1),[(.26,0),(.36,.35),(.26,.7)],10); o.path('web',[(.3,-.1,.3),(.7,-.3,.05),(.9,0,.03)],.05)
@m_('ClothRoll')
def _(o): o.c('cTeal',(-.7,0,.35),.34,1.4,n=10,r=(0,90,0)); o.flat('cTeal',[(-.7,-.1,.04),(.7,-.1,.04),(.7,-.85,.04),(-.7,-.85,.04)],(0,0,.07)); o.c('petW',(-.72,0,.35),.13,1.44,n=8,r=(0,90,0))
@m_('ThistleSpines')
def _(o): [o.beam('petP' if i%2 else 'fern',(i*.12-.3,0,.1),(i*.22-.55,.1*(i%3),1.2),.16,.02) for i in range(6)]; o.b('rope',(0,0,.3),(.7,.35,.18))
@m_('GloomWing')
def _(o): o.flat('chit',[(-.8,.2,.1),(-.2,.75,.1),(.9,.5,.1),(.65,.1,.1),(.35,.2,.1),(.15,-.3,.1),(-.15,-.1,.1),(-.45,-.45,.1)],(0,0,.08)); o.path('fDark',[(-.8,.2,.15),(-.2,.75,.15),(.9,.5,.15)],.12,.05)
@m_('BeetleShell')
def _(o): [o.flat('Copper',[(s*.04,-.6,.25),(s*.5,-.4,.12),(s*.6,.2,.1),(s*.3,.7,.12),(s*.04,.75,.25)],(0,0,.16)) for s in(-1,1)]; o.el('chitB',(0,0,.14),.45,.6,.14)
@m_('ChitinPlate')
def _(o): [o.lathe('chit',(0,y,.05),[(.6-.08*i,0),(.5-.08*i,.22),(0,.34)],7,(12,0,0),1,.55) for i,y in enumerate((-.3,.05,.4))]
@m_('FrostCore')
def _(o): o.glow('frost','ball',(0,0,.6),.3); [o.lathe('Ice',V((0,0,.6))+V(d)*.2,[(0,0),(.16,.2),(0,.6)],5,r) for d,r in(((0,0,1),(0,0,0)),((1,0,0),(0,90,0)),((-1,0,0),(0,-90,0)),((0,1,0),(-90,0,0)),((0,-1,0),(90,0,0)),((0,0,-1),(180,0,0)))]
@m_('SunScale')
def _(o): [o.leaf('sand' if i%2 else 'cOrange',(i*.28-.45,.35,.1+.05*i),(i*.28-.45,-.5,.16+.05*i),.6,.08) for i in range(4)]
@m_('GlassStinger')
def _(o): o.ball('Topaz',(0,0,.35),.34); o.path('Topaz',[(0,0,.6),(.15,0,1),(.5,0,1.3)],.3,.05,6); o.glow('eyeB','ball',(0,0,.35),.2)
@m_('SnapvineSeed')
def _(o): o.el('lfJungle',(0,0,.45),.42,.42,.5); [o.beam('bone',(C_(a)*.3,S_(a)*.3,.7),(C_(a)*.1,S_(a)*.1,1.1),.14,.02) for a in ang(5)]; o.leaf('petR',(0,0,.9),(.3,0,1.3),.3)
@m_('MudHeart')
def _(o): o.fr('mud',[(0,0),(.6,.6),(.55,1),(.25,1.1),(0,.88),(-.25,1.1),(-.55,1),(-.6,.6)],.45); o.glow('lava','path',[(-.25,-.24,.8),(0,-.25,.6),(.1,-.25,.35)],.09)
@m_('Pearl')
def _(o): [o.lathe('fPink' if s<0 else 'sand',(0,.35,.35),[(.7,0),(.55,.18),(0,.3)],9,(180 if s<0 else -55,0,0)) for s in(-1,1)]; o.ball('petW',(0,0,.5),.26,None,2)
@m_('GhostThread')
def _(o): o.glow('frost','ring',(0,0,.5),.4,.07,(70,0,0)); o.glow('frost','ring',(0,0,.5),.36,.06,(20,40,0)); o.path('ghost',[(.3,-.1,.4),(.7,-.2,.1),(1,.1,.05)],.06)
@m_('RotSpore')
def _(o): o.ball('rot',(0,0,.45),.42); [o.glow('ooze','ball',(C_(a)*.35,S_(a)*.35,.45+.3*(i%2)),.13) for i,a in enumerate(ang(6))]
@m_('RadiantPetal')
def _(o): [o.leaf('lfRadiant' if i%2 else 'fWhite',(0,0,.08+.04*i),(C_(a)*.8,S_(a)*.8,.2+.06*i),.5) for i,a in enumerate(ang(5))]; o.glow('rad','ball',(0,0,.25),.13)
@m_('PrismShard')
def _(o): [o.lathe(m,(x,0,0),[(.14*h,0),(.2*h,.5*h),(0,1.3*h)],5,(0,x*40,0)) for m,x,h in(('Diamond',0,1),('lfRadiant',.3,.7),('Amethyst',-.3,.65))]
@m_('EverburningCandle')
def _(o): o.c('dark',(0,0,0),.42,.08); o.c('wax',(0,0,.08),.24,.6); o.ball('wax',(.2,-.1,.45),.1); fire(o,(0,0,.68),.45,'magic','rad')
@m_('TempleGear')
def _(o): o.c('Gold',(0,.1,.6),.45,.2,n=12,r=(90,0,0)); [o.b('Gold',(C_(a)*.5,0,.5+S_(a)*.5),(.2,.2,.2)) for a in ang(8)]; o.glow('mint','c',(0,.14,.6),.18,.28,n=8,r=(90,0,0))
@m_('CinderCore')
def _(o): chunk(o,'Basalt',(0,0,.5),.48); o.glow('lava','ball',(0,0,.5),.42); [chunk(o,'Basalt',(C_(a)*.32,S_(a)*.32,.5+.25*(i%2)),.22,9) for i,a in enumerate(ang(5))]
@m_('SlagLump')
def _(o): [chunk(o,m,p,r,12) for m,p,r in(('dark',(0,0,.35),.42),('steel',(.4,.1,.25),.28),('dark',(-.35,.2,.22),.25))]; o.glow('lava','path',[(-.3,-.3,.5),(0,-.42,.4),(.3,-.3,.45)],.09)
@m_('SerpentFang')
def _(o): o.path('bone',[(-.5,0,.2),(0,0,.25),(.45,0,.5),(.65,0,.9)],.38,.03,6); o.c('ash',(-.62,0,.2),.24,.22,n=6,r=(0,90,0))
@m_('MoleClaw')
def _(o): o.ball('fPink',(-.4,0,.35),.36); o.path('bone',[(-.3,0,.4),(.3,0,.6),(.8,0,.4),(1,0,.05)],.42,.04,6)
@m_('WreckTimber')
def _(o): [o.b('OakD' if i%2 else 'Oak',(0,i*.32-.32,.05+.04*i),(1.7-.2*i,.28,.2)) for i in range(3)]; o.b('Copper',(.3,0,.1),(.2,1.05,.26)); o.lathe('petW',(-.4,-.1,.3),[(.16,0),(.08,.16),(0,.12)],6)
@m_('PuppetString')
def _(o): o.b('Oak',(0,0,.7),(1.1,.14,.14)); o.b('OakD',(0,0,.72),(.16,.8,.16)); [o.path('petP',[(x,0,.7),(x*.8,-.1,.3),(x*1.2,.1,.03)],.05) for x in(-.5,0,.5)]
@m_('BellBronze')
def _(o): o.raw('brass',[(x*.6+z*.0,y*.3,z) for x,y in((-1,-1),(1,-1),(1,1),(-1,1)) for z in(0,)]+[(-.4,-.2,.8),(.1,-.2,1),(.1,.2,1),(-.4,.2,.8),(.5,.1,.5)]); o.glow('eyeB','ball',(0,-.28,.4),.12)
@m_('FurnaceCore')
def _(o): o.c('dark',(0,0,0),.5,.18,n=8); o.c('dark',(0,0,.9),.5,.18,n=8); o.glow('lava','c',(0,0,.18),.34,.72,n=8); [o.b('Copper',(C_(a)*.42,S_(a)*.42,.15),(.12,.12,.8)) for a in ang(4,.78)]
@m_('SkyMembrane')
def _(o): o.flat('chitB',[(-.8,-.4,.1),(.2,-.6,.15),(.9,-.1,.3),(.5,.55,.2),(-.4,.5,.1)],(0,0,.06)); o.glow('frost','path',[(-.6,-.2,.17),(-.1,.1,.2),(.2,-.2,.24),(.6,.1,.3)],.08)
@m_('ChoirGlass')
def _(o): o.fr('Diamond',[(-.5,.1),(.2,0),(.55,.5),(.3,1.1),(-.1,.8),(-.45,.9)],.12); o.fr('ink',[(-.2,.5),(.15,.45),(.12,.6),(-.18,.64)],.18); o.path('Gold',[(.2,0,0),(.55,0,.5),(.3,0,1.1)],.1)
@m_('IdolEye')
def _(o): o.ring('Gold',(0,0,.55),.5,.12,(90,0,0),10); o.glow('eyeG','el',(0,0,.55),.36,.25,.36); o.b('ink',(0,-.2,.32),(.1,.14,.46))
@m_('EdgeInk')
def _(o): o.lathe('glass',(0,0,0),[(.45,0),(.5,.15),(.4,.5),(.16,.6),(.2,.8)],8); o.c('ink',(0,0,.05),.52,.35,.46,n=8); o.beam('petW',(0,0,.5),(.5,.1,1.6),.08,.03); [o.leaf('ghost',(.2+k*.1,.05,.95+k*.2),(.2+k*.1+s*.25,.05,1.25+k*.2),.18,.04,(0,1,0)) for k in range(3) for s in(-1,1)]
# ------------------------------------------------ pickups
def coin(n,m,g):
    @I('Coin'+n,'Pickups',n+' Coin','pickup')
    def _(o): o.c(m,(0,.08,.5),.5,.16,n=12,r=(90,0,0)); o.ring(m,(0,0,.5),.44,.07,(90,0,0),12); star(o,g,(0,0,.5),.27,.2,4,'xz')
coin('Copper','Copper','brass'); coin('Silver','Silver','petW'); coin('Gold','Gold','petY'); coin('Void','Voidglass','petP')
HE=[(0,0),(.62,.62),(.6,1),(.3,1.16),(0,.92),(-.3,1.16),(-.6,1),(-.62,.62)]
@I('HealthHeart','Pickups',None,'pickup')
def _(o): o.glow('eyeR','flat',[(x,0,z) for x,z in HE],(0,.34,0)); o.b('petW',(-.3,-.19,.78),(.16,.06,.16))
@I('ManaStar','Pickups',None,'pickup')
def _(o): star(o,'cap',(0,0,.62),.68,.3,5,'xz',.5,True); o.ball('petW',(0,-.12,.62),.14)
# ------------------------------------------------ potions and food
def potion(name,liq,shape=0,neck='glass',tag=None,k=1,g=False):
    pr=[[(.3,0),(.48,.2),(.48,.5),(.15,.85)],[(.42,0),(.42,.1),(.12,.85)],[(.34,0),(.34,.75),(.15,.9)],[(.12,0),(.5,.42),(.12,.85)],[(.4,0),(.5,.35),(.3,.6),(.42,.72),(.14,.95)]][shape]; pr=[(a*k,b*k) for a,b in pr]; n=(8,8,4,8,6)[shape]
    @I(name,'Consumables',None,'eat')
    def _(o):
        zt=pr[-1][1]; o.lathe(liq,(0,0,0),pr,n); o.c('glass',(0,0,zt-.02),.15*k,.22*k,n=8); o.ring('glass',(0,0,zt+.2*k),.16*k,.04*k,n=8,m=4); o.c('Oak',(0,0,zt+.18*k),.12*k,.16*k,n=6); o.b('petW',(-.18*k,-.4*k,.3*k),(.08*k,.1*k,.22*k))
        if g: o.glow(liq if MATS[liq][1]=='glow' else 'rad','ball',(.12*k,-.34*k,.45*k),.1*k)
        if tag: tag(o,k)
hrt=lambda o,k:o.flat('petW',[(x*.3*k,-.45*k,.22*k+z*.3*k) for x,z in HE],(0,.12*k,0)); stt=lambda o,k:star(o,'petY',(0,-.45*k,.38*k),.2*k,.1,5,'xz')
rng=lambda m:lambda o,k:o.ring(m,(0,0,.7*k),.3*k,.05*k,n=8)
for n,a in dict(MinorHealingPotion=('petR',0,'',hrt,.85),HealingPotion=('petR',3,'',hrt,1.1),GrandHealingPotion=('petR',4,'',hrt,1.35),MinorManaPotion=('cBlue',0,'',stt,.85),ManaPotion=('cBlue',3,'',stt,1.1),GrandManaPotion=('cBlue',4,'',stt,1.35)).items(): potion(n,*a)
for n,a in dict(SwiftnessPotion=('cLime',1,'',rng('petW')),StoneskinPotion=('Stone',2,'',rng('dark')),MoleSightPotion=('petY',0,'',rng('leather'),1,1),GlowPotion=('flame',3,'',None,1,1),FeatherfallPotion=('petB',1,'',lambda o,k:o.leaf('petW',(.15,-.3,.3),(.5,-.35,.9),.2)),GillPotion=('cTeal',4),EmberwardPotion=('fire',2,'',rng('Basalt'),1,1),ThornsPotion=('lfPine',0,'',lambda o,k:[o.beam('fern',(C_(a)*.4,S_(a)*.4,.35),(C_(a)*.68,S_(a)*.68,.42),.12,.01) for a in ang(6)]),HunterPotion=('cOrange',1),ArcanePotion=('magic',3,'',rng('Gold'),1,1),FishermanPotion=('sea',2),GravityPotion=('petP',4,'',rng('Silver'),1,1),SpelunkPotion=('Topaz',1,'',rng('brass')),SummonerPotion=('mint',0,'',rng('bone'),1,1)).items(): potion(n,*a)
f_=lambda n,d=None:I(n,'Consumables',d,'eat')
def plate(o): o.lathe('petW',(0,0,0),[(.45,0),(.75,.12),(.68,.12),(0,.06)],12)
def bowl(o,m): o.lathe('Oak',(0,0,0),[(.32,0),(.65,.45),(.56,.45),(0,.3)],10); o.c(m,(0,0,.33),.55,.06,n=10)
@f_('RoastDrumstick')
def _(o): o.beam('bone',(-.8,0,.3),(-.1,0,.4),.17); [o.ball('bone',(-.85,s*.09,.3),.13) for s in(-1,1)]; o.el('leather',(.3,0,.45),.62,.42,.42); o.el('clay',(.45,-.1,.55),.42,.36,.34)
@f_('MushroomSoup')
def _(o): bowl(o,'fTan'); [o.lathe('petR',(x,y,.38),[(.06,0),(.06,.08),(.18,.08),(0,.2)],7) for x,y in((-.2,.1),(.2,-.15),(.1,.25))]
@f_('CaveStew')
def _(o): bowl(o,'clay'); [o.b(m,(x,y,.34),(.18,.18,.16)) for m,x,y in(('pump',-.2,-.1),('fern',.2,.15),('petY',.05,-.25),('leather',-.1,.25))]; o.beam('Pine',(.2,.1,.35),(.7,.4,1),.09)
@f_('GrilledFish')
def _(o): plate(o); o.el('sea',(0,0,.28),.55,.26,.16); o.flat('sea',[(.45,0,.28),(.8,.25,.28),(.7,0,.28),(.8,-.25,.28)],(0,0,.08)); [o.b('dark',(x,0,.41),(.05,.4,.05)) for x in(-.2,0,.2)]; o.c('petY',(-.45,-.35,.13),.16,.06)
@f_('BerryPie')
def _(o): o.lathe('fTan',(0,0,0),[(.5,0),(.7,.28),(.6,.3),(0,.24)],12); o.c('Ruby',(0,0,.24),.56,.05,n=12); [o.b('PineL',(0,k*.3,.28),(1.15,.1,.06)) for k in(-1,0,1)]; [o.b('PineL',(k*.3,0,.3),(.1,1.15,.06)) for k in(-1,0,1)]
@f_('PumpkinBread')
def _(o): o.el('pump',(0,0,.3),.7,.36,.32); [o.b('fTan',(x,0,.5),(.08,.5,.14),(0,0,25)) for x in(-.35,0,.35)]
@f_('HoneyToast')
def _(o): o.b('Oak',(0,0,0),(1,1,.18),ch=.08); o.b('PineL',(0,0,.12),(.84,.84,.12),ch=.05); o.lathe('honey',(0,0,.22),[(.38,0),(.3,.1),(0,.14)],8); o.b('honey',(.3,-.45,.05),(.16,.14,.2))
@f_('Apple')
def _(o): o.lathe('petR',(0,0,0),[(.15,0),(.4,.18),(.46,.5),(.25,.72),(.05,.62)],9); o.beam('OakD',(0,0,.6),(.06,0,.9),.06); o.leaf('grass',(.03,0,.8),(.4,0,.95),.2)
@f_('SunMango')
def _(o): o.el('petY',(0,0,.42),.36,.33,.45); o.el('cOrange',(.1,-.08,.5),.29,.28,.33); o.leaf('fern',(0,0,.8),(-.35,0,1),.2)
@f_('FrostBerry')
def _(o): [o.ball('cap',(x,y,z),.26) for x,y,z in((-.22,0,.25),(.22,-.05,.25),(0,.15,.55))]; [o.leaf('lfPine',(0,.1,.75),(s*.4,.1,1),.22) for s in(-1,1)]
@f_('EmberPepper')
def _(o): o.path('petR',[(0,0,.9),(.05,0,.55),(.2,0,.25),(.5,0,.05)],.34,.05,7); o.ball('fern',(0,0,.92),.18,(.18,.18,.1)); o.path('fern',[(0,0,.95),(-.08,0,1.2)],.08); o.glow('fire','ball',(.45,0,.1),.09)
@f_('CloudCake')
def _(o): plate(o); o.c('fPink',(0,0,.1),.45,.22,n=10); o.c('petW',(0,0,.32),.46,.1,n=10); o.c('fPink',(0,0,.42),.4,.2,n=10); [o.ball('petW',(C_(a)*.28,S_(a)*.28,.68),.16) for a in ang(5)]; o.ball('petR',(0,0,.86),.14)
@f_('RootTea')
def _(o): o.lathe('clay',(0,0,0),[(.25,0),(.38,.15),(.4,.6),(.34,.6),(0,.45)],10); o.c('leather',(0,0,.45),.35,.05); o.ring('clay',(.45,0,.33),.17,.05,(90,0,0),8); [o.path('petW',[(x,0,.6),(x+.08,0,.8),(x-.04,0,1)],.05,.02) for x in(-.12,.12)]
# ------------------------------------------------ ammo and throwables
a_=lambda n,d=None,u='ammo':I(n,'Ammo',d,u)
def arrow(n,shaft,head,fl,g=None,tip=0):
    @a_(n+'Arrow',n+' Arrow')
    def _(o):
        o.beam(shaft,(0,1.1,.3),(0,-.95,.3),.08,n=6); [o.flat(fl,[(0,1.1,.3),(C_(a)*.2,1.15,.3+S_(a)*.2),(C_(a)*.2,.75,.3+S_(a)*.2),(0,.6,.3)],(.03,0,.03)) for a in ang(3,.5)]
        if tip==0: o.lathe(head,(0,-.9,.3),[(.16,0),(.1,.15),(0,.5)],4,(90,0,0))
        elif tip==1: [o.lathe(head,(0,-.85,.3+x*1.3),[(.1,0),(0,.55)],4,(90+x*200,0,0)) for x in(-.12,0,.12)]
        elif tip==2: o.c(head,(0,-.8,.3),.16,.5,n=8,r=(90,0,0)); o.lathe(head,(0,-1.3,.3),[(.16,0),(0,.2)],8,(90,0,0))
        else: star(o,head,(0,-1.05,.3),.28,.12)
        if g: [o.glow(g,'leaf',(0,-.85,.3),(C_(a)*.22,-.45,.3+S_(a)*.22),.18,.05) for a in ang(3)]
for a in(('Wooden','Pine','Stone','petW'),('Flaming','OakD','dark','petR','fire'),('Frost','PineL','Ice','petB','frost'),('Blight','BlightwoodD','rot','lfBlight','ooze'),('Gem','Silver','Amethyst','petP'),('Splitting','Oak','steel','grass',None,1),('Star','PineL','petY','lfRadiant','rad',3),('Blast','OakD','cRed','dark','fire',2)): arrow(*a)
def bullet(n,case,tip,g=None):
    @a_(n+'Bullet',n+' Bullet')
    def _(o):
        for x in(-.28,0,.28): o.c(case,(x,0,0),.12,.45,n=8); o.lathe(tip,(x,0,.45),[(.115,0),(.1,.16),(0,.34)],8); g and o.glow(g,'ring',(x,0,.45),.12,.025,(0,0,0),8,4)
for a in(('Musket','brass','steel'),('Silver','brass','Silver'),('Ember','Copper','cOrange','fire'),('Frost','Silver','Ice','frost'),('Seeker','dark','Verdanium','mint'),('Void','chit','Voidglass','magic')): bullet(*a)
def rocket(n,b,h,g):
    @a_(n+'Rocket',n+' Rocket')
    def _(o): o.c(b,(0,.6,.35),.2,1.2,n=8,r=(90,0,0)); o.lathe(h,(0,-.6,.35),[(.24,0),(.2,.2),(0,.5)],8,(90,0,0)); [o.flat(h,[(C_(a)*.18,.6,.35+S_(a)*.18),(C_(a)*.45,.75,.35+S_(a)*.45),(C_(a)*.18,.15,.35+S_(a)*.18)],(.04,0,.04)) for a in ang(4,.78)]; o.glow(g,'c',(0,.7,.35),.13,.12,n=8,r=(90,0,0))
rocket('Miner','steel','cYellow','fire'); rocket('Cluster','cGreen','cRed','lava')
def bomb(o,m,r=.45): o.ball(m,(0,0,r),r,None,2); o.c('steel',(0,0,r*1.9),r*.32,.14,n=8); o.path('rope',[(0,0,r*2.1),(.1,0,r*2.5),(.25,0,r*2.6)],.06); o.glow('fire','ball',(.28,0,r*2.65),.09)
@a_('Bomb',None,'throw')
def _(o): bomb(o,'dark')
@a_('StickyBomb',None,'throw')
def _(o): bomb(o,'dark'); [o.ball('ooze',(C_(a)*.4,S_(a)*.4,.3+.25*(i%3)),.19) for i,a in enumerate(ang(7))]
@a_('Dynamite',None,'throw')
def _(o): [o.c('cRed',(x,y,0),.17,1,n=8) for x,y in((-.17,0),(.17,0),(0,.28))]; o.b('rope',(0,.1,.4),(.75,.6,.18)); o.path('rope',[(0,.1,1),(.1,0,1.25),(.3,0,1.3)],.05); o.glow('fire','ball',(.33,0,1.32),.09)
@a_('Grenade',None,'throw')
def _(o): o.lathe('lfPine',(0,0,0),[(.2,0),(.36,.2),(.38,.5),(.2,.75)],8); [o.ring('dark',(0,0,z),.37,.03,n=8,m=4) for z in(.25,.48)]; o.c('steel',(0,0,.75),.14,.15); o.b('steel',(.2,0,.5),(.08,.16,.42),(0,-14,0)); o.ring('brass',(-.24,0,.88),.13,.03,(90,0,0),8,4)
@a_('ThrowingKnife',None,'throw')
def _(o): ribbon(o,'Iron','steel',lambda u:(0,.2+1.1*u),.3,'taper',.12); o.b('leather',(0,0,-.35),(.14,.16,.55)); o.ring('steel',(0,0,-.45),.12,.035,(0,90,0),8,4)
@a_('ThrowingStar',None,'throw')
def _(o): star(o,'steel',(0,0,.55),.6,.1,6); o.ring('dark',(0,0,.55),.14,.05,(0,90,0),8)
@a_('Javelin',None,'throw')
def _(o): o.beam('Pine',(0,0,-1.6),(0,0,1.6),.13,n=6); ribbon(o,'Iron','steel',lambda u:(0,1.5+.9*u),.34,'leaf',.14); o.b('cRed',(0,0,1.3),(.2,.2,.18))
@a_('FireFlask',None,'throw')
def _(o): o.lathe('cOrange',(0,0,0),[(.3,0),(.4,.2),(.38,.55),(.12,.8)],8); o.c('glass',(0,0,.78),.12,.25,n=8); o.b('petW',(0,0,.95),(.2,.12,.3),(0,20,0)); fire(o,(.05,0,1.15),.35)
