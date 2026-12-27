--!nonstrict
-- Run in Edit mode after importing (command bar, or execute_luau through the Studio MCP server):
--   require(game.ReplicatedStorage.PrepareModels)(game.ReplicatedStorage.Assets)
-- For every imported model it recognises by name it: checks the size, works out how the importer turned it, puts the pivot on the
-- model's own origin and axes (X = left, Y = up, Z = FRONT), anchors it, sets collision and shares one SurfaceAppearance per texture set.
-- It changes nothing else and prints what looks wrong. Safe to run again.
local Data = require(script.Parent:WaitForChild("ModelData"))
local function vec(t) return Vector3.new(t[1], t[2], t[3]) end

-- the smallest-error quarter turn (and offset) that maps model points onto world points
local function solve(points, scale)
	local best
	local n = #points
	for q = 0, 3 do
		local r = CFrame.Angles(0, math.rad(q * 90), 0)
		local a, b = Vector3.zero, Vector3.zero
		for _, p in points do a += r * (p.model * scale); b += p.world end
		local move, err = (b - a) / n, 0
		for _, p in points do err = math.max(err, (r * (p.model * scale) + move - p.world).Magnitude) end
		local new = {err = err, frame = CFrame.new(move) * r, turn = q, tie = best ~= nil and math.abs(err - best.err) < 0.02}
		if not best or err < best.err then best = new elseif new.tie then best.tie = true end
	end
	return best
end

local function collect(model, d, name)
	local meshes, points, body = {}, {}, nil
	for _, p in model:GetDescendants() do
		if p:IsA("MeshPart") then
			local info = d.parts[p.Name] or d.parts[(string.gsub(p.Name, "_Node$", ""))]
			if not info and next(d.parts, (next(d.parts))) == nil then info = select(2, next(d.parts)) end
			if info then
				table.insert(meshes, {part = p, info = info})
				table.insert(points, {model = vec(info.centre), world = p.Position})
				if not body or p.Size.Magnitude > body.part.Size.Magnitude then body = meshes[#meshes] end
			end
		end
	end
	if d.bones and body then
		local function world(b) return (b.Parent:IsA("Bone") and world(b.Parent) or b.Parent.CFrame) * b.CFrame end
		for _, b in model:GetDescendants() do
			if b:IsA("Bone") and d.bones[b.Name] then table.insert(points, {model = vec(d.bones[b.Name]), world = world(b).Position}) end
		end
	end
	return meshes, points, body
end

return function(root)
	local looks, todo, votes, bad, done = {}, {}, {0, 0, 0, 0}, {}, 0
	local function visit(inst)
		local d = Data[inst.Name]
		if d and (inst:IsA("Model")) then table.insert(todo, {model = inst, d = d}) return end
		if d and inst:IsA("MeshPart") then
			local m = Instance.new("Model"); m.Name = inst.Name; m.Parent = inst.Parent; inst.Parent = m
			table.insert(todo, {model = m, d = d}) return
		end
		for _, c in inst:GetChildren() do visit(c) end
	end
	visit(root)
	for _, t in todo do
		t.meshes, t.points, t.body = collect(t.model, t.d, t.model.Name)
		if t.body then
			t.scale = t.body.part.Size.Y / t.body.info.size[2]
			t.fit = solve(t.points, t.scale)
			if not t.fit.tie then votes[t.fit.turn + 1] += 1 end
		end
	end
	local usual = 0
	for q = 1, 4 do if votes[q] > votes[usual + 1] then usual = q - 1 end end
	print(("Importer turned the models by %d degrees (votes %s)"):format(usual * 90, table.concat(votes, "/")))
	for _, t in todo do
		local name = t.model.Name
		if not t.body then table.insert(bad, name .. ": no known MeshPart inside") continue end
		local want = 0
		for _ in t.d.parts do want += 1 end
		if #t.meshes ~= want then table.insert(bad, ("%s: %d of %d parts"):format(name, #t.meshes, want)) end
		if math.abs(t.scale - 1) > 0.02 then table.insert(bad, ("%s: imported at %.3fx, scale unit should be Studs"):format(name, t.scale)) end
		if t.d.bones then
			local have, need = 0, 0
			for b in t.d.bones do need += 1; if t.model:FindFirstChild(b, true) then have += 1 end end
			if have < need then table.insert(bad, ("%s: %d of %d bones"):format(name, have, need)) end
		end
		local frame = t.fit.frame
		if t.fit.tie then -- symmetric or single-part model: use the turn the others agree on
			local r = CFrame.Angles(0, math.rad(usual * 90), 0)
			local move = Vector3.zero
			for _, p in t.points do move += p.world - r * (p.model * t.scale) end
			frame = CFrame.new(move / #t.points) * r
		elseif t.fit.err > 0.15 * math.max(1, t.scale) then table.insert(bad, ("%s: parts do not line up (off by %.2f studs)"):format(name, t.fit.err)) end
		t.model.PrimaryPart = t.body.part
		t.body.part.PivotOffset = t.body.part.CFrame:ToObjectSpace(frame)
		t.model:SetAttribute("Model", name)
		for _, m in t.meshes do
			local p = m.part
			p.Anchored = true
			pcall(function() p.CollisionFidelity = t.d.collision == "Box" and Enum.CollisionFidelity.Box or Enum.CollisionFidelity.Hull end)
			if t.d.collision == "None" then p.CanCollide, p.CanTouch, p.CanQuery = false, false, false end
			local s = p:FindFirstChildWhichIsA("SurfaceAppearance")
			if s then
				if not looks[t.d.textures] then looks[t.d.textures] = s
				elseif looks[t.d.textures] ~= s then s:Destroy(); looks[t.d.textures]:Clone().Parent = p end
			else table.insert(bad, name .. ": no SurfaceAppearance on " .. p.Name) end
		end
		done += 1
	end
	local seen, missing = {}, {}
	for _, t in todo do seen[t.model.Name] = true end
	for n in Data do if not seen[n] then table.insert(missing, n) end end
	table.sort(missing)
	print(("%d models prepared, %d problems, %d not found under %s"):format(done, #bad, #missing, root:GetFullName()))
	for _, b in bad do warn("  " .. b) end
	if #missing > 0 then print("  not found: " .. table.concat(missing, ", ")) end
	return bad, missing
end
