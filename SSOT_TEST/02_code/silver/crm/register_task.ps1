# ตั้งเวลาให้ pipeline.py (clean → silver → gold) รันทุกวันหลัง migrate (Windows Task Scheduler) — รันซ้ำ = เขียนทับค่าเดิม
#
#   powershell -ExecutionPolicy Bypass -File register_task.ps1              ทุกวัน 06:15 (migrate รัน 00:00–05:00)
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -At 07:00    เปลี่ยนเวลา
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -Remove      ลบ
#
# หลังตั้งแล้ว: Start-ScheduledTask "SSOT clean crm" · Get-ScheduledTaskInfo "SSOT clean crm" (LastTaskResult 0 = สำเร็จ)
param(
    [string]$At = "06:15",
    [int]$MaxHours = 5,
    [switch]$Remove,
    [string]$Python = ""
)
$name = "SSOT clean crm"
if ($Remove) { Unregister-ScheduledTask -TaskName $name -Confirm:$false; "ลบ $name แล้ว"; return }
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Python) { $Python = [Environment]::GetEnvironmentVariable("SSOT_PYTHON", "User") }
if (-not $Python) { $Python = (Get-Command python -ErrorAction SilentlyContinue | Where-Object Source -notlike "*WindowsApps*" | Select-Object -First 1).Source }
if (-not $Python) { "ไม่พบ python — ใส่ -Python <path python.exe>"; return }

$action    = New-ScheduledTaskAction -Execute $Python -Argument "`"$here\pipeline.py`"" -WorkingDirectory $here
$trigger   = New-ScheduledTaskTrigger -Daily -At $At
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
$settings  = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -WakeToRun `
             -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours $MaxHours)
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings `
    -Description "CRM: raw_crm → silver (clean + ซ้ำภายในตาราง) → gold (ซ้ำข้ามตาราง + master_id) · log: $here\logs" -Force | Out-Null
Get-ScheduledTask $name | Select-Object TaskName, State, @{n = "NextRun"; e = { (Get-ScheduledTaskInfo $_).NextRunTime } }
"คำสั่งที่ task จะรัน: $Python `"$here\pipeline.py`""
