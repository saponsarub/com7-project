# setup_sftp_250.ps1 — ตั้ง "ที่วางไฟล์" แบบ SFTP บนเครื่อง 250 ให้ทีม CRM วางไฟล์ D-1 (ทาง C)
# ผู้ดูแลเครื่อง 250 เป็นคนรัน: PowerShell "Run as administrator" บนเครื่อง 250 · ยังไม่ได้รัน (เตรียมไว้ 3 ธ.ค. 2026)
#
#   .\setup_sftp_250.ps1 -AllowFrom 10.1.2.3 -Reader "DOMAIN\sapon.s"
#
#   -Root       โฟลเดอร์ที่วาง (ค่าเริ่มต้น D:\ssot_landing) · ทีม CRM เห็นเป็น /crm
#   -DropUser   user ของทีม CRM (เข้าได้แค่ SFTP · เห็นแค่โฟลเดอร์นี้ · ไม่มีสิทธิ์อื่นบนเครื่อง)
#   -AllowFrom  IP ของเครื่องทีม CRM ที่จะส่งไฟล์ (เปิด port 22 ให้เฉพาะ IP นี้) — ต้องใส่
#   -Reader     account ของเราที่ต้องอ่าน/ลบไฟล์ (ผ่าน share \\<250>\ssot_landing$) — ไม่ใส่ = ไม่สร้าง share
# รหัสผ่านของ DropUser พิมพ์ตอนรัน (ไม่เก็บในไฟล์) แล้วส่งให้ทีม CRM ทางช่องทางปลอดภัย
param(
    [string]$Root = "D:\ssot_landing",
    [string]$DropUser = "crm_drop",
    [Parameter(Mandatory = $true)][string]$AllowFrom,
    [string]$Reader = ""
)
$ErrorActionPreference = "Stop"

# 1) OpenSSH Server (มีใน Windows อยู่แล้ว)
if ((Get-WindowsCapability -Online -Name OpenSSH.Server*).State -ne "Installed") {
    Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
}
Set-Service sshd -StartupType Automatic
Start-Service sshd

# 2) user ของทีม CRM (local · ไม่อยู่ในกลุ่ม Users/Administrators)
if (-not (Get-LocalUser -Name $DropUser -ErrorAction SilentlyContinue)) {
    $pw = Read-Host "ตั้งรหัสผ่านของ $DropUser" -AsSecureString
    New-LocalUser -Name $DropUser -Password $pw -PasswordNeverExpires -UserMayNotChangePassword `
        -Description "CRM D-1 file drop (SFTP only)" | Out-Null
    try { Remove-LocalGroupMember -Group "Users" -Member $DropUser } catch {}
}

# 3) โฟลเดอร์ · ราก (chroot) ต้องเป็นของ Administrators/SYSTEM เท่านั้น · ทีม CRM เขียนได้แค่ \crm
New-Item -ItemType Directory -Force "$Root\crm" | Out-Null
icacls $Root /inheritance:r /grant:r "Administrators:(OI)(CI)F" "SYSTEM:(OI)(CI)F" | Out-Null
icacls "$Root\crm" /grant "${DropUser}:(OI)(CI)M" | Out-Null
if ($Reader) { icacls "$Root\crm" /grant "${Reader}:(OI)(CI)M" | Out-Null }

# 4) sshd: user นี้ใช้ได้แค่ SFTP และเห็นแค่ $Root
$cfg = "$env:ProgramData\ssh\sshd_config"
if (-not (Select-String -Path $cfg -Pattern "Match User $DropUser" -Quiet)) {
    Add-Content $cfg "`r`nMatch User $DropUser`r`n    ChrootDirectory $Root`r`n    ForceCommand internal-sftp`r`n    AllowTcpForwarding no`r`n    PermitTunnel no`r`n    X11Forwarding no`r`n"
}
Restart-Service sshd

# 5) firewall: port 22 เฉพาะ IP ทีม CRM
if (-not (Get-NetFirewallRule -DisplayName "SFTP CRM drop" -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName "SFTP CRM drop" -Direction Inbound -Protocol TCP -LocalPort 22 `
        -Action Allow -RemoteAddress $AllowFrom | Out-Null
}

# 6) share ซ่อน (ลงท้าย $) ให้ pipeline ของเราอ่าน/ลบไฟล์
if ($Reader -and -not (Get-SmbShare -Name "ssot_landing$" -ErrorAction SilentlyContinue)) {
    New-SmbShare -Name "ssot_landing$" -Path "$Root\crm" -ChangeAccess $Reader | Out-Null
}

Write-Host "เสร็จ · ทีม CRM: sftp $DropUser@<IP เครื่อง 250> → โฟลเดอร์ /crm" -ForegroundColor Green
if ($Reader) { Write-Host "pipeline ของเรา: ตั้ง env CRM_DROP_DIR = \\<IP เครื่อง 250>\ssot_landing$" -ForegroundColor Green }
