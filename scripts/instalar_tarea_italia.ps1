# Installs (or removes, with -Quitar) the daily Windows task that refreshes the Italian incentives. See scripts/refrescar_italia.py.
# ASCII only on purpose: Windows PowerShell 5 misreads accents in files without BOM.
param([switch]$Quitar)
$ErrorActionPreference = "Stop"
$name = "Ullswater - ayudas Italia"
$dir = Join-Path $env:LOCALAPPDATA "ullswater-italia"
if ($Quitar) {
  Unregister-ScheduledTask -TaskName $name -Confirm:$false
  Write-Output "Task removed. The copy in $dir can be deleted by hand."
  exit 0
}
$py = (Get-Command python).Source
if (-not (Test-Path (Join-Path $dir ".git"))) {
  git clone --quiet --depth 1 --branch main https://github.com/emiliomulet-commits/ullswater-www.git $dir
  if ($LASTEXITCODE) { throw "git clone failed" }
}
Set-Content -Path (Join-Path $dir ".solo-refresco-italia") -Value "clone used only by the daily refresh"
$cmd = "/c `"`"$py`" scripts\refrescar_italia.py > refresco.log 2>&1`""
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument $cmd -WorkingDirectory $dir
$trigger = New-ScheduledTaskTrigger -Daily -At "12:00"
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 20)
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Write-Output "Task installed: every day at 12:00, or as soon as the computer is on. Log: $dir\refresco.log"
