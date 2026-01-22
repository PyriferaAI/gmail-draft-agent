Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "cmd /c cd /d ""c:\Users\risha\OneDrive\30 - Projects\09 - AI Agents\01 - Gmail Integration"" && python main.py --continuous --interval 15", 7, False
