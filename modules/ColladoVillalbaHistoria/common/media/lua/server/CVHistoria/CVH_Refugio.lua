-- El ultimo tren: builds the survivor refuge once per square as the map loads.
-- Vanilla sprites added at runtime; the base map files stay untouched.
require "CVHistoria/CVH_Config"

local S = CVH.SPRITE
local P = CVH.P
local layout, lights, opening = {}, {}, {}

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
        if lx and x ~= lx and y ~= ly then
            if CVH.isGate(x, ly) then opening[key(x, ly)] = true else put(x, ly, horiz and S.barrierWE or S.barrierNS, true) end
        end
        if CVH.isGate(x, y) then
            opening[key(x, y)] = true
        else
            n = n + 1
            put(x, y, horiz and S.barrierWE or S.barrierNS, true)
            if n % 2 == 0 then
                local ox = (x > cx) and 1 or -1
                local oy = (y > cy) and 1 or -1
                if horiz then put(x, y + oy, S.stake) else put(x + ox, y, S.stake) end
            end
        end
        lx, ly = x, y
    end
end

-- Only military barriers are solid in B42 (sandbags, road blocks and stakes are hoppable), so
-- nothing below may replace a barrier square: later pieces never use force on the outline.
local function isFence(x, y)
    local v = layout[key(x, y)]
    return v == S.barrierWE or v == S.barrierNS
end
local function putFree(x, y, sprite) if not isFence(x, y) and not opening[key(x, y)] then put(x, y, sprite, true) end end

-- 2. Gates: concrete blocks on the flanks, warning signs, floodlight.
for _, g in ipairs(CVH.GATES) do light(g.x, g.y, 1, 0.95, 0.8, 9) end
local function gate(a, b, sx, sy)
    putFree(a.x - sx, a.y - sy, S.jersey); putFree(b.x + sx, b.y + sy, S.jersey)
    putFree(a.x - sx + sy, a.y - sy + sx, S.warning)
end
gate(CVH.GATES[1], CVH.GATES[3], 1, 0); gate(CVH.GATES[4], CVH.GATES[6], 0, 1); gate(CVH.GATES[7], CVH.GATES[9], 0, 1)

-- 3. Guard posts (green points): sandbag horseshoe, floodlight, crate. Placeholders for NPCs.
--    The green points sit on the outline; each post stands two squares inside it.
local function sgn(v) return v > 1 and 1 or (v < -1 and -1 or 0) end
CVH.POSTS = {}
for _, g0 in ipairs(CVH.GUARDS) do
    local g = { x = g0.x + 2 * sgn(cx - g0.x), y = g0.y + 2 * sgn(cy - g0.y) }
    table.insert(CVH.POSTS, g)
    putFree(g.x - 1, g.y, S.sandbag.W); putFree(g.x, g.y - 1, S.sandbag.N)
    putFree(g.x + 1, g.y, S.sandbag.E)
    putFree(g.x + 1, g.y + 1, S.flood); putFree(g.x - 1, g.y + 1, S.crate)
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

-- main platform: benches and lamps along the hall, lit day and night; welcome point
for x = 214, 262, 8 do
    local y = CVH.railTop(x + CVH.OFFSET.x) - CVH.OFFSET.y - 4
    local p = R(x, y)
    if (x / 8) % 2 == 0 then put(p.x, p.y, S.bench) else put(p.x, p.y, S.lamp) end
    light(p.x, p.y + 1, 1, 0.95, 0.85, 10)
end
-- welcome desk inside the hall: table and radio; the coordinator stands behind it (mannequin)
local inside = {}                                   -- objects allowed inside buildings
do
    local w = CVH.WELCOME
    put(w.x, w.y, S.table, true); put(w.x + 1, w.y, S.radio, true)
    inside[key(w.x, w.y)] = true; inside[key(w.x + 1, w.y)] = true
    lights[key(w.x, w.y)] = { 1, 1, 0.9, 10, true }
    for _, d in pairs(CVH.STATION_DOORS) do light(d.x, d.y, 1, 0.95, 0.85, 9); putFree(d.x - 1, d.y + 1, S.welcome) end
