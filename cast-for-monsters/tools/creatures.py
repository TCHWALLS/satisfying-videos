"""The ten launch creatures: one common and one headliner for zones 1-5."""
from kit import *
sin, cos, pi = math.sin, math.cos, math.pi

def pol(r, deg, z=0): return V(r*cos(math.radians(deg)), r*sin(math.radians(deg)), z)

def swim_rig(m, z1, z2, a1=9, a2=16, f=1.0, y=0):
    m.joint('Tail1', (0, y, z1), amp=a1, freq=f, phase=0)
    m.joint('Tail2', (0, y, z2), amp=a2, freq=f, phase=-.9, parent='Tail1')
    return lambda z: 'Body' if z < z1 else ('Tail1' if z < z2 else 'Tail2')

# ---------------------------------------------------------------- 1 SHALLOWS
def shrimp():
    m = Model('Shrimp', 3)
    P = curve([(0, .1, -2.3), (0, .55, -1.3), (0, .85, -.2), (0, .55, .9), (0, -.3, 1.55), (0, -1.2, 1.35)])
    L = Loft(P, [(0, .22), (.12, .6), (.35, .82), (.6, .7), (.85, .42), (1, .26)], [(0, .22), (.12, .62), (.35, .92), (.6, .78), (.85, .46), (1, .26)], transport=True)
    m.joint('Tail1', P(.6)+V(0, -.5, 0), (1, 0, 0), 9, 1.4); m.joint('Tail2', P(.86), (1, 0, 0), 14, 1.4, -.8, 'Tail1')
    part = lambda u: 'Body' if u < .6 else 'Tail1' if u < .86 else 'Tail2'
    def col(u, a, p):
        if a < -35 or a > 215: return '#ffd9b8'
        if u > .42 and (u*9) % 1 > .62: return '#fff0dc'
        return mix('#ff7a45', '#ff4f3d', (a-0)/90 if a < 90 else (180-a)/90)
    m.loft(L, .2, col, part=part)
    for i in range(6):                                  # overlapping shell plates
        u = .42+i*.088
        for a in range(-20, 201, 20):
            p, n, t, _ = L.at(u, a)
            m.add(p+n*.05+t*.05, np.column_stack([np.cross(n, norm(t+n*.35)), norm(np.cross(norm(t+n*.35), np.cross(n, norm(t+n*.35)))), norm(t+n*.35)]),
                  (.36, .1, .3), '#ff5a3c' if i % 2 else '#ff8a55', part=part(u))
    m.spike((0, .75, -1.95), (0, .32, -1), 1.5, .28, .22, '#ff4f3d')     # rostrum
    for i in range(4): m.spike((0, .92+i*.09, -2.1-i*.27), (0, 1, .5), .3, .14, .1, '#ffd9b8')
    def side():
        m.rod([(.4, .55, -1.9), (.75, .85, -2.15)], .1, .1, 2, '#ff7a45')
        m.eye((.78, .92, -2.2), (.75, .15, -.65), .36, '#3a2415', k=7, pupil=.55)
        A = m.joint('AntL', (.25, .3, -2.2), (1, 0, .3), 10, .8)
        m.rod([(.25, .35, -2.2), (.7, 1.5, -3.6), (1.3, 1.9, -2.2), (1.7, 1.2, .2), (2.0, 1.4, 1.8)], .07, .035, 26, lambda t: '#ff4f3d' if int(t*26) % 4 else '#fff0dc', part=A)
        m.rod([(.2, .2, -2.25), (.5, .6, -3.3), (.9, .2, -4.0)], .055, .03, 9, '#ff8a55', part=A)
        for i in range(5):
            z = -1.35+i*.42; y = .1-.02*i; n = m.joint(f'LegL{i}', (.45, y, z), (0, 0, 1), 10, 1.6, i*1.2)
            m.rod([(.45, y, z), (.85, y-.55, z-.1), (.7, y-1.35, z-.25)], .085, .045, 5, '#ffb48a', part=n)
        for i in range(3):
            p = P(.62+i*.1); m.sheet([p+V(.25, -.45, -.15), p+V(.3, -.45, .1)], [p+V(.4, -1.05, -.2), p+V(.4, -1.0, .15)], 2, 3, .07, '#ffc9a0', part='Tail1')
        for ang, ln in ((14, 1.15), (48, 1.05)):       # tail fan
            r = V(sin(math.radians(ang)), -.75, -.55); r = norm(r); c = P(1)
            w = norm(np.cross(r, [0, .6, -.8]))
            m.sheet([c-w*.12, c+w*.12], [c+r*ln-w*.34, c+r*ln+w*.34], 4, 6, .1, lambda u, v: '#fff0dc' if v > .82 else mix('#ff5a3c', '#ff9a62', v), part='Tail2')
    m.mirror(side)
    return m

