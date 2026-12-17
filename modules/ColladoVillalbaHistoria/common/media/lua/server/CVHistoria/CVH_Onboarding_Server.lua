-- El ultimo tren: server side of the one-time welcome kit (multiplayer). The character's mod data
-- decides; the server keeps its own record so a modified client cannot ask twice.
require "CVHistoria/CVH_Config"

local function onClientCommand(module, command, player, args)
    if module ~= "CVH" or command ~= "kit" or not CVH.ONBOARDING then return end
    local given = ModData.getOrCreate("CVHKits")
    if given[player:getUsername()] then return end
    given[player:getUsername()] = true
    local inv = player:getInventory()
    for _, t in ipairs(CVH.KIT) do
        local it = inv:AddItem(t)
        if it then sendAddItemToContainer(inv, it) end
    end
end
Events.OnClientCommand.Add(onClientCommand)
