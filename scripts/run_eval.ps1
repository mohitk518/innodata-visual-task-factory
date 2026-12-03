# Windows PowerShell: .\scripts\run_eval.ps1 -Model gemini:gemini-3.5-flash-lite
# The API key is typed in a hidden prompt and lives only in this window's memory. It is never written to a file.
param(
  [string]$Model = "gemini:gemini-3.5-flash-lite",
  [int]$Plants = 20,
  [int]$Rpm = 5,
  [string]$Tasks = "samples/v1/tasks.jsonl"
)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

if (-not (Test-Path ".venv")) {
  Write-Host "First run: creating Python environment (1-3 minutes)..."
  py -3 -m venv .venv
  .\.venv\Scripts\python -m pip install -q -r requirements.txt
}
$py = ".\.venv\Scripts\python"

if (-not $env:GEMINI_API_KEY) {
  $secure = Read-Host "Paste your Gemini API key (nothing will show while you paste), then press Enter" -AsSecureString
  $env:GEMINI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure))
}

$tag = ($Model -replace '[:/]', '_')
$sub = "results/v1/subset$Plants"
$out = "results/v1/$tag"

& $py -m isofactory preflight --model $Model
if ($LASTEXITCODE -ne 0) { throw "Key/model check failed. Fix that first (see message above)." }
if (-not (Test-Path $sub)) { & $py -m isofactory subset --tasks $Tasks --plants $Plants --out $sub }

# image run, then text-only (blind) run, then keyless baselines on the same tasks, then report
& $py -m isofactory evaluate --tasks "$sub/tasks.jsonl" --model $Model --out $out --rpm $Rpm
& $py -m isofactory evaluate --tasks "$sub/tasks.jsonl" --model $Model --out "$out-blind" --blind --rpm $Rpm
foreach ($b in "random","always-yes","always-no") {
  & $py -m isofactory evaluate --tasks "$sub/tasks.jsonl" --model "baseline:$b" --out "$out-base-$b" | Out-Null
}
& $py -m isofactory report --tasks "$sub/tasks.jsonl" $out "$out-blind" "$out-base-random" "$out-base-always-yes" "$out-base-always-no" --md "results/v1/REPORT_$tag.md" | Out-Null

$zip = "results_for_claude_$tag.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path $out, "$out-blind", "results/v1/REPORT_$tag.md" -DestinationPath $zip
Write-Host ""
Write-Host "DONE. Send this file to Claude in the chat: $((Resolve-Path $zip).Path)"