def buff_crab():
    m = Model('BuffCrab', 5)
    R1, R2, OR, CR = '#d8232f', '#a3142a', '#ff6a3a', '#ffe3bd'
    # torso (upright, V-shaped) -------------------------------------------------
    T = Loft([(0, 1.6, .2), (0, 3.6, .1), (0, 6.2, .1), (0, 7.6, .25)], [(0, 1.7), (.3, 2.1), (.72, 3.7), (.92, 3.0), (1, 1.5)],
             [(0, 1.2), (.3, 1.5), (.72, 2.1), (.92, 1.7), (1, .9)], e=2.5, up=(0, 0, -1))
    m.loft(T, .42, lambda u, a, p: mix(CR, '#f2b98a', abs(p[0])/2.6) if 55 < a < 125 and u < .9 else mix(R2, R1, u+.25))
    # carapace shell on the back
    m.ball((0, 5.6, 1.5), (4.5, 3.2, 1.9), .5, lambda u, a, p: None if p[2] < .7 else mix(R1, R2, (p[2]-1)/2.4) if (int(p[0]*1.1+20)+int(p[1]*1.1)) % 5 else OR)
    for i in range(13):
        a = math.radians(-10+i*200/12); d = V(cos(a), sin(a), .35)
        m.spike((4.2*cos(a), 5.6+2.9*sin(a), 1.35), d, 1.35 if i % 2 else 1.9, .75, .6, CR if i % 2 else '#ffc48a')
    # pecs + abs
    for sx in (-1, 1):
        for i in range(5):
            for q in range(4):
                x, y = (i+.5)/5, (q+.5)/4
                m.box((sx*(.12+x*2.1), 5.15+y*1.45, -1.95-.55*sin(pi*y)*sin(pi*min(1, x*.8+.25))), (.45, .4, .7), mix('#ffd9a8', '#f09a66', abs(y-.6)*.9+(x > .85)*.3), yaw=-sx*x*24, pitch=(y-.5)*28)
        for r in range(3):
            for i in range(2):
                for q in range(2):
                    m.box((sx*(.27+i*.42), 2.55+r*.82+q*.36, -1.62-r*.12), (.42, .36, .5), '#ffd9a8' if q else '#f3ac78', yaw=-sx*i*14)
        m.box((0, 5, -1.6), (.12, 3.2, .3), '#b8543c')
    # face ----------------------------------------------------------------------
    m.ball((0, 7.45, -.75), (2.0, 1.25, 1.5), .4, lambda u, a, p: mix(R1, OR, (p[1]-7)/3))
    m.box((0, 7.2, -2.05), (2.5, 1.0, .6), '#4a0d18')
    for i in range(8):
        m.box((-1.05+i*.3, 7.42-.02*(i-3.5)**2*.4, -2.4), (.28, .4, .22), '#fffbe8', j=.03); m.box((-1.05+i*.3, 6.98+.012*(i-3.5)**2, -2.36), (.28, .38, .22), '#fff3d0', j=.03)
    for i in range(7):
        t = (i-3)/3; m.box((t*1.3, 7.78-.12*t*t, -2.35), (.5, .3, .5), OR, roll=-t*14); m.box((t*1.3, 6.66+.16*t*t, -2.3), (.5, .34, .55), OR, roll=t*14)
    # gold chain
    for i in range(17):
        t = (i-8)/8; m.box((t*1.9, 6.35-1.15*(1-t*t), -3.05-.3*(1-t*t)+abs(t)*.7), (.42, .42, .36), '#ffc928' if i % 2 else '#ffe27a', roll=t*45)
    for i in range(5):
        for q in range(5):
            if math.hypot(i-2, q-2) < 2.4: m.box(((i-2)*.36, 4.75+(q-2)*.36, -3.4), (.37, .37, .35), '#fff0a0' if (i-2)**2+(q-2)**2 < 2 else '#ffb81c')
    def side():
        # eyes on stalks
        E = m.joint('EyeL', (.8, 7.7, -.9), (0, 0, 1), 5, .7)
        m.loft(Loft([(.75, 7.5, -.9), (.95, 8.4, -1.0), (1.05, 9.1, -1.05)], [(0, .42), (1, .5)]), .28, R1, part=E)
        m.ball((1.05, 9.35, -.95), .68, .28, R1, part=E)
        m.eye((1.05, 9.35, -1.45), (.12, 0, -1), .66, '#ffb400', k=9, pupil=.36, part=E, brow=R2, angry=28)
        # arm: shoulder, biceps, forearm, claw pressing the barbell
        A = m.joint('ArmL', (3.3, 6.6, 0), (1, 0, 0), 4, .6)
        def ac(u, a, p): return mix(R1, OR, max(0, sin(u*pi))*.5) if (u*7) % 1 > .12 else R2
        m.ball((3.75, 6.7, 0), (1.35, 1.3, 1.3), .38, lambda u, a, p: mix(R1, OR, (p[1]-6)/3), part=A)
        m.loft(Loft([(3.9, 6.6, 0), (5.2, 6.35, -.1), (6.5, 6.7, -.1)], [(0, .9), (.5, 1.25), (1, .75)], [(0, .9), (.45, 1.6), (1, .75)]), .36, ac, part=A)
        for i in range(5): m.box((4.7+i*.3, 7.9-abs(i-2)*.08, -.1), (.3, .3, .5), OR, part=A)
        F = m.joint('ForeL', (6.5, 6.7, -.1), (1, 0, 0), 3, .6, .5, 'ArmL')
        m.loft(Loft([(6.45, 6.5, -.1), (6.75, 8.0, -.1), (6.2, 9.5, -.1)], [(0, .8), (.4, 1.2), (1, .7)]), .36, ac, part=F)
        for i in range(4): m.spike((7.6-.12*i, 7.2+i*.6, -.1), (1, .35, 0), .8, .5, .4, CR, part=F)
        # claw: palm + two pincers wrapping the bar
        m.ball((6.05, 10.2, -.1), (1.25, 1.1, .95), .36, lambda u, a, p: mix(R1, OR, (p[1]-9.6)/2), part=F)
        for path, r in (([(6.9, 10.5, -.1), (7.75, 11.9, -.1), (6.9, 13.3, -.1), (6.1, 13.6, -.1)], .72), ([(5.3, 10.6, -.1), (4.55, 11.7, -.1), (5.0, 12.9, -.1), (5.7, 13.3, -.1)], .55)):
            C = Loft(path, [(0, r), (.55, r*.95), (1, .12)])
            m.loft(C, .32, lambda u, a, p: mix(R1, CR, (u-.55)*2.4), part=F)
            for i in range(4):
                p = C.P(.35+i*.17); m.spike(p, V(6.1, 12, -.1)-p, r*1.25, .3, .3, '#fff6dd', part=F)
        # legs
        for i, (z, sp) in enumerate(((-1.0, .85), (.1, 1.1), (1.2, 1.05))):
            n = m.joint(f'LegL{i}', (1.4, 2.4, z*.7), (0, 0, 1), 4, 1.2, i*2)
            m.loft(Loft([(1.2, 2.4, z*.7), (3.2*sp, 3.5, z*1.7), (4.2*sp, 2.2, z*2.2)], [(0, .55), (.5, .62), (1, .4)]), .32, ac, part=n)
            m.loft(Loft([(4.15*sp, 2.4, z*2.2), (4.7*sp, 1.1, z*2.5), (4.5*sp, 0, z*2.6)], [(0, .46), (.5, .36), (1, .08)]), .28, lambda u, a, p: mix(R2, CR, (u-.4)*2), part=n)
        # sweatbands
        for a in range(0, 360, 24):
            d = V(cos(math.radians(a)), .0, sin(math.radians(a))); m.box(V(6.45, 9.1, -.1)+d*.9, (.36, .5, .36), '#ffffff' if a % 48 else '#27b4e8', yaw=-a, part=F)
        # barbell: half log + boulder plate (mirrored to the other side)
        m.loft(Loft([(0, 12, -.1), (4.5, 12, -.1), (9.2, 12, -.1)], [(0, .42), (1, .42)]), .34, lambda u, a, p: '#8a5a2e' if (u*14) % 1 > .2 else '#6b4120', part=F)
        for x, r in ((8.4, 2.5), (9.7, 1.9)):
            m.loft(Loft([(x-.55, 12, -.1), (x, 12, -.1), (x+.55, 12, -.1)], [(0, r*.75), (.2, r), (.8, r), (1, r*.4)]), .5,
                   lambda u, a, p: '#58b04a' if p[1] > 12.6+m.rnd.random()*1.2 and m.rnd.random() < .6 else mix('#8b93a3', '#5e6675', m.rnd.random()), part=F)
    m.mirror(side)
    # seaweed headband with trailing tails
    for i in range(15):
        a = math.radians(i*24); m.box((1.55*cos(a), 7.85, -.35+1.15*sin(a)), (.62, .42, .3), '#2fae5a' if i % 2 else '#57d873', yaw=90-i*24)
    for k in range(2): m.rod([(.3-k*.6, 7.8, .8), (.9-k*1.8, 7.7, 2.4), (1.5-k*3, 6.6, 3.6)], .22, .1, 9, '#2fae5a')
    return m

# ---------------------------------------------------------------- generic fish
def fish(name, seed, L, col, s, tail, dorsal=None, anal=None, pect=None, eye=None, zspan=None, joints=(.45, .78), mouth=None, thick=.14):
    m = Model(name, seed); z = lambda u: L.P(u)[2]
    part = swim_rig(m, z(joints[0]), z(joints[1])); pu = lambda u: part(z(u))
    m.loft(L, s, col, part=pu)
    for f in (dorsal, anal, tail):
        if f:
            for q in f:
                P, T, nu, nv, c = q[:5]; f0 = curve(P); 
                b = len(m.B); m.sheet(P, T, nu, nv, q[5] if len(q) > 5 else thick, c)
                for i in range(b, len(m.B)): m.B[i] = (*m.B[i][:7], part(m.B[i][0][2]))
    def side():
        if pect:
            piv, P, T, nu, nv, c = pect; n = m.joint('FinL', piv, (0, .3, 1), 20, 1.2)
            m.sheet(P, T, nu, nv, thick, c, part=n)
        if eye: m.eye(**eye)
    m.mirror(side)
    return m

