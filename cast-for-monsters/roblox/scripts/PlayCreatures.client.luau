-- LocalScript, StarterPlayerScripts. Animates every model tagged "Creature".
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Animator = require(ReplicatedStorage:WaitForChild("CreatureAnimator"))

local stops = {}
local function add(model)
	if model:IsDescendantOf(workspace) then
		stops[model] = Animator.play(model)
	end
end
CollectionService:GetInstanceAddedSignal("Creature"):Connect(add)
CollectionService:GetInstanceRemovedSignal("Creature"):Connect(function(model)
	if stops[model] then
		stops[model]()
		stops[model] = nil
	end
end)
for _, model in CollectionService:GetTagged("Creature") do
	add(model)
end
