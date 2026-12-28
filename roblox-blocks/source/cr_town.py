from rig import *
N=lambda n,d:A(n,'NPC','Town','villager',d)
def hair(o,m,back=.5,top=.28,side=True):
    z,h=o.H['z'],o.H['hd']; o.at('Head').b(m,(0,.04,z+h*.88),(h*1.1,h*1.06,top),ch=.1); o.b(m,(0,h*.42,z+h*(1-back)-.1),(h*1.08,h*.3,h*back+.1),ch=.06)
    if side: [o.b(m,(s*h*.5,.1,z+h*.45),(h*.14,h*.7,h*.5)) for s in(-1,1)]
def held(o,n='ArmR'): o.at(n); s=1 if n[-1]=='L' else -1; return s*o.H['hx'],-.1,o.H['hz']
@N('Wren','Wren, the Pathfinder')
def _(o):
    hum(o,'sk2','cGreen','fTan',cuff='leather'); z=o.H['z']; hair(o,'hBrown',.7); o.c('lfPine',(0,0,z+1.2),1.05,.12,n=10); o.lathe('lfPine',(0,.05,z+1.3),[(.66,0),(.5,.5),(0,.62)],8); o.leaf('cOrange',(.5,.1,z+1.35),(.95,.5,z+2.3),.28,.05,(0,1,0))
    o.at('Torso'); o.b('leather',(0,0,1.85),(1.8,1.05,.22)); o.beam('leather',(-.8,-.5,3.5),(.75,-.5,2.1),.2); o.b('leather',(1,-.1,1.4),(.3,.9,.8)); o.beam('paper',(-.5,.6,2.2),(.6,.6,3.5),.3,n=7); o.j('Cape',(0,.5,3.6),'Torso').flat('cGreen',[(-.8,.55,3.65),(.8,.55,3.65),(1,.85,1.1),(0,.95,.8),(-1,.85,1.1)],(0,.1,0))
    x,y,h=held(o); o.beam('Oak',(x,y-.1,0),(x,y-.1,5.2),.18,.14,6); o.ring('OakD',(x,y-.1,5.35),.24,.07,(90,0,0),8); o.ball('Emerald',(x,y-.1,5.35),.13)
@N('OddTobb','Odd Tobb')
def _(o):
    hum(o,'sk1','cYellow','cBlue',lh=1.4,th=1.9,w=2.4,d=1.7,hd=1.35); z=o.H['z']; o.at('Torso').b('cRed',(0,-.86,1.35),(1.7,.12,1.6)); o.b('cRed',(0,-.92,1.6),(.8,.1,.5)); hair(o,'hGold',.5,.1); o.c('chit',(.1,0,z+1.4),.95,.12,n=10); o.lathe('chit',(.1,0,z+1.5),[(.62,0),(.55,.5),(.72,1.1),(0,1.12)],9,(0,9,0)); o.b('cYellow',(.1,-.0,z+1.52),(1.22,1.2,.2)); [o.beam('hGold',(0,-.8,z+.42),(s*.62,-.72,z+.52),.24,.04,5) for s in(-1,1)]
    o.at('Torso').b('leather',(0,1.4,1.7),(2.2,1.1,2.4),ch=.2); o.beam('cTeal',(-1.3,1.4,4.4),(1.3,1.4,4.4),.7,n=8); o.lathe('petB',(1.35,1.4,1.8),[(.2,0),(.35,.35),(.12,.7),(.2,.85)],7); o.c('Copper',(-1.4,1.4,2.3),.4,.15,r=(0,90,0)); o.beam('Oak',(.7,1.6,4),(.9,1.7,5.6),.14); o.b('Iron',(.9,1.7,5.4),(.7,.2,.3)); o.lathe('brass',(-.7,1.5,4.7),[(.3,0),(.12,.35),(.1,.6)],7)