# ---------------------------------------------------------------- 2 CORAL REEF
def clownfish():
    O, D, W, K = '#ff7a14', '#f2500f', '#ffffff', '#1c1a22'
    L = Loft([(0, 0, -2.6), (0, .05, -1), (0, .05, .8), (0, 0, 2.3)], [(0, .3), (.12, .72), (.38, 1.02), (.7, .7), (1, .26)], [(0, .32), (.12, .95), (.38, 1.62), (.7, 1.12), (1, .5)])
    def col(u, a, p):
        for c, w in ((.265, .062), (.57, .066), (.9, .045)):
            d = abs(u-c-(.03*cos(math.radians(a*2)) if c < .6 else 0))
            if d < w: return W
            if d < w+.03: return K
        return mix(O, D, .5+.5*p[1]/1.6) if a > -40 else mix(O, '#ffb04a', .7)
    edge = lambda u, v: K if v > .8 else (mix(O, '#ff9a35', v) if int(u*12) % 2 else D)
    m = fish('Clownfish', 7, L, col, .22,
        tail=[([(0, -.42, 2.1), (0, .42, 2.1)], [(0, -1.25, 3.5), (0, -.7, 3.85), (0, .7, 3.85), (0, 1.25, 3.5)], 9, 7, edge)],
        dorsal=[([(0, 1.35, -1.1), (0, 1.5, .1), (0, .95, 1.4)], [(0, 2.0, -.9), (0, 2.25, 0), (0, 1.75, .75), (0, 2.1, 1.3), (0, 1.35, 2.2)], 15, 4, edge)],
        anal=[([(0, -1.2, .2), (0, -.8, 1.4)], [(0, -1.95, .7), (0, -1.7, 1.4), (0, -1.2, 2.0)], 7, 4, edge), ([(0, -1.45, -1.0), (0, -1.5, -.5)], [(0, -2.4, -.5), (0, -2.35, .05)], 3, 5, edge)],
        pect=((.95, -.2, -.75), [(.95, .15, -.8), (.98, -.6, -.7)], [(1.9, .3, .15), (2.15, -.35, .3), (1.75, -.95, .1)], 7, 6, edge),
        eye=dict(p=(.66, .4, -1.82), n=(.9, .1, -.42), r=.5, iris='#c8480a', k=9, pupil=.5))
    for a in range(-150, -29, 15): m.box((.36*cos(math.radians(a)), -.12+.12*sin(math.radians(a)), -2.6), (.14, .13, .2), '#8a2408')
    # little anemone hitch-hiker on its head
    for i in range(16):
        a = i*2.4; r = .1+.022*i; b = V(r*cos(a), 1.12, -1.55+r*sin(a)); t = b+V(.35*cos(a), .75, .35*sin(a))
        m.rod([b, (b+t)/2+V(.05, .1, 0), t], .075, .06, 3, '#c96bff'); m.box(t+V(0, .08, 0), (.2, .2, .2), '#ff9df0')
    return m

def shark(m, L, s, back, belly, mouth, jaw, tail, fins, teeth=(.5, .34), line=-12, part=None, extra=None, gum='#c23a55'):
    """shark body with a carved, toothed mouth and a hinged jaw"""
    u0, u1, half = mouth
    def col(u, a, p):
        d = abs(((a+90+180) % 360)-180)                    # degrees away from straight down
        if u0-.03 < u < u1 and d < half: return None
        if extra:
            c = extra(u, a, p)
            if c is not None: return c
        e = line+9*sin(u*26)
        return belly(u, p) if (a < e or a > 180-e) else back(u, p)
    m.loft(L, s, col, part=part)
    I = Loft(L.P, lambda u: L.W(u)*.84, lambda u: L.H(u)*.8); m.loft(I, s*1.3, lambda u, a, p: '#5a1026', u0=max(0, u0-.05), u1=u1+.06, lift=0)
    J, js, jc = jaw; m.joint('Jaw', J.P(1)+V(0, .2*J.H(.5), 0), (1, 0, 0), 5, .9)
    m.loft(J, js, lambda u, a, p: gum if 25 < a < 155 else jc(u, p), part='Jaw')
    tl, tw = teeth; n = 11
    for row, k in ((0, 1.0), (1, .72)):
        for sx in (-1, 1):
            for i in range(n):
                u = u0+(u1-u0)*(i+.5+.5*row)/n; p, nn, t, _ = L.at(u, -90+sx*half*(1-.12*row))
                m.spike(p-nn*(.12+.5*row)*tw+V(0, tl*.18, 0), V(sx*.12, -1, -.18), tl*k*(1.1-.45*i/n), tw, tw*.6, '#fffdf0', up=(sx, 0, -.4), j=.04)
                q, nn, t, _ = J.at(.06+.8*(i+.5)/n, 90-sx*68)
                m.spike(q-V(0, tl*.15, 0)-nn*row*tw*.5, V(sx*.15, 1, -.1), tl*.85*k*(1.05-.4*i/n), tw*.95, tw*.6, '#fffdf0', up=(sx, 0, -.4), part='Jaw', j=.04)
        f = max(3, int(L.W(u0)*1.5/tw))
        for i in range(f):
            x = (i+.5)/f*2-1; p, *_ = L.at(u0, -90+x*half)
            m.spike(p+V(0, tl*.2, .3*row*tl), V(0, -1, -.12), tl*1.05*k, tw, tw*.6, '#fffdf0', j=.04)
            q, *_ = J.at(.05, 90-x*66); m.spike(q-V(0, tl*.1, -.3*row*tl), V(0, 1, -.1), tl*.9*k, tw, tw*.6, '#fffdf0', part='Jaw', j=.04)
    for P, T, nu, nv, c, th in tail+fins['mid']:
        b = len(m.B); m.sheet(P, T, nu, nv, th, c, taper=.45)
        for i in range(b, len(m.B)): m.B[i] = (*m.B[i][:7], part_z(m, m.B[i][0][2]))

def part_z(m, z):
    t1, t2 = m.rig['Tail1']['pivot'][2], m.rig['Tail2']['pivot'][2]
    return 'Body' if z < t1 else 'Tail1' if z < t2 else 'Tail2'

def hammerhead():
    m = Model('Hammerhead', 11); pz = swim_rig(m, 1.5, 6.0, 8, 14, .8)
    L = Loft([(0, .1, -7), (0, .2, -4.5), (0, .3, -1), (0, .1, 4), (0, .2, 8.2)], [(0, 1.1), (.15, 1.55), (.38, 2.05), (.65, 1.35), (.88, .5), (1, .32)], [(0, .75), (.12, 1.15), (.38, 2.15), (.65, 1.45), (.88, .55), (1, .4)])
    B1, B2, BL = '#2c8fb8', '#1b5f8c', '#eaf6f2'
    back = lambda u, p: mix(B1, B2, .35+p[1]/3) if m.rnd.random() > .07 else '#4fc4d8'
    fin = lambda u, v: mix(B2, '#123f63', v) if v < .84 else '#0f3350'
    J = Loft([(0, -2.35, -6.5), (0, -2.35, -5.0), (0, -1.3, -2.9)], [(0, .8), (.35, 1.25), (1, 1.35)], [(0, .22), (.4, .42), (1, .6)])
    gill = lambda u, a, p: '#123f63' if .27 < u < .37 and (u*55) % 1 < .34 and (-22 < a < 32 or 148 < a < 202) else None
    shark(m, L, .4, back, lambda u, p: BL, (.05, .25, 58), (J, .34, lambda u, p: BL),
        tail=[([(0, .3, 6.7), (0, .3, 8.8)], [(0, 4.6, 10.9), (0, 5.0, 11.7)], 7, 13, fin, .4), ([(0, -.1, 6.9), (0, .3, 8.8)], [(0, -2.9, 9.7), (0, -2.5, 10.5)], 7, 9, fin, .4)],
        fins=dict(mid=[([(0, 2.0, -2.6), (0, 2.3, -.6), (0, 1.8, 1.5)], [(0, 5.4, .5), (0, 5.9, 1.3), (0, 4.9, 1.9)], 10, 13, fin, .5), ([(0, 1.0, 4.6), (0, .9, 5.6)], [(0, 2.2, 5.9), (0, 2.0, 6.5)], 3, 5, fin, .3), ([(0, -.9, 4.4), (0, -.7, 5.5)], [(0, -2.0, 5.7), (0, -1.8, 6.4)], 3, 5, fin, .3)]),
        teeth=(.8, .36), part=lambda u: pz(L.P(u)[2]), extra=gill)
    # hammer: a lofted wing across X with a scalloped front edge
    H = Loft([(-5.1, .65, -6.6), (-3, .6, -7.5), (0, .6, -7.9), (3, .6, -7.5), (5.1, .65, -6.6)], [(0, .8), (.06, 1.15), (.5, 1.35), (.94, 1.15), (1, .8)], [(0, .5), (.06, .78), (.5, .85), (.94, .78), (1, .5)], e=2.6)
    m.loft(H, .38, lambda u, a, p: BL if p[1] < .3 else mix(B1, B2, .3+m.rnd.random()*.5))
    for i in range(12):
        u = .1+.8*i/11; p = H.P(u); m.box(p+V(0, .15, -1.25), (.62, .5, .55), '#58d0de' if i % 2 else B1, yaw=(u-.5)*-36)
    def side():
        m.ball((5.15, .45, -6.6), (.7, .85, 1.0), .32, B2)
        m.eye((5.7, .5, -6.75), (.93, .05, -.36), .72, '#ffcf1f', glow=True, k=9, white=None, pupil=.3, slit=True, rim='#0f3350')
        m.box((5.35, 1.25, -6.7), (1.1, .4, 1.6), '#0f3350', roll=-14, pitch=-12)
        F = m.joint('FinL', (1.6, -.6, -1.6), (0, 0, 1), 7, .8)
        m.sheet([(1.4, -.7, -3.3), (1.5, -.8, .3)], [(5.9, -2.7, .9), (6.1, -2.8, 1.5), (5.3, -2.5, 1.9)], 10, 13, .45, fin, part=F, taper=.45)
        m.sheet([(.9, -1.3, 2.4), (.9, -1.2, 3.4)], [(2.5, -2.4, 3.9), (2.2, -2.3, 4.5)], 3, 6, .28, fin, part='Tail1')
        m.box((.55, .75, -9.2), (.24, .16, .2), '#0f3350')
    m.mirror(side)
    # living reef growing on its back
    cols = ['#ff5f8f', '#ffb52e', '#b26bff', '#ff7a4d', '#46e0c0', '#ff9ad5']
    for i in range(30):
        u = .2+.42*m.rnd.random(); a = 90+m.rnd.uniform(-52, 52); p, n, t, _ = L.at(u, a); c = cols[i % 6]
        pt = pz(p[2])
        if abs(p[0]) < .5 and p[2] > -2.4: continue
        k = i % 3
        if k == 0:
            for q in range(5):
                d = norm(n+V(m.rnd.uniform(-.8, .8), .3, m.rnd.uniform(-.8, .8))); m.rod([p, p+d*.7, p+d*1.0+V(0, .7, 0)], .17, .11, 4, c, part=pt); m.box(p+d+V(0, .78, 0), .3*np.ones(3), mix(c, '#ffffff', .5), part=pt)
        elif k == 1:
            for q in range(4): 
                b = p+V(m.rnd.uniform(-.4, .4), 0, m.rnd.uniform(-.4, .4)); h = m.rnd.uniform(.6, 1.3); m.bar(b, b+n*h, .4, .4, c, part=pt); m.bar(b+n*h*.98, b+n*(h+.05), .22, .22, '#3a1030', part=pt)
        else: m.ball(p+n*.2, (.6, .5, .6), .26, lambda u, a, p: c if m.rnd.random() > .25 else mix(c, '#ffffff', .45), part=pt)
    return m