end
-- mannequins: guards at every post, coordinator behind the desk
local figures = {}
for _, g in ipairs(CVH.POSTS) do figures[key(g.x, g.y)] = "CVHGuard" end
figures[key(CVH.COORDINATOR.x, CVH.COORDINATOR.y)] = "CVHCoordinator"
CVH.FIGURES = figures

-- 24 h lighting: a light every 10 squares over the whole refuge (outdoors only, see below)
for x = CVH.BOUNDS.x1, CVH.BOUNDS.x2, 8 do
    for y = CVH.BOUNDS.y1, CVH.BOUNDS.y2, 8 do
        if CVH.inSafezone(x, y) and not lights[key(x, y)] then light(x, y, 1, 0.9, 0.7, 9) end
    end
end

-- station hall interior: grid of warm lights (the hall has no power after the shutoff)
for x = 220, 250, 6 do for y = 518, 545, 6 do local p = R(x, y); lights[key(p.x, p.y)] = { 1, 0.92, 0.75, 9, true } end end

-- Placement ---------------------------------------------------------------------------
local function clearable(obj)
    local sp = obj:getSprite() and obj:getSprite():getName() or ""
    return sp:find("^vegetation") or sp:find("^e_") or sp:find("^f_bushes") or sp:find("^trash")
        or sp:find("^d_plants") or sp:find("^d_generic") or sp:find("^blends_grassoverlays")
end

-- Pavement: the plaza gets cobbles and the main platform slabs; natural floors only, trees keep
-- their grass. Runs once per square (mod data), also where there is no object to place.
local function isNatural(name)
    return name and (name:find("^blends_natural") or name:find("^floors_exterior_natural")) ~= nil
end
local function hasTree(sq)
    local objs = sq:getObjects()
    for i = 0, objs:size() - 1 do
        local sp = objs:get(i):getSprite()
        if sp and sp:getName() and sp:getName():find("^e_.*tree") then return true end
        if sp and sp:getName() and sp:getName():find("^vegetation_trees") then return true end
    end
    return false
end
local function pave(sq)
    local floor = sq:getFloor()
    local name = floor and floor:getSprite() and floor:getSprite():getName()
    if not isNatural(name) or hasTree(sq) then return end
    local top = CVH.railTop(sq:getX())
    local y = sq:getY()
    if y >= top - 1 then return end                         -- ballast next to the track stays
    local sprite = (y >= top - 1 - CVH.PLATFORM_DEPTH) and CVH.FLOOR.platform or CVH.FLOOR.plaza
    local objs = sq:getObjects()
    for i = objs:size() - 1, 1, -1 do
        local o = objs:get(i)
        if clearable(o) then sq:transmitRemoveItemFromSquare(o) end
    end
    floor:setSprite(getSprite(sprite))
    if isServer() then pcall(function() floor:transmitUpdatedSpriteToClients() end) end
    sq:RecalcProperties()
end

-- Buildings crossed by the perimeter close it with their own walls; their openings on those
-- squares are secured: doors locked, windows with metal sheets (zombies cannot break in).
local function secureOpenings(sq)
    local objs = sq:getObjects()
    for i = 0, objs:size() - 1 do
        local o = objs:get(i)
        if instanceof(o, "IsoDoor") then
            o:setIsLocked(true); o:setLockedByKey(true)
        elseif instanceof(o, "IsoWindow") then
            pcall(function()
                local b = IsoBarricade.AddBarricadeToObject(o, false)
                if b and not b:isMetal() then b:addMetal(nil, nil) end
            end)
        end
    end
end

local function prepare(sq, allowInside)
    if sq:getBuilding() and not allowInside then return false end   -- building walls already close it
    local objs = sq:getObjects()
    for i = objs:size() - 1, 1, -1 do
        local o = objs:get(i)
        if clearable(o) then sq:transmitRemoveItemFromSquare(o) end
    end
    return sq:getFloor() ~= nil and not sq:isSolid() and not sq:isSolidTrans()
end

