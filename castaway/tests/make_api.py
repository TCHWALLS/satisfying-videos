"""Builds tests/api.json (members of every class the game touches) from a clone of github.com/Roblox/creator-docs.
usage: python3 tests/make_api.py <creator-docs>/content/en-us/reference/engine"""
import json, re, sys, glob, yaml, os
root = sys.argv[1]
src = "".join(open(f).read() for f in glob.glob("src/**/*.luau", recursive=True))
names = {os.path.basename(f)[:-5] for f in glob.glob(root + "/classes/*.yaml")}
want = {n for n in names if re.search(r"\b%s\b" % n, src)} | {"Part", "Model", "BodyColors", "PlayerGui", "Terrain", "Camera", "InputObject", "StarterGui", "ModuleScript", "LocalScript", "Script", "StarterPlayer", "Folder", "ServerScriptService"}
out, todo = {}, list(want)
while todo:
    n = todo.pop()
    if n in out or n not in names: continue
    d = yaml.safe_load(open(f"{root}/classes/{n}.yaml"))
    tail = lambda s: re.split(r"[:.]", s)[-1]
    sec = lambda m: (m.get("security") or {}).get("write", "None") if isinstance(m.get("security"), dict) else "None"
    out[n] = {
        "inherits": d.get("inherits") or [],
        "props": {tail(m["name"]): [(m.get("type") or "").replace("Datatype.", ""), "ReadOnly" not in (m.get("tags") or []) and sec(m) == "None", "Deprecated" in (m.get("tags") or [])] for m in d.get("properties") or []},
        "methods": {tail(m["name"]): sum(1 for p in m.get("parameters") or [] if p.get("default") is None and p.get("type") != "Tuple" and p.get("name") != "timeOut" and not str(p.get("type")).endswith("?")) for k in ("methods",) for m in d.get(k) or []},
        "events": [tail(m["name"]) for m in d.get("events") or []],
    }
    todo += out[n]["inherits"]
json.dump(out, open("tests/api.json", "w"), separators=(",", ":"), sort_keys=True)
print(len(out), "classes")
