"""How every creature bites the hook, breaks off the line, and gets reeled in. Three animations each, no two creatures alike.
An animation is a run of beats. A beat is a short list of keys: time 0..1, then
 x side, y up, z away from the player (in body lengths, 0 = mouth on the hook), pitch, yaw, roll (degrees), size, how hard its own joints work, jaw, and how far it has been reeled in (0..1).
The same keys play in the viewer and in Roblox."""
import math
F = dict(x=1, y=2, z=3, pitch=4, yaw=5, roll=6, s=7, g=8, j=9, p=10)
def k(u, **q):
    r = [u, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0]
    for n, v in q.items(): r[F[n]] = v
    return r
class Path(list): pass              # keys along a curve: joined smoothly instead of easing at every key
def path(n, fn): return Path(k(i/n, **fn(i/n)) for i in range(n+1))
S, C, P = math.sin, math.cos, math.pi
# ---- coming in: every one of these ends with the mouth on the hook
IN = dict(
    dart=[k(0, z=3.4, y=-.5, g=1.5), k(.55, z=2.6, y=-.45, g=1), k(.7, z=2.75, y=-.45, g=.4, j=.4), k(1, g=2.4, j=1)],
    circle=path(10, lambda u: dict(x=S(u*2*P)*1.5*(1-u*.55), z=(1-C(u*2*P))*1.1*(1-u*.4)+(1-u)*.5, y=-.5*(1-u), yaw=-360*(1-u), roll=22*S(u*P), g=1.5)),
    rise=[k(0, y=-3, z=.5, pitch=80), k(.45, y=-2.2, z=.5, pitch=84, g=.6), k(.85, y=-.4, z=.25, pitch=66, g=2, j=1), k(1, pitch=0, g=2, j=.8)],
    drop=[k(0, y=3.2, z=1.2, pitch=-60), k(.3, y=3.3, z=1, pitch=-70, g=.5), k(.8, y=.5, z=.3, pitch=-62, g=2, j=1), k(1, g=1.6, j=.7)],
    zigzag=path(12, lambda u: dict(x=S(u*3*P)*1.1*(1-u), z=3.1*(1-u), y=-.4*(1-u), yaw=-46*C(u*3*P)*(1-u), roll=16*C(u*3*P)*(1-u), g=2)),
    creep=[k(0, z=2.2, y=-.3, g=.7), k(.2, z=1.4, y=-.3, g=1.4), k(.36, z=1.42, y=-.3, g=.1), k(.55, z=.7, y=-.2, g=1.4), k(.74, z=.72, y=-.2, g=.1, j=.2), k(.9, z=.35, pitch=-6, g=.4, j=.9), k(1, g=1.5, j=1)],
    leap=[k(0, z=3.4, y=-1.4, pitch=40, g=2), k(.3, z=2.5, y=.5, pitch=46, g=1.6), k(.55, z=1.4, y=1.5, pitch=2, g=1, j=.5), k(.82, z=.35, y=.65, pitch=-50, g=2, j=1), k(1, g=1.5, j=.8)],
    drill=path(8, lambda u: dict(z=3.2*(1-u)**1.4, y=-.35*(1-u), roll=720*u-720, g=2.4, j=u)),
    backin=[k(0, z=2.6, yaw=180, y=-.3), k(.45, z=1.1, yaw=180, y=-.2, g=1.8), k(.6, z=.95, yaw=186, y=-.15, g=.3), k(.82, z=.8, yaw=60, roll=20, g=2.6, j=.6), k(1, g=2, j=1)],
    sneak=[k(0, x=-2.4, z=.9, yaw=-84, y=-.5), k(.4, x=-1.1, z=.7, yaw=-76, y=-.5, g=.8), k(.55, x=-1.05, z=.7, yaw=-70, y=-.5, g=.1), k(.75, x=-.55, z=.6, yaw=-40, y=-.3, j=.7, g=1), k(1, g=2, j=1)],
    loop=path(10, lambda u: dict(z=2.4*(1-u)-S(u*2*P)*.8, y=(1-C(u*2*P))*.95-.3*(1-u), pitch=360*u-360, g=1.6, j=u)),
    drift=[k(0, x=1.5, z=2.2, y=-.9, roll=20, g=.4), k(.35, x=.8, z=1.5, y=-.2, roll=-14, yaw=14, g=.4), k(.7, x=-.35, z=.7, y=-.4, roll=12, yaw=-10, g=.5), k(1, g=.8, j=.6)],
    hopin=path(12, lambda u: dict(z=2.7*(1-u), y=abs(S(u*4*P))*.55*(1.1-u*.6)-.25*(1-u), pitch=24*C(u*8*P)*(1-u), g=1.8, j=u)))
