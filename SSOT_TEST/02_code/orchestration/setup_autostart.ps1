# ตั้ง Task Scheduler 2 ตัว ให้เปิด Prefect server + serve เองทุกครั้งที่ login (ของ user นี้ · ไม่ต้อง admin)
#   powershell -ExecutionPolicy Bypass -File setup_autostart.ps1                     ตั้ง 2 task
#   powershell -ExecutionPolicy Bypass -File setup_autostart.ps1 -DisableOldCrmTask  + ปิด task เดิม "SSOT pipeline crm"
#   powershell -ExecutionPolicy Bypass -File setup_autostart.ps1 -Remove             ลบ 2 task ออก
param([switch]$DisableOldCrmTask, [switch]$Remove)

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$names = @('Prefect server', 'Prefect serve')

if ($Remove) {
    foreach ($n in $names) { Unregister-ScheduledTask -TaskName $n -Confirm:$false -ErrorAction SilentlyContinue }
    "ลบแล้ว: $($names -join ', ')"
    return
}

$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -StartWhenAvailable
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME

$server = New-ScheduledTaskAction -Execute "$here\start_server.bat" -WorkingDirectory $here
Register-ScheduledTask -TaskName 'Prefect server' -Action $server -Trigger $trigger -Settings $settings -Force | Out-Null

$trigger2 = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$trigger2.Delay = 'PT1M'                       # รอ server ขึ้นก่อน 1 นาที (start_serve.bat ก็รอเองอีกชั้น)
$serve = New-ScheduledTaskAction -Execute "$here\start_serve.bat" -WorkingDirectory $here
Register-ScheduledTask -TaskName 'Prefect serve' -Action $serve -Trigger $trigger2 -Settings $settings -Force | Out-Null

"ตั้งแล้ว: Prefect server · Prefect serve (เปิดเองตอน login)"

if ($DisableOldCrmTask) {
    Disable-ScheduledTask -TaskName 'SSOT pipeline crm' | Out-Null
    "ปิด task เดิม 'SSOT pipeline crm' แล้ว (Prefect คุม CRM 01:00 แทน) · เปิดคืน: Enable-ScheduledTask -TaskName 'SSOT pipeline crm'"
}
"เริ่มใช้ทันทีโดยไม่ต้อง log out: Start-ScheduledTask 'Prefect server'; Start-ScheduledTask 'Prefect serve'"