@N('SisterYarrow','Sister Yarrow')
def _(o):
    hum(o,'sk3','cWhite','cTeal',cuff='cTeal'); z=o.H['z']; o.at('Torso').lathe('cWhite',(0,0,.35),[(1.25,0),(1,1.1),(.85,1.7)],10,sy=.8); o.ring('cTeal',(0,0,.5),1.16,.1); o.b('cTeal',(0,-.5,1.9),(.55,.12,1.6)); o.at('Head').lathe('cWhite',(0,.14,z-.05),[(.98,0),(1.02,.8),(.9,1.35),(.45,1.7),(0,1.75)],9); o.b('sk3',(0,-.68,z+.12),(1,.5,.9),ch=.15); eyes(o,.26,-.95,z+.6,.12); [o.leaf('lfPine',(s*.1,-.86,z+1.2),(s*.8,-.7,z+1.35),.3,.08,(0,1,0)) for s in(-1,1)]; o.ball('petY',(0,-.92,z+1.22),.17)
    x,y,h=held(o); o.path('Pine',[(x,y,0),(x,y,4.6),(x-.3,y,5.1),(x-.2,y,5.5)],.17,.12); [o.leaf('petY',(x-.2,y,5.5),(x-.2+math.cos(a)*.5,y,5.5+math.sin(a)*.5),.3,.08,(0,1,0)) for a in[i*1.05 for i in range(6)]]; o.glow('mint','ball',(x-.2,y-.05,5.5),.17); x,y,h=held(o,'ArmL'); o.lathe('glass',(x,y-.3,h-.2),[(.2,0),(.25,.2),(.08,.45),(.08,.6)],7); o.c('petR',(x,y-.3,h-.17),.27,.2)
@N('Brakka','Brakka')
def _(o):
    hum(o,'sk4','fTan','dark',lh=1.9,th=2.1,w=2.5,d=1.3,hd=1.25,aw=.8,al=1.9,cuff='Iron'); z=o.H['z']; o.at('Torso').b('leather',(0,-.68,1),(1.7,.14,2.6)); [o.beam('leather',(s*.7,-.72,3.4),(s*.6,.2,4.05),.2) for s in(-1,1)]; [o.ball('brass',(s*.65,-.76,3.4),.12) for s in(-1,1)]; hair(o,'hRed',.3,.3); [o.path('hRed',[(s*.62,.2,z+.8),(s*.85,-.1,z+.1),(s*.75,-.45,z-.7)],.3,.16) for s in(-1,1)]; [o.b('brass',(s*.76,-.42,z-.65),(.22,.22,.15)) for s in(-1,1)]; o.b('dark',(0,-.02,z+.95),(1.45,1.35,.16)); [o.c('brass',(s*.3,-.62,z+1.03),.22,.2,r=(90,0,0)) for s in(-1,1)]; [o.at('Arm'+n).ball('steel',(s*o.H['hx'],0,z-.2),.62) for s,n in SD]
    x,y,h=held(o); o.beam('OakD',(x,.9,h),(x,-2,h),.22,n=6); o.b('steel',(x,-2,h-.55),(.9,.8,1.1)); o.b('Copper',(x,-2,h-.6),(1,.3,1.2))
@N('Fizzwick','Fizzwick')
def _(o):
    hum(o,'sk1','cOrange','cBlack',lh=1.5,th=1.5,w=1.5,hd=1.4,cuff='dark'); z=o.H['z']; o.at('Head'); [o.leaf('hRed',(math.cos(a)*.45,math.sin(a)*.4+.1,z+1.2),(math.cos(a)*1.15,math.sin(a)*1+.25,z+1.9+.35*(i%2)),.6,.3,(0,0,1)) for i,a in enumerate([k*.8-.3 for k in range(8)])]; o.b('hRed',(0,.2,z+1.2),(1.4,1.2,.3)); o.b('leather',(0,-.05,z+.62),(1.5,1.42,.2)); [(o.c('brass',(s*.36,-.62,z+.75),.32,.25,n=9,r=(90,0,0)),o.glow('eyeG','c',(s*.36,-.84,z+.75),.23,.06,n=9,r=(90,0,0))) for s in(-1,1)]; o.b('ink',(0,-.68,z+.2),(.55,.08,.12)); o.el('ash',(-.4,-.67,z+.28),.17,.05,.13,1)
    o.at('Torso').beam('leather',(-.7,-.5,2.8),(.7,-.5,1.6),.22); [(o.ball('dark',(-.5+i*.5,-.65,2.6-i*.42),.2),o.b('rope',(-.5+i*.5,-.65,2.75-i*.42),(.06,.06,.2))) for i in range(3)]; o.beam('cRed',(-.45,.65,1.8),(-.45,.65,3.6),.5,n=8); o.beam('cRed',(.45,.65,1.8),(.45,.65,3.9),.5,n=8); [o.beam('steel',(s*.45,.65,3.6 if s<0 else 3.9),(s*.45,.65,4.1 if s<0 else 4.5),.48,.02,8) for s in(-1,1)]
    x,y,h=held(o); o.ball('dark',(x,y-.2,h-.1),.5); o.path('rope',[(x,y-.2,h+.35),(x+.1,y-.3,h+.65),(x-.1,y-.35,h+.8)],.09); o.glow('fire','ball',(x-.1,y-.35,h+.9),.13)
