"""python export_factory.py <roblox-blocks dir>  -- writes automation/factory/models.json for the factory page and the Lua layout test."""
import sys,os,json,base64; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auto_set import *; from io import BytesIO; import bpy,numpy as np; from factory_layout import LAYOUT; from PIL import Image
OUT=os.path.abspath(sys.argv[1]); bpy.ops.wm.read_factory_settings(use_empty=True); kit=vox.kit if hasattr(vox,'kit') else __import__('kit'); rows=math.ceil(len(kit.NAMES)/16); PAL={}; pal=[]; hx=lambda c:''.join('%02x'%int(round(v*255)) for v in c)
def pack(o):
    P=[]
    for pn,me,pos in o.done():
        co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); T=np.zeros(len(me.polygons)*3,int); me.polygons.foreach_get('vertices',T); uv=me.uv_layers[0].data; c=[]
        for p in me.polygons:
            u=uv[p.loop_start].uv; k=(round(u[0]*96-.5),round((1-u[1])*rows-.5))
            if k not in PAL: PAL[k]=len(pal); pal.append(hx(vox.shades(kit.NAMES[k[1]*16+k[0]//6])[k[0]%6]))
            c.append(PAL[k])
        v=co[T]; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); P.append(dict(n=pn,at=[round(pos.x,3),round(pos.z,3),round(-pos.y,3)],v=base64.b64encode((v*256).round().astype('<i2').tobytes()).decode(),c=base64.b64encode(np.array(c,'<u2').tobytes()).decode()))
    return P
AX=dict(x=[-1,0,0],y=[0,0,1],z=[0,1,0]); M={}; I={}
for n in dict.fromkeys(l[0] for l in LAYOUT):
    d=MS[n]; o=Mac(n,d['cells']); d['fn'](o); M[n]=pack(o); w,dp,h=d['cells']
    I[n]=dict(cells=[w,h,dp],cat=d['cat'],desc=d['desc'],watts=d.get('watts',0),secs=d.get('secs',0),ports=[dict(k=k,at=[-(q[0]-o.W/2)*H,q[2]*H,(q[1]-o.D/2)*H],f=[-r[0],r[2],r[1]]) for k,q,r in o.ports],anim={p:{k:([AX[v[0]],*v[1:]] if isinstance(v,tuple) and isinstance(v[0],str) else v) for k,v in a.items()} for p,a in o.anim.items()})
G={n:pack(goods(n)) for n in 'CopperOre CopperDust CopperBar CopperPlate Log Planks StoneChunk WheatSheaf CaughtFish PotionVial'.split()}
def png(im): b=BytesIO(); im.save(b,'PNG'); return base64.b64encode(b.getvalue()).decode()
tex={}
for n in 'MeadowGrass Dirt PackedDirt Stone CopperOre StoneBrick OakPlanks Sand Basalt'.split(): p=f'{OUT}/textures/tile/{n}'; f=lambda q:Image.open(q).convert('RGB').resize((16,16),Image.NEAREST); tex[n]=[png(f(p+'.png')),png(f(p+'_top.png' if os.path.exists(p+'_top.png') else p+'.png'))]
place=[]
for n,x,y,z,t in LAYOUT: w,d,_=MS[n]['cells']; w=d if t%2 else w; place.append([n,-(x+w-1),z,y,t])
json.dump(dict(palette=pal,tiers={k:[hx(c) for c in vox.shades(m)] for k,m in TIERS.items()},models=M,goods=G,info=I,tiles=tex,layout=place),open(OUT+'/automation/factory/models.json','w'),separators=(',',':')); print('REPORT',len(M),len(G),os.path.getsize(OUT+'/automation/factory/models.json')//1024,'KB')
