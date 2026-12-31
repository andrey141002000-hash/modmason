' ModMason Studio - silent desktop launcher (no console window)
' Uses this script's own folder and pythonw from PATH.
Option Explicit
Dim fso, sh, scriptDir
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = scriptDir
sh.Run "pythonw.exe """ & scriptDir & "\desktop.py""", 0, False
