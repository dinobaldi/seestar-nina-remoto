$a = New-ScheduledTaskAction -Execute "C:\Users\Hp\AppData\Local\Programs\Python\Launcher\py.exe" -Argument "-3 C:\Users\HP\claude\pubblica_live.py" -WorkingDirectory "C:\Users\HP\claude"
$p = New-ScheduledTaskPrincipal -UserId "HP" -LogonType Interactive -RunLevel Limited
$s = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
$t = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$t2 = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName "claude_live" -Action $a -Principal $p -Settings $s -Trigger $t,$t2 -Force | Out-Null
Start-ScheduledTask claude_live; "ok"
