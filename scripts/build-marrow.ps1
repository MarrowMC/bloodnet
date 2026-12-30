# Rebuild Marrow itself from the Marrow checkout (after a pull, or after editing Marrow).
# The checkout is MARROW_REPO, or a `marrow` folder next to this repository.
#
#     .\scripts\build-marrow.ps1              CLI + native runtime
#     .\scripts\build-marrow.ps1 -HostJars    also rebuild the Java host jars (runs their test suites)
#
# Everything it writes stays in that checkout: marrow.exe, packages\runtime\build\marrow.dll and,
# with -HostJars, host\build\*.jar. A marrow.exe installed elsewhere is left as it is.
param([switch]$HostJars)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'env.ps1')
$repo = $env:MARROW_REPO
$db = Join-Path $env:TEMP 'marrow-db'
$cli = Join-Path $repo 'marrow.exe'
$dll = Join-Path $repo 'packages\runtime\build\marrow.dll'
$env:NO_COLOR = '1'

function Invoke-Step {
    param([string]$Name, [scriptblock]$Body)
    $sw = [Diagnostics.Stopwatch]::StartNew()
    & $Body
    if ($LASTEXITCODE -ne 0) { throw "$Name failed (exit $LASTEXITCODE)" }
    "{0}: ok in {1:n1}s" -f $Name, $sw.Elapsed.TotalSeconds
}

Push-Location -LiteralPath $repo
try {
    Invoke-Step 'marrow CLI' { & blood --no-color --db (Join-Path $db 'cli') build cli.main --opt=2 -o $cli }
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dll) | Out-Null
    Invoke-Step 'marrow.dll' { & blood --no-color --db (Join-Path $db 'runtime') build runtime --cdylib --opt=2 -o $dll }
    if ($HostJars) {
        # The host is compiled against Minecraft itself, which play.ps1 keeps here.
        $mc = '26.4.1'
        $game = Join-Path $env:MARROW_GAMES "mc-$mc"
        & python -I (Join-Path $PSScriptRoot 'get_minecraft.py') $mc $game
        if ($LASTEXITCODE -ne 0) { throw "could not fetch Minecraft $mc" }
        $launch = Get-Content -Raw -LiteralPath (Join-Path $game 'launch.json') | ConvertFrom-Json
        # Only what its sources use, as in Marrow's own CI: all of it makes the command line too long.
        $uses = '\\(failureaccess|guava|brigadier|datafixerupper|netty-(buffer|common|transport)|fastutil|joml|gson|lwjgl(-(openal|sdl|spvc|shaderc|vulkan|vma))?|minecraft)-[0-9][^\\]*\.jar$'
        $env:MARROW_MC264_CP = ($launch.classPath | Where-Object { $_ -match $uses -and $_ -notmatch 'natives' } |
            ForEach-Object { Join-Path $game $_ }) -join ';'
        $env:MARROW_MC264_JAR = Join-Path $game "libraries\com\mojang\minecraft\$mc\minecraft-$mc-client.jar"
        Invoke-Step 'host jars' { & powershell -NoProfile -File (Join-Path $repo 'host\src\build-core.ps1') }
    }
    & $cli doctor
} finally {
    Pop-Location
}
