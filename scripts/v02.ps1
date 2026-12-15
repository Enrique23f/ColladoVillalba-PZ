param(
 [ValidateSet('all','sources','geo','build','check','review')][string]$Step='check',
 [string]$Knox=$env:KNOXMAP_HOME,
 [switch]$Fresh
)
$ErrorActionPreference='Stop'
if (!$Knox -or !(Test-Path -LiteralPath (Join-Path $Knox '.venv\Scripts\python.exe'))) {
    throw 'Configura KNOXMAP_HOME o pasa -Knox con la carpeta de KnoxMap 1.8.7.7'
}
$Knox = (Resolve-Path -LiteralPath $Knox).Path
$root=Split-Path $PSScriptRoot
$oldPath=$env:PYTHONPATH
$oldUtf=$env:PYTHONUTF8
Push-Location $root
try {
 $env:PYTHONPATH=$Knox
 $env:PYTHONUTF8='1'
 $python=Join-Path $Knox '.venv\Scripts\python.exe'
 foreach($folder in 'data','logs','backups','compiled','releases'){
    [void][IO.Directory]::CreateDirectory((Join-Path $root $folder))
 }
 function Invoke-VillalbaModule([string]$Module,[string[]]$Parameters=@()){
    & $python -u "scripts/$Module.py" @Parameters 2>&1 | Tee-Object -FilePath "logs/$Module-run.txt"
    if($LASTEXITCODE){throw "Error en $Module"}
 }
 if($Step -in 'sources','all'){Invoke-VillalbaModule sources02}
 if($Step -in 'geo','all'){Invoke-VillalbaModule geo02}
 if($Step -in 'build','all'){
    if($Fresh){Invoke-VillalbaModule build02 @('--fresh')}else{Invoke-VillalbaModule build02}
 }
 if($Step -in 'check','build','all'){
    Invoke-VillalbaModule validate @('--v02')
    Invoke-VillalbaModule check02
 }
 if($Step -in 'review','all'){
    Invoke-VillalbaModule renders02
    Invoke-VillalbaModule review02
 }
} finally {
 $env:PYTHONPATH=$oldPath
 $env:PYTHONUTF8=$oldUtf
 Pop-Location
}
