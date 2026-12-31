# Creates a Desktop shortcut for ModForge Studio (run: right-click -> Run with PowerShell)
$ErrorActionPreference = "Stop"
$studio = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pythonw) { $pythonw = "pythonw.exe" }
$icon = Join-Path $studio "assets\modforge.ico"
$desktop = [Environment]::GetFolderPath("Desktop")
$lnkPath = Join-Path $desktop "ModForge Studio.lnk"
$ws = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut($lnkPath)
$lnk.TargetPath = $pythonw
$lnk.Arguments = "`"$(Join-Path $studio 'desktop.py')`""
$lnk.WorkingDirectory = $studio
if (Test-Path $icon) { $lnk.IconLocation = "$icon,0" }
$lnk.Description = "ModForge Studio - Fabric Mod Factory"
$lnk.Save()
Write-Host "Shortcut created: $lnkPath"
