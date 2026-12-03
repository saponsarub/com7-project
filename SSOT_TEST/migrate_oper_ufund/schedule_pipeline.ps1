# ตั้งให้ Windows รัน pipeline UFUND อัตโนมัติ (ยังไม่ได้ตั้ง · รันไฟล์นี้เองเมื่อตกลงแล้ว)
# ใช้:  powershell -File schedule_pipeline.ps1 [-At "01:00"] [-Quick]      ยกเลิก:  Unregister-ScheduledTask -TaskName UFUND_Pipeline
# รันในชื่อ user ปัจจุบัน "เฉพาะตอน login อยู่" เพราะต้องใช้ env SSOT_TEST_* และ Outlook ของ user นี้ · โน้ตบุ๊กต้องเปิดและต่อเครือข่ายออฟฟิศ
param([string]$At = "01:00", [switch]$Quick)
$bat = Join-Path $PSScriptRoot "run_pipeline.bat"
$arg = if ($Quick) { "--quick" } else { "" }
$action = New-ScheduledTaskAction -Execute $bat -Argument $arg -WorkingDirectory $PSScriptRoot
$trigger = New-ScheduledTaskTrigger -Daily -At $At
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 4) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName "UFUND_Pipeline" -Action $action -Trigger $trigger -Settings $settings `
    -Description "อัปเดต [Public-Zone].Operation.Ufund_App + Ufund_Portfolio บนเครื่อง 250" -Force | Out-Null
"ตั้งแล้ว: UFUND_Pipeline ทุกวัน $At $arg"