# ---------------------------------------------------------------- 3 KELP FOREST
def kelp_bass():
    G, D, Y = '#7f9a3a', '#43602b', '#e9d98a'
    L = Loft([(0, -.1, -3.4), (0, .1, -1.6), (0, .1, .8), (0, 0, 3.2)], [(0, .35), (.12, .75), (.36, 1.08), (.7, .68), (1, .28)], [(0, .4), (.12, .95), (.36, 1.6), (.7, 1.05), (1, .5)])
    def col(u, a, p):
        if a < -25 or a > 205: return Y
        if p[1] > .5 and (int(u*17)+int(p[1]*2.3)) % 3 == 0: return '#dfe08c'
        return mix(G, D, .4+p[1]/1.8)
    ray = lambda u, v: mix(D, '#a9b84e', v) if int(u*16) % 2 else mix('#5c7a30', '#c5c860', v)
    m = fish('KelpBass', 13, L, col, .24,
        tail=[([(0, -.45, 3.0), (0, .45, 3.0)], [(0, -1.35, 4.9), (0, -.6, 4.65), (0, .6, 4.65), (0, 1.35, 4.9)], 9, 7, ray)],
        dorsal=[([(0, 1.2, .9), (0, .85, 2.1)], [(0, 2.5, 1.7), (0, 1.6, 2.9)], 7, 5, ray)],
        anal=[([(0, -1.15, .8), (0, -.8, 1.9)], [(0, -2.2, 1.5), (0, -1.5, 2.5)], 6, 4, ray), ([(0, -1.4, -1.2), (0, -1.45, -.6)], [(0, -2.4, -.5), (0, -2.35, .1)], 3, 5, ray)],
        pect=((1.0, -.35, -1.0), [(1.0, 0, -1.1), (1.0, -.7, -.9)], [(1.9, .1, .3), (2.0, -.7, .4), (1.6, -1.2, .1)], 6, 6, ray),
        eye=dict(p=(.7, .42, -2.35), n=(.9, .15, -.4), r=.52, iris='#ffb52e', k=9, pupil=.45))
    for i in range(9):                                   # spiny dorsal
        t = i/8; b = V(0, 1.2+.42*sin(pi*(.25+t*.6)), -1.7+t*2.5); m.spike(b-V(0, .2, 0), (0, 1, .35), 1.0+.75*sin(pi*(.15+.75*t)), .3, .16, '#c5c860')
        if i < 8: m.box(b+V(0, .42, .2), (.08, .75, .34), '#5c7a30', pitch=18)
    for sx in (-1, 1): m.bar((sx*.24, -.42, -3.45), (sx*.72, -.5, -2.5), .2, .24, '#2e4420')
    m.box((0, -.5, -3.36), (.5, .2, .3), '#c9b968')
    def side():                                          # draped kelp
        for i in range(3):
            z = -.6+i*.85; m.rod([(.5, 1.45-.1*i, z), (1.25, .9, z+.1), (1.32, -.3, z+.3), (1.15, -1.3-.3*i, z+.8)], .13, .07, 9, '#2f8a4a', part=part_z(m, z+.2))
            for q in range(4): m.spike((1.3, .7-q*.55, z+.12+.1*q), (.55, -.5, .7), .8, .4, .1, '#4fc46a', up=(1, 0, 0), part=part_z(m, z+.2))
    m.mirror(side)
    return m

