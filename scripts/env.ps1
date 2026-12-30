# Dot-source this from PowerShell before working on bloodnet:
#
#     . .\scripts\env.ps1
#
# It changes this shell only. Nothing is written to Windows settings.
# It puts blood, bdev and clang on PATH and tells Blood and Marrow where things live.

$local = Join-Path $env:USERPROFILE '.local'
$llvmBin = Join-Path $local 'llvm-21.1.8\bin'      # Clang, lld-link, LLVM-C.dll
$bloodBin = Join-Path $local 'blood\bin'           # blood.exe, bdev.exe (Blood 0.0.22)
$marrowShare = Join-Path $local 'share\marrow'     # SDK and Minecraft itself

foreach ($dir in @($llvmBin, $bloodBin)) {
    if (-not (Test-Path -LiteralPath $dir)) { Write-Warning "env.ps1: missing $dir" }
    if (($env:PATH -split ';') -notcontains $dir) { $env:PATH = "$dir;$env:PATH" }
}

# Blood: where to find the LLVM tools it compiles and links with.
$env:BLOOD_LLVM_BIN = $llvmBin
$env:BLOOD_CC = Join-Path $llvmBin 'clang.exe'
$env:BLOOD_LLVM_DLL = Join-Path $llvmBin 'LLVM-C.dll'
$env:BLOOD_LIBLLVM = $env:BLOOD_LLVM_DLL

# Marrow: compiler, SDK, and the folder play.ps1 keeps Minecraft in, one mc-<version> each.
$env:MARROW_BLOOD = Join-Path $bloodBin 'blood.exe'
$env:MARROW_SDK = Join-Path $marrowShare 'sdk'
$env:MARROW_GAMES = $marrowShare

# bloodnet is its own repository. The game needs Marrow's built host jars and marrow.dll,
# which come from a Marrow checkout: MARROW_REPO if you set it, else a `marrow` folder
# next to this repository.
$env:BLOODNET_REPO = Split-Path -Parent $PSScriptRoot
if (-not $env:MARROW_REPO -or -not (Test-Path -LiteralPath $env:MARROW_REPO)) {
    $env:MARROW_REPO = Join-Path (Split-Path -Parent $env:BLOODNET_REPO) 'marrow'
}
if (-not (Test-Path -LiteralPath (Join-Path $env:MARROW_REPO 'workspace.blood'))) {
    Write-Warning "env.ps1: no Marrow checkout at $env:MARROW_REPO (set MARROW_REPO)"
}
