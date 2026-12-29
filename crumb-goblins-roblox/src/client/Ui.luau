--!strict
-- Small kit for the chunky block-style interface.
local Ui = {}
Ui.INK, Ui.CREAM, Ui.GOLD, Ui.PINK, Ui.GREY = Color3.fromHex("33203a"), Color3.fromHex("fff7e6"), Color3.fromHex("ffd166"), Color3.fromHex("d3305f"), Color3.fromHex("ddd3c4")
function Ui.make(class: string, props: { [string]: any }, parent: Instance?): any
	local o: any = Instance.new(class :: any)
	for k, v in props do o[k] = v end
	if o:IsA("GuiObject") and props.BorderSizePixel == nil then o.BorderSizePixel = 0 end
	o.Parent = parent
	return o
end
function Ui.edge(o: Instance, width: number?) Ui.make("UIStroke", { Color = Ui.INK, Thickness = width or 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o) end
function Ui.text(parent: Instance, props: { [string]: any }): TextLabel
	local p: { [string]: any } = { BackgroundTransparency = 1, Font = Enum.Font.GothamBold, TextColor3 = Ui.INK, TextSize = 16, TextWrapped = true }
	for k, v in props do p[k] = v end
	return Ui.make("TextLabel", p, parent)
end
function Ui.button(parent: Instance, text: string, props: { [string]: any }, click: () -> ()): TextButton
	local p: { [string]: any } = { Text = text, Font = Enum.Font.GothamBold, TextSize = 16, TextColor3 = Ui.INK, BackgroundColor3 = Ui.GOLD, AutoButtonColor = true, TextWrapped = true }
	for k, v in props do p[k] = v end
	local b = Ui.make("TextButton", p, parent); Ui.edge(b); b.Activated:Connect(click)
	return b
end
return Ui