def kelp_dragon():
    m = Model('KelpDragon', 17)
    G1, G2, G3, LT, AU, AM = '#1f8f52', '#0f5a3f', '#46c464', '#b6ee6a', '#e9b93a', '#ffd45e'
    P = curve([(0, 9.2, -7.2), (0, 7.4, -5.2), (0, 4.4, -3.6), (0, 3.6, 0), (0, 5.4, 4), (0, 5.2, 8), (0, 2.6, 11), (0, 2.8, 15), (0, 5.6, 17.8)])
    L = Loft(P, [(0, 1.0), (.12, 1.15), (.3, 1.75), (.5, 1.6), (.75, .95), (1, .14)], [(0, 1.05), (.12, 1.25), (.3, 1.95), (.5, 1.75), (.75, 1.0), (1, .14)], up=(0, 1, .35))
    cuts = [('Seg1', .36), ('Seg2', .54), ('Seg3', .70), ('Seg4', .85)]; par = 'Body'
    for i, (n, u) in enumerate(cuts): m.joint(n, P(u), (0, 1, 0), 7+2*i, .5, -.9*i, par); par = n
    def part(u):
        r = 'Body'
        for n, c in cuts:
            if u >= c: r = n
        return r
    def under(a): return a < -48 or a > 228
    m.loft(L, .5, lambda u, a, p: (AU if int(u*46) % 2 else AM) if under(a) else mix(G2, G1, .3+m.rnd.random()*.7), part=part)
    m.scales(L, .05, .97, 40, -42, 222, .85, lambda u: 1.7-.9*u, lambda u, a, p: (LT if m.rnd.random() < .12 else mix(G2, G3, m.rnd.random())), lift=.3, part=part)
    def leaf(p, d, ln, w, c, part, up=(0, 0, 1), n=7):     # frond: stem + blades both sides
        d = norm(d); q = norm(np.cross(d, up)); T = lambda t: p+d*ln*t+V(0, -.18*ln*t*t, 0)
        m.rod(T, .16, .06, n, AU, part=part)
        for i in range(n):
            t = (i+.6)/n; k = w*sin(pi*(.2+.75*t))
            for s in (-1, 1): m.spike(T(t), q*s+d*.8, k, w*.42, .14, mix(c, LT, t*.7), up=np.cross(q, d), part=part)
    # dorsal sail of fronds + side fronds
    for i in range(17):
        u = .1+i*.052; p, n, t, _ = L.at(u, 90); leaf(p-n*.2, n+t*.75, 4.0*sin(pi*(.18+.75*i/17))+.9, 1.9-.04*i, G3 if i % 2 else G1, part(u), up=(1, 0, 0))
    def side():
        for i in range(9):
            u = .2+i*.085; p, n, t, _ = L.at(u, 12); leaf(p-n*.2, n*1.0+t*.8+V(0, .1, 0), 3.9-.26*i, 1.9-.1*i, G1 if i % 2 else G3, part(u), up=(0, 1, 0))
        # limbs with golden claws
        for u, nm, dz in ((.3, 'LegL0', -1), (.6, 'LegL1', 1)):
            c, n, t, _ = L.at(u, -20); N = m.joint(nm, c, (1, 0, 0), 9, .5, dz, part(u))
            K = Loft([c-n*.5, c+V(1.5, -.7, .6), c+V(1.9, -2.3, -.5), c+V(2.0, -3.3, -1.0)], [(0, .95), (.4, .75), (.8, .45), (1, .5)]); m.loft(K, .36, lambda u, a, p: mix(G1, G2, m.rnd.random()), part=N)
            m.scales(K, .02, .55, 5, 0, 360, .7, 1.0, lambda u, a, p: mix(G1, LT, m.rnd.random()*.6), part=N)
            f = K.P(1)
            for q in (-1, 0, 1): m.rod([f, f+V(q*.55, -.15, -.7), f+V(q*.8, -.55, -1.2)], .24, .2, 3, G1, part=N); m.spike(f+V(q*.8, -.45, -1.1), (q*.15, -.75, -.7), 1.0, .36, .36, AM, part=N)
    m.mirror(side)
    # head -------------------------------------------------------------------
    m.joint('Head', P(.03), (1, 0, 0), 5, .5); h = 'Head'; o = P(0)+V(0, .45, -.2)
    S = Loft([o+V(0, .3, 1.1), o+V(0, .5, -.5), o+V(0, .1, -2.3), o+V(0, 0, -4.3)], [(0, .9), (.25, 1.6), (.55, 1.05), (.88, .95), (1, .5)], [(0, .9), (.25, 1.35), (.55, .75), (.88, .68), (1, .35)], e=2.5)
    m.loft(S, .34, lambda u, a, p: '#6b1230' if a < -40 or a > 220 else mix(G2, G1, m.rnd.random()) if (int(u*18)) % 4 else G3, part=h)
    J = Loft([o+V(0, -1.35, -3.9), o+V(0, -1.45, -2.2), o+V(0, -.75, .2)], [(0, .35), (.2, .75), (1, 1.05)], [(0, .2), (.3, .36), (1, .55)], e=2.5)
    m.joint('Jaw', o+V(0, -.5, .2), (1, 0, 0), 5, .5, .6, 'Head'); m.loft(J, .32, lambda u, a, p: '#c23a55' if 30 < a < 150 else AU, part='Jaw')
    for i in range(9): 
        for sx in (-1, 1):
            p, *_ = S.at(.97-.065*i, -90+sx*50); m.spike(p+V(0, .15, 0), (0, -1, -.1), .95 if i in (1, 5) else .5, .26, .2, '#fffdf0', part=h, j=.03)
            p, *_ = J.at(.04+.075*i, 90-sx*60); m.spike(p-V(0, .1, 0), (0, 1, -.1), .8 if i == 2 else .42, .24, .2, '#fffdf0', part='Jaw', j=.03)
    def hs():
        m.eye(o+V(1.22, .82, -1.15), (.8, .12, -.6), .58, '#ffe14a', glow=True, k=9, white=None, pupil=.36, slit=True, rim='#07301f', part=h)
        m.bar(o+V(.55, 1.05, -2.15), o+V(1.75, 1.75, -.3), .5, .6, G2, part=h); m.bar(o+V(.6, 1.35, -2.1), o+V(1.7, 2.05, -.3), .28, .4, AU, part=h)
        # antlers
        A = [o+V(.75, 1.4, .2), o+V(1.5, 3.2, 1.2), o+V(2.6, 4.7, 1.3), o+V(2.8, 6.4, .5)]
        m.rod(A, .36, .1, 13, lambda t: AU if int(t*13) % 3 else AM, part=h); f = curve(A)
        for t, d in ((.35, (1, .9, -.3)), (.6, (-.6, 1, -.7)), (.72, (1, .6, .5))): b = f(t); d = norm(d); m.rod([b, b+d*.9, b+d*1.3+V(0, .8, 0)], .2, .07, 5, AM, part=h)
        # mane of leaf shards
        for i in range(34):
            a = math.radians(m.rnd.uniform(-60, 90)); b = o+V(1.35*cos(a), .3+1.35*sin(a), .4+m.rnd.random()*1.3)
            m.spike(b, V(cos(a)*1.0, sin(a)*.9, 1.1), m.rnd.uniform(1.5, 2.9), .75, .24, m.rnd.choice([G1, G3, LT, G2, G3]), up=(cos(a), sin(a), 0), part=h)
        for q in (0, 1): m.rod([o+V(.8, -.1, -3.9), o+V(2.2, .5-q*.9, -5.2), o+V(3.4, -.6-q, -4.2), o+V(4.0, -2.2-q*.8, -2.6)], .14, .05, 13, AM, part=h)
        m.box(o+V(.42, .62, -4.15), (.42, .34, .5), G3, part=h); m.box(o+V(.45, .55, -4.42), (.2, .16, .1), '#07301f', part=h)
    m.mirror(hs)
    for i in range(3): 
        for a in range(0, 360, 60): m.spike(o+V(0, 1.95, -.7)+V(.16*cos(a), 0, .16*sin(a)), V(.35*cos(math.radians(a)), 1, .35*sin(math.radians(a))), 1.1, .34, .3, ('#7dffcf', True), part=h) if i == 0 else None
    # tail tuft
    e = P(1)
    for i in range(9): a = (i-4)*20; leaf(e, V(sin(math.radians(a))*.9, 1.0, .7+cos(math.radians(a))*.5), 3.6-abs(i-4)*.3, 1.3, G3 if i % 2 else LT, 'Seg4', up=(0, .3, 1))
    return m

