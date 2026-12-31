-- lune run tests/export.luau <outdir> <what>   Dumps generated art so tests/preview.html can draw it.
local load = require("./loader")
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local V3 = require("@lune/roblox").Vector3.new
local Shapes, Hand, Textures, MeshData, Fracture = load("Shapes"), load("HandModel"), load("Textures"), load("MeshData"), load("Fracture")
local args = require("@lune/process").args
local out, what = args[1], args[2]
if not fs.isDir(out) then fs.writeDir(out) end

local function save(name, m)
	local nv, nt = #m.p, #m.t
	local b = buffer.create(8 + nv * 12 * 4 + nt * 12)
	buffer.writeu32(b, 0, nv) buffer.writeu32(b, 4, nt)
	local o = 8
	for i = 1, nv do
		local p, n, uv, c = m.p[i], m.n[i], m.uv[i], m.c[i]
		for _, v in { p.X, p.Y, p.Z, n.X, n.Y, n.Z, uv.X, uv.Y, c.R, c.G, c.B, m.a[i] } do buffer.writef32(b, o, v) o += 4 end
	end
	for _, t in m.t do for k = 1, 3 do buffer.writeu32(b, o, t[k] - 1) o += 4 end end
	fs.writeFile(`{out}/{name}.mesh`, b)
	local vol = m:volume()
	print(string.format("%-14s %6d verts %6d tris  volume %.3f", name, nv, nt, vol))
	assert(nt < 20000 and nv < 60000, "over Roblox mesh limit: " .. name)
end
local function pix(name, b) fs.writeFile(`{out}/{name}.rgba`, b) end

if what == "tex" then
	for i = 3, #args do
		local n = args[i]
		local t0 = os.clock()
		if n == "ripples" then
			local r = Textures.ripples(128, 32)
			pix("ripple", r[1])
		else
			local s = Textures.make(n, if n == "sand" then 1024 else 512)
			pix(n .. "_c", s.color) pix(n .. "_n", s.normal) pix(n .. "_r", s.rough)
		end
		print(n, os.clock() - t0)
	end
elseif what == "mesh" then
	for i = 1, 5 do save("rock" .. i, Shapes.rock(i * 13, 4, ({ V3(1, .8, 1.1), V3(1.2, .6, .9), V3(.8, 1.3, .7), V3(1, .7, 1), V3(1.3, .5, 1) })[i], 5 + i * 2)) end
	save("trunk", Shapes.trunk(3, 22, 24, 3))
	local fine = Shapes.trunk(3, 40, 60, 3) fine:scale(V3(2, 3.4, 2))
	Shapes.notch(fine, 0.2, V3(1, 0, 0), 1, 0.9, 5) save("chopped", fine)
	save("half", Shapes.halfLog(4)) save("stick", Shapes.stick(4))
	save("frond", Shapes.frond(3, 11, 5.5, false)) save("dryfrond", Shapes.frond(5, 9, 3, true))
	save("bush", Shapes.bush(2)) save("grass", Shapes.grass(2))
	save("nut", Shapes.coconut(1, false)) save("nutopen", Shapes.coconut(1, true))
	local r = Shapes.rock(99, 4, V3(1, .8, 1.1), 8)
	local v = r:volume()
	local a, b = Fracture.split(r, V3(.1, 0, 0), V3(1, .3, .2), .12, 1.7, Shapes.FRESH_ROCK, 4)
	local c, d = Fracture.split(b, V3(-.3, 0, .1), V3(.2, .1, 1), .12, 1.7, Shapes.FRESH_ROCK, 9)
	print("fracture volume in/out", v, a:volume() + c:volume() + d:volume())
	assert(math.abs(v - a:volume() - c:volume() - d:volume()) < 0.02 * v, "fracture lost volume")
	save("shardA", a) save("shardB", c) save("shardC", d)
elseif what == "hand" then
	local t0 = os.clock()
	local s = Hand.build(0.019)
	print("hand built", os.clock() - t0, #s.mesh.p)
	local CF = require("@lune/roblox").CFrame
	local function posed(name, pose, mirror)
		local m = s.mesh:clone()
		local P, N = {}, {}
		local t = os.clock()
		Hand.skin(s, pose, CF.Angles(0.25, 0, 0), mirror, P, N)
		m.p, m.n = P, N
		if mirror then for _, f in m.t do f[2], f[3] = f[3], f[2] end end
		save(name, m) print("  skin ms", (os.clock() - t) * 1000)
	end
	posed("hand_open", Hand.pose(0.12), false)
	posed("hand_fist", Hand.pose(1.25), false)
	-- grip a ball of radius .3 sitting in the palm
	local R = 0.27
	local centre = V3(-0.02, -0.075 - R, -0.27)
	local pose = Hand.wrap(function(p) return R - (p - centre).Magnitude end, 1)
	for f = 1, 5 do print("  grip finger", f, pose[f][1], pose[f][2], pose[f][3]) end
	posed("hand_grip", pose, false)
	local ball = Shapes.rock(21, 4, V3(1, 1, 1), 4) ball:scale(V3(R, R, R))
	for i, p in ball.p do ball.p[i] = p + centre end
	save("gripball", ball)
end
