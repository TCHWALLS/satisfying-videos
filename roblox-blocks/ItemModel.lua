-- Turns the item meshes into Tools (to hold) or plain parts (drops, projectiles, displays).
-- ModuleScript "ItemModel" in ReplicatedStorage, next to "ItemData" and the "Items" folder.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ItemData = require(ReplicatedStorage:WaitForChild("ItemData"))

local ItemModel = {}

local function piece(name, partName, info)
	local source = ReplicatedStorage:WaitForChild("Items"):FindFirstChild(name .. "_" .. partName, true)
	assert(source, "Missing mesh: " .. name .. "_" .. partName)
	local part = source:Clone()
	part.Name = partName
	part.Size = info.size
	part.Anchored = false
	part.CanCollide = false
	part.Massless = true
	if info.glow then
		part.TextureID = ""
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		if surface then surface:Destroy() end
		part.Material = Enum.Material.Neon
		part.Color = info.glow
	end
	return part
end

-- One part with everything else welded to it. The second result is the item's origin inside that part.
function ItemModel.part(name)
	local data = assert(ItemData.ByName[name], "Unknown item: " .. tostring(name))
	local mainName = data.parts.Body and "Body" or next(data.parts)
	local main = data.parts[mainName]
	local handle = piece(name, mainName, main)
	handle.Name = "Handle"
	for partName, info in data.parts do
		if partName ~= mainName then
			local extra = piece(name, partName, info)
			extra.CFrame = handle.CFrame * CFrame.new(info.centre - main.centre)
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = handle
			weld.Part1 = extra
			weld.Parent = extra
			extra.Parent = handle
		end
	end
	handle:SetAttribute("ItemId", data.id)
	return handle, CFrame.new(main.centre * -1)
end

function ItemModel.tool(name)
	local handle, origin = ItemModel.part(name)
	local tool = Instance.new("Tool")
	tool.Name = ItemData.ByName[name].displayName
	tool.CanBeDropped = false
	tool.Grip = origin
	handle.Parent = tool
	tool:SetAttribute("ItemId", ItemData.ByName[name].id)
	return tool
end

return ItemModel
