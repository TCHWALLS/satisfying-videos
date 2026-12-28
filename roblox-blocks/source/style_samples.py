import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import tempfile; S=tempfile.gettempdir()+'/'
import rig,kit,vox,bpy,math; from mathutils import Vector as V,Matrix
from rig import *; import it,items_a,items_b; from sculpt import *
class VI(vox.Rec,it.It): pass
M={}
def mk(n,h=.2):
    def d(f): o=Sc(n,h); f(o); M[n]=o
    return d
@mk('Fox')
def _(o):
    z=quadruped(o,'fOrange',5,4,(-6,7),6,3,'fDark','fWhite','fWhite')
    o.j('Head',(0,-6,11),'Body').b('fOrange',5,(-13,-5),(9,17),1); o.s('fWhite',(2,5),(-14,-9),(9,12)); o.b('fWhite',2,(-16,-13),(9,12)); o.b('ink',1,(-17,-15),(11,13)); o.b('fWhite',1,(-14,-13),(12,15))
    o.s('ink',(3,4),(-14,-13),(13,15)); o.s('petW',(3,4),(-14,-13),(14,15)); o.s('ink',(3,4),(-14,-13),(12,14))
    for k,(a,b) in enumerate(((2,5),(2,5),(3,5),(3,4))): o.s('fOrange' if k<2 else 'fDark',(a,b),(-9,-7),(17+k,18+k))
    o.s('fDark',(3,4),(-10,-9),(17,19))
    o.j('Tail',(0,7,9),'Body').b('fOrange',2,(6,9),(8,12)); o.b('fOrange',3,(8,15),(8,15),1); o.b('fWhite',3,(14,17),(10,16),1); o.b('fWhite',1,(17,18),(13,16))
