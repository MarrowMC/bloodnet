# Launch Minecraft 26.4.1 with Marrow and the bloodnet pack attached.
#
#     .\scripts\play.ps1                        title screen
#     .\scripts\play.ps1 -World bloodnet_dev    straight into a flat test world (created if missing)
#     .\scripts\play.ps1 -Build                 recompile the mod into build\pack.clot first
#     .\scripts\play.ps1 -Run run-check -Headless -NoWait
#                                              a second, hidden game in its own folder, for
#                                              automated checks while another game is open
#
# The game runs in .\game with an offline dev profile, so singleplayer only.
# PrismLauncher is not involved and is never written to.
# While it runs, `marrow drive state --game-dir .\game` talks to it.
param(
    [string]$World = '',
    [string]$Player = 'Dev',
    [switch]$Build,
    [switch]$Headless,   # no audio device, Marrow headless mode (used for automated checks)
    [switch]$NoWait,     # start in the background, log to game\stdout.log and game\stderr.log
    [string]$Run = 'game',           # game folder, relative to the repo or a full path
    [string]$Pack = 'build\pack.clot',  # the fused pack to load, relative to the repo
    [int]$Width = 1280,
    [int]$Height = 720
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
. (Join-Path $PSScriptRoot 'env.ps1')

$mc = '26.4.1'
$repo = $env:MARROW_REPO
$game = Join-Path $env:MARROW_GAMES "mc-$mc"
$run = if ([IO.Path]::IsPathRooted($Run)) { $Run } else { Join-Path $root $Run }
# The game cannot write files with a path of 260 characters or more, and a world's Marrow data is
# then lost without a word. So a folder that sits this deep is a link to one in a short place.
if ($run.Length -gt 120) {
    $sum = [Security.Cryptography.MD5]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($run.ToLowerInvariant()))
    $short = Join-Path $env:MARROW_GAMES ('run-' + [BitConverter]::ToString($sum, 0, 4).Replace('-', '').ToLowerInvariant())
    New-Item -ItemType Directory -Force -Path $short | Out-Null
    if (-not (Test-Path -LiteralPath $run)) {
        New-Item -ItemType Junction -Path $run -Target $short | Out-Null
    } elseif (-not (Get-Item -LiteralPath $run -Force).LinkType) {
        throw "play.ps1: $run is too deep for the game to save in. Rename it, or pick another folder with -Run."
    }
    $run = $short
}
$clot = Join-Path $root $Pack
$agent = Join-Path $repo 'host\build\marrow-agent-core.jar'
$dll = Join-Path $repo 'packages\runtime\build\marrow.dll'

$javaHome = if ($env:MARROW_JDK25_HOME) { $env:MARROW_JDK25_HOME } else { $env:JAVA_HOME }
if (-not $javaHome) { throw 'play.ps1: set JAVA_HOME or MARROW_JDK25_HOME to a JDK 25' }
$java = Join-Path $javaHome 'bin\java.exe'
$release = Join-Path $javaHome 'release'
if (-not (Test-Path -LiteralPath $java)) { throw "play.ps1: no java.exe under $javaHome" }
if ((Test-Path -LiteralPath $release) -and -not (Select-String -LiteralPath $release -Pattern '^JAVA_VERSION="25' -Quiet)) {
    throw "play.ps1: $javaHome is not a JDK 25 (set MARROW_JDK25_HOME)"
}

if ($Build -or -not (Test-Path -LiteralPath $clot)) {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $clot) | Out-Null
    $mod = Join-Path $root 'mods\bloodnet'
    # --assets-dir puts the models and textures where the item-icon baker looks for them.
    & marrow fuse --compile $mod -o $clot --mc $mc --assets-dir $mod
    if ($LASTEXITCODE -ne 0) { throw "play.ps1: marrow fuse failed (exit $LASTEXITCODE)" }
}
foreach ($need in @($agent, $dll, $clot)) {
    if (-not (Test-Path -LiteralPath $need)) { throw "play.ps1: missing $need" }
}
# Minecraft itself: fetched from Mojang once, into a folder of its own.
$plan = Join-Path $game 'launch.json'
if (-not (Test-Path -LiteralPath $plan)) {
    & python -I (Join-Path $PSScriptRoot 'get_minecraft.py') $mc $game
    if ($LASTEXITCODE -ne 0) { throw "play.ps1: could not fetch Minecraft $mc" }
}
$launch = Get-Content -Raw -LiteralPath $plan | ConvertFrom-Json

New-Item -ItemType Directory -Force -Path $run | Out-Null
if ($World -and -not (Test-Path -LiteralPath (Join-Path $run "saves\$World"))) {
    & marrow arena-init --version $mc --game-dir $run --name $World
    if ($LASTEXITCODE -ne 0) { throw "play.ps1: marrow arena-init failed (exit $LASTEXITCODE)" }
}

$cp = ($launch.classPath | ForEach-Object { Join-Path $game $_ }) -join ';'

# What Mojang's own launcher fills in. The natives unpack themselves into the folder given here.
$values = @{
    'natives_directory' = Join-Path $run 'natives'; 'classpath' = $cp
    'launcher_name' = 'bloodnet'; 'launcher_version' = '1'
    'auth_player_name' = $Player; 'version_name' = $mc; 'game_directory' = $run
    'assets_root' = Join-Path $game 'assets'; 'assets_index_name' = $launch.assetIndex
    'auth_uuid' = '00000000000030008000000000000001'; 'auth_access_token' = '0'
    'clientid' = '0'; 'auth_xuid' = '0'; 'version_type' = 'release'
}
function Complete-Argument([string]$Text) {
    [regex]::Replace($Text, '\$\{(\w+)\}', { param($m) "$($values[$m.Groups[1].Value])" })
}

$jvmArgs = @(
    '-Xms1G', $(if ($Headless) { '-Xmx2G' } else { '-Xmx4G' }), '-Xss8m',
    "-javaagent:$agent",
    "-Dmarrow.gamedir=$run",
    '-Dmarrow.agent=true',
    "-Dmarrow.mc=$mc",
    "-Dmarrow.dll=$dll",
    "-Dmarrow.clot=$clot"
)
if ($Headless) { $jvmArgs += '-Dmarrow.headless=true'; $env:ALSOFT_DRIVERS = 'null' }

$jvmArgs += $launch.jvm | ForEach-Object { Complete-Argument $_ }
$gameArgs = @($launch.game | ForEach-Object { Complete-Argument $_ }) + @('--width', "$Width", '--height', "$Height")
if ($World) { $gameArgs += @('--quickPlaySingleplayer', $World) }

$all = $jvmArgs + $launch.main + $gameArgs
Push-Location -LiteralPath $run
try {
    if ($NoWait) {
        $quoted = $all | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }
        $javaw = Join-Path $javaHome 'bin\javaw.exe'
        $p = Start-Process -FilePath $javaw -ArgumentList $quoted -WorkingDirectory $run -PassThru `
            -RedirectStandardOutput (Join-Path $run 'stdout.log') -RedirectStandardError (Join-Path $run 'stderr.log')
        "started Minecraft $mc on Marrow, pid $($p.Id), game dir $run"
    } else {
        & $java @all
        "Minecraft exited with code $LASTEXITCODE"
    }
} finally {
    Pop-Location
}