-- Station: doors open to everyone, platform awning along the south-west face.
local function stationSquare(sq)
    local x, y = sq:getX(), sq:getY()
    local md = sq:getModData()
    if md.cvhStation == CVH.VERSION then return end
    md.cvhStation = CVH.VERSION
    if CVH.inStation(x, y) then
        local objs = sq:getObjects()
        for i = 0, objs:size() - 1 do
            local o = objs:get(i)
            if instanceof(o, "IsoDoor") then o:setIsLocked(false); o:setLockedByKey(false) end
        end
    elseif not sq:getBuilding() and CVH.inStation(x, y - 1) and y - CVH.OFFSET.y >= 541 then
        local obj = IsoObject.new(getCell(), sq, S.canopy[(x % 2) + 1])
        sq:AddTileObject(obj); sq:RecalcProperties()
        if isServer() then obj:transmitCompleteItemToClients() end
    end
end

-- Windows of the refuge's buildings stay whole (no broken glass inside the safe zone).
local function repairGlass(sq)
    local objs = sq:getObjects()
    for i = 0, objs:size() - 1 do
        local o = objs:get(i)
        if instanceof(o, "IsoWindow") and (o:isSmashed() or o:isGlassRemoved()) then
            pcall(function() o:setSmashed(false); o:setGlassRemoved(false) end)
        end
    end
end

local function placeFigure(sq, script)
    local md = sq:getModData()
    if md.cvhFigure == CVH.VERSION then return end
    md.cvhFigure = CVH.VERSION
    local female = script == "CVHCoordinator"
    local ok, err = pcall(function()
        local obj = IsoMannequin.new(getCell(), sq, getSprite(female and S.mannequin.female or S.mannequin.male))
        obj:setMannequinScriptName(script)
        sq:AddSpecialObject(obj)
        for _, t in ipairs(CVH.WARDROBE[script] or {}) do
            local it = obj:getContainer() and obj:getContainer():AddItem(t)
            if it then pcall(function() obj:wearItem(it, nil) end) end
        end
        if isServer() then obj:transmitCompleteItemToClients() end
    end)
    if not ok then print("CVH figure failed " .. sq:getX() .. "," .. sq:getY() .. ": " .. tostring(err)) end
end

local function onLoadGridsquare(sq)
    -- no building alarm anywhere inside the refuge (the station siren went off at night)
    local b = sq:getBuilding()
    if b and b:getDef() and b:getDef():isAlarmed() and CVH.inSafezone(sq:getX(), sq:getY()) then
        b:getDef():setAlarmed(false); print("CVH alarm off " .. sq:getX() .. "," .. sq:getY())
    end
    if sq:getZ() ~= 0 then return end
    local k = key(sq:getX(), sq:getY())
    if not isClient() and CVH.inSafezone(sq:getX(), sq:getY()) then
        if not sq:getBuilding() then
            local md0 = sq:getModData()
            if md0.cvhFloor ~= CVH.VERSION then md0.cvhFloor = CVH.VERSION; pave(sq) end
        elseif not layout[k] then
            repairGlass(sq)
        end
        stationSquare(sq)
        if figures[k] then placeFigure(sq, figures[k]) end
    end
    if not isClient() and layout[k] and sq:getBuilding() then
        local md1 = sq:getModData()
        if md1.cvhSecured ~= CVH.VERSION then
            md1.cvhSecured = CVH.VERSION
            for dx = -1, 1 do for dy = -1, 1 do
                local n = getCell():getGridSquare(sq:getX() + dx, sq:getY() + dy, 0)
                if n and n:getBuilding() then secureOpenings(n) end
            end end
            print("CVH secured " .. k)
        end
    end
    local l = lights[k]
    if l and not isServer() and (not sq:getBuilding() or l[5]) then getCell():addLamppost(IsoLightSource.new(sq:getX(), sq:getY(), 0, l[1], l[2], l[3], l[4])) end
    local sprite = layout[k]
    if not sprite or isClient() then return end
    local md = sq:getModData()
    if md.cvhPlaced == CVH.VERSION then return end
    md.cvhPlaced = CVH.VERSION
    if not prepare(sq, inside[k]) then print("CVH skip " .. k) return end
    local obj = IsoObject.new(getCell(), sq, sprite)
    sq:AddTileObject(obj)
    sq:RecalcProperties()
    if isServer() then obj:transmitCompleteItemToClients() end
end
CVH.LAYOUT = layout
CVH.LIGHTS = lights
CVH.OPENING = opening
Events.LoadGridsquare.Add(onLoadGridsquare)