# ---- the bite itself: starts and ends on the hook
BITE = dict(
    chomp=[k(0, j=1, g=2), k(.18, z=.1, pitch=8, j=1.4), k(.34, z=-.07, pitch=-7, j=-1, g=2.4), k(.55, z=.02, j=.6), k(.72, z=-.05, pitch=-4, j=-1), k(1)],
    gulp=[k(0, j=.6), k(.3, pitch=12, y=-.12, j=1.6, s=.96), k(.55, pitch=22, y=.1, j=-1, s=1.1), k(.78, pitch=10, s=1.14, g=.5), k(1)],
    nibble=[k(0)]+[k(.12+i*.26+d, z=z, pitch=q, j=j, g=1.6) for i in range(3) for d, z, q, j in ((0, .08, 4, .9), (.12, -.03, -5, -.8))]+[k(1)],
    slam=[k(0, g=1.5), k(.35, z=.5, y=.35, pitch=26, g=.5, j=1), k(.55, z=-.1, y=-.15, pitch=-30, g=3, j=-1), k(.75, y=.06, pitch=8, g=1.6), k(1)],
    whip=[k(0), k(.28, yaw=-46, z=.2, g=1), k(.52, yaw=62, z=.1, roll=-22, g=4), k(.76, yaw=-24, roll=10, g=3, j=.7), k(1)],
    grab=[k(0, j=.6), k(.25, roll=-24, z=.12, g=2.4), k(.5, roll=94, y=-.1, g=3, j=-1), k(.75, roll=70, y=-.24, g=2, j=-1), k(1)],
    shake=[k(0)]+[k(.1+i*.13, yaw=(-1)**i*(34-i*3), roll=(-1)**i*14, g=3, j=-1) for i in range(6)]+[k(1)],
    slurp=[k(0, j=.8), k(.3, z=.34, s=.94, j=1.7, g=.4), k(.6, z=-.05, s=1.06, j=-1, g=2), k(1)],
    bonk=[k(0), k(.24, z=.36, pitch=-12, g=2), k(.36, z=-.08, pitch=-16, g=.3), k(.55, z=.26, pitch=16, roll=8, g=1), k(.7, z=-.02, pitch=-4, j=1.2), k(.84, j=-1), k(1)],
    pounce=[k(0), k(.28, y=-.22, z=.4, pitch=16, s=.94, g=.4), k(.55, y=.6, z=.14, pitch=-22, g=2.6, j=1.4), k(.78, y=-.18, pitch=-30, j=-1, g=2.4), k(1)],
    spin=path(8, lambda u: dict(yaw=360*u, y=-.16*S(u*P), roll=18*S(u*P), g=1+2*S(u*P), j=1-2*u if u < 1 else 0)),
    clap=[k(0)]+[k(.14+i*.24+d, y=y, s=s_, g=g, j=j) for i in range(3) for d, y, s_, g, j in ((0, .1, 1.05, 4, 1), (.1, -.04, .97, .3, -.9))]+[k(1)],
    peek=[k(0), k(.2, z=.32, yaw=28, roll=12, g=.5), k(.45, z=.32, yaw=-28, roll=-12, g=.5), k(.65, z=.36, g=.2, j=.5), k(.8, z=-.06, g=3, j=-1), k(1)],
    twist=path(8, lambda u: dict(roll=360*u, z=.12*S(u*P), y=-.2*S(u*P), g=1+2.4*S(u*P), j=-S(u*P))))
