# Restart the post-P5 job queue after a reboot or shutdown (2026-12-27; docs/program_status.md, "Restart").
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\start_queue_workers.ps1 [-Workers 2] [-Threads 6] [-DryRun]
#
# 1. Refuses if queue workers (tools/job_queue.sh) are already running: a second set with fresh locks would run
#    the same jobs twice.
# 2. Runs tools/check_jobs.py on logs/postP5/queue/jobs.tsv and refuses if it reports a problem (e.g. a training
#    job that could be marked done without the trainer's own finish marker).
# 3. Starts the workers detached (they survive closing the app, not a shutdown) with a fresh locks folder in %TEMP%,
#    because a killed job leaves its lock behind. Output goes to logs/postP5/queue/worker_<id>.log.
# 4. Starts tools/qos_optout.ps1 detached (Windows throttles hidden processes; see that file).
# Jobs with a .done or .failed marker are skipped by the queue. Deletes nothing.
param([int]$Workers = 2, [int]$Threads = 6, [double]$MaxIdleHours = 30, [switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$bash = 'C:\Program Files\Git\bin\bash.exe'
if (-not (Test-Path $bash)) { $bash = (Get-Command bash -ErrorAction Stop).Source }

$running = @(Get-CimInstance Win32_Process -Filter "Name='bash.exe'" | Where-Object { $_.CommandLine -match 'job_queue\.sh' })
if ($running.Count -gt 0) {
  Write-Output ("Queue workers already running (pid {0}); not starting more." -f (($running | ForEach-Object ProcessId) -join ', '))
  exit 1
}

Push-Location $root
try {
  $check = & python -I tools/check_jobs.py logs/postP5/queue/jobs.tsv 2>&1
  $rc = $LASTEXITCODE
} finally { Pop-Location }
$check | ForEach-Object { Write-Output "check_jobs: $_" }
if ($rc -ne 0) { Write-Output "check_jobs.py reported problems; fix the job list first."; exit 1 }

function To-Posix([string]$p) { $p = $p -replace '\\', '/'; if ($p -match '^([A-Za-z]):(.*)$') { "/" + $Matches[1].ToLower() + $Matches[2] } else { $p } }
$locks = Join-Path $env:TEMP ("crcd_queue_locks_" + (Get-Date -Format 'yyyyMMdd_HHmmss'))
$script = To-Posix (Join-Path $root 'tools\job_queue.sh')
foreach ($w in 1..$Workers) {
  $log = To-Posix (Join-Path $root "logs\postP5\queue\worker_$w.log")
  $cmd = "-c `"QUEUE_ROOT='$(To-Posix $root)' exec bash '$script' $w $Threads '$(To-Posix $locks)' logs/postP5/queue/jobs.tsv $MaxIdleHours >> '$log' 2>&1`""
  if ($DryRun) { Write-Output "would start: `"$bash`" $cmd" }
  else {
    $p = Start-Process -FilePath $bash -ArgumentList $cmd -WindowStyle Hidden -PassThru
    Write-Output "worker $w started, pid $($p.Id)"
    Start-Sleep -Seconds 20  # let worker 1 claim its first job before worker 2 reads the list
  }
}
$qos = Join-Path $root 'tools\qos_optout.ps1'
if ($DryRun) { Write-Output "would start: powershell -File `"$qos`"" }
else {
  $q = Start-Process -FilePath 'powershell.exe' -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$qos`"" -WindowStyle Hidden -PassThru
  Write-Output "throttling opt-out helper started, pid $($q.Id)"
}
Write-Output "locks: $locks; queue log: logs\postP5\queue\queue.log"
