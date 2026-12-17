-- El ultimo tren: builds the survivor refuge once per square as the map loads.
-- Vanilla sprites added at runtime; the base map files stay untouched.
require "CVHistoria/CVH_Config"

local S = CVH.SPRITE
local P = CVH.P
local layout, lights = {}, {}

local function key(x, y) return x .. "," .. y end
local function put(x, y, sprite, force) local k = key(x, y); if force or not layout[k] then layout[k] = sprite end end
local function putP(p, sprite) put(p.x, p.y, sprite) end
local function light(x, y, r, g, b, rad) lights[key(x, y)] = { r, g, b, rad } end

-- 1. Fence along every edge of the red outline: continuous military barriers (solid),
--    stakes ("pinchos") one square outside every second square, gates left open.
local poly, cx, cy = CVH.PERIMETER, 0, 0
for _, p in ipairs(poly) do cx = cx + p.x / #poly; cy = cy + p.y / #poly end
local n = 0
for i = 1, #poly do
    local a, b = poly[i], poly[i % #poly + 1]
    local dx, dy = b.x - a.x, b.y - a.y
    local steps = math.max(math.abs(dx), math.abs(dy))
    local horiz = math.abs(dx) >= math.abs(dy)
    local lx, ly
    for t = 0, steps do
        local x = math.floor(a.x + dx * t / steps + 0.5)
        local y = math.floor(a.y + dy * t / steps + 0.5)
        -- keep the line 4-connected so nothing slips through diagonal corners
        if lx and x ~= lx and y ~= ly and not CVH.isGate(x, ly) then
            put(x, ly, horiz and S.barrierWE or S.barrierNS)
        end
        if not CVH.isGate(x, y) then
            n = n + 1
            put(x, y, horiz and S.barrierWE or S.barrierNS)
            if n % 2 == 0 then
                local ox = (x > cx) and 1 or -1
                local oy = (y > cy) and 1 or -1
                if horiz then put(x, y + oy, S.stake) else put(x + ox, y, S.stake) end
            end
        end
        lx, ly = x, y
    end
end

-- 2. Gates: concrete blocks on the flanks, warning signs, floodlight.
for _, g in ipairs(CVH.GATES) do light(g.x, g.y, 1, 0.95, 0.8, 9) end
local function gate(a, b, sx, sy)
    put(a.x - sx, a.y - sy, S.jersey, true); put(b.x + sx, b.y + sy, S.jersey, true)
    put(a.x - sx + sy, a.y - sy + sx, S.warning, true)
end
gate(CVH.GATES[1], CVH.GATES[3], 1, 0); gate(CVH.GATES[4], CVH.GATES[6], 0, 1); gate(CVH.GATES[7], CVH.GATES[9], 0, 1)

-- 3. Guard posts (green points): sandbag horseshoe, floodlight, crate. Placeholders for NPCs.
for _, g in ipairs(CVH.GUARDS) do
    put(g.x - 1, g.y, S.sandbag.W, true); put(g.x, g.y - 1, S.sandbag.N, true)
    put(g.x + 1, g.y, S.sandbag.E, true)
    put(g.x + 1, g.y + 1, S.flood, true); put(g.x - 1, g.y + 1, S.crate, true)
    light(g.x, g.y, 1, 1, 0.9, 12)
end

-- 4. Camp and market in the station plaza (orange zone), laid out as streets of a camp.
local function R(x, y) return P(x, y) end
for i = 0, 5 do                                   -- two rows of tents facing a lane
    local a, b = R(158 + i * 3, 451), R(158 + i * 3, 457)
    put(a.x, a.y, S.tent[1]); put(a.x + 1, a.y, S.tent[2])
    put(b.x, b.y, S.tent[1]); put(b.x + 1, b.y, S.tent[2])
end
for i = 0, 5 do                                   -- market: stalls with crates behind
    local s = R(178 + i * 3, 462)
    put(s.x, s.y, S.table); put(s.x, s.y - 1, S.crate)
end
local k1 = R(186, 449)                            -- community kitchen
put(k1.x, k1.y, S.stove); put(k1.x + 2, k1.y, S.campfire); put(k1.x + 4, k1.y, S.barrel)
for i = 0, 3 do local b = R(185 + i * 2, 452); put(b.x, b.y, S.bench) end
local m = R(198, 453)                             -- medical tent
put(m.x, m.y, S.aid); put(m.x + 1, m.y, S.bed); put(m.x + 3, m.y, S.bed); put(m.x + 5, m.y, S.bed)
local r = R(204, 458)                             -- radio and communications
put(r.x, r.y, S.table); put(r.x + 1, r.y, S.radio); put(r.x, r.y + 1, S.crate)
for i = 0, 3 do local s = R(149 + (i % 2) * 2, 459 + math.floor(i / 2) * 2); put(s.x, s.y, S.crate) end
put(R(153, 459).x, R(153, 459).y, S.barrel); put(R(153, 461).x, R(153, 461).y, S.barrel)
for i = 0, 6 do local b = R(156 + i * 6, 470); put(b.x, b.y, S.bench) end   -- rest area
for _, p in ipairs({ R(156, 454), R(166, 454), R(176, 454), R(186, 456), R(196, 456), R(206, 456),
                     R(160, 466), R(176, 466), R(192, 466), R(150, 462), R(172, 446), R(200, 446) }) do
    put(p.x, p.y, S.lamp); light(p.x, p.y, 1, 0.85, 0.6, 10)
end
-- station frontage and platform: light only (no objects in the hall or on the tracks)
for _, p in ipairs({ R(225, 505), R(245, 505), R(220, 556), R(250, 556), R(190, 560), R(160, 552) }) do
    light(p.x, p.y, 1, 0.95, 0.85, 11)
end

-- station hall interior: grid of warm lights (the hall has no power after the shutoff)
for x = 220, 250, 6 do for y = 518, 545, 6 do local p = R(x, y); light(p.x, p.y, 1, 0.92, 0.75, 9) end end

-- Placement ---------------------------------------------------------------------------
local function clearable(obj)
    local sp = obj:getSprite() and obj:getSprite():getName() or ""
    return sp:find("^vegetation") or sp:find("^e_") or sp:find("^f_bushes") or sp:find("^trash")
        or sp:find("^d_plants") or sp:find("^d_generic")
end

local function prepare(sq)
    if sq:getBuilding() then return false end              -- building walls already close it
    local objs = sq:getObjects()
    for i = objs:size() - 1, 1, -1 do
        local o = objs:get(i)
        if clearable(o) then sq:transmitRemoveItemFromSquare(o) end
    end
    return sq:getFloor() ~= nil and not sq:isSolid() and not sq:isSolidTrans()
end

local function onLoadGridsquare(sq)
    -- no building alarm anywhere inside the refuge (the station siren went off at night)
    local b = sq:getBuilding()
    if b and b:getDef() and b:getDef():isAlarmed() and CVH.inSafezone(sq:getX(), sq:getY()) then
        b:getDef():setAlarmed(false); print("CVH alarm off " .. sq:getX() .. "," .. sq:getY())
    end
    if sq:getZ() ~= 0 then return end
    local k = key(sq:getX(), sq:getY())
    local l = lights[k]
    if l and not isServer() then getCell():addLamppost(IsoLightSource.new(sq:getX(), sq:getY(), 0, l[1], l[2], l[3], l[4])) end
    local sprite = layout[k]
    if not sprite or isClient() then return end
    local md = sq:getModData()
    if md.cvhPlaced == CVH.VERSION then return end
    md.cvhPlaced = CVH.VERSION
    if not prepare(sq) then print("CVH skip " .. k) return end
    local obj = IsoObject.new(getCell(), sq, sprite)
    sq:AddTileObject(obj)
    sq:RecalcProperties()
    if isServer() then obj:transmitCompleteItemToClients() end
end
CVH.LAYOUT = layout
Events.LoadGridsquare.Add(onLoadGridsquare)