# ---- fighting the line: starts and ends on the hook
FIGHT = dict(
    thrash=[k(0)]+[k(.1+i*.14, x=(-1)**i*.35, yaw=(-1)**i*52, roll=(-1)**i*-26, y=.08*i, g=4, j=.8) for i in range(6)]+[k(1)],
    headshake=[k(0)]+[k(.08+i*.11, yaw=(-1)**i*30, z=.05*i, g=2.6, j=1) for i in range(8)]+[k(1)],
    tug=[k(0), k(.2, z=.9, y=-.2, g=3), k(.36, z=.35, g=1), k(.56, z=1.15, y=-.3, g=3.4), k(.72, z=.5, g=1), k(.86, z=.9, y=-.3, g=3), k(1)],
    barrel=path(8, lambda u: dict(roll=720*u, y=-.35*S(u*P), z=.3*S(u*P), g=3)),
    slap=[k(0), k(.2, y=.25, pitch=-52, g=2), k(.38, y=.05, pitch=-20, g=5), k(.58, y=.3, pitch=-58, g=2), k(.78, y=.05, pitch=-18, g=5), k(1)],
    playdead=[k(0), k(.2, roll=90, y=.1, g=.3), k(.36, roll=176, y=.16, g=0), k(.74, roll=182, y=.12, g=0), k(.84, roll=178, y=.2, g=3), k(1, g=3)],
    buck=[k(0)]+[k(.1+i*.21+d, y=y, pitch=q, g=3) for i in range(4) for d, y, q in ((0, .42, 38), (.1, -.06, -28))]+[k(1)],
    glare=[k(0), k(.2, z=.2, g=.4), k(.45, z=.16, pitch=8, s=1.05, g=.1), k(.62, z=.22, pitch=10, s=1.08, g=.1, j=.3), k(.8, z=-.12, pitch=-6, s=1.12, g=4, j=1.7), k(1, g=2, j=1)],
    puff=[k(0), k(.25, s=.9, g=.6), k(.45, s=1.28, y=.2, g=2), k(.6, s=1.2, y=.24, roll=16), k(.75, s=1.34, y=.3, roll=-16, g=3), k(1, s=1)],
    whirl=path(10, lambda u: dict(x=.6*S(u*4*P), z=.6*(1-C(u*4*P)), yaw=-720*u, roll=26*S(u*P), y=-.2*S(u*P), g=2.6)),
    stomp=[k(0)]+[k(.12+i*.24+d, x=(-1)**i*x, y=y, roll=(-1)**i*r, g=g) for i in range(3) for d, x, y, r, g in ((0, .3, .34, 20, 3), (.1, .3, -.12, 6, .6))]+[k(1)],
    chew=[k(0)]+[k(.1+i*.15, pitch=(-1)**i*9, z=.12, yaw=i*5-12, g=1.6, j=(-1)**i*1.3) for i in range(6)]+[k(1)])
