"""Builds the hand-off: data/ (MANIFEST.json + Luau data modules) and the zip for the local Claude Code session.
Usage: python3 build_package.py [output.zip]"""
import glob, hashlib, importlib.util, io, json, os, re, struct, sys, zipfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import kit
FOLDERS = ["ores", "wood", "deposits", "machines", "stations", "tools", "armor", "accessories", "creatures/animals", "creatures/enemies", "creatures/bosses"]
SHEET = re.compile(r"^All[A-Z]")
MOTION = {k: v for k, v in json.load(open("animations/machine_motion.json")).items() if k[0] != "_"}
WEAR = {"Helmet": "Head", "Chest": "UpperTorso", "Shoulder": "UpperArm", "Bracer": "LowerArm", "Belt": "LowerTorso", "Thigh": "UpperLeg", "Knee": "LowerLeg", "Boot": "LowerLeg"}

def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
r = lambda v, n=3: [round(float(x), n) + 0. for x in v]

PORTS = {}
class PortKit(kit.Kit):
    def port(s, x, z, kind, ry=0, y=0, w=3.3):
        p = s.R @ kit.V(x, y, z) + s.T; d = s.R @ kit.rot(0, ry, 0) @ kit.V(0, 0, 1)
        s.log.append({"kind": kind, "cell": r([round(p[0] / 2) * 2, round(p[1] / 4) * 4, round(p[2] / 2) * 2], 1), "facing": r(np.round(d), 0)}); super().port(x, z, kind, ry, y, w)
for g in load("machines/generate_machines.py").GROUPS.values():
    for n, f in g.items(): k = PortKit(1); k.log = []; f(k); PORTS[n] = k.log
P = lambda kind, cell, facing: {"kind": kind, "cell": cell, "facing": facing}
for t in ("Bronze", "Electrum", "Hellsteel"):
    PORTS["Conveyor_" + t] = [P("in", [0, 0, -2], [0, 0, -1]), P("out", [0, 0, 2], [0, 0, 1])]
    PORTS["Corner_" + t] = [P("in", [0, 0, -2], [0, 0, -1]), P("out", [2, 0, 0], [1, 0, 0])]
    PORTS["CornerRight_" + t] = [P("in", [0, 0, -2], [0, 0, -1]), P("out", [-2, 0, 0], [-1, 0, 0])]
    PORTS["Ramp_" + t] = [P("in", [0, 0, -2], [0, 0, -1]), P("out", [0, 4, 2], [0, 0, 1])]
    PORTS["Drill_" + t] = [P("in", [0, 0, -2], [0, 0, -1]), P("out", [0, -4, 2], [0, 0, 1])]
    # a drill stands on a deposit; its chute ends over the belt one block down, right in front of the deposit
C = lambda kind, a: P(kind, r([2 * np.sin(np.radians(a)), 0, 2 * np.cos(np.radians(a))], 0), r([np.sin(np.radians(a)), 0, np.cos(np.radians(a))], 0))
for n, i, o in (("Splitter", [180], [0, 90, 270]), ("Merger", [90, 180, 270], [0]), ("Filter", [180], [0, 90]), ("OverflowGate", [180], [0, 270])): PORTS[n] = [C("in", a) for a in i] + [C("out", a) for a in o]
PORTS["Packer"].append(P("out", [0, 0, 6], [0, 0, 1])); PORTS["Tunnel"] = [P("in", [0, 0, -2], [0, 0, -1])]; PORTS["WaterPump"] = [P("out", [0, 0, 4], [0, 0, 1])]
weld = load("accessories/generate_accessories.py").WELD

