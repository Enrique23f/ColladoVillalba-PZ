-- El último tren: builds the survivor refuge once per square as the map loads.
-- Objects are vanilla sprites added at runtime, so the base map stays untouched.
require "CVHistoria/CVH_Config"

local S = CVH.SPRITE
local Z = CVH.SAFEZONE
local layout = {}

local function put(x, y, sprite) layout[x .. "," .. y] = sprite end

-- Perimeter: military barriers with posts every 6 squares, gaps at the gates.
for x = Z.x1, Z.x2 do
    for _, y in ipairs({ Z.y1, Z.y2 }) do
        if not CVH.isGate(x, y) then put(x, y, (x % 6 == 0) and S.post or S.barrierWE) end
    end
end
for y = Z.y1 + 1, Z.y2 - 1 do
    for _, x in ipairs({ Z.x1, Z.x2 }) do
        if not CVH.isGate(x, y) then put(x, y, (y % 6 == 0) and S.post or S.barrierNS) end
    end
end
put(232, 511, S.sign); put(235, 511, S.sign)

-- Camp inside the north plaza: tents, supplies, medical corner, radio, light.
for i, x in ipairs({ 216, 219, 222 }) do put(x, 514, S.tent[1]); put(x + 1, 514, S.tent[2]) end
put(226, 513, S.crate); put(227, 513, S.crate)
put(240, 513, S.aid); put(241, 513, S.bed); put(243, 513, S.bed)
put(246, 514, S.radio)
put(230, 516, S.campfire)
put(225, 516, S.lamp); put(238, 516, S.lamp); put(248, 520, S.lamp)

local function isFree(sq)
    local objs = sq:getObjects()
    if objs:size() > 1 then return false end      -- only the floor allowed
    return sq:getFloor() ~= nil and not sq:getBuilding()
end

local function onLoadGridsquare(sq)
    if isClient() or sq:getZ() ~= 0 then return end
    local sprite = layout[sq:getX() .. "," .. sq:getY()]
    if not sprite then return end
    local md = sq:getModData()
    if md.cvhPlaced then return end
    md.cvhPlaced = true
    if not isFree(sq) then print("CVH skip " .. sq:getX() .. "," .. sq:getY()) return end
    local obj = IsoObject.new(getCell(), sq, sprite)
    sq:AddTileObject(obj)
    if isServer() then obj:transmitCompleteItemToClients() end
end
Events.LoadGridsquare.Add(onLoadGridsquare)
