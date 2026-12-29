$ErrorActionPreference = 'Stop'
$name = "TechRadar-DailyEdge"
$python = "$HOME\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe"
if (-not (Test-Path -LiteralPath $python)) { $python = (Get-Command pythonw.exe).Source }
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute $python -Argument ('-B "' + (Join-Path $PSScriptRoot 'startup.py') + '"') -WorkingDirectory $PSScriptRoot
$login = New-ScheduledTaskTrigger -AtLogOn -User $user
$morning = New-ScheduledTaskTrigger -Daily -At '08:00'
# Local wall time follows daylight saving changes.
$morning.StartBoundary = (Get-Date).Date.AddHours(8).ToString('yyyy-MM-ddTHH:mm:ss')
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 55)
if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) { throw "Task already exists" }
Register-ScheduledTask -TaskName $name -Action $action -Trigger @($login,$morning) -Settings $settings -Principal $principal
Get-ScheduledTaskInfo -TaskName $name | Select-Object NextRunTime