# ---------------------------------------------------------------- 4 DEEP BLUE
def tuna():
    N, B, S, Y = '#14305f', '#2568c4', '#dfe9f2', '#ffd21f'
    L = Loft([(0, 0, -4.4), (0, .05, -2), (0, 0, 1.2), (0, 0, 4.5)], [(0, .12), (.1, .6), (.36, 1.15), (.72, .6), (.95, .17), (1, .2)], [(0, .14), (.1, .75), (.36, 1.55), (.72, .8), (.95, .2), (1, .24)])
    def col(u, a, p):
        if abs(p[1]-.32) < .15 and .2 < u < .9: return '#57c7ff'
        if p[1] > .3: return mix(B, N, (p[1]-.2)/.9)
        return mix('#aebfd4', S, -p[1]+.3) if (int(u*30)+int(p[1]*4)) % 6 else '#b9cadb'
    f = lambda u, v: mix(N, '#0d1f40', v)
    ye = lambda u, v: mix('#ffb400', Y, v)
    m = fish('Tuna', 19, L, col, .26,
        tail=[([(0, .1, 3.8), (0, 0, 5.1)], [(0, 2.6, 6.2), (0, 2.8, 6.7)], 6, 9, f, .22), ([(0, -.1, 3.8), (0, 0, 5.1)], [(0, -2.6, 6.2), (0, -2.8, 6.7)], 6, 9, f, .22)],
        dorsal=[([(0, 1.4, -1.5), (0, 1.35, .2)], [(0, 2.9, -.7), (0, 1.8, .5)], 8, 5, f), ([(0, 1.2, .5), (0, 1.05, 1.1)], [(0, 3.0, 2.2), (0, 2.8, 2.4)], 3, 8, ye)],
        anal=[([(0, -1.2, .6), (0, -1.05, 1.2)], [(0, -3.0, 2.3), (0, -2.8, 2.5)], 3, 8, ye), ([(0, -1.4, -1.5), (0, -1.45, -1)], [(0, -2.2, -.7), (0, -2.1, -.4)], 3, 4, f)],
        pect=((1.05, -.1, -1.4), [(1.0, .1, -1.6), (1.1, -.35, -1.2)], [(2.0, -.5, 1.3), (1.9, -.75, 1.2)], 4, 9, f),
        eye=dict(p=(.58, .2, -3.35), n=(.93, .08, -.32), r=.46, iris='#57c7ff', k=9, pupil=.45))
    for i in range(7):
        z = 1.7+i*.38; y = .98-.12*i
        for s in (-1, 1): m.spike((0, s*(y-.12), z), (0, s, .8), .5, .3, .12, Y, up=(1, 0, 0), part=part_z(m, z))
    for sx in (-1, 1): m.bar((sx*.18, -.2, -4.3), (sx*.6, -.38, -3.3), .16, .14, '#0d1f40'); m.box((sx*.3, 0, 4.2), (.35, .14, .8), N, part='Tail2')
    return m

def megalodon():
    m = Model('Megalodon', 23); pz = swim_rig(m, 4, 13, 7, 13, .5)
    A, B, BL, GL, ST = '#46536e', '#28324a', '#c9d3dc', ('#3df0ff', True), '#7a8597'
    L = Loft([(0, .9, -14.5), (0, 1.0, -10), (0, .6, -3), (0, .3, 7), (0, .6, 17)], [(0, .7), (.07, 2.1), (.2, 3.5), (.4, 4.1), (.68, 2.4), (.9, .8), (1, .6)], [(0, .6), (.07, 1.6), (.2, 3.1), (.4, 4.3), (.68, 2.6), (.9, .9), (1, .75)])
    scars = [(.45, 26, .20, 1.0), (.50, 24, .20, -.9), (.66, 26, .18, .9), (.70, 22, .16, -.8), (.80, 15, .12, .8)]
    def ex(u, a, p):
        aa = a if a < 90 else 180-a
        if .285 < u < .4 and (u*48) % 1 < .3 and -25 < aa < 25: return '#141a29'
        for c, ang, ln, k in scars:
            t = (u-c)/ln
            if abs(t) < .5 and abs(aa-ang-k*t*34-5*sin(t*16)) < 4.6: return GL
        return None
    fin = lambda u, v: None if v > .9 and int(u*9) % 3 == 1 else mix(B, '#161d2e', v)
    J = Loft([(0, -3.3, -12.2), (0, -3.9, -9.6), (0, -3.0, -5.2)], [(0, 1.1), (.2, 2.2), (1, 3.0)], [(0, .35), (.35, .85), (1, 1.4)])
    shark(m, L, .56, lambda u, p: mix(A, B, .25+p[1]/6+m.rnd.random()*.25), lambda u, p: BL if m.rnd.random() > .15 else '#aab6c4', (.055, .29, 62), (J, .62, lambda u, p: BL if p[1] < -3.6 else ST),
        tail=[([(0, .9, 13.6), (0, .6, 18.2)], [(0, 9.4, 21.6), (0, 10.6, 23.6)], 10, 16, fin, .9), ([(0, .1, 14.2), (0, .6, 18.2)], [(0, -6.0, 20.0), (0, -5.2, 21.8)], 9, 11, fin, .9)],
        fins=dict(mid=[([(0, 4.1, -5.4), (0, 4.6, -1), (0, 3.6, 3.8)], [(0, 10.6, 1.6), (0, 11.8, 3.2), (0, 9.8, 5.4)], 13, 14, fin, 1.1), ([(0, 2.0, 8.4), (0, 1.8, 10.4)], [(0, 4.4, 11), (0, 4.1, 12.2)], 4, 6, fin, .6), ([(0, -1.9, 8), (0, -1.6, 10)], [(0, -4.2, 10.8), (0, -3.9, 12)], 4, 6, fin, .6)]),
        teeth=(1.5, .78), line=-16, part=lambda u: pz(L.P(u)[2]), extra=ex, gum='#8e2440')
    # stone armour plates along the spine
    for i in range(46):
        u = .1+.55*m.rnd.random(); a = 90+m.rnd.uniform(-48, 48); p, n, t, d = L.at(u, a)
        q = norm(t+n*.22); X = norm(np.cross(n, q)); m.add(p+n*.12, np.column_stack([X, np.cross(q, X), q]), (m.rnd.uniform(1.0, 1.7), .5, m.rnd.uniform(1.1, 2.0)), m.rnd.choice([ST, '#68748a', '#8b96a6', '#58647c']), part=pz(p[2]))
    def side():
        ep, en, _, _ = L.at(.17, 14); m.eye(ep+en*.1, (.84, .12, -.53), 1.0, '#3df0ff', glow=True, k=9, white=None, pupil=.3, slit=True, rim='#0b101c')
        m.bar(ep+V(-.7, .6, -1.9), ep+V(.75, 1.75, 1.7), .9, 1.0, B); m.bar(ep+V(-.8, 1.15, -1.7), ep+V(.5, 2.3, 1.5), .6, .9, ST)
        m.box((1.15, 1.7, -14.1), (.5, .35, .5), '#0b101c')
        F = m.joint('FinL', (3.2, -1.3, -3), (0, 0, 1), 6, .5)
        m.sheet([(2.7, -1.6, -6.6), (3.1, -1.8, 1.0)], [(12.2, -5.6, 2.2), (12.8, -5.9, 3.6), (11.0, -5.2, 4.8)], 13, 15, 1.0, fin, part=F, taper=.45)
        m.sheet([(1.7, -2.3, 5), (1.7, -2.1, 7)], [(5.0, -4.6, 8.2), (4.5, -4.5, 9.4)], 4, 7, .55, fin, part='Tail1')
        for i in range(10):                              # barnacles
            u = .3+.4*m.rnd.random(); p, n, *_ = L.at(u, m.rnd.uniform(-10, 60)); r = m.rnd.uniform(.3, .55); m.spike(p-n*.1, n, r*1.2, r*1.6, r*1.6, '#e6e0cf', shape=TAPER, part=pz(p[2])); m.add(p+n*r*1.0, frame(n, (0, 0, 1)), (r*.6, .12, r*.6), '#3a3f4d', part=pz(p[2]))
    m.mirror(side)
    # broken harpoons trailing rope and a snapped chain
    for u, a, ln in ((.36, 62, 5.2), (.47, 118, 4.4), (.58, 74, 4.0)):
        p, n, t, _ = L.at(u, a); d = norm(n+t*.75); pt = pz(p[2]); e = p+d*ln
        m.bar(p-d*.8, e, .34, .34, '#8a5a2e', part=pt); m.bar(p-d*.2, p+d*1.0, .5, .5, '#b9c3cf', part=pt)
        m.rod([e, e+V(.5, .3, 1.6), e+V(-.3, -1.4, 3.2), e+V(.6, -1.8, 5)], .15, .12, 12, lambda t: '#d9bd84' if int(t*12) % 2 else '#b8955a', part=pt)
        for i in range(4): m.box(e-d*(.3+i*.28), (.55, .2, .55), '#d9bd84', part=pt)
    for i in range(22):
        t = i/21; a = math.radians(200+t*330); u = .235; p, n, _, w = L.at(u, math.degrees(a))
        m.add(p+n*.35, frame(w, n), (.62 if i % 2 else .34, 1.05, .34 if i % 2 else .62), '#8f9aa8')
    # half a rowing boat still stuck in its teeth
    for i in range(9):
        for k in range(4):
            if i > 6 and k % 2: continue
            a = math.radians(-100+k*36); m.box((-3.4+i*.62, -1.45+.8*sin(a)-.2*abs(i-3)/4, -11.7+.95*cos(a)), (.66, .5, .22), '#b5482f' if k == 3 else ('#a06a38' if i % 2 else '#8a5a2e'), pitch=-90+math.degrees(a)+90, roll=-6)
    return m

