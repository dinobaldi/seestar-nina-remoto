$a = New-ScheduledTaskAction -Execute "C:\Users\Hp\AppData\Local\Programs\Python\Launcher\py.exe" -Argument "-3 C:\Users\HP\claude\scatta.py" -WorkingDirectory "C:\Users\HP\claude"
$p = New-ScheduledTaskPrincipal -UserId "HP" -LogonType Interactive -RunLevel Limited
$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 14) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "claude_scatta" -Action $a -Principal $p -Settings $s -Force | Out-Null
Remove-Item C:\Users\HP\claude\STOP -ea 0
Start-ScheduledTask claude_scatta; "avviato"
