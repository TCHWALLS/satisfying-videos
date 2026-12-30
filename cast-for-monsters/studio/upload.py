#!/usr/bin/env python3
"""Uploads models or mutation textures to Roblox with Open Cloud, so nothing has to be clicked. Python 3.8+, no packages needed.

  export ROBLOX_API_KEY=...            an API key with the "assets" permission (Read and Write)
  python3 upload.py test     --user 123    one creature only (Shrimp). Always do this first
  python3 upload.py models   --user 123    the 297 models, then writes InsertUploaded.luau
  python3 upload.py textures --user 123    the 1100 mutation textures, then fills in ../roblox/scripts/TextureIds.luau

Use --group instead of --user if a group owns the game. Safe to stop and run again: finished uploads are remembered in
uploaded.json, and nothing is uploaded twice. The key is read from the environment only and is never written to a file.
"""
import argparse, glob, json, os, re, sys, threading, time, urllib.error, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', 'roblox'); DONE = os.path.join(HERE, 'uploaded.json')
API = os.environ.get('ROBLOX_API_BASE', 'https://apis.roblox.com') + '/assets/v1/'
LOOKS = ['Golden', 'Neon', 'Frozen', 'Radioactive', 'Prismatic']
lock = threading.Lock()


def call(url, key, body=None, kind=None):
    wait = 2
    for attempt in range(9):
        request = urllib.request.Request(url, data=body, headers={'x-api-key': key, **({'Content-Type': kind} if kind else {})})
        try:
            with urllib.request.urlopen(request, timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors='replace')[:300]
            if e.code != 429 and not (e.code >= 500 and body is None): raise RuntimeError(f'{e.code} {text}')  # a failed upload is not repeated blindly
            pause = float(e.headers.get('retry-after') or wait)
        except urllib.error.URLError as e:
            if body is not None: raise RuntimeError(str(e))
            pause = wait
        time.sleep(pause); wait = min(60, wait * 2)
    raise RuntimeError('gave up after 9 tries')


def upload(path, kind, mime, creator, key):
    name = os.path.splitext(os.path.basename(path))[0]
    info = {'assetType': kind, 'displayName': name[:50], 'description': 'Cast for Monsters', 'creationContext': {'creator': creator}}
    edge = uuid.uuid4().hex
    body = (f'--{edge}\r\nContent-Disposition: form-data; name="request"\r\n\r\n{json.dumps(info)}\r\n--{edge}\r\nContent-Disposition: form-data; '
            f'name="fileContent"; filename="{os.path.basename(path)}"\r\nContent-Type: {mime}\r\n\r\n').encode() + open(path, 'rb').read() + f'\r\n--{edge}--\r\n'.encode()
    job = call(API + 'assets', key, body, f'multipart/form-data; boundary={edge}')
    for i in range(120):
        if job.get('done'):
            if 'response' not in job: raise RuntimeError(json.dumps(job.get('error') or job.get('status') or job)[:300])
            return job['response']['assetId']
        time.sleep(min(10, 1 + i)); job = call(API + job['path'], key)
    raise RuntimeError('still processing after a long wait')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=['test', 'models', 'textures']); p.add_argument('--user'); p.add_argument('--group'); p.add_argument('--at-once', type=int, default=3)
    a = p.parse_args(); key = os.environ.get('ROBLOX_API_KEY')
    if not key or bool(a.user) == bool(a.group): sys.exit('Set ROBLOX_API_KEY and give either --user or --group (the numeric id).')
    creator = {'userId': a.user} if a.user else {'groupId': a.group}
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    if a.what == 'textures': files, kind, mime = [f for f in sorted(glob.glob(ROOT + '/textures/*.png')) if f[:-4].rsplit('_', 1)[1] in LOOKS], 'Image', 'image/png'
    else: files, kind, mime = sorted(glob.glob(ROOT + '/*/*.glb')), 'Model', 'model/gltf-binary'
    if a.what == 'test': files = [f for f in files if f.endswith('/Shrimp.glb') or f.endswith('\\Shrimp.glb')]
    name = os.path.basename; todo = [f for f in files if name(f) not in done]; failed = []; stop = threading.Event()
    print(f'{len(files)} files, {len(files) - len(todo)} already uploaded')

    def one(f):
        if stop.is_set(): return
        try: got = upload(f, kind, mime, creator, key)
        except Exception as e:
            with lock:
                failed.append(name(f)); print('FAILED', name(f), e, flush=True)
                if str(e)[:3] in ('401', '403') or len(failed) >= 10: stop.set()
            return
        with lock:
            done[name(f)] = str(got); json.dump(done, open(DONE + '.tmp', 'w'), indent=0); os.replace(DONE + '.tmp', DONE)
            n = sum(name(x) in done for x in files); print(f'{n}/{len(files)} {name(f)} -> {got}', flush=True)
    with ThreadPoolExecutor(a.at_once) as pool: list(pool.map(one, todo))
    if stop.is_set(): print('Stopped early: fix the error above, then run the same command again.')

    if a.what == 'textures':
        t = {'big': {}, 'mini': {}}
        for f in files:
            if name(f) in done:
                c, look = name(f)[:-4].rsplit('_', 1); mini = c.endswith('_Mini'); t['mini' if mini else 'big'].setdefault(c[:-5] if mini else c, {})[look] = done[name(f)]
        path = os.path.join(ROOT, 'scripts', 'TextureIds.luau'); head = open(path).read().split('return {')[0]
        rows = lambda d: ''.join(f'\t\t{c} = {{ ' + ', '.join(f'{k} = "rbxassetid://{v}"' for k, v in L.items()) + ' },\n' for c, L in sorted(d.items()))
        open(path, 'w').write(head + 'return {\n\tbig = {\n' + rows(t['big']) + '\t},\n\tmini = {\n' + rows(t['mini']) + '\t},\n}\n'); print('wrote', os.path.relpath(path))
    else:
        ids = {name(f)[:-4]: done[name(f)] for f in files if name(f) in done}
        open(os.path.join(HERE, 'InsertUploaded.luau'), 'w').write('''-- Run in Studio in edit mode (Command Bar or execute_luau). Brings the uploaded models into Workspace. Safe to run again.
local AssetService = game:GetService("AssetService")
local ids = {
''' + ''.join(f'\t{k} = {v},\n' for k, v in ids.items()) + '''}
local store = game:GetService("ReplicatedStorage")
local function have(name)
	for _, place in { workspace, store:FindFirstChild("Creatures"), store:FindFirstChild("Models") } do
		if place:FindFirstChild(name) then
			return true
		end
	end
	return false
end
local added, failed = 0, {}
for name, id in ids do
	if not have(name) then
		local worked, model = pcall(AssetService.LoadAssetAsync, AssetService, id)
		if worked and model then
			model.Name = name
			model.Parent = workspace
			added = added + 1
		else
			table.insert(failed, name .. ": " .. tostring(model))
		end
	end
end
print(added .. " models added, " .. #failed .. " failed")
print(table.concat(failed, "\\n"))
'''); print('wrote InsertUploaded.luau with', len(ids), 'models')
    print(len(failed), 'failed'); sys.exit(1 if failed else 0)


if __name__ == '__main__': main()
