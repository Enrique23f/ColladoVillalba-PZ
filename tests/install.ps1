$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
foreach ($file in @("$root\Install-ColladoVillalba.ps1") + @(Get-ChildItem "$root\scripts","$root\tests" -Filter *.ps1 -File).FullName) {
    $errors = $null
    [void][Management.Automation.Language.Parser]::ParseFile($file,[ref]$null,[ref]$errors)
    if ($errors) { throw "$file $errors" }
}
$tmp = Join-Path ([IO.Path]::GetTempPath()) "Villalba test $([guid]::NewGuid())"
$folder = Join-Path $tmp 'test profile'
$installer = "$tmp\Install-ColladoVillalba.ps1"
[void][IO.Directory]::CreateDirectory("$folder\Saves")
Set-Content "$folder\Saves\test" 'sentinel'
Set-Content "$folder\options.ini" 'unchanged'
Copy-Item "$root\Install-ColladoVillalba.ps1" $installer
$hashes = @{}
foreach ($key in (Get-Content "$root\config\release02.json" -Raw | ConvertFrom-Json).PSObject.Properties.Name) {
    $path = "$tmp\ColladoVillalba\$key"
    [void][IO.Directory]::CreateDirectory((Split-Path $path))
    Set-Content -LiteralPath $path 'id=ColladoVillalba' -Encoding ascii
    $hashes[$key] = (Get-FileHash -LiteralPath $path).Hash
}
$hashes | ConvertTo-Json | Set-Content "$tmp\manifest.json" -Encoding ascii
& $installer -UserFolder $folder
$target = "$folder\mods\ColladoVillalba"
Set-Content "$target\obsolete.txt" 'old'
& $installer -UserFolder $folder
if ((Test-Path "$target\obsolete.txt") -or !(Test-Path "$folder\ColladoVillalba-backups\*\obsolete.txt")) { throw 'Update failed' }
Set-Content "$tmp\ColladoVillalba\42\mod.info" 'corrupt'
$rejected = $false
try { & $installer -UserFolder $folder } catch { $rejected = $_.Exception.Message -like 'Archivo incorrecto*' }
if (!$rejected -or (Get-Content "$target\42\mod.info") -ne 'id=ColladoVillalba') { throw 'Invalid package accepted' }
if ((Get-Content "$folder\Saves\test") -ne 'sentinel' -or (Get-Content "$folder\options.ini") -ne 'unchanged') { throw 'Profile modified' }
Write-Host 'Installer OK'
