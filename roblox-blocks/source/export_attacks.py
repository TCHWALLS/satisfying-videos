"""python export_attacks.py <roblox-blocks dir>  -- writes boss-attacks/models.json for the attack viewer.
Vertices: int16, 1/256 stud, relative to each part's pivot; one palette index per triangle; base64."""
import sys,os,json,base64
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.abspath(sys.argv[1]); _a=sys.argv
from rig import *; import cr_town,cr_foes,cr_more,vox,items_b,items_a
from vox_creatures import SC
from it import It,ITEMS
from PIL import Image
class VCr(vox.Creature,Cr): pass
class VIt(vox.Vox,It): pass
bpy.ops.wm.read_factory_settings(use_empty=True); PAL={}; pal=[]
def pack(o,parents=True):
    P=[]; D=o.done(); names={d[0] for d in D}
    for pn,me,pos in D:
        co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); T=np.zeros(len(me.polygons)*3,int); me.polygons.foreach_get('vertices',T); uv=me.uv_layers[0].data; c=[]
        for p in me.polygons:
            u=uv[p.loop_start].uv; k=(round(u[0]*96-.5),round((1-u[1])*rows-.5))
            if k not in PAL:
                n=k[1]*16+k[0]//6; PAL[k]=len(pal); pal.append(''.join('%02x'%int(round(v*255)) for v in vox.shades(kit.NAMES[n])[k[0]%6]))
            c.append(PAL[k])
        v=co[T]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); q=o.par.get(pn) if parents else None
        while q is not None and q not in names: q=o.par.get(q)
        P.append(dict(n=pn,p=q,at=[round(pos.x,3),round(pos.z,3),round(-pos.y,3)],v=base64.b64encode((v*256).round().astype('<i2').tobytes()).decode(),c=base64.b64encode(np.array(c,'<u2').tobytes()).decode()))
    return P
rows=math.ceil(len(kit.NAMES)/16); M={}
for n,(cat,area,ai,disp,fn) in CREG.items():
    if cat!='Boss': continue
    o=VCr(n); o.big=1.; o.angry=True; fn(o); M[n]=pack(o)
for n in 'FallingRubble ClawShockwave CannonballShot AnchorShot PuppetNeedle PoisonGlob BellShockwave MoltenLadleSplash Fireball LightningStrike StormBolt SungNote GlassSpear IdolBeam TidalWall TideOrb InkComet CompassRay WoodenArrow EmberWave'.split():
    o=VIt(n); o.hmin=.06; ITEMS[n][3](o); M[n]=pack(o,False)
tex={}
import io
def png(im): b=io.BytesIO(); im.save(b,'PNG'); return base64.b64encode(b.getvalue()).decode()
for n in 'Stone Sand Dirt BlightGrass Blightstone CryptBrick BasaltTile Basalt Cloud RadiantStoneTile SunkenTempleBrick MarbleTile VoidglassPlating StoneBrick'.split():
    p=f'{OUT}/textures/tile/{n}'; f=lambda q:Image.open(q).convert('RGB').resize((16,16),Image.NEAREST); tex[n]=[png(f(p+'.png')),png(f(p+'_top.png' if os.path.exists(p+'_top.png') else p+'.png'))]
json.dump(dict(palette=pal,models=M,tiles=tex),open(OUT+'/boss-attacks/models.json','w'),separators=(',',':')); print('REPORT',len(M),len(pal),os.path.getsize(OUT+'/boss-attacks/models.json')//1024,'KB')
