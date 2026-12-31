-- lune run tests/film/textures.luau <outdir> <names...>   The game's textures at the sizes it uses.
local load = require("../loader")
local fs = require("@lune/fs")
local Textures, Config = load("Textures"), load("Config")
local args = require("@lune/process").args
local out = args[1]
for i = 2, #args do
	local n = args[i]
	if n == "ripples" then
		for k, b in Textures.ripples(Config.RippleSize, Config.RippleFrames) do fs.writeFile(`{out}/ripple{k - 1}.rgba`, b) end
	else
		local s = Textures.make(n, if n == "sand" then Config.SandTextureSize elseif n == "leaf" or n == "skin" then 256 else Config.TextureSize)
		fs.writeFile(`{out}/{n}_c.rgba`, s.color) fs.writeFile(`{out}/{n}_n.rgba`, s.normal) fs.writeFile(`{out}/{n}_r.rgba`, s.rough)
	end
end
