# ตั้งเวลาให้ nightly.py รันเองทุกวัน (Windows Task Scheduler) — รันครั้งเดียว · รันซ้ำ = เขียนทับค่าเดิม
#
#   powershell -ExecutionPolicy Bypass -File register_task.ps1                        ทุกวัน 00:00 · ตาม MAX_ROWS_PER_RUN ใน config.py
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -MaxRows 5000000       Phase 1 ไม่เกิน 5 ล้านแถว/ตาราง/คืน
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -At 22:00 -MaxHours 8  เปลี่ยนเวลา / รันนานสุด
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -At 06:00 -EveryHours 2   เริ่ม 06:00 แล้วซ้ำทุก 2 ชม. (รอบก่อนยังไม่จบ → ข้ามรอบนั้น)
#   ... -At 00:00 -EveryHours 1 -WindowHours 6 -MaxHours 1 -MaxRows 2000000           ทุก ชม. ช่วง 00:00–06:00 · รอบละไม่เกิน 1 ชม.
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -Background            รันแม้ไม่มีใคร login (เครื่อง server)
#   powershell -ExecutionPolicy Bypass -File register_task.ps1 -Remove                ลบ
#
# หลังตั้งแล้ว:  Start-ScheduledTask "SSOT migrate src"   (รันเดี๋ยวนี้)  ·  Disable-/Enable-ScheduledTask "SSOT migrate src"
#               Get-ScheduledTaskInfo "SSOT migrate src"  (LastTaskResult 0 = สำเร็จ · 1 = มีตารางพัง · 267009 = กำลังรัน)
# log: โฟลเดอร์ logs\
param(
    [string]$At = "00:00",
    [int]$MaxRows = -1,           # -1 = ใช้ค่าใน config.py
    [int]$MaxHours = 8,
    [int]$EveryHours = 0,         # 0 = วันละครั้ง · 2 = ซ้ำทุก 2 ชม. ตั้งแต่ -At
    [int]$WindowHours = 24,       # ซ้ำได้ภายในกี่ ชม. นับจาก -At (เช่น 6 = รอบสุดท้ายเริ่มก่อน -At+6 ชม.)
    [switch]$Background,
    [switch]$Remove,
    [string]$Python = ""          # ไม่ใส่ = env SSOT_PYTHON หรือ python ใน PATH
)
$name = "SSOT migrate src"
if ($Remove) { Unregister-ScheduledTask -TaskName $name -Confirm:$false; "ลบ $name แล้ว"; return }

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Python) { $Python = [Environment]::GetEnvironmentVariable("SSOT_PYTHON", "User") }
if (-not $Python) { $Python = (Get-Command python -ErrorAction SilentlyContinue | Where-Object Source -notlike "*WindowsApps*" | Select-Object -First 1).Source }
if (-not $Python) { "ไม่พบ python — ใส่ -Python <path python.exe> หรือตั้ง env SSOT_PYTHON"; return }

$arg = "`"$here\nightly.py`""
if ($MaxRows -ge 0) { $arg += " --max-rows $MaxRows" }

# task ชุดเก่า (ssot\ingest) เขียนตาราง/สถานะเดียวกัน → ปิดไว้ ห้ามรันพร้อมกัน
if (Get-ScheduledTask "SSOT ingest src" -ErrorAction SilentlyContinue) {
    Disable-ScheduledTask "SSOT ingest src" | Out-Null
    "ปิด task เก่า 'SSOT ingest src' แล้ว (ใช้ชุดนี้แทน · ลบถาวร: Unregister-ScheduledTask 'SSOT ingest src')"
}

$action    = New-ScheduledTaskAction -Execute $Python -Argument $arg -WorkingDirectory $here
$trigger   = New-ScheduledTaskTrigger -Daily -At $At
if ($EveryHours -gt 0) {          # PowerShell 5.1: -Daily ใส่ repetition ตรง ๆ ไม่ได้ → ยืมจาก trigger แบบ -Once
    $trigger.Repetition = (New-ScheduledTaskTrigger -Once -At $At -RepetitionInterval (New-TimeSpan -Hours $EveryHours) `
                           -RepetitionDuration (New-TimeSpan -Minutes ($WindowHours * 60 - 1))).Repetition
}
$logon     = if ($Background) { "S4U" } else { "Interactive" }
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType $logon -RunLevel Limited
$settings  = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable `
             -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours $MaxHours)
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings `
    -Description "migrate GI Core → 250 raw_gicore (nightly.py: Phase 1 ต่อ / Phase 2 CDC) · log: $here\logs" -Force | Out-Null
Get-ScheduledTask $name | Select-Object TaskName, State, @{n = "NextRun"; e = { (Get-ScheduledTaskInfo $_).NextRunTime } }
"คำสั่งที่ task จะรัน: $Python $arg"
