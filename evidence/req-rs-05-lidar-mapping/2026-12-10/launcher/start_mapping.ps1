# Windows side of the one-press growing map. Started by START_MAPPING.bat.
# 1) opens an Ubuntu window running start_mapping.sh (keeps WSL running)
# 2) attaches the C1 (Silicon Labs CP210x, 10c4:ea60) to WSL with usbipd
$Distro = "Ubuntu-24.04"
$HwId   = "10c4:ea60"
$Script = "/mnt/c/Users/Admin/Documents/SCHOOL/SEM 5 PROJECT/laptop_mapping/start_mapping.sh"
$Quoted = '"' + $Script + '"'   # path has spaces

Write-Host "Opening Ubuntu mapping window..."
if (Get-Command wt.exe -ErrorAction SilentlyContinue) {
  Start-Process wt.exe -ArgumentList @("new-tab","--title","C1-mapping","wsl.exe","-d",$Distro,"--","bash",$Quoted)
} else {
  Start-Process wsl.exe -ArgumentList @("-d",$Distro,"--","bash",$Quoted)
}
Start-Sleep -Seconds 6

$list = usbipd list | Out-String
if ($list -notmatch $HwId) {
  Write-Host "C1 not found in 'usbipd list'. Plug it in and run this again." -ForegroundColor Red
  Write-Host $list; Read-Host "Press Enter to close"; exit 1
}
if ($list -match "$HwId.*Attached") {
  Write-Host "C1 already attached to WSL." -ForegroundColor Green
} else {
  $out = usbipd attach --wsl $Distro --hardware-id $HwId 2>&1 | Out-String
  if ($LASTEXITCODE -ne 0 -and $out -match "share|bind") {
    Write-Host "First-time setup: sharing the C1 (Windows will ask for admin once)..."
    Start-Process usbipd -ArgumentList @("bind","--hardware-id",$HwId) -Verb RunAs -Wait
    $out = usbipd attach --wsl $Distro --hardware-id $HwId 2>&1 | Out-String
  }
  if ($LASTEXITCODE -ne 0) {
    Write-Host "Attach failed:" -ForegroundColor Red; Write-Host $out
    Read-Host "Press Enter to close"; exit 1
  }
  Write-Host "C1 attached to WSL." -ForegroundColor Green
}
Write-Host "Done. Use the Ubuntu C1-mapping window: s+Enter saves the map, q+Enter stops."
Start-Sleep -Seconds 4
