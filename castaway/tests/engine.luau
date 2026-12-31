--!nocheck
-- A strict stand-in for the Roblox engine: enough physics and raycasting to play the game headlessly,
-- and an error for any property, method, event or value type that Roblox's API reference doesn't have.
local serde = require("@lune/serde")
local fs = require("@lune/fs")
local task = table.clone(require("@lune/task")) -- a copy, so tests/film can swap in a simulated clock
local R = require("@lune/roblox")
local API = serde.decode("json", fs.readFile("tests/api.json"))
local V3, CF = R.Vector3, R.CFrame

local E = { problems = {}, parts = {}, stats = { meshes = 0, images = 0, tris = 0 }, folderCount = 0 }
local function problem(msg)
	if not E.problems[msg] then
		E.problems[msg] = true
		print("  API PROBLEM: " .. msg .. "\n" .. debug.traceback("", 3):gsub("\n+", "\n"):sub(1, 700))
	end
end

local function find(class, group, name)
	local c = API[class]
	if not c then return nil end
	if group == "events" then
		if table.find(c.events, name) then return true end
	elseif c[group][name] ~= nil then
		return c[group][name]
	end
	for _, p in c.inherits do
		local r = find(p, group, name)
		if r ~= nil then return r end
	end
	return nil
end
local known = {}
local function lookup(class, group, name)
	local key = class .. group .. tostring(name)
	local v = known[key]
	if v == nil then
		v = find(class, group, name)
		if v == nil then v = false end
		known[key] = v
	end
	if v == false then return nil end
	return v
end
local function isA(class, base)
	if class == base then return true end
	for _, p in (API[class] or { inherits = {} }).inherits do
		if isA(p, base) then return true end
	end
	return false
end

local function signal()
	local s = { list = {} }
	function s:Connect(fn)
		table.insert(s.list, fn)
		return { Disconnect = function() local i = table.find(s.list, fn) if i then table.remove(s.list, i) end end }
	end
	function s:Once(fn) return s:Connect(fn) end
	function s:Wait() return task.wait() end
	function s:Fire(...) for _, f in table.clone(s.list) do task.spawn(f, ...) end end
	return s
end

local DEFAULTS = {
	Size = V3.new(4, 1, 2), CFrame = CF.new(), Transparency = 0, Anchored = false, CanCollide = true, CanTouch = true, CanQuery = true,
	AssemblyLinearVelocity = V3.zero, AssemblyAngularVelocity = V3.zero, Massless = false, CollisionGroup = "Default", Enabled = true,
	Health = 100, MaxHealth = 100, WalkSpeed = 16, MoveDirection = V3.zero, FloorMaterial = R.Enum.Material.Sand, PlatformStand = false,
	Volume = 0.5, Gravity = 196.2, Position = V3.zero, Text = "", Visible = true, Color = R.Color3.new(1, 1, 1),
	RightArmColor3 = R.Color3.fromRGB(180, 130, 100), CharacterAutoLoads = false, KeyCode = R.Enum.KeyCode.Menu, Archivable = true,
	CustomPhysicalProperties = R.PhysicalProperties.new(1, 0.3, 0.5, 1, 1), CelestialBodiesShown = true,
}
local NUM = { float = true, double = true, int = true, int64 = true, number = true }
local function typeOk(want, v, inst)
	local t = typeof(v)
	if want:sub(-1) == "?" then if v == nil then return true end want = want:sub(1, -2) end
	if NUM[want] then return t == "number" and v == v end
	if want == "boolean" or want == "string" then return t == want end
	if want == "ContentId" then return t == "string" end
	if want == "Content" then return t == "table" and v.__content end
	if t == "EnumItem" then return tostring(v):match("^Enum%.(%w+)%.") == want or tostring(v):find(want, 1, true) ~= nil end
	if API[want] then return v == nil or (t == "table" and v.__class ~= nil and isA(v.__class, want)) end
	return t == want
end

