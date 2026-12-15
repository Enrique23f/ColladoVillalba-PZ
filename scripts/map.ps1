param([ValidateSet("check","generate","buildings","compile","install","survey","validate","open")][string]$Phase="check",
[string]$Knox=$env:KNOXMAP_HOME)
$ErrorActionPreference="Stop"
if (!$Knox -or !(Test-Path -LiteralPath (Join-Path $Knox '.venv\Scripts\python.exe'))) {
    throw 'Configura KNOXMAP_HOME o pasa -Knox con la carpeta de KnoxMap 1.8.7.7'
}
$Knox = (Resolve-Path -LiteralPath $Knox).Path
$root=Split-Path $PSScriptRoot
foreach($dir in "logs","backups","data","generated","compiled","releases","tmp"){
    [void][IO.Directory]::CreateDirectory((Join-Path $root $dir))
}
$python=Join-Path $Knox ".venv\Scripts\python.exe"
if($Phase -eq "open"){
    if(!(Get-Process KnoxMap -ErrorAction SilentlyContinue)){Start-Process "$Knox\KnoxMap.exe" -WorkingDirectory $Knox -WindowStyle Normal}
    return
}
Push-Location $root
try {
    $env:PYTHONUTF8="1"
    if($Phase -eq "validate"){
        & $python -u scripts/validate.py
        if($LASTEXITCODE){throw "Validación fallida"}
        return
    }
    if($Phase -eq "survey"){
        if(!(Test-Path data/madrid.osm.pbf)){
            Invoke-WebRequest "https://download.geofabrik.de/europe/spain/madrid/madrid-261213.osm.pbf" -OutFile data/madrid.osm.pbf
        }
        & $python scripts/survey.py
        if($LASTEXITCODE){throw "Error GIS"}
        return
    }
    if($Phase -ne "check" -and (Get-Process KnoxMap,ProjectZomboid64 -ErrorAction SilentlyContinue)){throw "Cierra el juego y KnoxMap antes de regenerar"}
    $tag=Get-Date -Format yyyyMMdd-HHmmss
    $p=Start-Process $python -ArgumentList "-u scripts/pipeline.py $Phase" -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput "logs/$tag.out" -RedirectStandardError "logs/$tag.err"
    while(!$p.HasExited){
        $proc=Get-Process python,knoxlots,PZWorldEd_cli,knoxroute -ErrorAction SilentlyContinue
        [pscustomobject]@{sec=[math]::Round(((Get-Date)-$p.StartTime).TotalSeconds,2);rss=($proc | Measure-Object WorkingSet64 -Sum).Sum;cpu=($proc | Measure-Object CPU -Sum).Sum} | Export-Csv "logs/$tag.csv" -Append -NoTypeInformation
        Start-Sleep -Milliseconds 500
    }
    Get-Content "logs/$tag.out"
    if($p.ExitCode){Get-Content "logs/$tag.err" -Tail 18;throw "Fallo en $Phase"}
} finally {Pop-Location}