# ---------------------------------------------------------------- 5 SHIPWRECK
def rusty_piranha():
    R, D, O, ME = '#b4552a', '#6e3420', '#e0833a', '#76808c'
    L = Loft([(0, 0, -2.5), (0, .25, -1.2), (0, .15, .6), (0, 0, 2.4)], [(0, .55), (.15, .95), (.42, 1.15), (.75, .65), (1, .28)], [(0, .6), (.15, 1.4), (.42, 1.95), (.75, 1.1), (1, .42)], e=2.3)
    pal = {}
    def col(u, a, p):
        if u < .2 and -80 < ((a+90) % 360-180+90) and p[1] < -.1 and p[1] > -.75: return '#2a1210'
        k = (int(u*6+20*(p[0] > 0)), int((p[1]+3)*1.1)); 
        if k not in pal: pal[k] = m0.rnd.choice([R, R, O, ME, D, '#94452a', '#8a939c'])
        return pal[k] if m0.rnd.random() > .12 else mix(pal[k], '#3fae8f', .55)
    m0 = Model('x', 29)
    f = lambda u, v: None if v > .75 and int(u*20) % 4 == 1 else (D if int(u*14) % 3 == 0 else mix(ME, R, v))
    m = fish('RustyPiranha', 29, L, col, .25,
        tail=[([(0, -.4, 2.2), (0, .4, 2.2)], [(0, -1.7, 3.8), (0, -.6, 3.5), (0, .6, 3.5), (0, 1.7, 3.8)], 9, 7, f)],
        dorsal=[([(0, 1.9, -.6), (0, 1.3, 1.1)], [(0, 3.0, .3), (0, 2.1, 1.8)], 8, 5, f)],
        anal=[([(0, -1.7, 0), (0, -1.0, 1.3)], [(0, -2.6, .8), (0, -1.7, 2.0)], 7, 4, f)],
        pect=((1.1, -.4, -.6), [(1.1, 0, -.7), (1.1, -.7, -.5)], [(2.0, -.1, .5), (1.8, -1.1, .4)], 5, 5, f),
        eye=dict(p=(.95, .72, -1.68), n=(.85, .08, -.5), r=.52, iris='#ff3b1f', glow=True, k=8, white='#ffd9a0', pupil=.26, brow=D, angry=24))
    # riveted underbite
    m.joint('Jaw', (0, -.6, -1.0), (1, 0, 0), 7, 1.6)
    m.loft(Loft([(0, -.95, -3.0), (0, -1.05, -2.0), (0, -.9, -.8)], [(0, .75), (.4, 1.05), (1, 1.1)], [(0, .3), (.4, .45), (1, .55)]), .26, lambda u, a, p: ME if int(u*9) % 3 else D, part='Jaw')
    for i in range(9):
        a = math.radians(200+i*17.5); x, z = 1.02*cos(a), -1.7+1.35*sin(a); m.spike((x, -.8, z), (x*.08, 1, 0), 1.0 if i % 2 else .7, .34, .24, '#f3ecd2' if i % 3 else '#ffd36b', part='Jaw', j=.04)
        m.spike((x*.88, .1, z*.94), (0, -1, 0), .62, .28, .2, '#f3ecd2', j=.04)
    def side():
        for u in (.3, .5, .68):
            for a in range(-50, 71, 20):
                p, n, t, _ = L.at(u, a); m.add(p+n*.06, frame(n, (0, 0, 1)), (.17, .16, .17), '#c9d2da', part=part_z(m, p[2]))
        m.box((1.12, .1, .35), (.18, .9, 1.1), '#8a939c', yaw=6); [m.box((1.22, .1+y, .35+z), (.14, .15, .15), O) for y in (-.35, .35) for z in (-.42, .42)]
    m.mirror(side)
    m.rod([(0, 1.7, -1.3), (.1, 2.5, -1.5), (.5, 2.9, -1.2)], .13, .1, 6, ME)                 # bent pipe with ghost smoke
    for i in range(4): m.box((.6+.12*i, 3.05+.3*i, -1.1+.15*i), np.ones(3)*(.2+.06*i), ('#6bffd0', True), yaw=i*20, roll=i*15)
    return m

