# Builds a Windows desktop release of ModMason Studio with PyInstaller.
# Usage:  powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$ver = (python -c "from modmason import __version__; print(__version__)").Trim()
Write-Host "Building ModMason Studio $ver"

python -m pip install --upgrade pyinstaller | Out-Null

python -m PyInstaller --noconfirm --clean --windowed `
  --name ModMasonStudio `
  --icon "assets\modmason.ico" `
  --add-data "assets;assets" `
  --add-data "modmason\templates;modmason\templates" `
  --paths "." `
  desktop.py

$dist = Join-Path $PSScriptRoot "dist\ModMasonStudio"
if (-not (Test-Path (Join-Path $dist "ModMasonStudio.exe"))) {
  throw "Build failed: ModMasonStudio.exe not found"
}

# Copy a short usage note into the release folder
Copy-Item "RELEASE_README.txt" (Join-Path $dist "README.txt") -Force

$zip = Join-Path $PSScriptRoot "dist\ModMasonStudio-$ver-windows.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path $dist -DestinationPath $zip
Write-Host "OK -> $zip"