# ---- getting away
OUT = dict(
    bolt=[k(0), k(.16, z=-.2, pitch=6, g=.6), k(.4, z=.7, yaw=170, g=4), k(1, z=7, yaw=180, y=-1, g=4)],
    dive=[k(0), k(.22, y=.3, pitch=20, g=2), k(.45, y=.1, pitch=-70, g=3), k(1, y=-4.5, z=.8, pitch=-88, g=3)],
    skyleap=[k(0), k(.16, y=-.6, pitch=40, g=1), k(.45, y=2.3, z=1.2, pitch=60, yaw=60, g=3), k(.68, y=2, z=2.6, pitch=-30, yaw=150, g=1.6), k(1, y=-2.6, z=4, pitch=-80, yaw=180, g=3)],
    corkscrew=path(10, lambda u: dict(z=6*u*u, y=-1.6*u, x=.7*S(u*4*P)*u, yaw=180*min(1, u*3), roll=900*u, g=3)),
    backflip=[k(0), k(.2, y=.5, pitch=60, g=2), k(.42, y=1.6, z=.7, pitch=180, g=2), k(.62, y=.7, z=1.6, pitch=290, g=2), k(1, y=-3, z=3.4, pitch=280, g=3)],
    moonwalk=[k(0)]+[k(.12+i*.16, z=.35+i*.62, y=.05*(i % 2), roll=(-1)**i*8, g=2.4) for i in range(4)]+[k(.8, z=2.6, pitch=14, g=.4), k(1, z=3, y=-3, pitch=30)],
    sink=[k(0), k(.3, y=-.2, roll=8, g=.4), k(.6, y=-1, roll=-10, g=.3), k(1, y=-3.6, roll=6, pitch=10, g=.3)],
    skip=path(14, lambda u: dict(z=6.5*u, y=abs(S(u*4*P))*1.0*(1-u*.4)-u**8*2, yaw=180*min(1, u*4), pitch=26*C(u*8*P), g=2.4)),
    spiral=path(12, lambda u: dict(x=S(u*5*P)*1.1*(1-u*.4), z=(1-C(u*5*P))*.8+u, y=-4*u*u, yaw=-900*u, pitch=-24*u, g=2)),
    rocket=[k(0), k(.24, y=-.7, pitch=70, g=1, s=.95), k(.4, y=-.6, pitch=86, g=4, s=.95), k(1, y=9, z=1.4, pitch=92, roll=360, g=4)],
    vanish=[k(0), k(.3, y=.2, s=1.1, g=.4), k(.45, y=.3, yaw=90, s=.8), k(.6, y=.3, yaw=300, s=.9), k(1, y=.7, yaw=900, s=.02)],
    farewell=[k(0), k(.2, z=.6, y=.2, yaw=70, g=4), k(.42, z=.7, y=.25, yaw=70, roll=14, g=5), k(.58, z=.8, y=.2, yaw=150, g=2), k(1, z=5, y=-2.4, yaw=180, pitch=-24, g=3)],
    tailwalk=path(12, lambda u: dict(z=4.8*u, y=.75*S(min(1, u*2.5)*P/2)-max(0, u-.8)*16, pitch=74-150*max(0, u-.8)*4, yaw=30*S(u*6*P), g=4)),
    plunge=[k(0), k(.24, y=1.2, pitch=34, g=2), k(.44, y=1.5, pitch=-10, roll=90, g=1), k(.62, y=.2, z=.4, roll=172, g=1), k(1, y=-4, z=.9, roll=180, pitch=-30, g=2)])
