# Dot-source this from PowerShell before working on bloodnet:
#
#     . .\scripts\env.ps1
#
# It changes this shell only. Nothing is written to Windows settings.
# It puts blood, bdev, clang and marrow on PATH and tells Blood and Marrow where things live.

$local = Join-Path $env:USERPROFILE '.local'
$llvmBin = Join-Path $local 'llvm-21.1.8\bin'      # Clang, lld-link, LLVM-C.dll
$bloodBin = Join-Path $local 'blood-0.0.30\bin'    # blood.exe, bdev.exe
$marrowShare = Join-Path $local 'share\marrow'     # Minecraft itself

foreach ($dir in @($llvmBin, $bloodBin)) {
    if (-not (Test-Path -LiteralPath $dir)) { Write-Warning "env.ps1: missing $dir" }
    if (($env:PATH -split ';') -notcontains $dir) { $env:PATH = "$dir;$env:PATH" }
}

# Blood: where to find the LLVM tools it compiles and links with.
$env:BLOOD_LLVM_BIN = $llvmBin
$env:BLOOD_CC = Join-Path $llvmBin 'clang.exe'
$env:BLOOD_LLVM_DLL = Join-Path $llvmBin 'LLVM-C.dll'
$env:BLOOD_LIBLLVM = $env:BLOOD_LLVM_DLL

# Marrow: the compiler, and the folder play.ps1 keeps Minecraft in, one mc-<version> each.
$env:MARROW_BLOOD = Join-Path $bloodBin 'blood.exe'
$env:MARROW_GAMES = $marrowShare

# bloodnet is its own repository. Marrow's tool, SDK, host jars and marrow.dll all come from one
# Marrow checkout, so that their versions match: MARROW_REPO if you set it, else a `marrow`
# folder next to this repository. build-marrow.ps1 builds them there.
$env:BLOODNET_REPO = Split-Path -Parent $PSScriptRoot
if (-not $env:MARROW_REPO -or -not (Test-Path -LiteralPath $env:MARROW_REPO)) {
    $env:MARROW_REPO = Join-Path (Split-Path -Parent $env:BLOODNET_REPO) 'marrow'
}
if (-not (Test-Path -LiteralPath (Join-Path $env:MARROW_REPO 'workspace.blood'))) {
    Write-Warning "env.ps1: no Marrow checkout at $env:MARROW_REPO (set MARROW_REPO)"
}
$env:MARROW_SDK = $env:MARROW_REPO
$env:PATH = "$env:MARROW_REPO;$env:PATH"
