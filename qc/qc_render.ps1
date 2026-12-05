# Render QC: headless Edge screenshots + in-page self-test (every control and button exercised).
$ErrorActionPreference = "Continue"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$url = "file:///" + ($root -replace "\\", "/") + "/index.html"
$shots = Join-Path $here "shots"; New-Item -ItemType Directory -Force $shots | Out-Null
$prof = Join-Path $env:TEMP "usp1033_edge_profile"
# full-page screenshots at two widths
foreach ($w in @(@(1440, 9000, "desktop"), @(420, 16000, "mobile"))) {
  $out = Join-Path $shots ("full_" + $w[2] + ".png")
  & $edge --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$prof" --window-size="$($w[0]),$($w[1])" --virtual-time-budget=8000 --screenshot="$out" "$url" 2>$null | Out-Null
  Start-Sleep -Milliseconds 500
  Write-Output "screenshot $out exists=$(Test-Path $out)"
}
# self-test via dump-dom
$dom = & $edge --headless=new --disable-gpu --user-data-dir="$prof" --window-size=1440,3000 --virtual-time-budget=400000 --dump-dom "$url`?selftest=1" 2>$null
$line = ($dom | Select-String -Pattern "SELFTEST (.*)</pre>").Matches
if ($line.Count -eq 0) { Write-Output "SELFTEST block not found"; exit 1 }
$json = [System.Net.WebUtility]::HtmlDecode($line[0].Groups[1].Value)
Set-Content -Path (Join-Path $here "selftest_result.json") -Value $json -Encoding UTF8
Write-Output $json