local methods = {}
E.methods = methods
local Instance_ = {}
local meta = {}
local function new(class, parent)
	if not API[class] then problem("unknown class " .. class) end
	local self = setmetatable({ __class = class, __p = {}, __kids = {}, __attr = {}, __sig = {}, __parent = nil }, meta)
	self.__p.Name = class
	if isA(class, "BasePart") then
		E.parts[self] = true
		self.__p.Material = R.Enum.Material.Plastic
	end
	if parent then self.Parent = parent end
	return self
end
E.new = new

local function setParent(self, p)
	local old = rawget(self, "__parent")
	if old then local i = table.find(old.__kids, self) if i then table.remove(old.__kids, i) end end
	rawset(self, "__parent", p)
	if p then
		table.insert(p.__kids, self)
	end
end

meta.__tostring = function(s) return s.__class .. ":" .. tostring(s.__p.Name) end
meta.__index = function(self, k)
	local class = rawget(self, "__class")
	if k == "Parent" then return rawget(self, "__parent") end
	if k == "ClassName" then return class end
	if lookup(class, "methods", k) ~= nil then
		local m = methods[k]
		if not m then problem(`mock has no {class}:{k}()`) return function() end end
		local need = lookup(class, "methods", k)
		return function(s, ...)
			if s ~= self then problem(`{class}:{k} called without ':'`) end
			if select("#", ...) < need then problem(`{class}:{k} needs {need} args, got {select("#", ...)}`) end
			return m(s, ...)
		end
	end
	if lookup(class, "events", k) then
		local s = self.__sig[k] or signal()
		self.__sig[k] = s
		return s
	end
	local p = lookup(class, "props", k)
	if p then
		local v = self.__p[k]
		if isA(class, "BasePart") then
			if k == "Position" then return self.CFrame.Position end
			local density = (self.__p.CustomPhysicalProperties or DEFAULTS.CustomPhysicalProperties).Density
			local s = self.__p.Size or DEFAULTS.Size
			if k == "Mass" or k == "AssemblyMass" then return s.X * s.Y * s.Z * 0.52 * density end
			if k == "CurrentPhysicalProperties" then return self.__p.CustomPhysicalProperties or DEFAULTS.CustomPhysicalProperties end
			if k == "AssemblyCenterOfMass" then return self.CFrame.Position end
		end
		if v == nil then v = DEFAULTS[k] end
		return v
	end
	for _, c in self.__kids do if c.__p.Name == k then return c end end
	problem(`{class}.{k} does not exist`)
	return nil
end
meta.__newindex = function(self, k, v)
	local class = rawget(self, "__class")
	if k == "Parent" then setParent(self, v) return end
	local p = lookup(class, "props", k)
	if not p then problem(`{class}.{k} does not exist (write)`) return end
	if not p[2] then problem(`{class}.{k} is not writable from game scripts`) end
	if p[3] then problem(`{class}.{k} is deprecated`) end
	if k == "Size" and isA(class, "BasePart") and math.max(v.X, v.Y, v.Z) > 2048 then problem(`{class} larger than 2048 studs: {v}`) end
	if not typeOk(p[1], v) then problem(`{class}.{k} wants {p[1]}, got {typeof(v)} {tostring(v)}`) end
	if isA(class, "BasePart") and k == "Position" then self.__p.CFrame = CF.new(v) * self.CFrame.Rotation return end
	self.__p[k] = v
end

function Instance_.new(class, parent) return new(class, parent) end