# ---- being reeled in: p goes from 0 (out at the hook) to 1 (up at the player)
REEL = dict(
    arc=[k(0, g=2), k(.2, y=-.2, pitch=30, p=.04, g=3), k(.55, y=1.3, pitch=10, p=.5, g=1.6), k(.85, y=.5, pitch=-30, p=.93), k(1, p=1)],
    skim=path(14, lambda u: dict(y=abs(S(u*5*P))*.55*(1-u), pitch=18*C(u*10*P)*(1-u), p=u, g=1.8)),
    drag=[k(0), k(.18, z=.4, p=.1, g=3), k(.32, z=.1, p=.28, g=1), k(.5, z=.5, x=.2, yaw=14, p=.42, g=3), k(.68, z=.1, p=.7, g=1), k(.84, z=.3, x=-.2, yaw=-14, p=.82, g=3), k(1, p=1)],
    spinner=path(12, lambda u: dict(roll=1080*u, y=.5*S(u*P), p=u*u*(3-2*u), g=.6)),
    flop=path(14, lambda u: dict(y=abs(S(u*4*P))*.5*(1-u*.5)*(u < 1), roll=70*S(u*8*P)*(1-u), yaw=30*S(u*4*P)*(1-u), p=u, g=3.4)),
    somersault=path(12, lambda u: dict(pitch=720*u, y=1.2*S(u*P), p=u*u*(3-2*u), g=1)),
    surf=[k(0), k(.2, y=.3, pitch=16, p=.08), k(.4, x=.7, y=.35, roll=-22, yaw=-20, pitch=12, p=.34, g=.6), k(.65, x=-.7, y=.35, roll=22, yaw=20, pitch=12, p=.66, g=.6), k(.88, y=.2, pitch=10, p=.94), k(1, p=1)],
    zigreel=path(14, lambda u: dict(x=.9*S(u*5*P)*(1-u), yaw=-40*C(u*5*P)*(1-u)*min(1, u*6), roll=20*C(u*5*P)*(1-u)*min(1, u*6), p=u, g=2.4)),
    pop=[k(0), k(.22, y=-.7, p=.02, pitch=60, g=1), k(.42, y=2.2, p=.3, pitch=80, g=3), k(.66, y=2.1, p=.78, pitch=190, g=1), k(.86, y=.4, p=1, pitch=350), k(1, p=1, pitch=360)],
    heavy=[k(0), k(.2, p=.12, pitch=10, g=.6), k(.3, p=.12, y=-.1), k(.5, p=.42, pitch=12, g=.6), k(.6, p=.42, y=-.1), k(.82, p=.86, pitch=12, g=.6), k(.9, p=.87), k(1, p=1)],
    glide=[k(0), k(.3, y=.7, p=.18, roll=14, g=.5), k(.6, y=.95, p=.58, roll=-14, g=.4), k(.85, y=.5, p=.92, roll=6, g=.5), k(1, p=1)],
    tumble=path(12, lambda u: dict(pitch=360*u, roll=-720*u, yaw=20*S(u*4*P), y=.8*S(u*P), p=u, g=1.4)),
    backward=[k(0), k(.16, yaw=100, z=.3, g=4), k(.3, yaw=180, z=.5, p=.1, g=4), k(.8, yaw=180, z=.3, p=.86, g=4), k(.92, yaw=60, p=.97, g=1), k(1, p=1)])
# ---- showing off once caught
SHOW = dict(
    bow=[k(0), k(.3, pitch=-34, y=.05, g=.4), k(.6, pitch=-36, y=.05, g=.2), k(1)],
    dance=[k(0)]+[k(.1+i*.16, x=(-1)**i*.16, roll=(-1)**i*18, y=.08*(i % 2), g=2.4) for i in range(5)]+[k(1)],
    flex=[k(0), k(.2, s=1.07, pitch=10, g=4), k(.42, s=1, g=.4), k(.62, s=1.1, pitch=12, yaw=20, g=4), k(.85, s=1.1, pitch=12, yaw=20, g=.2), k(1)],
    roar=[k(0), k(.2, z=.12, pitch=-10, s=.96, j=-1, g=.3), k(.4, z=-.1, pitch=16, s=1.1, j=1.8, g=4), k(.75, z=-.08, pitch=14, s=1.1, j=1.8, g=4), k(1)],
    twirl=path(8, lambda u: dict(yaw=360*u, y=.14*S(u*P), g=1.6)),
    hop=path(12, lambda u: dict(y=abs(S(u*3*P))*.34, pitch=8*C(u*6*P)*S(u*P), g=2)),
    wave=[k(0), k(.15, roll=14, g=5), k(.8, roll=14, yaw=8, g=5), k(1)],
    shiver=[k(0)]+[k(.06+i*.09, x=(-1)**i*.035, roll=(-1)**i*4, g=3) for i in range(10)]+[k(1)],
    wiggle=[k(0)]+[k(.1+i*.13, yaw=(-1)**i*22, g=3.6) for i in range(6)]+[k(1)],
    strut=[k(0), k(.2, yaw=-34, x=-.12, y=.06, g=2.4), k(.4, yaw=-34, x=-.12, g=.6), k(.6, yaw=34, x=.12, y=.06, g=2.4), k(.8, yaw=34, x=.12, g=.6), k(1)],
    slambam=[k(0), k(.3, y=.5, pitch=16, g=.6), k(.46, y=-.06, pitch=-8, g=5), k(.6, y=.05, g=1), k(1)],
    nap=[k(0), k(.3, roll=80, y=-.05, g=.3), k(.6, roll=84, s=1.03, g=.1), k(.78, roll=84, g=.1), k(1)],
    salute=[k(0), k(.24, pitch=30, y=.12, g=.6), k(.42, pitch=26, y=.1, g=4), k(.72, pitch=30, y=.12, g=.4), k(1)],
    chatter=[k(0)]+[k(.08+i*.1, j=(-1)**i*1.2, pitch=(-1)**i*3, g=2) for i in range(8)]+[k(1)])