def twin(o,c1,c2,hr,s):
    hum(o,'sk2',c1,c2,lh=1.3,th=1.4,w=1.4,hd=1.3,al=1.4); z=o.H['z']; hair(o,hr,.5,.3); [o.ball(hr,(k*.72,.1,z+1.25),.36) for k in(-1,1)]; [o.b(c2,(k*.55,.1,z+1.1),(.2,.3,.2)) for k in(-1,1)]; o.el(c2,(s*.35,-.62,z+.35),.18,.05,.1,1); o.at('Torso').b('paper',(0,-.5,1.1),(1.1,.1,1.4)); [o.el(m,(x,-.57,h),.13,.04,.13,1) for m,x,h in((c2,-.3,1.5),('petP',.25,1.8),('petR',.1,1.3))]; o.b('leather',(0,0,1.25),(1.5,1.05,.18))
@N('Pim','Pim')
def _(o): twin(o,'cPink','cTeal','hBlack',1); x,y,h=held(o); o.beam('Pine',(x,y,h-1),(x,y-.5,h+2),.14); o.b('steel',(x,y-.52,h+1.9),(.3,.2,.3)); o.beam('cTeal',(x,y-.52,h+2.2),(x,y-.65,h+2.8),.36,.05,6); x,y,h=held(o,'ArmL'); o.lathe('steel',(x,y,h-.75),[(.3,0),(.36,.6),(.3,.6),(.28,.45),(0,.45)],8); o.c('cPink',(x,y,h-.27),.31,.08)
@N('Pom','Pom')
def _(o): twin(o,'cTeal','cPink','hBlack',-1); x,y,h=held(o); o.b('Oak',(x,y,h-.2),(.2,.5,.45)); o.raw('Silver',[(x+a,y-.3-b,h+c) for a in(-.03,.03) for b,c in((0,-.2),(0,.3),(1.9,-.2),(1.9,0))]); x,y,h=held(o,'ArmL'); [o.b('PineL',(x,y-.1,h-.2+i*.2),(.45,2.4,.17)) for i in range(3)]
@N('Marrow','Marrow')
def _(o):
    hum(o,'ivory','cPurple','ink',lh=2.1,th=2,w=1.4,d=.8,hd=1.1,aw=.38,al=2.1,eye='eyeP'); z=o.H['z']; o.at('Torso').lathe('cPurple',(0,.05,.15),[(1.2,0),(.8,1.4),(.7,2.2)],9,sy=.8); [o.beam('bone',(-.4+i*.2,-.46,3.35-.1*(2-abs(i-2))),(-.4+i*.2,-.52,3-.1*(2-abs(i-2))),.13,.02) for i in range(5)]; o.at('Head'); o.lathe('cPurple',(0,.16,z-.1),[(.9,0),(.95,.9),(.75,1.5),(.2,2.05),(0,2.15)],8,(-8,0,0)); o.b('ivory',(0,-.5,z+.1),(.85,.5,.95),ch=.16); eyes(o,.22,-.77,z+.62,.14,'eyeP'); [o.b('ink',(-.2+i*.13,-.76,z+.2),(.05,.05,.2)) for i in range(4)]
    x,y,h=held(o,'ArmL'); o.lathe('Granite',(x,y-.3,h-.1),[(.2,0),(.45,.5),(.25,.9),(.35,1),(0,1.1)],8); o.glow('magic','ball',(x,y-.3,h+1.25),.2); x,y,h=held(o); o.beam('bone',(x,y,0),(x,y,4.4),.16,n=6); o.path('bone',[(x,y,4.3),(x+.5,y,4.9),(x,y,5.4),(x-.35,y,5)],.15,.06)
