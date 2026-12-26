# Measures the frame rate of DRH and of the official game in the same few
# scenes, on Windows, with PresentMon. See README.md. From a PowerShell started
# as administrator, which PresentMon needs:
#
#   powershell -ExecutionPolicy Bypass -File windows.ps1 official
#   powershell -ExecutionPolicy Bypass -File windows.ps1 drh V21
param(
    [Parameter(Mandatory)][ValidateSet('drh', 'official')][string]$Game,
    [string]$Version = '',
    [int]$Seconds = 30,
    [string]$Process = @{ drh = 'Dungeon Rampage Haxe.exe'; official = 'DungeonRampage.exe' }[$Game]
)
$ErrorActionPreference = 'Stop'
if ($Game -eq 'drh' -and -not $Version) { throw 'Say which version of DRH: windows.ps1 drh V21' }
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$culture = [Globalization.CultureInfo]::InvariantCulture

$tool = Join-Path $here 'PresentMon-2.6.1-x64.exe'
if (-not (Test-Path $tool)) {
    [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
    Invoke-WebRequest -UseBasicParsing 'https://github.com/GameTechDev/PresentMon/releases/download/v2.6.1/PresentMon-2.6.1-x64.exe' -OutFile $tool
}
if ((Get-FileHash $tool -Algorithm SHA256).Hash -ne '809C339627136CB618B1C702A330045614D90BED42A9A4C74F0D817D8142845A') {
    Remove-Item $tool
    throw 'PresentMon is not the expected file: it was deleted, start again.'
}

$kept = @()
foreach ($scene in (Get-Content -Raw -Encoding UTF8 (Join-Path $here 'scenes.json') | ConvertFrom-Json)) {
    Write-Host "`n$($scene.name): $($scene.do)"
    Read-Host '  Press Enter here, then go back to the game within 5 seconds' | Out-Null
    Start-Sleep 5
    $log = Join-Path $env:TEMP "versus-$($scene.id).csv"
    Remove-Item $log -ErrorAction SilentlyContinue
    # Its progress goes to stderr, which must not count as a failure.
    $ErrorActionPreference = 'Continue'
    & $tool --process_name $Process --output_file $log --timed $Seconds --terminate_after_timed --stop_existing_session --no_console_stats --v1_metrics 2>&1 | Out-Null
    $ErrorActionPreference = 'Stop'
    $times = @(if (Test-Path $log) { Import-Csv $log | ForEach-Object { [double]::Parse($_.msBetweenPresents, $culture) } | Where-Object { $_ -gt 0 } })
    if ($times.Count -lt 10) { throw "PresentMon saw no frame of $Process. Is the game open, and this PowerShell an administrator's?" }
    $sum = ($times | Measure-Object -Sum).Sum
    $slow = ($times | Sort-Object)[[Math]::Min($times.Count - 1, [Math]::Floor($times.Count * 0.99))]
    $fps = [Math]::Round(1000 * $times.Count / $sum, 1)
    $low = [Math]::Round(1000 / $slow, 1)
    Write-Host "  $fps FPS, 1% low $low"
    $kept += [ordered]@{ scene = $scene.id; fps = $fps; low = $low; seconds = [Math]::Round($sum / 1000, 1) }
}
$machine = Read-Host "`nThis computer, in a few words (desktop, laptop...)"
$results = Join-Path $here 'results'
New-Item -ItemType Directory -Force $results | Out-Null
$out = Join-Path $results "$(Get-Date -Format 'yyyyMMdd-HHmmss')-$Game.json"
[ordered]@{ machine = $machine; system = 'Windows'; game = $Game; version = $Version; scenes = $kept } | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $out
Write-Host "Kept in $out"
