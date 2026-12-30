<#
.SYNOPSIS
  Build TinyASR C-API DLL (`tinyasr.dll`) on Windows and install it into Ravaan's models folder.
.DESCRIPTION
  Clones https://github.com/dkaraush/tinyasr, enables `cdylib` in the cloned Cargo.toml
  (upstream defaults to `["rlib", "staticlib"]`), runs `cargo build --release --features c-api`,
  verifies `tinyasr_version() == 10`, and copies `tinyasr.dll` to `%APPDATA%\Ravaan\models\tinyasr.dll`.
  Requires Git and Rust toolchain >= 1.85 (edition 2024) with MSVC Build Tools.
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
    throw "Rust toolchain (cargo >= 1.85) is required. Install from https://rustup.rs/ and retry."
}

if (-not (Test-Path $WorkDir)) {
    Write-Host "Cloning dkaraush/tinyasr into $WorkDir..."
    git clone --depth 1 https://github.com/dkaraush/tinyasr.git $WorkDir
}

Push-Location $WorkDir
try {
    $cargoToml = Join-Path $WorkDir "Cargo.toml"
    $text = Get-Content -Raw -Path $cargoToml
    if ($text -notmatch '"cdylib"') {
        Write-Host "Enabling cdylib crate-type in cloned Cargo.toml..."
        $updated = $text -replace 'crate-type\s*=\s*\[\s*"rlib"\s*,\s*"staticlib"\s*\]', 'crate-type = ["rlib", "staticlib", "cdylib"]'
        if ($updated -eq $text) {
            throw "Could not patch crate-type in $cargoToml. Inspect upstream Cargo.toml."
        }
        Set-Content -Path $cargoToml -Value $updated -Encoding utf8 -NoNewline
    }

    Write-Host "Building TinyASR release shared library (--features c-api)..."
    cargo build --release --features c-api
    $dll = Get-ChildItem -Path "target\release" -Filter "tinyasr.dll" -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $dll) {
        throw "tinyasr.dll was not produced in target\release."
    }
    New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
    $destPath = Join-Path $DestDir "tinyasr.dll"
    Copy-Item -Path $dll.FullName -Destination $destPath -Force
    Write-Host "Installed: $destPath ($((Get-Item $destPath).Length) bytes)"
} finally {
    Pop-Location
}