@N('Juniper','Juniper')
def _(o):
    hum(o,'sk3','petY','cBlue',cuff='petY',boots='cGreen'); z=o.H['z']; o.at('Torso').b('cBlue',(0,-.06,1.8),(1.5,1,1)); [o.b('cBlue',(s*.5,0,2.7),(.22,1.05,1.05)) for s in(-1,1)]; hair(o,'hBrown',.4,.1); o.path('hBrown',[(0,.7,z+.5),(.1,.9,z-.3),(0,.8,z-1.2)],.38,.16); o.c('Pine',(0,0,z+1.15),1.6,.1,1.5,12); o.lathe('Pine',(0,0,z+1.25),[(.75,0),(.65,.5),(0,.62)],10); o.ring('cRed',(0,0,z+1.32),.75,.08); [o.leaf('petR',(.6,-.5,z+1.4),(.6+math.cos(a)*.35,-.6,z+1.4+math.sin(a)*.35),.22,.06,(0,1,0)) for a in[i*1.26 for i in range(5)]]
    x,y,h=held(o); o.lathe('Copper',(x,y-.35,h-1.1),[(.5,0),(.45,.9),(.35,.9),(0,.8)],9); o.beam('Copper',(x,y-.75,h-.9),(x,y-1.6,h-.1),.18); o.c('Copper',(x,y-1.55,h-.15),.14,.2,.28,r=(50,0,0)); o.ring('Copper',(x,y-.35,h-.1),.32,.06,(0,90,0),8); x,y,h=held(o,'ArmL'); o.lathe('rope',(x,y-.2,h-.9),[(.4,0),(.6,.55),(.5,.55),(0,.4)],9); [o.ball(m,(x+a,y-.2+b,h-.3),.2) for m,a,b in(('petR',.2,0),('pump',-.2,.1),('fern',0,-.25))]
@N('CaptainSorrel','Captain Sorrel')
def _(o):
    hum(o,'sk1','cYellow','cBlue',lh=1.7,th=2,w=1.9,d=1.1,hd=1.3,aw=.6,al=1.8,boots='cYellow'); z=o.H['z']; o.at('Torso').lathe('cYellow',(0,0,1.1),[(1.25,0),(.95,.9)],10,sy=.75); [o.ball('ink',(0,-.58,2+i*.5),.1) for i in range(3)]; o.at('Head'); o.lathe('hWhite',(0,-.3,z-.55),[(0,0),(.45,.35),(.72,.85),(.6,1.05),(0,1)],8,sy=.8); o.b('hWhite',(0,-.7,z+.35),(.8,.2,.18)); o.lathe('cYellow',(0,.1,z+.95),[(1.2,-.15),(.75,.1),(.65,.55),(0,.7)],10,(8,0,0),1,1.15); o.b('hWhite',(0,.5,z+.3),(1.35,.4,.6))
    x,y,h=held(o); o.path('Oak',[(x,y+.6,h-.2),(x,y-1,h+1.2),(x,y-2.3,h+3)],.16,.06); o.c('brass',(x+.1,y-.1,h+.25),.2,.18,r=(0,90,0)); o.beam('web',(x,y-2.3,h+3),(x,y-2.5,h+.3),.03,n=3); o.ball('cRed',(x,y-2.5,h+.2),.14); x,y,h=held(o,'ArmL'); o.el('sea',(x,y-.1,h-.7),.14,.3,.65); o.leaf('sea',(x,y-.1,h-1.25),(x,y-.1,h-1.8),.6,.08,(0,1,0))
@N('CopperNell','Copper Nell')
def _(o):
    hum(o,'sk4','cBlue','cBlue',cuff='leather'); z=o.H['z']; o.at('Torso').b('petW',(0,0,2.9),(1.76,1.02,.83)); o.b('brass',(-.45,-.52,2.6),(.2,.1,.2)); o.b('brass',(.45,-.52,2.6),(.2,.1,.2)); o.b('leather',(0,0,1.8),(1.85,1.1,.25)); [o.beam('steel',(x,-.62,1.4),(x,-.62,2.1),.12) for x in(-.6,-.3)]; hair(o,'hBlack',.5,.25); o.ball('hBlack',(0,.4,z+1.5),.5); o.b('leather',(0,-.02,z+.95),(1.4,1.34,.16)); [o.c('Copper',(s*.3,-.6,z+1.03),.24,.2,r=(90,0,0)) for s in(-1,1)]
    o.at('ArmL'); x=o.H['hx']; h=o.H['hz']; o.b('Copper',(x,0,h+.1),(.68,.72,1.5)); o.ring('brass',(x,0,h+.9),.4,.1,(0,0,0),8); o.ball('brass',(x,0,z-.2),.45); [o.beam('Copper',(x+a,-.1,h+.1),(x+a*1.6,-.35,h-.5),.16,.08) for a in(-.2,0,.2)]; o.glow('fire','b',(x+.36,0,h+.5),(.06,.3,.3)); x,y,h=held(o); o.beam('steel',(x,y+.3,h),(x,y-1.5,h),.24); [o.beam('steel',(x,y-1.4,h),(x,y-2,h+s*.3),.24,.16) for s in(-1,1)]
    o.j('Drone',(1.3,.5,5.6),'Torso').ball('Copper',(1.3,.5,5.6),.38).ring('brass',(1.3,.5,5.6),.42,.06); o.glow('eyeB','ball',(1.3,.16,5.6),.17); o.beam('brass',(1.3,.5,5.9),(1.3,.5,6.3),.07); [o.leaf('Silver',(1.3,.5,6.3),(1.3+a,.5,6.35),.2,.04) for a in(-.6,.6)]
