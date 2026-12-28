"""python build.py <output dir>  -- needs: pip install bpy pillow numpy"""
import bpy,bmesh,sys,os,math,random,json
from mathutils import Vector,Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from catalog import blocks; from textures import make
OUT=os.path.abspath(sys.argv[1]); S=4.0; H=2.0
for d in('textures/atlas','textures/tile','models'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
class M:
    def __init__(s): s.bm=bmesh.new(); s.d=s.bm.faces.layers.int.new('detail')
    def mark(s,vs,d):
        for f in {f for v in vs for f in v.link_faces}: f[s.d]=d
    def box(s,lo,hi,ch=.08,d=0):
        """Chamfered box, closed, 44 tris."""
        c=[(a+b)/2 for a,b in zip(lo,hi)]; h=[(b-a)/2 for a,b in zip(lo,hi)]; pts=[]
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    g=(sx,sy,sz)
                    for ax in range(3): pts.append(s.bm.verts.new([c[i]+g[i]*(h[i]-(0 if i==ax else ch)) for i in range(3)]))
        r=bmesh.ops.convex_hull(s.bm,input=pts); s.mark(pts,d); return pts
    def hull(s,co,d=1):
        vs=[s.bm.verts.new(p) for p in co]; bmesh.ops.convex_hull(s.bm,input=vs); s.mark(vs,d)
AX=[(Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))),(Vector((-1,0,0)),Vector((0,-1,0)),Vector((0,0,1))),(Vector((0,1,0)),Vector((-1,0,0)),Vector((0,0,1))),(Vector((0,-1,0)),Vector((1,0,0)),Vector((0,0,1))),(Vector((0,0,1)),Vector((1,0,0)),Vector((0,1,0))),(Vector((0,0,-1)),Vector((1,0,0)),Vector((0,-1,0)))]
def nug(m,f,u,v,r,h,rn,n=6,tip=.55):
    N_,U,V=AX[f]; a0=rn.random()*6; h*=rn.uniform(.8,1.2); ring=[]
    for z,k in((-.12,1),(h*.5,.95),(h,tip)):
        for i in range(n):
            a=a0+i*math.tau/n; ring.append(N_*(H+z)+U*(u+math.cos(a)*r*k)+V*(v+math.sin(a)*r*k))
    m.hull(ring)
def crystal(m,f,u,v,r,h,rn):
    N_,U,V=AX[f]; t=U*rn.uniform(-.2,.2)+V*rn.uniform(-.2,.2); c=[]
    for i in range(5):
        a=i*math.tau/5; o=U*(u+math.cos(a)*r)+V*(v+math.sin(a)*r); c+=[N_*(H-.12)+o,N_*(H+h*.55)+o+t*.5]
    c.append(N_*(H+h)+U*u+V*v+t); m.hull(c)
def bricks(m,rn,rough=0):
    m.box((-1.9,)*3,(1.9,)*3,.02)
    for k in range(4):
        z=2-k; j=lambda:rn.uniform(0,rough)
        q=[(-2,0),(0,2)] if k%2==0 else[(-2,2)]
        for x in q:
            for y in q: m.box((x[0]+(j() if x[0]==-2 else 0),y[0]+(j() if y[0]==-2 else 0),z-1),(x[1]-(j() if x[1]==2 else 0),y[1]-(j() if y[1]==2 else 0),z),.07)
def frame(m,w=.3,d=1):
    """Border along all 12 cube edges. Beams butt together, so no faces overlap."""
    e=((-2,-2+w),(2-w,2)); c=.02
    for a in e:
        for b in e:
            m.box((a[0],b[0],-2),(a[1],b[1],2),c,d)
            m.box((-2+w,a[0],b[0]),(2-w,a[1],b[1]),c,d); m.box((a[0],-2+w,b[0]),(a[1],2-w,b[1]),c,d)
def puff(m,c,r):
    v=bmesh.ops.create_icosphere(m.bm,subdivisions=2,radius=r,matrix=Matrix.Translation(c))['verts']; m.mark(v,0)
