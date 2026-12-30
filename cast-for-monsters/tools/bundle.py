"""Packs the viewer into few files for publishing: python3 tools/bundle.py <folder>. The page's own fetch calls stay as they are."""
import json, os, shutil, sys
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'viewer'); OUT = sys.argv[1]
os.makedirs(OUT + '/data', exist_ok=True)
zone = {c['file']: c['zone'] for c in json.load(open(V + '/data/roster.json'))['creatures']}
packs = {}
for f in sorted(os.listdir(V + '/data')):
    n = f[:-5]
    k = 'minis' if n.endswith('_Mini') else f'fish{zone[n]}' if n in zone else n.split('_')[0].lower() if n.startswith('Zone') else 'icons' if n.startswith('Icon_') else 'base'
    packs.setdefault(k, {})[n] = json.load(open(f'{V}/data/{f}'))
for k, d in packs.items(): json.dump(d, open(f'{OUT}/data/pack-{k}.json', 'w'), separators=(',', ':'))
where = {n: k for k, d in packs.items() for n in d}
shim = '''<script>{const W=%s,P={},F=window.fetch;window.fetch=(u,o)=>{const m=/data\\/([\\w-]+)\\.json$/.exec(String(u)),k=m&&W[m[1]];if(!k)return F(u,o);
const p=P[k]??=F('data/pack-'+k+'.json').then(r=>{if(!r.ok)throw Error('pack '+k);return r.json()}).catch(e=>{delete P[k];throw e});return p.then(d=>({ok:true,status:200,json:async()=>structuredClone(d[m[1]])}))}}</script>''' % json.dumps(where, separators=(',', ':'))
for f in os.listdir(V):
    if os.path.isfile(f'{V}/{f}') and f != 'index.html': shutil.copy(f'{V}/{f}', OUT)
h = open(V + '/index.html').read(); i = h.index('<script'); open(OUT + '/index.html', 'w').write(h[:i] + shim + '\n' + h[i:])