@N('Ilex','Ilex')
def _(o):
    hum(o,'sk4','cBlue','chit',lh=2,th=1.9,w=1.5,cuff='Silver'); z=o.H['z']; o.at('Torso').lathe('cBlue',(0,0,.1),[(1.35,0),(.9,1.2),(.76,2)],10,sy=.85); o.ring('Silver',(0,0,.25),1.28,.09); [o.leaf('Silver',(math.cos(a)*.5,math.sin(a)*.4,z-.25),(math.cos(a)*1.25,math.sin(a)*1.1,z+.25),.5,.08) for a in[i*.785+.39 for i in range(8)]]; [o.b('petY',(x,-.95,h),(.16,.08,.16),(0,45,0)) for x,h in((-.4,.7),(.35,1.1),(0,.45))]; hair(o,'hWhite',1,.3); o.path('hWhite',[(.3,.6,z+.4),(.4,.8,z-.6),(.3,.7,z-1.8)],.5,.2); o.b('Silver',(0,-.03,z+.92),(1.36,1.3,.1)); o.glow('cap','b',(0,-.68,z+.85),(.2,.1,.25),(0,45,0))
    o.j('Geode',(-1.7,-.8,3.2),'ArmR').lathe('Granite',(-1.7,-.8,2.8),[(0,0),(.5,.25),(.55,.5),(.4,.5),(0,.3)],8); [o.glow('cap','beam',(-1.7+a*.5,-.8+b*.5,3.15),(-1.7+a,-.8+b,3.8+.2*(a==0)),.2,.02,6) for a,b in((0,0),(.25,.1),(-.25,.1),(0,-.28))]; o.j('Halo',(0,.7,z+1),'Head').ring('Silver',(0,.7,z+1),1.1,.06,(90,0,0),16); [o.b('petY',(math.cos(a)*1.1,.7,z+.88+math.sin(a)*1.1),(.24,.14,.24),(0,45,0)) for a in[i*math.pi/4 for i in range(5)]]
@N('Tamsin','Tamsin')
def _(o):
    hum(o,'sk2','fWhite','fBrown',cuff='leather'); z=o.H['z']; o.at('Torso').lathe('cRed',(0,0,2.1),[(1.5,0),(.5,1.65)],4,sy=.75); o.lathe('cYellow',(0,0,2.45),[(1.2,0),(1.08,.18)],4,sy=.75); hair(o,'hRed',.6,.2); [o.path('hRed',[(s*.6,.3,z+.4),(s*.8,.1,z-.3),(s*.7,-.2,z-1)],.26,.12) for s in(-1,1)]; o.c('leather',(0,0,z+1.15),1.15,.1,1.25,10); o.lathe('leather',(0,0,z+1.25),[(.7,0),(.6,.55),(.35,.5),(0,.45)],8)
    x,y,h=held(o); [o.ring('rope',(x-.05*i,y,h-.4),.45+.04*i,.07,(0,90,0),10) for i in range(3)]; o.j('Bird',(1.05,0,z-.1),'ArmL').el('petB',(1.05,0,z+.25),.24,.36,.3); o.el('petB',(1.05,-.22,z+.6),.2,.2,.2,1); o.beam('pump',(1.05,-.38,z+.6),(1.05,-.6,z+.55),.12,.01); o.leaf('cBlue',(1.05,.25,z+.2),(1.05,.85,z),.25); [o.ball('ink',(1.05+s*.1,-.38,z+.66),.05) for s in(-1,1)]
