# switch_to_repo.ps1 - one-time switch: D:\SSOT_TEST becomes a junction to this repo folder (C:\Projects\my-first-project\SSOT_TEST)
# Every old path (D:\SSOT_TEST\...) keeps working; the code now lives in git.
#
# Run in a normal PowerShell window (no admin needed):
#   powershell -ExecutionPolicy Bypass -File C:\Projects\my-first-project\SSOT_TEST\switch_to_repo.ps1
#
# What it does:
#   1. stops Prefect (server + scheduler) - asks first
#   2. copies any newer files from D:\SSOT_TEST (logs) into the repo folder
#   3. renames D:\SSOT_TEST -> D:\SSOT_TEST_old_20261203 (kept as a backup) and creates the junction
#   4. starts Prefect again in two new windows (scheduler now also runs the alert-mail job)
#   5. re-applies the Automations rules and sends one [TEST] alert e-mail to check the whole chain
# Undo: close the Prefect windows, then  cmd /c rmdir D:\SSOT_TEST  ;  Rename-Item D:\SSOT_TEST_old_20261203 SSOT_TEST
$ErrorActionPreference = "Stop"
$Repo = "C:\Projects\my-first-project\SSOT_TEST"
$Old = "D:\SSOT_TEST"
$Backup = "D:\SSOT_TEST_old_20261203"
$Orch = "$Old\02_code\orchestration"

if ((Get-Item $Old).LinkType -eq "Junction") { Write-Host "D:\SSOT_TEST is already a junction -> nothing to switch." -ForegroundColor Yellow; exit 0 }
if (Test-Path $Backup) { throw "$Backup already exists - remove or rename it first." }

# 1) stop Prefect
$procs = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -match 'flows\.py serve|prefect(\.exe)?"? +server start|-m prefect server start' }
if ($procs) {
    $procs | ForEach-Object { Write-Host "  running: $($_.ProcessId)  $($_.CommandLine)" }
    if ((Read-Host "Stop these Prefect processes now? (y/n)") -ne "y") { Write-Host "Cancelled - nothing changed."; exit 1 }
    $procs | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    Start-Sleep -Seconds 3
}

# 2) newer files (logs) into the repo folder
robocopy $Old $Repo /E /COPY:DAT /XO /R:1 /W:1 /NFL /NDL /NP /NJH /NJS | Out-Null

function Start-Prefect {
    # /c (not /k): when Prefect stops, its window closes too - an idle window left inside the folder is what blocks the switch
    Start-Process cmd.exe -ArgumentList "/c", "`"$Orch\start_server.bat`"" -WorkingDirectory $Orch
    Start-Process cmd.exe -ArgumentList "/c", "`"$Orch\start_serve.bat`"" -WorkingDirectory $Orch
}

# 3) rename + junction
try { Rename-Item $Old (Split-Path $Backup -Leaf) }
catch {
    Start-Prefect     # never leave the nightly schedule stopped: Prefect back on the old folder, nothing switched
    Write-Host ""
    Write-Host "NOT switched - a window is still open inside D:\SSOT_TEST (usually an old 'Prefect server' / 'Prefect serve'" -ForegroundColor Yellow
    Write-Host "cmd or Windows Terminal window sitting in 02_code\orchestration). Prefect was started again on the old folder," -ForegroundColor Yellow
    Write-Host "so tonight's runs are safe. To switch: close the OTHER cmd / Terminal windows (not this one), then run this again." -ForegroundColor Yellow
    exit 1
}
New-Item -ItemType Junction -Path $Old -Target $Repo | Out-Null
if (-not (Test-Path "$Orch\flows.py")) { throw "Junction check failed - $Orch\flows.py not found" }
Write-Host "D:\SSOT_TEST -> $Repo  (backup: $Backup)" -ForegroundColor Green

# 4) Prefect again, in its own windows
Start-Prefect
Write-Host "Waiting for the scheduler to register the alert-mail job ..."
$deadline = (Get-Date).AddMinutes(3)
do {
    Start-Sleep -Seconds 5
    try { $ok = (Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 "http://127.0.0.1:4200/api/deployments/name/pipeline-alert/alert-mail").StatusCode -eq 200 } catch { $ok = $false }
} until ($ok -or (Get-Date) -gt $deadline)
if (-not $ok) { throw "alert-mail job did not appear within 3 minutes - look at the 'Prefect serve' window." }

# 5) Automations + one end-to-end test (sends one [TEST] alert e-mail through Outlook)
$env:PYTHONIOENCODING = "utf-8"
Push-Location $Orch
& "$env:USERPROFILE\anaconda3\python.exe" automations.py
& "$env:USERPROFILE\anaconda3\python.exe" automations.py --test
Pop-Location
Write-Host "Done. Keep the two Prefect windows open. CRM runs 01:00, UFUND 02:00." -ForegroundColor Green
