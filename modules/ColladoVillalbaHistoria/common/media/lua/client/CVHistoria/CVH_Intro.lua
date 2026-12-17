-- El ultimo tren: introduction. The first mission is kept but disabled in Mini Alpha 1
-- (CVH.MISSIONS_ENABLED).
require "CVHistoria/CVH_Config"
require "ISUI/ISModalRichText"

local INTRO = " <CENTRE> <SIZE:large> EL \195\154LTIMO TREN <LINE> <SIZE:medium> <LINE> <LEFT> Llegas a Collado Villalba en uno de los \195\186ltimos trenes que a\195\186n cruzan Espa\195\177a. Viajabas desde otra regi\195\179n para ayudar a los supervivientes de la Sierra. Durante el trayecto lo perdiste casi todo: tus provisiones se quedaron en el vag\195\179n. <LINE> <LINE> No conoces Villalba. La estaci\195\179n es ahora un refugio organizado: vallas, barricadas y turnos de guardia mantienen fuera a los muertos. <LINE> <LINE> Fuera del per\195\173metro la ciudad es peligrosa. En el monte se puede empezar de nuevo. <LINE> <LINE> <RGB:1,0.85,0.4> El tren se ha detenido en el and\195\169n. <RGB:1,1,1> Explora, busca provisiones y sobrevive. "

local function showModal(text)
    local w, h = 640, 460
    local m = ISModalRichText:new((getCore():getScreenWidth() - w) / 2,
        (getCore():getScreenHeight() - h) / 2, w, h, text, false)
    m:initialise()
    m:addToUIManager()
end

local function onGameStart()
    local p = getPlayer()
    if not p then return end
    local md = p:getModData()
    if md.cvhIntro then return end
    md.cvhIntro = true
    if CVH.MISSIONS_ENABLED then md.cvhMission = 1 end
    showModal(INTRO)
end
Events.OnGameStart.Add(onGameStart)

local function countFood(inv)
    local n, items = 0, inv:getItems()
    for i = 0, items:size() - 1 do
        local it = items:get(i)
        if instanceof(it, "Food") then n = n + 1 end
        if it.getInventory and it:getInventory() then n = n + countFood(it:getInventory()) end
    end
    return n
end

local function checkMission()
    local p = getPlayer()
    if not p then return end
    local md = p:getModData()
    if not CVH.MISSIONS_ENABLED or md.cvhMission ~= 1 then return end
    local bag = p:getClothingItem_Back()
    local weapon = p:getPrimaryHandItem()
    if bag and weapon and instanceof(weapon, "HandWeapon") and countFood(p:getInventory()) >= 3 then
        md.cvhMission = 2
        showModal(" <CENTRE> <SIZE:medium> MISI\195\147N COMPLETADA <LINE> <LINE> <LEFT> Tienes lo justo para salir. Los guardias abren el acceso norte al amanecer. Recuerda: dentro del refugio est\195\161s a salvo; fuera, no. ")
    end
end
Events.EveryTenMinutes.Add(checkMission)