SETS = [('bite', (IN, BITE)), ('escape', (FIGHT, OUT)), ('land', (REEL, SHOW))]
SEC = dict(bite=(1.5, .8), escape=(1.1, 1.3), land=(1.7, 1.3))                 # seconds per beat for a one-metre fish; giants take longer
# creature: bite / break off / reeled in. Secrets and legendaries get extra beats.
MOVES = {q.split(':')[0]: [w.split() for w in q.split(':')[1].split('/')] for q in '''
Shrimp: hopin nibble / slap moonwalk / skim shiver
Sardine: zigzag chomp / headshake bolt / zigreel wiggle
HermitCrab: creep peek / playdead sink / drag nap
Pufferfish: drift gulp / puff vanish / pop shiver
Seagull: drop bonk / buck rocket / glide wave
Stingray: sneak slurp / whirl sink / glide twirl
SeaTurtle: drift nibble / tug dive / surf bow
Barracuda: dart shake / thrash bolt / skim chatter
SandShark: rise chomp / barrel dive / arc roar
BuffCrab: creep grab clap / stomp glare skyleap / heavy flex flex
SandcastleKing: rise slam roar / stomp chew plunge / heavy slambam roar
Clownfish: loop peek / whirl farewell / flop dance
Seahorse: drift peek / buck plunge / surf salute
Starfish: drill clap / whirl skip / spinner dance
Parrotfish: circle chomp / chew bolt / zigreel chatter
Lionfish: sneak bonk / glare farewell / glide flex
MorayEel: backin grab / barrel spiral / drag chatter
Octopus: drop grab / puff moonwalk / tumble wave
ReefShark: circle shake / headshake dive / arc strut
GiantClam: hopin clap / glare sink / heavy chatter
Hammerhead: zigzag bonk whip / thrash slap bolt / drag slambam strut
LivingReef: rise gulp spin / puff stomp sink / heavy twirl bow
KelpBass: leap gulp / headshake skyleap / flop wiggle
SeaSnail: creep slurp / playdead moonwalk / heavy nap
Urchin: drill twist / whirl plunge / spinner shiver
Otter: loop grab / playdead farewell / surf wave
Garibaldi: dart bonk / headshake skip / zigreel strut
LeopardShark: sneak chomp / thrash spiral / skim roar
Seal: loop bonk / slap farewell / tumble salute
SeaLion: leap slam / buck tailwalk / pop roar
GiantSeaBass: drift slurp / chew dive / heavy nap bow
GreatWhite: dart chomp shake / thrash barrel skyleap / arc roar slambam
KelpDragon: loop twist roar / whirl glare spiral / glide twirl roar
Tuna: dart gulp / tug corkscrew / skim wiggle
Squid: backin slurp / puff bolt / backward dance
Mackerel: zigzag nibble / thrash skip / flop shiver
Swordfish: drill bonk / headshake tailwalk / arc salute
Dolphin: leap spin / slap backflip / somersault hop
Marlin: leap whip / thrash tailwalk / skim flex
MantaRay: loop slurp / barrel backflip / glide bow
Orca: rise pounce / slap plunge / pop chatter
GiantSquid: backin grab gulp / whirl dive / backward twirl
BlueWhale: rise gulp slam / tug slap sink / heavy bow wave
Megalodon: rise chomp shake / glare thrash plunge / arc roar flex
Bonefish: hopin chomp / chew vanish / tumble chatter
BarnacleCrab: creep clap / stomp moonwalk / drag slambam
RustyPiranha: dart nibble / chew skip / flop chatter
AnchorEel: drop twist / tug sink / heavy wiggle
CannonCrab: backin bonk / stomp rocket / pop slambam
TreasureMimic: hopin gulp / chew backflip / somersault chatter
GhostShark: drift chomp / glare vanish / glide shiver
SkeletonWhale: rise shake / barrel sink / drag bow
PirateOctopus: sneak whip / glare moonwalk / tumble strut
GhostKraken: rise grab spin / whirl puff vanish / backward flex wave
TheLivingShip: circle slam chomp / tug stomp plunge / surf salute roar
IceCod: loop chomp / playdead dive / skim nap
Penguin: leap peek / slap tailwalk / backward wave
SnowCrab: creep nibble / stomp skip / spinner strut
Narwhal: drill peek / tug plunge / arc bow
Walrus: hopin slam / slap sink / flop nap
PolarBear: leap pounce / stomp farewell / drag shiver
IcicleShark: dart twist / headshake corkscrew / spinner roar
YetiCrab: hopin pounce / buck moonwalk / heavy dance
FrostOrca: leap chomp / thrash backflip / somersault salute
MammothWhale: creep slurp slam / stomp buck dive / heavy wave roar
IcebergTitan: rise slam clap / glare puff sink / heavy flex slambam
ThreeEyedFish: circle peek / headshake farewell / zigreel hop
SludgeEel: sneak slurp gulp / barrel moonwalk / drag wiggle
BarrelCrab: drill bonk clap / barrel skip / tumble dance
GlowJelly: drift clap / puff spiral / glide dance
MutantFrog: leap slurp / buck skyleap / pop hop
TwoHeadedShark: zigzag shake / thrash corkscrew / drag roar
AcidRay: circle slurp / whirl backflip / surf twirl
SlimeWhale: drift gulp chomp / puff sink / flop slambam
ReactorTurtle: backin slam / glare rocket / spinner flex
HydraShark: circle chomp nibble shake / thrash headshake chew plunge / drag chatter roar
PatientZero: sneak grab gulp / puff whirl vanish / backward dance roar
EmberFish: dart spin / whirl bolt / somersault wiggle
CoalCrab: hopin grab / stomp dive / drag flex
AshEel: zigzag twist / chew spiral / zigreel nap
LavaJelly: drop clap / puff rocket / glide hop
MagmaRay: circle twist / barrel corkscrew / surf strut
ObsidianTurtle: creep slam / playdead plunge / heavy strut
FlameShark: drill chomp / buck bolt / tumble roar
VolcanoCrab: creep pounce / glare skyleap / heavy hop
InfernoWhale: rise whip / thrash rocket / pop bow
MagmaLeviathan: loop shake spin / whirl thrash spiral / zigreel roar twirl
CoreEater: rise pounce chomp / glare stomp rocket / heavy roar roar
MarbleFish: circle bonk / playdead tug bolt / spinner bow
CoinCrab: drill nibble / whirl moonwalk / spinner twirl
TempleEel: backin whip / headshake spiral / zigreel salute
TridentFish: dart whip / tug skyleap / arc twirl
RoyalSeahorse: drift bow2 / buck farewell / surf bow strut
StatueShark: drop slam / playdead bolt / drag flex bow
GoldenTurtle: circle gulp / puff skyleap / spinner salute
Siren: loop clap / glare spiral / glide wave twirl
MinotaurCrab: dart slam / stomp bolt / somersault roar
TempleColossus: rise clap slam / stomp slap plunge / heavy salute strut
TheDrownedGod: circle grab roar / glare whirl dive / glide bow flex
StarFry: hopin spin / whirl rocket / somersault dance
MoonCrab: drop peek / slap skyleap / pop strut
CometEel: dart grab / tug rocket / skim twirl
UFOJelly: drop slurp / whirl vanish / glide chatter
AstroSeal: drift spin / playdead rocket / tumble hop
NebulaRay: loop twist / barrel tug spiral / surf shiver
MeteorShark: drop chomp / thrash dive / arc slambam
SaturnWhale: circle spin / whirl dive2 / spinner hop
BlackHoleAngler: creep gulp / puff corkscrew / pop shiver nap
GalaxyKraken: drop grab spin / puff thrash vanish / tumble twirl flex
PlanetEater: rise gulp chomp roar / glare chew slap plunge / arc roar flex slambam
'''.strip().split('\n')}
FIX = dict(bow2=('bite', [k(0), k(.3, pitch=-34, z=.2, g=.4), k(.55, pitch=-34, z=.2, g=.3), k(.75, j=1, g=1.4), k(.88, j=-1), k(1)]), dive2=('escape', [k(0), k(.3, y=.8, roll=180, g=1), k(.5, y=.6, roll=360, pitch=-60, g=2), k(1, y=-4.5, roll=360, z=1, pitch=-86, g=2)]))
BITE['bow2'] = FIX['bow2'][1]; OUT['dive2'] = FIX['dive2'][1]
ALLB = {}
for d in (IN, BITE, FIGHT, OUT, REEL, SHOW):
    for n, v in d.items(): assert n not in ALLB, n; ALLB[n] = dict(smooth=isinstance(v, Path), keys=[[round(float(x), 3)+0. for x in q] for q in v])
