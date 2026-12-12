# Nastavení recepčního PC SVJ: kiosk s obrazovkou, bez uspávání, monitor 0:00 vyp / 7:00 zap.
# Spustit jednou jako uživatel, pod kterým PC běží (PowerShell jako správce kvůli powercfg).
$ErrorActionPreference = 'Stop'
$Url  = 'https://milanrejholec.github.io/svj-recepce/'
$Dir  = 'C:\SVJ-Recepce'
New-Item -ItemType Directory -Force -Path $Dir | Out-Null

# 1) Bez uspávání a spořiče (monitor řídí naplánované úlohy níže)
powercfg /change monitor-timeout-ac 0
powercfg /change standby-timeout-ac 0
powercfg /change hibernate-timeout-ac 0
Set-ItemProperty 'HKCU:\Control Panel\Desktop' -Name ScreenSaveActive -Value 0

# 2) Chrome v kiosku po přihlášení
$Chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
            "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
            "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Chrome) { throw 'Chrome není nainstalovaný.' }
$ChromeArgs = "--kiosk `"$Url`" --user-data-dir=`"$Dir\chrome`" --noerrdialogs --disable-session-crashed-bubble --disable-infobars --no-first-run --autoplay-policy=no-user-gesture-required"
$Lnk = Join-Path ([Environment]::GetFolderPath('Startup')) 'SVJ Recepce.lnk'
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($Lnk)
$s.TargetPath = $Chrome; $s.Arguments = $ChromeArgs; $s.Save()

# 3) Skript pro vypnutí/zapnutí monitoru
@'
param([ValidateSet('off','on')][string]$Mode)
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class Mon {
  [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int x, int y, uint d, UIntPtr e);
}
"@
if ($Mode -eq 'off') { [Mon]::SendMessage([IntPtr]0xFFFF, 0x0112, [IntPtr]0xF170, [IntPtr]2) | Out-Null }
else { [Mon]::mouse_event(1, 1, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 200; [Mon]::mouse_event(1, -1, 0, 0, [UIntPtr]::Zero) }
'@ | Set-Content -Encoding UTF8 "$Dir\monitor.ps1"

# 4) Naplánované úlohy (běží v sezení přihlášeného uživatele, jinak monitor neovládnou)
foreach ($t in @(@{N='SVJ monitor vypnout'; M='off'; T='00:00'}, @{N='SVJ monitor zapnout'; M='on'; T='07:00'})) {
  $a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$Dir\monitor.ps1`" -Mode $($t.M)"
  $tr = New-ScheduledTaskTrigger -Daily -At $t.T
  $p = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive
  $st = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
  Register-ScheduledTask -TaskName $t.N -Action $a -Trigger $tr -Principal $p -Settings $st -Force | Out-Null
}

Write-Host "HOTOVO: kiosk $Url po přihlášení, monitor vyp 0:00 / zap 7:00."
Get-ScheduledTask -TaskName 'SVJ monitor*' | Select-Object TaskName, State