def shape(b):
    m=M(); rn=random.Random(b['name']); v=b['variant']; core=lambda c=.08,i=0,d=0:m.box((-2+i,)*3,(2-i,)*3,c,d)
    if v=='Log':
        core(.4)
    elif v=='Planks':
        m.box((-1.9,)*3,(1.9,)*3,.02)
        for k in range(4): m.box((-2,-2,1-k),(2,2,2-k),.09)
    elif v=='Polished': core(.22)
    elif v=='GemBlock': core(.6)
    elif v=='Carved':
        core(.08,.12); frame(m,.38,0)
        for f in range(6):
            N_,U,V=AX[f]; m.hull([N_*1.8+U*x+V*y for x,y in((1,0),(-1,0),(0,1),(0,-1))]+[N_*2],0)
        m.mark([x for x in m.bm.verts],0)
    elif v in('Brick','PaintedBrick'): bricks(m,rn)
    elif v=='Cracked': bricks(m,rn,.22)
    elif v=='Mossy':
        bricks(m,rn)
        for f in(0,1,2,3,4):
            for _ in range(2): nug(m,f,rn.uniform(-1.2,1.2),rn.uniform(.3,1.4),rn.uniform(.4,.65),.1,rn,7,.8)
    elif v in('CryptBrick','SunkenTempleBrick'):
        bricks(m,rn)
        for f in range(4):
            if v=='CryptBrick': nug(m,f,0,.0,.45,.12,rn,4,.7)
            else:
                for u in(-1,0,1): nug(m,f,u,0,.26,.12,rn,3,.6)
    elif v=='Tile':
        m.box((-1.9,)*3,(1.9,)*3,.02)
        for x in(-2,0):
            for y in(-2,0):
                for z in(-2,0): m.box((x,y,z),(x+2,y+2,z+2),.1)
    elif v in('Ore','GemOre'):
        core(.12)
        for f in range(6):
            sp=[(-1,.9),(.95,.55),(-.3,-.95),(1.1,-1.1)]; rn.shuffle(sp)
            for u,w in sp[:3]:
                u+=rn.uniform(-.2,.2); w+=rn.uniform(-.2,.2)
                if v=='Ore': nug(m,f,u,w,rn.uniform(.32,.55),.16,rn,rn.choice((5,6)))
                else: crystal(m,f,u,w,rn.uniform(.18,.28),rn.uniform(.35,.6),rn)
    elif v=='Plating':
        core(.1,.08); frame(m,.35,0)
        for f in range(6):
            for x in(-1,1):
                for y in(-1,1): nug(m,f,x*1.35,y*1.35,.14,.0,rn,6,.7)
        m.mark(list(m.bm.verts),0)
    elif v in('GlowGlass','StainedGlass','ClearGlass','Neon'):
        core(.05,.1); frame(m,.22)
    elif v=='Loose':
        core(.16)
        for f in range(6): nug(m,f,rn.uniform(-1.2,1.2),rn.uniform(-1.2,1.2),rn.uniform(.2,.4),.08,rn,6,.7)
    elif v=='Packed':
        for k,(a,z) in enumerate(((-2,-.7),(-.7,.6),(.6,2))): i=.07*(k%2); m.box((-2+i,-2+i,a),(2-i,2-i,z),.08)
    elif v=='Grass':
        m.box((-2,-2,-2),(2,2,1.5),.1); m.box((-2.08,-2.08,1.35),(2.08,2.08,2),.12,1)
        for f in range(4):
            N_,U,V=AX[f]
            for i in range(5):
                u=-1.6+i*.8+rn.uniform(-.1,.1); L=rn.uniform(.3,.9); m.hull([N_*n+U*(u+x)+V*z for n in(1.95,2.06) for x,z in((-.3,1.45),(.3,1.45),(.12,1.4-L),(-.12,1.4-L))])
        for _ in range(7):
            x,y=rn.uniform(-1.6,1.6),rn.uniform(-1.6,1.6); a=rn.random()*6; p=[Vector((x+math.cos(a+i*2.09)*.14,y+math.sin(a+i*2.09)*.14,1.95)) for i in range(3)]; m.hull(p+[Vector((x+rn.uniform(-.15,.15),y,2.0+rn.uniform(.25,.45)))])
    elif v in('Cloud','RainCloud'):
        m.box((-1.7,)*3,(1.7,)*3,.4)
        for x in(-.85,.85):
            for y in(-.85,.85):
                for z in(-.85,.85): puff(m,(x+rn.uniform(-.06,.06),y+rn.uniform(-.06,.06),z+rn.uniform(-.06,.06)),rn.uniform(1.08,1.2))
    elif v=='Hive':
        core(.15)
        for f in range(6):
            for u,w in((0,0),(1.1,.65),(-1.1,.65),(1.1,-.65),(-1.1,-.65),(0,1.3),(0,-1.3)): nug(m,f,u,w,.5,.1,random.Random(0),6,.75)
    elif v=='Cobweb':
        core(.3,.15)
        for f in range(6):
            N_,U,V=AX[f]
            for k in range(4):
                a=k*math.pi/4; D=U*math.cos(a)+V*math.sin(a); E=N_.cross(D); L=1.8 if k%2==0 else 2.4; m.hull([N_*n+D*x+E*y for n in(1.8,2-k*.015) for x in(-L,L) for y in(-.05,.05)])
    elif v=='Thatch':
        for k in range(4): i=0; m.hull([Vector((x*(2 if z==0 else 1.75),y*(2 if z==0 else 1.75),1-k+z)) for x in(-1,1) for y in(-1,1) for z in(0,1)],0)
    elif v in('Gravel','Crumbling'):
        core(.3,.08)
        for f in range(6):
            for u in(-1.2,0,1.2):
                for w in(-1.2,0,1.2):
                    if v=='Gravel' or rn.random()<.55: nug(m,f,u+rn.uniform(-.1,.1),w+rn.uniform(-.1,.1),rn.uniform(.45,.65),.08,rn,6,.7)
        m.mark(list(m.bm.verts),0)
    elif v=='Trap':
        core(.1,.06); frame(m,.3)
        for f in range(4): nug(m,f,0,0,.7,.05,random.Random(1),8,.7)
    elif v=='Conveyor':
        core(.1)
        for k in range(6): y=-1.75+k*.7; m.box((-1.8,y-.12,1.9),(1.8,y+.12,2.1),.03,1)
    elif v=='Bouncy':
        core(.55)
        for f in range(6): nug(m,f,0,0,1.0,.12,random.Random(1),10,.75)
    elif v=='Spike':
        m.box((-2,-2,-2),(2,2,.6),.12)
        for x in(-1.25,0,1.25):
            for y in(-1.25,0,1.25): m.hull([Vector((x+a*.5,y+c*.5,.5)) for a in(-1,1) for c in(-1,1)]+[Vector((x,y,2))])
    elif v=='Bedrock':
        core(.3,.05)
        for f in range(6):
            for u,w in((-.9,.8),(.9,.9),(.1,-.9)): nug(m,f,u,w,rn.uniform(.7,.95),.12,rn,5,.5)
        m.mark(list(m.bm.verts),0)
    else:                                          # Raw stone: chipped, faceted slabs
        core(.2)
        for f in range(6):
            for u,w in((-.8,.8),(.9,-.7)): nug(m,f,u,w,rn.uniform(.6,.9),.07,rn,5,.8)
        m.mark(list(m.bm.verts),0)
    return m
