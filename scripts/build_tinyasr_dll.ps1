<#
.SYNOPSIS
  Build TinyASR C-API DLL (`tinyasr.dll`) on Windows and install it into Ravaan's models folder.
.DESCRIPTION
  Clones https://github.com/dkaraush/tinyasr, builds `cargo build --release --features c-api`,
  and copies the compiled `tinyasr.dll` into `%APPDATA%\Ravaan\models\tinyasr.dll`.
  Requires Git and the Rust toolchain (https://rustup.rs/) with MSVC Build Tools.
#>
param(
    [string]$WorkDir = "$env:TEMP\tinyasr-build",
    [string]$DestDir = "$env:APPDATA\Ravaan\models"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git is required. Install Git for Windows and retry."
}
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) {
    throw "Rust toolchain (cargo) is required. Install from https://rustup.rs/ and retry."
}

if (-not (Test-Path $WorkDir)) {
    Write-Host "Cloning dkaraush/tinyasr into $WorkDir..."
    git clone --depth 1 https://github.com/dkaraush/tinyasr.git $WorkDir
}

Push-Location $WorkDir
try {
    Write-Host "Building TinyASR release shared library (--features c-api)..."
    cargo build --release --features c-api
    $dll = Get-ChildItem -Path "target\release" -Filter "tinyasr.dll" -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $dll) {
        throw "tinyasr.dll was not produced in target\release. Check Cargo crate-type (cdylib) output."
    }
    New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    Copy-Item -Path $dll.FullName -Destination (Join-Path $DestDir "tinyasr.dll") -Force
    Write-Host "Installed: $(Join-Path $DestDir 'tinyasr.dll')"
} finally {
    Pop-Location
}
