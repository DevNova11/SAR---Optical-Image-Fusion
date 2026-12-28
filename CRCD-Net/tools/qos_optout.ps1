# Opt this project's queue jobs out of Windows execution-speed power throttling (EcoQoS), every 60 s.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\qos_optout.ps1 [-Hours 72] [-Log <file>]
#
# Why (2026-12-27, docs/experiments.md section M): queue workers started hidden and detached ran their trainings at
# 8.4 s/it; opting the training processes out moved them to about 6 s/it. Only python processes whose command line
# runs fusion/train_flex.py, fusion/eval_fusion.py or evaluation/*.py are touched, once each; nothing else, and no
# system setting. The numbers a run produces do not depend on its speed.
param([double]$Hours = 72, [string]$Log = "")
if (-not $Log) { $Log = Join-Path (Split-Path -Parent $PSScriptRoot) "logs\postP5\queue\qos_optout.log" }
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class CrcdQos {
  [StructLayout(LayoutKind.Sequential)] public struct S { public uint Version; public uint ControlMask; public uint StateMask; }
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr OpenProcess(uint a, bool i, int pid);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetProcessInformation(IntPtr h, int cls, ref S info, uint size);
  [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h);
  public static bool Off(int pid) { IntPtr h = OpenProcess(0x0200, false, pid); if (h == IntPtr.Zero) return false;
    S s = new S(); s.Version = 1; s.ControlMask = 1; s.StateMask = 0;
    bool ok = SetProcessInformation(h, 4, ref s, (uint)Marshal.SizeOf(s)); CloseHandle(h); return ok; }
}
'@
$pattern = 'fusion[/\\](train_flex|eval_fusion)\.py|evaluation[/\\]\w+\.py'
$seen = @{}
$end = (Get-Date).AddHours($Hours)
while ((Get-Date) -lt $end) {
  Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -match $pattern -and -not $seen.ContainsKey($_.ProcessId) } |
    ForEach-Object {
      $ok = [CrcdQos]::Off([int]$_.ProcessId); $seen[$_.ProcessId] = $ok
      $what = $_.CommandLine -replace '^.*?((fusion|evaluation)[/\\]\S+\.py)(.*?--name (\S+))?.*$', '$1 $4'
      Add-Content -Path $Log -Value ("{0} pid {1} {2}: {3}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $_.ProcessId, $what.Trim(),
        $(if ($ok) { 'throttling off' } else { 'FAILED' }))
    }
  Start-Sleep -Seconds 60
}
