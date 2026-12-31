-- Lets the game's pure modules run outside Roblox, under Lune (https://lune-org.github.io).
-- Copies src/shared to tests/.build with Roblox-style requires rewritten, so native codegen stays on.
local fs = require("@lune/fs")

local PRELUDE = "local __r = require('@lune/roblox') local Vector3, Vector2, CFrame, Color3 = __r.Vector3, __r.Vector2, __r.CFrame, __r.Color3 "
if not fs.isDir("tests/.build") then
	fs.writeDir("tests/.build")
end
for _, f in fs.readDir("src/shared") do
	local src = fs.readFile("src/shared/" .. f):gsub("require%(script%.Parent%.(%w+)%)", 'require("./%1")')
	-- keep the --! directives first and line numbers intact
	local head, body = src:match("^((%-%-![^\n]*\n)*)")
	head = ""
	body = src
	while body:sub(1, 3) == "--!" do
		local e = body:find("\n") :: number
		head ..= body:sub(1, e)
		body = body:sub(e + 1)
	end
	fs.writeFile("tests/.build/" .. f, (head:gsub("%-%-!strict", "--!nocheck")) .. PRELUDE .. body)
end

return function(name: string): any
	return (require :: any)("./.build/" .. name)
end
