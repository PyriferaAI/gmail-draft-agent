$WshShell = New-Object -ComObject WScript.Shell
$StartupPath = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup"
$ShortcutPath = "$StartupPath\Gmail Agent.lnk"

$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = "c:\Users\risha\OneDrive\30 - Projects\09 - AI Agents\01 - Gmail Integration\gmail_draft_agent.vbs"
$Shortcut.WorkingDirectory = "c:\Users\risha\OneDrive\30 - Projects\09 - AI Agents\01 - Gmail Integration"
$Shortcut.WindowStyle = 7  # Minimized
$Shortcut.Save()

Write-Host "Startup shortcut created at: $ShortcutPath"
Write-Host "The Gmail Agent will now start automatically when you log in to Windows."