-- generic methods
function methods.GetService(_, n) return E.service(n) end
function methods.WaitForChild(s, n) for _ = 1, 400 do local c = methods.FindFirstChild(s, n) if c then return c end task.wait() end error("WaitForChild timeout " .. n) end
function methods.FindFirstChild(s, n) for _, c in s.__kids do if c.__p.Name == n then return c end end return nil end
function methods.FindFirstChildOfClass(s, n) for _, c in s.__kids do if c.__class == n then return c end end return nil end
function methods.GetChildren(s) return table.clone(s.__kids) end
function methods.GetDescendants(s) local o = {} local function go(x) for _, c in x.__kids do table.insert(o, c) go(c) end end go(s) return o end
function methods.IsA(s, n) return isA(s.__class, n) end
function methods.GetAttribute(s, n) return s.__attr[n] end
function methods.SetAttribute(s, n, v) s.__attr[n] = v end
function methods.Destroy(s)
	for _, c in table.clone(s.__kids) do methods.Destroy(c) end
	setParent(s, nil)
	E.parts[s] = nil
	rawset(s, "__dead", true)
end
function methods.Clone(s)
	local c = new(s.__class)
	c.__p = table.clone(s.__p)
	c.__attr = table.clone(s.__attr)
	for _, k in s.__kids do setParent(methods.Clone(k), c) end
	return c
end
function methods.Play() end
function methods.Emit() end
function methods.AddItem(_, i, t) task.delay(0.05, function() if i.__parent then methods.Destroy(i) end end) end
function methods.Create(_, inst, info, goal) for k, v in goal do inst[k] = v end return { Play = function() end } end
function methods.SetCoreGuiEnabled() end
function methods.UnbindAction() end
function methods.FireServer(s, ...) s.__server:Fire(E.player, ...) end
function methods.RegisterCollisionGroup() end
function methods.CollisionGroupSetCollidable() end
function methods.TakeDamage(s, n) s.__p.Health = math.max(0, s.Health - n) if s.Health == 0 then s.Died:Fire() end end
function methods.ChangeState() end
function methods.PivotTo(s, cf) for _, c in s.__kids do if isA(c.__class, "BasePart") then c.CFrame = cf end end end
function methods.IsKeyDown(_, k) return E.keys[k] == true end
function methods.IsGamepadButtonDown() return false end
function methods.GetGamepadState() return {} end
function methods.BindToRenderStep(_, name, pri, fn) assert(type(pri) == "number") E.render = fn end
function methods.LoadCharacterAsync(plr)
	local m = new("Model", E.workspace)
	m.Name = "Body"
	local r = new("Part", m) r.Name = "HumanoidRootPart" r.CFrame = CF.new(0, 100, 0) r.Size = V3.new(2, 2, 1)
	local h = new("Humanoid", m)
	new("BodyColors", m)
	E.root, E.humanoid = r, h
	plr.__p.Character = m
	plr.CharacterAdded:Fire(m)
end

-- parts
function methods.ApplyImpulseAtPosition(s, j) assert(j == j, "NaN impulse") s.__p.AssemblyLinearVelocity = s.AssemblyLinearVelocity + j / s.Mass end
function methods.GetVelocityAtPosition(s) return s.AssemblyLinearVelocity end
function methods.GetClosestPointOnSurface(s, p)
	local l, h = s.CFrame:PointToObjectSpace(p), s.Size / 2
	return s.CFrame * V3.new(math.clamp(l.X, -h.X, h.X), math.clamp(l.Y, -h.Y, h.Y), math.clamp(l.Z, -h.Z, h.Z))
