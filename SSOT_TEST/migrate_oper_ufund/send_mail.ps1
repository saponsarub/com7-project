# ส่งอีเมลแจ้งสถานะผ่าน Outlook บนเครื่องนี้ (ผู้ใช้ขอ 26 พ.ย. 2026) · ห้ามใส่ข้อมูลลูกค้าในเนื้อหา — ส่งแค่สถานะ / ตัวเลข
# ใช้:  powershell -File send_mail.ps1 -MailFile path\to\mail.txt
#   บรรทัดแรกของไฟล์ = หัวเรื่อง · ที่เหลือ = เนื้อหา (อ่านแบบ UTF-8 · ภาษาไทยไม่เพี้ยนเหมือนส่งผ่าน argument)
param(
    [Parameter(Mandatory = $true)][string]$MailFile,
    [string]$To = "saponsarub@gmail.com"
)
$lines = Get-Content -Path $MailFile -Encoding UTF8
$ol = New-Object -ComObject Outlook.Application
$m = $ol.CreateItem(0)
$m.To = $To
$m.Subject = $lines[0]
$m.Body = ($lines | Select-Object -Skip 1) -join "`r`n"
$m.Send()
"sent"