def timing(name, length):
    """[[beat, seconds, strength]] for bite, escape and land. Big creatures move slower and a little less far."""
    big = min(1.7, max(.85, .62+math.log10(max(length, 5))*.45)); far = min(1.1, max(.62, 1.42-math.log10(max(length, 5))*.42)); out = {}
    for (act, sets), beats in zip(SETS, MOVES[name]):
        first, rest = SEC[act]; out[act] = [[b, round((first if (b in sets[0] and act != 'escape') else SEC['escape'][1] if b in OUT else rest if act != 'escape' else first)*big, 2), round(far, 2)] for b in beats]
        assert beats[0] in sets[0] and all(b in ALLB for b in beats), (name, act, beats)
    assert [b[0] in OUT for b in out['escape']] == [False]*(len(out['escape'])-1)+[True], name; return out
def check(names):
    assert set(names) == set(MOVES), (set(names) ^ set(MOVES))
    for i, (act, _) in enumerate(SETS): seen = {}; [seen.setdefault(tuple(v[i]), []).append(n) for n, v in MOVES.items()]; dup = [v for v in seen.values() if len(v) > 1]; assert not dup, (act, dup)
for d in (BITE, FIGHT, OUT, REEL, SHOW):
    for n in d: ALLB[n]['keys'][0][1:8] = [0, 0, 0, 0, 0, 0, 1]      # always start on the hook, whatever the curve says