def read(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def views(g, blob, i): v = g["bufferViews"][i]; o = v.get("byteOffset", 0); return blob[o:o + v["byteLength"]]
models, sets = {}, {}
for folder in FOLDERS:
    for f in sorted(glob.glob(folder + "/*.glb")):
        name = os.path.basename(f)[:-4]
        if SHEET.match(name): continue
        g, blob = read(f); cat = folder.split("/")[0]; parts = {}; tris = 0; lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for node in g["nodes"]:
            if "mesh" not in node: continue
            pr = g["meshes"][node["mesh"]]["primitives"]; ac = [g["accessors"][p["attributes"]["POSITION"]] for p in pr]; t = np.array(node.get("translation", [0, 0, 0]) if "skin" not in node else [0, 0, 0])
            a, b = np.min([x["min"] for x in ac], 0) + t, np.max([x["max"] for x in ac], 0) + t; lo, hi = np.minimum(lo, a), np.maximum(hi, b)
            tris += sum(g["accessors"][p["indices"]]["count"] if "indices" in p else x["count"] for p, x in zip(pr, ac)) // 3; parts[node["name"]] = {"centre": r((a + b) / 2), "size": r(b - a)}
        key = hashlib.md5(b"".join(views(g, blob, i["bufferView"]) for i in g["images"])).hexdigest(); sets.setdefault(key, cat.capitalize() + ("Basic" if cat == "tools" and g["materials"][0]["name"] == "ToolAtlas" else ""))
        if key in sets and cat in ("machines", "stations", "accessories"): sets[key] = "Machines"
        m = {"category": cat, "file": f"models/{f}", "triangles": tris, "size": r(hi - lo, 2), "textures": key, "parts": parts}
        if cat == "creatures":
            m["group"] = folder.split("/")[1]; B = {}
            def walk(i, p):
                q = p + np.array(g["nodes"][i].get("translation", [0, 0, 0])); B[g["nodes"][i]["name"]] = r(q); [walk(c, q) for c in g["nodes"][i].get("children", [])]
            kids = {c for x in g["nodes"] for c in x.get("children", []) if "mesh" not in g["nodes"][c]}; J = set(g["skins"][0]["joints"])
            [walk(j, np.zeros(3)) for j in J if not any(j in g["nodes"][q].get("children", []) for q in J)]; m["bones"] = B
            lua = open(f"animations/Clips/{name}.lua").read(); m["clips"] = {c: {"seconds": float(d), "loop": l == "true"} for c, d, l in re.findall(r"^\t(\w+) = \{dur = ([\d.]+), loop = (\w+)", lua, re.M)}
        if PORTS.get(name) and cat == "machines": m["ports"] = PORTS[name]
        if name in MOTION: m["moving"] = list(MOTION[name])
        if cat in ("machines", "stations", "deposits"): s = m["size"]; m["blocks"] = [max(1, int(round(s[0] / 4 + .02 - .12 * (s[0] % 4 < .6)))), max(1, int(round(s[2] / 4 + .02 - .12 * (s[2] % 4 < .6))))]
        if name.startswith("Drill_"): m["blocks"] = [1, 1]
        if cat == "armor":
            w = {}
            for p in parts:
                q = p[len(name) + 1:]
                if q == "Body": q = {"Helmet": "Helmet", "Chestplate": "Chest", "Leggings": "Belt"}.get(name.split("_")[1], q)
                w[p] = next(((side + v) if side else v for k, v in WEAR.items() for side in ("Left", "Right", "") if q == side + k), None) or q
            m["weldTo"] = w
        if cat == "accessories": m["weldTo"] = {p: weld[name.split("_")[0]] for p in parts}
        m["collision"] = "Box" if cat in ("ores", "wood", "deposits") else "None" if cat in ("tools", "armor", "accessories") or (cat == "creatures") else "Hull"
        assert name not in models, name; models[name] = m
for m in models.values(): m["textures"] = sets[m["textures"]]
bad = [n for n, d in MOTION.items() for p in d if f"{n}_{p}" not in models[n]["parts"]]; assert not bad, bad
os.makedirs("data", exist_ok=True)
json.dump({"units": "studs, 1 block = 4 studs", "axes": "+X left, +Y up, +Z front", "models": models}, open("data/MANIFEST.json", "w"), indent=1)

def lua(v, k=None):
    if isinstance(v, dict): return "{" + ", ".join(f"{a} = {lua(b)}" if re.match(r"^[A-Za-z_]\w*$", str(a)) else f"[{json.dumps(a)}] = {lua(b)}" for a, b in v.items()) + "}"
    if isinstance(v, (list, tuple)): return "{" + ", ".join(lua(x) for x in v) + "}"
    return "true" if v is True else "false" if v is False else "nil" if v is None else json.dumps(v)
KEEP = ("category", "textures", "collision", "parts", "bones", "ports", "blocks", "weldTo")
head = "-- Generated by build_package.py. Do not edit by hand.\nreturn {\n"
open("data/ModelData.lua", "w").write(head + "".join(f"\t{n} = {lua({k: m[k] for k in KEEP if k in m})},\n" for n, m in models.items()) + "}\n")
open("data/MachineMotion.lua", "w").write(head + "".join(f"\t{n} = {lua(d)},\n" for n, d in MOTION.items()) + "}\n")
print(len(models), "models,", sum(m["triangles"] for m in models.values()), "tris; ModelData", os.path.getsize("data/ModelData.lua") // 1000, "KB")
if len(sys.argv) > 1:
    out, top = sys.argv[1], "RobloxGame/"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        put = lambda a, b: z.write(a, top + b)
        def pic(a, b):
            if a.endswith(".gif"): return put(a, b)
            im = Image.open(a).convert("RGB"); im.thumbnail((1800, 1800)); o = io.BytesIO(); im.save(o, "JPEG", quality=85); z.writestr(top + b[:-4] + ".jpg", o.getvalue())
        for m in models.values(): put(m["file"][7:], m["file"])
        for f in glob.glob("docs/*"): put(f, os.path.basename(f) if os.path.basename(f) in ("CLAUDE.md", "START_HERE.md") else f)
        for f in glob.glob("studio/*.lua"): put(f, f)
        for f in ("ModelData.lua", "MachineMotion.lua"): put("data/" + f, "studio/" + f)
        put("data/MANIFEST.json", "data/MANIFEST.json")
        for f in glob.glob("animations/Clips/*.lua"): put(f, "studio/CreatureClips/" + os.path.basename(f))
        for f in glob.glob("animations/*.gif") + glob.glob("animations/*.png"): pic(f, "previews/" + os.path.basename(f))
        for d in sorted({x.split("/")[0] for x in FOLDERS}):
            for f in glob.glob(d + "/*.png") + glob.glob(d + "/*.gif"): pic(f, f"previews/{d}_{os.path.basename(f)}")
        for f in glob.glob("*.py") + glob.glob("*/generate_*.py") + ["animations/clips.js", "animations/bake.js", "animations/viewer.js", "animations/machine_motion.json"]:
            if os.path.exists(f): put(f, "source/" + f)
    print(out, os.path.getsize(out) // 10**6, "MB")