@N('Dray','Dray')
def _(o):
    hum(o,'fTan','cBlack','chit',lh=2.2,th=2,w=1.6,hd=1.2,al=1.9,cuff='Gold',boots='dark'); z=o.H['z']; o.at('Torso').b('cPurple',(0,-.45,2.3),(1,.2,1.8)); o.b('leather',(0,0,2.1),(1.72,1.06,.25)); [o.b(m,(-.55+i*.37,-.56,2.12),(.2,.12,.2),(0,45,0)) for i,m in enumerate(('Ruby','Emerald','Topaz','Sapphire'))]; o.flat('cBlack',[(-.75,.5,2.2),(.75,.5,2.2),(.6,.7,.8),(.1,.7,1.3),(-.1,.7,1.3),(-.6,.7,.8)],(0,.12,0)); o.at('Head'); o.el('fWhite',(0,-.65,z+.35),.32,.38,.26); o.el('ink',(0,-1.02,z+.42),.1,.05,.07,1); o.b('hWhite',(0,.05,z+1.1),(1.15,1.05,.3)); [o.path('bone',[(s*.45,.1,z+1.2),(s*1,.35,z+1.45),(s*1.25,.3,z+.9),(s*1.05,-.1,z+.6),(s*.85,-.25,z+.85)],.36,.1,7) for s in(-1,1)]; [o.leaf('fTan',(s*.55,.1,z+.75),(s*1.05,.1,z+.4),.3,.1) for s in(-1,1)]; o.ring('Gold',(.3,-.64,z+.65),.22,.05,(90,0,0)); o.leaf('hWhite',(0,-.6,z+.15),(0,-.7,z-.5),.35,.15,(0,1,0))
    x,y,h=held(o); o.beam('steel',(x,y,h-.2),(x,y-.9,h+.4),.1); o.lathe('Ruby',(x,y-1,h+.3),[(0,0),(.22,.25),(.14,.4),(0,.42)],6); x,y,h=held(o,'ArmL'); o.b('dark',(x,y-.3,h-.35),(1,.8,.35)); o.b('Gold',(x,y-.3,h),(1.04,.84,.08))
@N('NamelessGuest','The Nameless Guest')
def _(o):
    hum(o,'ivory','chit','ink',lh=2.6,th=2.1,w=1.4,d=.85,hd=1.15,aw=.4,al=2.2,cuff='petW',face=False,boots='dark'); z=o.H['z']; o.at('Torso').lathe('chit',(0,.05,.5),[(1.05,0),(.8,1.2),(.72,2.3)],8,sy=.8); [o.ball('Gold',(0,-.45,2.9+i*.45),.08) for i in range(4)]; o.b('cRed',(0,-.42,4.35),(.6,.2,.3)); o.at('Head'); o.b('ink',(0,.1,z+.02),(1.2,1,1.2)); o.lathe('ivory',(0,-.45,z+.6),[(.66,0),(.6,.14),(0,.24)],8,(90,0,0)); [o.glow('eyeB','b',(s*.25,-.7,z+.55),(.24,.06,.09)) for s in(-1,1)]; [o.leaf('Gold',(0,-.68,z+.95),(math.cos(a)*.35,-.72,z+.95+math.sin(a)*.35),.16,.05,(0,1,0)) for a in[i*math.pi/2 for i in range(4)]]; o.c('ink',(0,.05,z+1.2),1.25,.1,n=12); o.lathe('ink',(0,.05,z+1.3),[(.6,0),(.55,.7),(0,.72)],9); o.ring('cRed',(0,.05,z+1.4),.6,.08)
    x,y,h=held(o); o.beam('OakD',(x,y,h-.5),(x,y,h+5),.12); o.lathe('cRed',(x,y,h+3.7),[(2.3,0),(1.7,.65),(.8,1.1),(0,1.25),(0,1.05),(.8,.95),(1.7,.5)],8); x,y,h=held(o,'ArmL'); o.b('leather',(x,y,h-1.6),(.8,2,1.4)); [o.b('brass',(x,y+k,h-1.62),(.86,.2,1.45)) for k in(-.6,.6)]; o.ring('dark',(x,y,h-.15),.25,.06,(0,90,0),8)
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
