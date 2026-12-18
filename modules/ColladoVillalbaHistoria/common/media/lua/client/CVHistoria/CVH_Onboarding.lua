-- El ultimo tren: onboarding (story mode). A welcome point on the platform stands in for the
-- welcome NPC until B42 NPCs are viable: one talk, one basic kit per character, and the world
-- map stays locked until then. Disabled with CVH.ONBOARDING = false.
require "CVHistoria/CVH_Config"
require "ISUI/ISModalRichText"
require "ISUI/Maps/ISWorldMap"
require "ISUI/Maps/ISMiniMap"

local TALK = " <CENTRE> <SIZE:large> REFUGIO DE LA ESTACI\195\147N <LINE> <SIZE:medium> <LINE> <LEFT> \"Bienvenido a Villalba. Aqu\195\173 nadie llega con nada, as\195\173 que esto es para ti: una mochila, agua, algo de comida, vendas, cerillas y una linterna. No habr\195\161 otro reparto.\" <LINE> <LINE> \"Dentro de las vallas no entran los muertos. Las puertas son el acceso norte, a la plaza; el oeste, junto a las v\195\173as; y el este, hacia Julio Gonz\195\161lez Valerio. Fuera, la ciudad est\195\161 perdida. El monte es m\195\161s tranquilo para levantar una base.\" <LINE> <LINE> \"Toma, apunta en tu cuaderno lo que veas. El mapa se ir\195\161 completando seg\195\186n explores.\" <LINE> <LINE> <RGB:1,0.85,0.4> Mapa desbloqueado (M). <RGB:1,1,1> Explora, consigue provisiones y vuelve al refugio cuando lo necesites. "

local function unlocked(p) return not CVH.ONBOARDING or (p and p:getModData().cvhWelcomed == true) end
CVH.mapUnlocked = unlocked

-- World map and minimap: vanilla rules, plus the welcome talk in story mode.
local vanillaAllowed = ISWorldMap.IsAllowed
function ISWorldMap.IsAllowed()
    if not unlocked(getPlayer()) then return false end
    return vanillaAllowed()
end
local vanillaToggle = ISWorldMap.ToggleWorldMap
function ISWorldMap.ToggleWorldMap(playerNum)
    local p = getSpecificPlayer(playerNum or 0)
    if not unlocked(p) then
        if p then p:setHaloNote("Todav\195\173a no tienes mapa. Habla con la coordinadora del refugio, en el and\195\169n.", 255, 220, 120, 300) end
        return
    end
    return vanillaToggle(playerNum)
end

local function nearWelcome(p)
    local w = CVH.WELCOME
    return p and math.abs(p:getX() - w.x) <= 3 and math.abs(p:getY() - w.y) <= 3 and p:getZ() == 0
end

local function welcome(p)
    local md = p:getModData()
    if md.cvhWelcomed then return end
    md.cvhWelcomed = true
    if isClient() then
        sendClientCommand(p, "CVH", "kit", {})
    else
        for _, t in ipairs(CVH.KIT) do p:getInventory():AddItem(t) end
    end
    local m = ISModalRichText:new((getCore():getScreenWidth() - 640) / 2, (getCore():getScreenHeight() - 500) / 2,
        640, 500, TALK, false)
    m:initialise(); m:addToUIManager()
    pcall(function() ISMiniMap.InitPlayer(p:getPlayerNum()) end)
    -- the map starts with the refuge only; the rest appears as the player explores (vanilla)
    local b = CVH.BOUNDS
    pcall(function() WorldMapVisited.getInstance():setKnownInSquares(b.x1, b.y1, b.x2, b.y2) end)
end

CVH.welcome = welcome          -- public: future NPC dialogue and tests call it

local function onFill(playerNum, context, worldobjects, test)
    if not CVH.ONBOARDING then return end
    local p = getSpecificPlayer(playerNum)
    if not nearWelcome(p) or p:getModData().cvhWelcomed then return end
    for _, o in ipairs(worldobjects) do
        local sq = o:getSquare()
        if sq and math.abs(sq:getX() - CVH.WELCOME.x) <= 1 and math.abs(sq:getY() - CVH.WELCOME.y) <= 1 then
            if test then return true end
            context:addOption("Hablar con la coordinadora del refugio", p, welcome)
            return
        end
    end
end
Events.OnFillWorldObjectContextMenu.Add(onFill)