def joins():
    """every beat must hand over to the next one in the same pose, or the creature would jump"""
    rest = [0]*9; full = lambda q: [q[1], q[2], q[3], q[4] % 360, q[5] % 360, q[6] % 360, q[7]-1]
    near = lambda a: all(min(abs(x), 360-abs(x) if 2 < i < 6 else 9e9) < .011 for i, x in enumerate(a))
    for d in (IN, BITE, FIGHT, REEL, SHOW):
        for n in d: assert near(full(ALLB[n]['keys'][-1])), (n, 'end', ALLB[n]['keys'][-1])
    for d in (BITE, FIGHT, OUT, REEL, SHOW):
        for n in d: a = full(ALLB[n]['keys'][0]); assert near(a), (n, 'start', a)
    for n in REEL: assert ALLB[n]['keys'][-1][10] == 1, n
    for b in ALLB.values(): assert b['keys'][0][0] == 0 and b['keys'][-1][0] == 1 and all(p[0] < q[0] for p, q in zip(b['keys'], b['keys'][1:]))
joins()
if __name__ == '__main__':
    for i, (act, _) in enumerate(SETS):
        seen = {}; [seen.setdefault(tuple(v[i]), []).append(n) for n, v in MOVES.items()]; print(act, len(seen), 'different;', 'shared:', [(k_, v) for k_, v in seen.items() if len(v) > 1])
    print(len(MOVES), len(ALLB), 'beats')