def mesh(b,m):
    bm=m.bm; loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.triangulate(bm,faces=bm.faces)
    uv=bm.loops.layers.uv.new('UVMap'); e=.004
    for f in bm.faces:
        n=f.normal; ax=max(range(3),key=lambda i:abs(n[i])); cell=3 if f[m.d] else(1 if ax==2 and n.z>0 else 2 if ax==2 else 0)
        for l in f.loops:
            p=l.vert.co
            if ax==0: a,c=p.y*(1 if n.x>0 else -1),p.z
            elif ax==1: a,c=p.x*(-1 if n.y>0 else 1),p.z
            else: a,c=p.x,p.y
            a=min(1-e,max(e,(a+2)/4)); c=min(1-e,max(e,(c+2)/4))
            l[uv].uv=((a+cell%2)/2,(c+1-cell//2)/2)
    me=bpy.data.meshes.new(b['name']); bm.to_mesh(me); bm.free()
    if me.attributes.get('detail'): me.attributes.remove(me.attributes['detail'])
    return me
B=blocks(); fam={}; rep=[]
for b in B:
    at,s,t=make(b); p=f"{OUT}/textures/atlas/{b['name']}.png"; at.save(p,optimize=True); s.save(f"{OUT}/textures/tile/{b['name']}.png",optimize=True)
    if b['variant'] in('Grass','Log','Conveyor'): t.save(f"{OUT}/textures/tile/{b['name']}_top.png",optimize=True)
    me=mesh(b,shape(b)); mt=bpy.data.materials.new(b['name']); mt.use_nodes=True; nt=mt.node_tree; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(p); im.interpolation='Closest'; nt.links.new(im.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.35 if b['family'] in('Metal','Gem') and b['variant'] not in('Ore','GemOre') else .85
    if b.get('light') and b['variant'] in('Neon','GlowGlass'): nt.links.new(im.outputs[0],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=.8
    me.materials.append(mt); o=bpy.data.objects.new(b['name'],me)
    c=fam.setdefault(b['family'],bpy.data.collections.new(b['family']))
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    c.objects.link(o); i=b['id']-1; o.location=((i%20)*6,-(i//20)*6,2)
    vs=[v.co for v in me.vertices]; rep.append((b['name'],len(me.polygons),max(abs(x) for v in vs for x in v)))
bpy.context.view_layer.update()
for f,c in fam.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in c.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/models/{f}.glb',export_format='GLB',use_selection=True,export_yup=True)
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/AllBlocks.blend',compress=True)
L=['-- Generated by source/build.py. Block size: 4 studs.','local BlockData = {','\tSize = 4,','\tById = {']
for b in B:
    r,g,bl=(int(b['color'][i:i+2],16) for i in(0,2,4)); x=''.join(f', {k} = true' for k in('light','falls','slippery','transparent','unbreakable') if b.get(k))
    if b.get('tier'): x+=f", tier = {b['tier']}"
    L.append(f"\t\t[{b['id']}] = {{ name = \"{b['name']}\", family = \"{b['family']}\", color = Color3.fromRGB({r}, {g}, {bl}), hardness = {round(b['hardness'],2)}, power = {b.get('power',0)}, drop = {b['id']}{x} }},")
L+=['\t},','\tByName = {},','}','','for id, block in BlockData.ById do','\tblock.id = id','\tBlockData.ByName[block.name] = block','end','','return BlockData','']
open(f'{OUT}/BlockData.lua','w').write('\n'.join(L))
tr=[r[1] for r in rep]; print('REPORT',len(rep),'tris',min(tr),max(tr),sum(tr)//len(tr),'extent',max(rep,key=lambda r:r[2]))
# previews (Cycles CPU)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.55,.65,.85,1); bg.inputs[1].default_value=.7
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=2.6; sun.rotation_euler=(.7,.25,.5); sc.collection.objects.link(sun)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.type='ORTHO'; sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=1000
cam.rotation_euler=(math.radians(52),0,0); fw=cam.rotation_euler.to_matrix()@Vector((0,0,1))
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=90
for o in bpy.data.objects:
    if o.type=='MESH': i=o.location; o.rotation_euler.z=math.radians(28); o.location=(i.x*1.05,i.y*1.25,2)
def shot(n,at,w_,x,y): cam.location=Vector(at)+fw*200; cam.data.ortho_scale=w_; sc.render.resolution_x=x; sc.render.resolution_y=y; sc.render.filepath=f'{OUT}/{n}'; bpy.ops.render.render(write_still=True)
shot('preview.jpg',(60,-33.75,2),128,2400,1000)