end
function methods.BulkMoveTo(_, parts, cfs) assert(#parts == #cfs) for i, p in parts do p.__p.CFrame = cfs[i] end end

local function rayBox(part, o, d)
	local cf, h = part.CFrame, part.Size / 2
	local lo, ld = cf:PointToObjectSpace(o), cf:VectorToObjectSpace(d)
	local t0, t1, axis, sgn = 0, 1, nil, 1
	for _, a in { "X", "Y", "Z" } do
		if math.abs(ld[a]) < 1e-9 then
			if math.abs(lo[a]) > h[a] then return nil end
		else
			local s = if ld[a] > 0 then -1 else 1
			local a0, a1 = (s * h[a] - lo[a]) / ld[a], (-s * h[a] - lo[a]) / ld[a]
			if a0 > t0 then t0, axis, sgn = a0, a, s end
			t1 = math.min(t1, a1)
			if t0 > t1 then return nil end
		end
	end
	if not axis then return nil end
	local n = V3.new(if axis == "X" then sgn else 0, if axis == "Y" then sgn else 0, if axis == "Z" then sgn else 0)
	return t0, cf:VectorToWorldSpace(n)
end
local function inWorld(p) while p do if p == E.workspace then return true end p = rawget(p, "__parent") end return false end
function methods.Raycast(_, o, d, params)
	assert(o == o and d == d, "NaN ray")
	local best, inst, normal = 1.0001, nil, nil
	local include = params and tostring(params.FilterType):find("Include")
	local list = params and params.FilterDescendantsInstances or {}
	local function listed(p) for _, f in list do local q = p while q do if q == f then return true end q = rawget(q, "__parent") end end return false end
	local set = if include then list else nil
	local function test(p)
		if p.Name == "Ground" or not p.CanQuery then return end
		if (p.CFrame.Position - o).Magnitude > d.Magnitude + p.Size.Magnitude then return end
		if not include and (listed(p) or not inWorld(p)) then return end
		local t, n = rayBox(p, o, d)
		if t and t < best then best, inst, normal = t, p, n end
	end
	if set then for _, p in set do test(p) end else for p in E.parts do test(p) end end
	if not include and E.groundHeight then
		for s = 1, 80 do
			local t = s / 80
			local p = o + d * t
			if t < best and p.Y < E.groundHeight(p.X, p.Z) then best, inst, normal = t, E.groundPart, V3.yAxis break end
		end
	end
	if inst then return { Instance = inst, Position = o + d * best, Normal = normal, Distance = d.Magnitude * best, Material = inst.Material } end
	return nil
end
function methods.Spherecast(s, o, _, d, params) return methods.Raycast(s, o, d, params) end

-- assets
local function content(o) return { __content = true, Object = o } end
local Mesh, Image = {}, {}
Mesh.__index, Image.__index = Mesh, Image
E.Mesh = Mesh
function Mesh:BatchAdd(attr, data, extra)
	assert(not self.dead, "destroyed mesh used")
	local k = tostring(attr):match("(%w+)$")
	local want = ({ Vertex = "Vector3", Normal = "Vector3", UV = "Vector2", Color = "Color3", Face = "table" })[k]
	local ids = table.create(#data)
	for i, v in data do
		assert(typeof(v) == want, `BatchAdd {k}: got {typeof(v)}`)
		if want == "Vector3" then assert(v == v and v.Magnitude < 1e5, `bad {k} value {v}`) end
		if k == "Face" then for _, id in v do assert(self.kind[id] == "Vertex", "face references a non-vertex") end end
		self.next += 1
		ids[i] = self.next
		self.kind[self.next] = k
	end
	self.count[k] = (self.count[k] or 0) + #data
	assert((self.count.Vertex or 0) <= 60000 and (self.count.Face or 0) <= 20000, "over EditableMesh limits")
	if k == "Color" then assert(#extra == #data, "alpha count") end
	if k == "Vertex" then for i, v in data do self.lo = if self.lo then self.lo:Min(v) else v self.hi = if self.hi then self.hi:Max(v) else v end end
	return ids
end
function Mesh:BatchSetFaceAttributes(f, a)
	assert(#f == #a)
	local kind = self.kind[a[1][1]]
	for _, t in a do for q = 1, 3 do assert(self.kind[t[q]] == kind, "mixed or nil attribute ids") end end
end
function Mesh:BatchSetValues(ids, vals)
	assert(not self.dead, "destroyed mesh used")
	assert(#ids == #vals, `BatchSetValues length mismatch {#ids} vs {#vals}`)
	if #ids == 0 then return end
	local kind = self.kind[ids[1]]
	local v = vals[1]
	local ok = ({ Vertex = "Vector3", Normal = "Vector3", UV = "Vector2" })[kind]
	assert(if kind == "Color" then typeof(v) == "Color3" or type(v) == "number" else typeof(v) == ok, `BatchSetValues {kind} got {typeof(v)}`)
	assert(self.kind[ids[#ids]] == kind and vals[#vals] ~= nil)
	if kind == "Vertex" then
		for i, p in vals do
			assert(p == p, "NaN vertex")
			-- pinned bounds must hold or parts would visibly shift
			if self.pinned then assert(p.X >= self.lo.X - 1e-3 and p.X <= self.hi.X + 1e-3 and p.Y >= self.lo.Y and p.Y <= self.hi.Y and p.Z >= self.lo.Z - 1e-3 and p.Z <= self.hi.Z + 1e-3, `vertex {p} escapes pinned bounds {self.lo}..{self.hi}`) end
		end
	end
end
function Mesh:RemoveUnused() return {} end
function Mesh:Destroy() self.dead = true end
function Image:WritePixelsBuffer(pos, size, b)
	assert(not self.dead)
	assert(buffer.len(b) == size.X * size.Y * 4, "pixel buffer size")
end
function Image:Destroy() self.dead = true end
function methods.CreateEditableMesh() return setmetatable({ next = 100, kind = {}, count = {} }, Mesh) end
function methods.CreateEditableImage(_, o) assert(o.Size.X <= 1024) E.stats.images += o.Size.X * o.Size.Y * 4 return setmetatable({ size = o.Size }, Image) end
function methods.CreateDataModelContentAsync(_, c) task.wait() return R.Enum.CreateContentResult.Success, content({ __content = true, lo = c.Object.lo, hi = c.Object.hi, count = c.Object.count }) end
function methods.CreateSurfaceAppearanceAsync(_, maps)
	for k, v in maps do assert(({ ColorMap = 1, NormalMap = 1, RoughnessMap = 1, MetalnessMap = 1, EmissiveMask = 1 })[k] and v.__content, "bad surface map " .. k) end
	return new("SurfaceAppearance")
end
function methods.CreateMeshPartAsync(_, c, o)
	task.wait()
	local p = new("MeshPart")
	local m = c.Object
	p.Size = m.hi - m.lo
	local mid = (m.hi + m.lo) / 2
	if mid.Magnitude > 0.01 then problem(`mesh handed over off-centre by {mid}`) end
	if getmetatable(m) == Mesh then m.pinned = true end
	E.stats.meshes += 1
	E.stats.tris += m.count.Face
	return p
end

-- world ------------------------------------------------------------------------
local services = {}
E.game = setmetatable({ __class = "DataModel", __p = { Name = "game" }, __kids = {}, __attr = {}, __sig = {} }, meta)
API.DataModel = API.DataModel or { inherits = { "ServiceProvider" }, props = {}, methods = { GetService = 1 }, events = {} }
API.DataModel.methods.GetService = 1
function E.service(n)
	if not services[n] then services[n] = new(n, E.game) end
	return services[n]
end
E.keys = {}
E.workspace = E.service("Workspace")
E.workspace.__p.CurrentCamera = new("Camera", E.workspace)
E.workspace.__p.Terrain = new("Terrain", E.workspace)
E.groundPart = new("Part", E.workspace)
E.groundPart.Name = "Ground"
E.player = new("Player", E.service("Players"))
E.service("Players").__p.LocalPlayer = E.player
new("PlayerGui", E.player)

-- crude dynamics: gravity, sand floor, AlignPosition, sphere contacts, weld groups as single leaders
function E.physics(dt)
	local g = E.workspace.Gravity
	local free = {}
	for p in E.parts do
		if not p.Anchored and inWorld(p) and p ~= E.root then
			local pin
			for _, c in p.__kids do if c.__class == "AlignPosition" then pin = c end end
			local v = p.AssemblyLinearVelocity
			if pin then
				v = (pin.Position - p.Position) * math.min(1 / dt, pin.Responsiveness)
				for _, c in p.__kids do if c.__class == "AlignOrientation" then p.__p.CFrame = CF.new(p.Position) * c.CFrame.Rotation end end
			else
				v += V3.new(0, -g * dt, 0)
			end
			assert(v == v, "NaN velocity on " .. p.Name)
			local at = p.Position + v * dt
			local low = math.min(p.Size.X, p.Size.Y, p.Size.Z) * 0.5
			local y = E.groundHeight(at.X, at.Z) + low
			if at.Y < y then at = V3.new(at.X, y, at.Z) v = V3.new(v.X * 0.8, math.max(0, v.Y), v.Z * 0.8) end
			local pre = p.AssemblyLinearVelocity
			p.__p.AssemblyLinearVelocity = v
			p.__p.CFrame = CF.new(at) * p.CFrame.Rotation
			if (v.Magnitude > 2 or pre.Magnitude > 2) and p.CanCollide then table.insert(free, p) end
		end
	end
	for _, p in free do
		for q in E.parts do
			if q ~= p and q.CanCollide and q.CanTouch and inWorld(q) and (q.Position - p.Position).Magnitude < 9 then
				local a = methods.GetClosestPointOnSurface(q, p.Position)
				if (a - p.Position).Magnitude < math.min(p.Size.X, p.Size.Y, p.Size.Z) * 0.6 then
					if p.Touched then p.Touched:Fire(q) end
				end
			end
		end
	end
	local r = E.root
	if r and not r.Anchored then
		local h = E.humanoid
		local v = r.AssemblyLinearVelocity
		local f = methods.FindFirstChildOfClass(r, "VectorForce")
		if f then v += f.Force / r.Mass * dt end
		v += V3.new(0, -g * dt, 0)
		if not h.PlatformStand then v = V3.new(h.MoveDirection.X * h.WalkSpeed, v.Y, h.MoveDirection.Z * h.WalkSpeed) end
		local at = r.Position + v * dt
		local y = E.groundHeight(at.X, at.Z) + 2.95
		h.__p.FloorMaterial = R.Enum.Material.Air
		if at.Y <= y + 0.02 then at = V3.new(at.X, math.max(y, at.Y), at.Z) v = V3.new(v.X, math.max(0, v.Y), v.Z) h.__p.FloorMaterial = R.Enum.Material.Sand end
		assert(at == at, "player NaN")
		r.__p.AssemblyLinearVelocity = v
		r.__p.CFrame = CF.new(at)
	end
end

-- globals handed to game code
E.globals = {
	game = E.game, workspace = E.workspace, Instance = Instance_, task = { wait = function(n) return task.wait(if n and n > 1 then n * 0.7 else 0) end, spawn = task.spawn, defer = task.defer, cancel = task.cancel, delay = function(t, f, ...) return task.delay(t * 0.05, f, ...) end },
	warn = function(...) problem("warn: " .. table.concat({ ... }, " ")) end,
	RaycastParams = { new = function() return { FilterType = R.Enum.RaycastFilterType.Exclude, FilterDescendantsInstances = {} } end },
	TweenInfo = { new = function() return {} end },
	Content = { fromObject = function(o) assert(o) return if o.__content then o else content(o) end },
	Random = { new = function(seed)
		local s = seed % 2147483647 + 1
		local function n() s = (s * 48271) % 2147483647 return s / 2147483647 end
		return { NextNumber = function(_, a, b) if a then return a + (b - a) * n() end return n() end, NextInteger = function(_, a, b) return a + math.floor(n() * (b - a + 1)) end }
	end },
}
for _, k in { "Vector3", "Vector2", "CFrame", "Color3", "UDim2", "UDim", "NumberSequence", "NumberSequenceKeypoint", "ColorSequence", "ColorSequenceKeypoint", "NumberRange", "PhysicalProperties", "Enum", "Font" } do
	E.globals[k] = R[k]
end
E.task = task
return E
