-- LocalScript, StarterPlayerScripts. Fades fog, time of day and light colour as the camera flies down the lane.
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")
local LENGTH = 150
local MOODS = {
	{ clock = 13.5, haze = "BFEAFF", ambient = "A8B4C8" }, -- Shallows
	{ clock = 16.5, haze = "FFC0E2", ambient = "C0A0C4" }, -- Coral Reef
	{ clock = 10, haze = "B4F08C", ambient = "98B48C" }, -- Kelp Forest
	{ clock = 0, haze = "1C2C9E", ambient = "7C84D8" }, -- Deep Blue
	{ clock = 18.1, haze = "A04A86", ambient = "9480B8" }, -- Shipwreck Graveyard
}
local current = 0
while true do
	local z = workspace.CurrentCamera.CFrame.Position.Z
	local zone = math.clamp(math.floor(-z / LENGTH) + 1, 1, #MOODS)
	if zone ~= current then
		current = zone
		local mood = MOODS[zone]
		local info = TweenInfo.new(2)
		TweenService:Create(Lighting, info, { ClockTime = mood.clock, OutdoorAmbient = Color3.fromHex(mood.ambient) }):Play()
		local atmosphere = Lighting:FindFirstChildOfClass("Atmosphere")
		if atmosphere then
			local haze = Color3.fromHex(mood.haze)
			TweenService:Create(atmosphere, info, { Color = haze, Decay = haze }):Play()
		end
	end
	task.wait(0.5)
end