def ghost_kraken():
    m = Model('GhostKraken', 31)
    G1, G2, G3, PK, GL = '#5b4bc4', '#3a2a86', '#8f86f2', '#c9b8ff', ('#5dffd6', True)
    M = Loft([(0, 5.6, -.6), (0, 8.5, .1), (0, 12.5, 1.6), (0, 16.2, 3.6)], [(0, 3.1), (.18, 3.7), (.5, 4.3), (.82, 3.0), (1, .8)], [(0, 3.0), (.18, 3.5), (.5, 4.0), (.82, 2.8), (1, .8)], up=(0, 0, -1))
    spots = [(m.rnd.random(), m.rnd.uniform(-90, 270), m.rnd.uniform(4, 9)) for _ in range(26)]
    def mc(u, a, p):
        for su, sa, r in spots:
            if .3 < su and math.hypot((u-su)*110, (a-sa)*.45) < r*.62: return GL if r > 7.2 else PK
        return mix(G2, G1, .15+u*.8+m.rnd.random()*.25)
    m.loft(M, .62, mc)
    m.scales(M, .5, .97, 10, 0, 360, 1.25, 1.7, lambda u, a, p: mix(G1, G3, m.rnd.random()) if m.rnd.random() > .15 else PK, lift=.28, d=.3)
    # brow ridge, cheeks, eyes, maw
    for i in range(11):
        t = (i-5)/5; m.box((t*3.5, 8.95+abs(t)*1.15, -3.55+abs(t)**2*1.9), (.95, .95, 1.2), G2 if i % 2 else '#2b1f68', yaw=-t*42, roll=-(-t)*22)
    def side():
        m.eye((1.85, 7.75, -3.28), (.38, .02, -.92), 1.15, '#5dffd6', glow=True, k=11, white='#eafff8', pupil=.22, slit=True, rim='#160e3d')
        m.sheet([(3.2, 13.6, 2.4), (2.2, 16, 3.6)], [(7.4, 14.6, 4.2), (4.6, 18.6, 5.4)], 6, 8, .45, lambda u, v: PK if v > .85 else mix(G1, G3, v), part=m.joint('FinL', (3, 14.6, 3), (.4, 1, 0), 12, .5), taper=.4)
    m.mirror(side)
    m.ball((0, 5.35, -2.7), (1.75, 1.15, 1.2), .4, lambda u, a, p: '#160e3d')
    for i in range(16):
        a = i/16*2*pi; b = V(1.6*cos(a), 5.35+1.05*sin(a), -3.6); m.spike(b, V(-cos(a)*.8, -sin(a)*.8, -.45), 1.15 if i % 2 else .8, .45, .35, '#f6f2da', j=.04)
    for i in range(20): a = i/20*2*pi; m.box((1.95*cos(a), 5.35+1.35*sin(a), -3.4), (.62, .5, .7), G3, roll=math.degrees(a)+90)
    # tentacles ------------------------------------------------------------------
    def tent(k, pts, r=1.25, amp=6):
        f = curve(pts); names = []; par = 'Body'
        cut = [0, .36, .68]
        for i, c in enumerate(cut): n = f'Arm{k}_{i}'; m.joint(n, f(c), (0, 1, .4), amp*(.5+.5*i), .45, k*.8-i*.8, par); par = n; names.append(n)
        part = lambda u: names[0 if u < cut[1] else 1 if u < cut[2] else 2]
        T = Loft(f, [(0, r), (.5, r*.66), (1, .16)], up=(0, 1, 0), transport=True)
        m.loft(T, .5, lambda u, a, p: mix(G2, G3, u*.75+m.rnd.random()*.25) if (u*15) % 1 > .16 else PK, part=part)
        n = int(T.L/1.0)
        for i in range(n):
            u = .06+.9*i/n
            for s in (-1, 1):
                p, nn, t, _ = T.at(u, -90+s*27); q = T.W(u)*.44; m.add(p+nn*.08, frame(nn, t), (q, .25, q), PK, part=part(u)); m.add(p+nn*.2, frame(nn, t), (q*.5, .14, q*.5), GL, part=part(u), j=.03)
        return f, part
    tent(0, [(1.6, 5, -1.8), (4.4, 2.0, -5.0), (7.6, .9, -6.2), (9.6, 2.6, -4.4), (8.6, 4.4, -3.4), (7.7, 3.4, -4.0)])
    tent(1, [(-1.6, 5, -1.8), (-3.8, 1.6, -5.6), (-6.6, .8, -8.0), (-9.4, 1.5, -7.4), (-9.6, 3.8, -6.2), (-8.4, 4.0, -6.0)])
    tent(2, [(2.8, 5, .5), (6.8, 1.8, 1.0), (11, .9, 2.2), (13.6, 1.8, .6), (12.9, 3.8, -.6), (11.7, 3.1, 0)])
    tent(3, [(-2.8, 5, .5), (-6.8, 1.8, 1.4), (-11, .9, 3.0), (-13.4, 1.8, 1.2), (-12.6, 3.8, .3), (-11.5, 3.1, 1)])
    tent(4, [(1.8, 5, 2.2), (4.4, 1.6, 5.8), (6.8, .9, 9.2), (9.6, 1.6, 9.4), (9.8, 3.6, 8.2)])
    tent(5, [(-1.8, 5, 2.2), (-4.4, 1.6, 5.8), (-6.8, .9, 9.2), (-9.6, 1.6, 9.2), (-9.6, 3.6, 7.8)])
    f, _ = tent(6, [(2.9, 5.6, -.9), (6.6, 5.0, -2.2), (9.0, 8.6, -2.6), (8.0, 12.4, -2.8), (9.4, 15.6, -3.0), (11.2, 16.0, -3.0)], 1.2, 5)
    g, _ = tent(7, [(-2.9, 5.6, -.9), (-6.6, 5.0, -2.2), (-9.2, 8.8, -2.8), (-8.2, 12.8, -2.8), (-9.8, 16.0, -3.0), (-11.6, 15.6, -3.2)], 1.2, 5)
    # anchor swinging from one arm
    p = f(.985); k = 'Arm6_2'; I1, I2 = '#5b6675', '#7e8b9b'
    for i in range(4): m.box(p+V(0, -.6-i*.7, 0), (.5 if i % 2 else .25, .85, .25 if i % 2 else .5), I2, part=k)
    q = p+V(0, -3.4, 0); m.bar(q, q-V(0, 5, 0), .62, .62, I1, part=k); m.bar(q+V(-1.5, -.8, 0), q+V(1.5, -.8, 0), .5, .5, '#8a5a2e', part=k)
    for s in (-1, 1):
        m.rod([q-V(0, 4.9, 0), q+V(s*1.5, -4.6, 0), q+V(s*2.4, -3.2, 0)], .4, .3, 6, I1, part=k); m.spike(q+V(s*2.2, -3.6, 0), (s*.35, 1, 0), 1.5, 1.1, .6, I2, part=k)
    # ghost lantern on the other
    p = g(.985)+V(0, -.9, 0); k = 'Arm7_2'; m.bar(p+V(0, .7, 0), p-V(0, .7, 0), .2, .2, I2, part=k)
    for y, w in ((-.8, .7), (-1.05, 1.5), (-3.35, 1.5), (-3.6, 1.1)): m.box(p+V(0, y, 0), (w, .28, w), '#d9a02e', part=k)
    m.box(p+V(0, -2.2, 0), (1.0, 2.0, 1.0), ('#8dffe0', True), part=k)
    for x in (-.58, .58):
        for z in (-.58, .58): m.box(p+V(x, -2.2, z), (.2, 2.1, .2), '#b57d1c', part=k)
    # crown: the pirate ship it swallowed, wedged on its head
    o = V(0, 15.7, 2.2); Rm = euler(28, -10, 9); a0 = len(m.B)
    W1, W2, W3 = '#8a5a35', '#6b4227', '#a8744a'
    H = Loft([(0, .5, -5.4), (0, 0, -3), (0, 0, 2), (0, .5, 4.6)], [(0, .25), (.22, 1.5), (.6, 1.9), (1, 1.45)], [(0, 1.0), (.22, 1.5), (.6, 1.6), (1, 1.7)], e=2.4)
    m.loft(H, .5, lambda u, a, p: None if 40 < a < 140 or (abs(p[2]-.6) < .8 and p[0] > 0 and p[1] < .3 and m.rnd.random() < .8) else (W3 if int(p[1]*2+9) % 3 == 0 else W1 if m.rnd.random() > .3 else W2), aspect=2.2, thick=.35)
    for i in range(16): z = -4+i*.55; m.box((0, .75, z), (2*H.W((z+5.4)/10)*.86, .25, .5), W3 if i % 2 else W1)
    for s in (-1, 1):
        for i in range(15): z = -4.2+i*.6; m.box((s*H.W((z+5.4)/10)*.95, 1.55, z), (.22, .75, .22), W2)
        m.sheet([(s*1.1, 1.95, -4.3), (s*1.75, 1.95, 4.2)], [(s*1.1, 2.15, -4.3), (s*1.75, 2.15, 4.2)], 14, 1, .35, '#d9a02e')
        for z in (-1.8, 1.9): m.box((s*1.9, .1, z), (.35, .55, .55), '#1b1626'); m.bar((s*1.7, .1, z), (s*2.6, .1, z), .34, .34, '#3a3f4d')
    m.box((0, 2.4, 3.7), (2.9, 1.9, 1.5), W1); m.box((0, 3.45, 3.7), (3.3, .3, 1.9), W3)
    for x in (-.8, 0, .8): m.box((x, 2.5, 4.5), (.5, .7, .15), ('#8dffe0', True))
    m.bar((0, .7, -.4), (.2, 8.6, -.4), .5, .5, W2); m.bar((0, .9, -5), (0, 2.8, -8.2), .36, .36, W2)
    m.bar((-2.9, 6.9, -.6), (3.1, 7.3, -.6), .3, .3, W2); m.bar((-2.3, 3.2, -.6), (2.6, 3.0, -.6), .28, .28, W2)
    m.sheet([(-2.6, 6.8, -.7), (2.8, 7.1, -.7)], [(-2.1, 3.4, -.7), (2.4, 3.2, -.7)], 11, 8, .16, lambda u, v: None if (u > .62 and v > .55 and m.rnd.random() < .7) or (v > .9 and m.rnd.random() < .4) else ('#2a2440' if math.hypot(u-.45, (v-.45)*.8) < .15 else '#d9d3ea' if m.rnd.random() > .2 else '#b8aed6'), bow=lambda u, v: V(0, 0, -.9*sin(pi*v)*sin(pi*u)))
    m.sheet([(.2, 8.5, -.4), (.2, 7.7, -.4)], [(2.2, 8.7, .1), (2.0, 7.9, .1)], 2, 5, .1, '#2a2440')
    for i in range(a0, len(m.B)): b = m.B[i]; m.B[i] = (o+Rm@b[0]*.92, Rm@b[1], tuple(x*.92 for x in b[2]), *b[3:])
    return m

ALL = [('Shallows', 'Common', shrimp), ('Shallows', 'Legendary', buff_crab), ('Coral Reef', 'Common', clownfish), ('Coral Reef', 'Legendary', hammerhead),
       ('Kelp Forest', 'Common', kelp_bass), ('Kelp Forest', 'Secret', kelp_dragon), ('Deep Blue', 'Common', tuna), ('Deep Blue', 'Secret', megalodon),
       ('Shipwreck Graveyard', 'Common', rusty_piranha), ('Shipwreck Graveyard', 'Legendary', ghost_kraken)]
