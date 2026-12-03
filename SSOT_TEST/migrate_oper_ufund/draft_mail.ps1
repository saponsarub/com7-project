# สร้างอีเมลเป็น Draft ใน Outlook (ไม่ส่ง) พร้อมไฟล์แนบ · ผู้ใช้ใส่ผู้รับ / ตรวจ / กดส่งเอง
# ใช้:  powershell -File draft_mail.ps1 -MailFile mail.txt -Attach "path1;path2" [-To "a@x.com"]
#   บรรทัดแรกของไฟล์ = หัวเรื่อง · ที่เหลือ = เนื้อหา (UTF-8)
param(
    [Parameter(Mandatory = $true)][string]$MailFile,
    [string]$Attach = "",
    [string]$To = ""
)
$lines = Get-Content -Path $MailFile -Encoding UTF8
$ol = New-Object -ComObject Outlook.Application
$m = $ol.CreateItem(0)
if ($To) { $m.To = $To }
$m.Subject = $lines[0]
$m.Body = ($lines | Select-Object -Skip 1) -join "`r`n"
foreach ($p in ($Attach -split ";")) { if ($p.Trim()) { [void]$m.Attachments.Add((Resolve-Path $p.Trim()).Path) } }
$m.Save()
"draft saved: " + $m.Subject + " · attachments " + $m.Attachments.Count
