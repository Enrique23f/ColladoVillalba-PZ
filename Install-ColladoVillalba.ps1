#requires -Version 5.1
[CmdletBinding()]
param([string]$UserFolder = (Join-Path $env:USERPROFILE 'Zomboid'))
$ErrorActionPreference = 'Stop'
$all = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
# 0.2 manifests are flat (one mod); from Mini Alpha 1 the manifest has one entry per mod folder.
if ($all.PSObject.Properties.Name -contains 'ColladoVillalba' -and $all.ColladoVillalba -is [psobject]) { $mods = $all } else { $mods = [pscustomobject]@{ ColladoVillalba = $all } }
function Assert-RealFolder($path) {
    if (Test-Path -LiteralPath $path) {
        $item = Get-Item -LiteralPath $path -Force
        if (!$item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Carpeta no valida o enlazada: $path"
        }
    }
}
function Get-VillalbaDigest($file) {
    $stream = $file.OpenRead()
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','') }
    finally { $stream.Dispose(); $sha.Dispose() }
}
function Test-VillalbaFiles($folder) {
    Assert-RealFolder $folder
    $base = 'common/media/maps/Collado Villalba'
    $required = @('42/mod.info')
    if ($name -eq 'ColladoVillalba') {
        $required += @('ATTRIBUTION.txt',"$base/map.info","$base/objects.lua","$base/spawnpoints.lua","$base/worldmap.xml.bin","$base/0_0.lotheader","$base/world_0_0.lotpack")
    }
    foreach ($key in $required) {
        if (!$manifest.$key) { throw "Falta $key en el manifiesto" }
    }
    $files = @(Get-ChildItem -LiteralPath $folder -Recurse -Force -File)
    if ($files.Count -ne @($manifest.PSObject.Properties).Count) { throw 'Lista de archivos incompleta o con extras' }
    foreach ($file in $files) {
        $key = $file.FullName.Substring($folder.Length+1).Replace('\','/')
        if (!$file.Length -or (Get-VillalbaDigest $file) -ne $manifest.$key) {
            throw "Archivo incorrecto: $key"
        }
    }
    if (!(Select-String -LiteralPath "$folder\42\mod.info" -Pattern "^id=$name`$" -Quiet)) { throw 'ID incorrecto' }
}
function Install-VillalbaMod {
    Test-VillalbaFiles $source
    $profileDir = [IO.Path]::GetFullPath($UserFolder)
    if ($profileDir.TrimEnd('\') -match '(?i)\\(saves|mods)(\\|$)') { throw 'Indica la raiz del perfil de PZ' }
    $mods = Join-Path $profileDir 'mods'
    $target = Join-Path $mods $name
    $backup = Join-Path $profileDir 'ColladoVillalba-backups'
    foreach ($dir in $profileDir,$mods,$target,$backup) { Assert-RealFolder $dir }
    if ($target -eq $source) { throw 'Extrae el ZIP fuera del perfil' }
    [void][IO.Directory]::CreateDirectory($mods)
    $id = [guid]::NewGuid().ToString('N')
    $stage = Join-Path $profileDir "Villalba-stage-$id"
    Copy-Item -LiteralPath $source -Destination $stage -Recurse -Force
    Test-VillalbaFiles $stage
    $old = $null
    if (Test-Path -LiteralPath $target) {
        if (!(Select-String -LiteralPath "$target\42\mod.info" -Pattern "^id=$name`$" -Quiet)) { throw 'Carpeta anterior desconocida' }
        [void][IO.Directory]::CreateDirectory($backup)
        $old = Join-Path $backup "$(Get-Date -Format yyyyMMdd-HHmmss)-$id"
        [IO.Directory]::Move($target,$old)
        Write-Host "Copia anterior: $old"
    }
    $placed = $false
    try {
        [IO.Directory]::Move($stage,$target)
        $placed = $true
        Test-VillalbaFiles $target
    } catch {
        if ($placed) { [IO.Directory]::Move($target,$stage) }
        if ($old) { [IO.Directory]::Move($old,$target) }
        throw
    }
    Write-Host "Instalado y verificado: $target. Crea una partida NUEVA."
}
if (Get-Process ProjectZomboid64,ProjectZomboid32,ProjectZomboid -ErrorAction SilentlyContinue) { throw 'Cierra Project Zomboid' }
foreach ($name in $mods.PSObject.Properties.Name) {
    $source = Join-Path $PSScriptRoot $name
    $manifest = $mods.$name
    Install-VillalbaMod
}