@mk('MoonHowler',.25)
def _(o):
    z=quadruped(o,'fDark',7,5,(-8,9),8,3,'ink'); o.b('fDark',6,(-10,-1),(7,18),2); paint(o,'fGrey',lambda x,y,k:y<-8 and k<14); [o.s('fGrey',(0,1),(-7+i*3,-5+i*3),(17-i//2,20-i//2)) for i in range(6)]
    for i in range(6): o.s('ink',(0,1),(-6+i*3,-4+i*3),(18-i//2,21-i//2))
    o.j('Head',(0,-9,16),'Body').b('fDark',5,(-18,-9),(14,23),1); o.b('fGrey',3,(-24,-17),(15,19),1); o.b('fDark',2,(-24,-17),(18,20)); o.b('ink',1,(-25,-23),(18,20))
    o.at('Head').b('ink',3,(-23,-17),(14,15)); o.s('bone',(2,3),(-23,-22),(12,15)); o.s('bone',(2,3),(-20,-19),(13,15)); o.s('fDark',(1,5),(-19,-17),(21,23)); o.glow('eyeR',{(x,-19,z) for x in(2,3,-3,-4) for z in(19,20)}|{(4,-19,20),(-5,-19,20)})
    for k,(a,b) in enumerate(((2,5),(2,5),(3,5),(3,5),(4,5))): o.s('fDark',(a,b),(-13,-10),(23+k,24+k))
    o.s('petR',(3,4),(-14,-13),(23,26)); o.glow('eyeR',{(x,-14,21) for x in(0,-1)}|{(x,-19,23) for x in()})
    o.j('Tail',(0,9,13),'Body').line('fDark',[(-.5,9,12),(-.5,14,14),(-.5,18,18)],4,w2=5); o.line('fGrey',[(-.5,18,19),(-.5,20,22)],3,w2=1)
    for n in('LegFL','LegFR','LegBL','LegBR'):
        s=1 if n[-1]=='L' else -1; o.at(n); y=min(c[1] for c in o.G[n])
        for i in(0,2): o.put('bone',[((2+i if s>0 else -3-i),y-1,0)])
@mk('FrostMatriarch',.3)
def _(o):
    z=quadruped(o,'fWhite',12,6,(-9,10),10,4,'chitB'); o.b('snow',7,(-12,0),(12,25),3); [o.b('snow',(x,x+2),(-13+abs(x+1)//3,-10),(9+abs(x+1)//2,16)) for x in range(-7,6,3)]
    for x,y,k in((-1,-6,8),(-1,0,10),(-1,6,7),(3,-3,6),(-5,-3,6),(3,4,6),(-5,4,6)):
        for t in range(k): w=2 if t<k*.6 else 1; o.b('Ice' if t<k-2 else 'Diamond',(x,x+w),(y,y+w),(21+t,22+t))
    o.j('Head',(0,-10,23),'Body').b('fWhite',4,(-14,-8),(19,31),1); o.b('fWhite',5,(-19,-9),(28,37),2); o.b('snow',3,(-24,-18),(28,33),1); o.b('chitB',2,(-25,-23),(30,33)); o.b('ink',2,(-24,-19),(28,29)); o.glow('eyeB',{(x,-20 if x in(3,-4) else -19,z) for x in(3,4,-4,-5) for z in(32,33,34)})
    o.at('Head').s('fWhite',(3,5),(-20,-17),(35,36)); o.s('fWhite',(5,10),(-13,-11),(33,36)); o.s('petB',(6,9),(-14,-13),(34,35)); o.glow('frost',{(x,-20,z) for x in(0,-1) for z in(34,35,36,37)})
    for a in([(3,-13,37),(5,-12,42),(10,-11,46),(13,-12,52),(12,-13,58)],[(6,-12,43),(5,-13,49)],[(10,-11,46),(15,-13,48),(18,-14,53)],[(12,-12,50),(16,-12,55)]): o.at('Head').line('Ice',a,3,True,2)
    for x in(13,-14): pass
    [o.at('Head').put('Diamond',[(x,y,z),(-1-x,y,z)]) for x,y,z in((12,-13,58),(5,-13,49),(18,-14,53),(16,-12,55),(12,-13,59))]
    o.j('Tail',(0,10,20),'Body').b('snow',2,(9,14),(14,21),1); o.b('Ice',1,(12,15),(12,16))
    for n in('LegFL','LegFR','LegBL','LegBR'):
        g=o.G[n]; lo=min(c[0] for c in g if c[2]<4); y=min(c[1] for c in g if c[2]==3); o.at(n).b('snow',(lo-(1 if n[-1]=='R' else 0),lo+5-(0 if n[-1]=='R' else 0)),(y-1,y+5),(2,6),1); o.b('Ice',(lo+1,lo+3),(y-1,y),(6,9))
@mk('Puddlekin')
def _(o):
    o.j('Body',(0,0,0)); o.b('water',7,(-7,7),(0,11),2); o.b('water',8,(-8,8),(0,2),2); o.b('water',5,(-5,5),(11,12)); [o.b('cap',(x,x+a),(-8,-7) if 0 else (-7,-6),(z,z+b)) for x,z,a,b in((-5,8,2,1),(-6,6,1,2))]
    o.art(['.II','.IW','.II'],{'I':'ink','W':'petW'},1,7,-7); o.put('petW',[(2,-7,7),(-3,-7,7)]); o.b('ink',2,(-7,-6),(3,4)); o.s('petR',(5,6),(-7,-6),(4,5)); o.put('ink',[(2,-7,4),(-3,-7,4)])
    o.j('Hat',(0,0,12),'Body').b('lfOak',6,(-5,6),(12,14),2); o.b('grass',4,(-3,4),(14,15),1); o.s('lfPine',(3,8),(-1,2),(12,13)); o.b('petP',1,(-2,0),(15,17)); o.b('petY',1,(-1,0),(17,18)); o.put('petP',[(1,-1,15),(-2,-1,15),(1,-1,16),(-2,-1,16)])
    for n,s in(('L',1),('R',-1)): o.j('Arm'+n,(s*7,0,5),'Body').b('water',(7,10) if s>0 else (-10,-7),(-2,1),(3,6),1)
@mk('Gloombat')
def _(o):
    o.j('Body',(0,0,10)); o.b('fDark',4,(-3,4),(6,12),1); o.b('chit',2,(-4,-3),(7,11)); o.s('fPink',(1,2),(-2,0),(5,6)); o.j('Head',(0,0,12),'Body').b('fDark',5,(-6,4),(11,19),1); o.b('fTan',2,(-7,-5),(12,14)); o.b('ink',1,(-8,-6),(13,15)); o.s('bone',(1,2),(-7,-6),(10,12)); o.glow('eyeY',{(x,-7,z) for x in(2,3,-3,-4) for z in(15,16)}|{(x,-7,17) for x in(3,-4)})
    for k,(a,b) in enumerate(((2,6),(3,7),(3,7),(4,7),(5,7),(6,7))): o.at('Head').s('fDark',(a,b),(-2,0),(18+k,19+k)); k<4 and o.s('fPink',(a+1,b-1),(-3,-2),(18+k,19+k))
    for n,s in(('L',1),('R',-1)):
        o.j('Wing'+n,(s*4,0,11),'Body'); f=lambda x:x if s>0 else -1-x
        for i in range(17):
            top=12+round(5*math.sin(min(1,i/9)*1.5))-max(0,(i-10)//2); bot=top-(9-i//3)+(2 if i%5==0 else 0)-(1 if i%5==3 else 0)
            for z in range(bot,top+1): o.put('fDark' if z>=top-1 or i%5==0 else 'cPurple' if z>bot+1 else 'chit',[(f(4+i),1,z)])
            o.put('fDark',[(f(4+i),0,top)])
        o.put('bone',[(f(13),0,17),(f(13),0,18)])
@mk('BoneMiner')
def _(o):
    o.j('Torso',(0,0,8)); o.b('ink',3,(-1,2),(8,16)); o.b('bone',1,(1,3),(7,17)); [o.b('bone',4,(-2,2),(z,z+1)) for z in(10,12,14)]; o.b('bone',5,(-2,2),(16,17)); [o.b('ink',1,(-2,-1),(z,z+1)) for z in(10,12)]; o.b('leather',4,(-2,3),(7,9)); o.b('brass',1,(-3,-2),(7,9)); o.s('leather',(2,3),(-3,-2),(9,17)); 
    o.j('Head',(0,0,17),'Torso').b('bone',5,(-5,4),(17,26),1); o.s('ink',(1,4),(-6,-4),(20,23)); o.b('ink',1,(-5,-4),(19,20)); o.b('bone',4,(-5,-3),(16,18)); [o.b('ink',(x,x+1),(-6,-4),(16,18)) for x in(-3,-1,1)]; o.glow('eyeR',{(x,-5,z) for x in(2,-3) for z in(21,)}|{(x,-5,21) for x in(1,-2)})
    o.at('Head').b('cYellow',6,(-6,5),(25,29),2); o.b('cYellow',7,(-8,6),(25,26),1); o.b('cOrange',1,(-6,5),(29,30)); o.b('steel',2,(-8,-6),(26,29)); o.glow('flame',{(x,-9,z) for x in(-1,0) for z in(27,28)}|{(x,-9,z) for x in(-1,0) for z in(26,)})
    for n,s in(('L',1),('R',-1)):
        m=lambda a,b:(a,b) if s>0 else (-b,-a); o.j('Leg'+n,(s*2,0,8),'Torso').b('bone',m(1,3),(-1,1),(2,8)); o.b('bone',m(1,4),(-2,1),(4,6)); o.b('leather',m(1,4),(-3,2),(0,3)); o.b('ink',m(1,4),(-3,2),(0,1)); o.j('Arm'+n,(s*6,0,16),'Torso').b('bone',m(5,7),(-1,1),(9,17)); o.b('bone',m(4,7),(-2,2),(15,17)); o.b('bone',m(5,8),(-2,1),(7,10))
    o.at('ArmR'); o.b('Oak',(-7,-6),(-12,4),(8,9)); o.line('Iron',[(-7,-11,2),(-7,-13,5),(-7,-13,11),(-7,-11,14)],1); o.line('steel',[(-7,-10,3),(-7,-12,6),(-7,-12,10),(-7,-10,13)],1); o.b('dark',(-8,-5),(-13,-10),(7,10))
IT=[('CopperPickaxe',.125),('GloomsteelBroadsword',.125),('CinderiteAxe',.125),('VerdaniumHammer',.125),('PumpkinFlail',.125),('HeartwoodX',.125)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; vox.HUE.update(fOrange='f07a26',fDark='3c3650',fGrey='8f93ad',fWhite='f6f3ee',snow='cfe4f7',Ice='74c4f5',water='3d9bff',chit='5d4590',bone='efe4c6'); vox.atlas(S+'va.png')
def mat(n,glow=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(S+'va.png',check_existing=True); t.interpolation='Closest'; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9
    if glow: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.6
    return m
MA,MG=mat('v'),mat('g',1); E=[(n,o.G,o.h) for n,o in M.items()]
for n,h in IT:
    if n not in it.ITEMS: n=next(k for k in it.ITEMS if k.startswith(n[:6]) and it.ITEMS[k][0]=='Weapons')
    o=VI(n); it.ITEMS[n][3](o); E.append((n,vox.build(o,h),h))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.type='ORTHO'; sc.collection.objects.link(cam); sc.camera=cam; cam.rotation_euler=(math.radians(70),0,0); R3=cam.rotation_euler.to_matrix(); up=R3@V((0,1,0)); fw=R3@V((0,0,1))
for i,(n,G,h) in enumerate(E):
    root=bpy.data.objects.new(n,None); sc.collection.objects.link(root); lo=V((9e9,)*3); hi=-lo; tr=0; zs=[c[2] for g in G.values() for c in g]
    for p,g in G.items():
        me=vox.mesh(n+p,g,h,zr=(min(zs),max(zs)))
        if not me: continue
        me.materials.append(MG if p.endswith('Glow') else MA); q=bpy.data.objects.new(n+p,me); q.parent=root; sc.collection.objects.link(q); tr+=2*len(me.polygons)
        for v in me.vertices: lo=V(map(min,lo,v.co)); hi=V(map(max,hi,v.co))
    s=hi-lo; I=n in it.ITEMS; f=8.4/max(s.z*1.0+.2*s.y,math.hypot(s.x,s.y)*.9); rz=math.radians(180+(72 if I else 32)); nc=6 if 0 else 6; r,c=divmod(i,6); root.rotation_euler.z=rz; root.scale=(f,)*3; root.location=V((c*10,0,0))-up*r*10-(Matrix.Rotation(rz,3,'Z')@((lo+hi)/2))*f; print('V',n,sum(map(len,G.values())),tr)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; g=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); g.inputs[0].default_value=(.6,.7,.9,1); g.inputs[1].default_value=.75
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sun.data.energy=2.6; sun.rotation_euler=(.75,-.3,.3); sc.collection.objects.link(sun)
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=2100; sc.render.resolution_y=700; cam.data.ortho_scale=60; cam.data.clip_end=2000; cam.location=V((25,0,0))-up*5+fw*500; sc.render.filepath=S+'sty.png'; bpy.ops.render.render(write_still=True)
