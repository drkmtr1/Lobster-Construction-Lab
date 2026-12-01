$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$python = Join-Path $root '.venv/d269-runtime/python.exe'
$entry = 'research/d273_shared_row_parity/fixed.py'
$evidence = Join-Path $root 'evidence/validation/D273_SHARED_ROW_PARITY/FIXED_LIFETIME.json'
$records = [Collections.Generic.List[object]]::new()
$batch = [Diagnostics.Stopwatch]::StartNew()
$handle = [IO.File]::Open($evidence, [IO.FileMode]::CreateNew)

function Invoke-FixedStep(
    [string] $label, [string] $source, [string[]] $switches, [string] $expected = ''
) {
    $allowance = [int][Math]::Min(90000, 140000 - $batch.ElapsedMilliseconds)
    if ($allowance -le 0) { throw 'Fixed batch deadline exhausted' }
    $config = [Diagnostics.ProcessStartInfo]::new()
    $config.FileName = $python
    $config.WorkingDirectory = $root
    $config.UseShellExecute = $false
    $config.CreateNoWindow = $true
    $config.RedirectStandardOutput = $true
    $config.RedirectStandardError = $true
    foreach ($arg in (@('-I', '-S', '-B', $source) + $switches)) { $config.ArgumentList.Add($arg) }
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $worker = [Diagnostics.Process]::Start($config)
    try {
        $stdout = $worker.StandardOutput.ReadToEndAsync()
        $stderr = $worker.StandardError.ReadToEndAsync()
        $timedOut = -not $worker.WaitForExit($allowance)
        if ($timedOut) {
            $worker.Kill($true)
            $worker.WaitForExit()
        }
        $cpu = $null
        try { $cpu = $worker.TotalProcessorTime.TotalSeconds } catch {}
        $record = [ordered]@{
            step = $label; exit = $worker.ExitCode; timed_out = $timedOut
            cpu_seconds = $cpu; wall_seconds = $watch.Elapsed.TotalSeconds
            stdout = $stdout.GetAwaiter().GetResult(); stderr = $stderr.GetAwaiter().GetResult()
        }
        $records.Add($record)
        if ($timedOut) { throw "Fixed worker timed out: $label" }
        if ($expected) {
            if ($record.exit -eq 0 -or !$record.stderr.Contains($expected)) { throw "Adverse failure: $label" }
        } elseif ($record.exit -ne 0) { throw ("Failed {0}: {1}" -f $label, $record.stderr) }
        return $record.stdout.Trim()
    } finally {
        $worker.Dispose()
    }
}

try {
    $null = Invoke-FixedStep 'original names and pins' $entry @('originals')
    $digest = Invoke-FixedStep 'frozen runtime and sources' $entry @('freeze')
    if ($digest -cnotmatch '^[a-f0-9]{64}$') { throw 'Freeze did not emit a single digest' }
    $null = Invoke-FixedStep 'native normal and interrupted inert cases' $entry @('inert')
    $null = Invoke-FixedStep 'malformed native startup tail' 'research/d269_transfer_orders/run.py' @('child', 'invalid') 'exact startup-only child arguments'
    $null = Invoke-FixedStep 'stale binding' $entry @('verify', ('0' * 64), 'fixed-002') 'source identity'
    $prefix = Join-Path $root 'evidence/validation/D273_SHARED_ROW_PARITY'
    if (Test-Path -LiteralPath (Join-Path $prefix 'fixed-002/admission.json')) { throw 'Stale binding admitted' }
    $null = Invoke-FixedStep 'literal named A/B' $entry @('verify', $digest, 'fixed-001')
    Write-Output $digest
} finally {
    $result = [ordered]@{schema = 'lcl.d273.fixed-watchdog.v1'; elapsed_seconds = $batch.Elapsed.TotalSeconds
                         commands = $records.ToArray()}
    $bytes = [Text.Encoding]::UTF8.GetBytes(($result | ConvertTo-Json -Depth 6) + [Environment]::NewLine)
    $handle.Write($bytes, 0, $bytes.Length)
    $handle.Dispose()
}
