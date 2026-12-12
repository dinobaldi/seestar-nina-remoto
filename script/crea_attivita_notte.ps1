$a = New-ScheduledTaskAction -Execute "C:\Users\Hp\AppData\Local\Programs\Python\Launcher\py.exe" -Argument "-3 C:\Users\HP\claude\notte.py" -WorkingDirectory "C:\Users\HP\claude"
$p = New-ScheduledTaskPrincipal -UserId "HP" -LogonType Interactive -RunLevel Limited
$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 10) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$t = New-ScheduledTaskTrigger -Once -At (Get-Date "2026-12-12 21:22")
Register-ScheduledTask -TaskName "claude_notte" -Action $a -Principal $p -Settings $s -Trigger $t -Force | Out-Null
(Get-ScheduledTask claude_notte).Triggers | select StartBoundary
