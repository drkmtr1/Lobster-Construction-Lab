param([ValidateSet('prepare','science')][string]$Phase, [string]$Digest)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$python = Join-Path $root '.venv/d269-runtime/python.exe'
$runner = Join-Path $PSScriptRoot 'run.py'
$out = Join-Path $root 'evidence/validation/D278_TERMINAL_DEFECT_ABSORPTION/release-001'
if ($Phase -eq 'prepare') { $null = New-Item -ItemType Directory -Path $out }
$batch = [Diagnostics.Stopwatch]::StartNew()
$lifetime = [Collections.Generic.List[object]]::new()
$receiptFile = [IO.File]::Open((Join-Path $out "$Phase-lifetime.json"), [IO.FileMode]::CreateNew)

function Save-Receipt([string]$Path, [object]$Value) {
    $encoded = [Text.Encoding]::UTF8.GetBytes(($Value | ConvertTo-Json -Depth 8) + "`n")
    $stream = [IO.File]::Open($Path, [IO.FileMode]::CreateNew)
    try { $stream.Write($encoded, 0, $encoded.Length) } finally { $stream.Dispose() }
}

function Invoke-Worker([string[]]$Arguments, [string]$Mode, [string]$Id, [string]$ActualDigest) {
    $seconds = if ($Mode -eq 'science') { 450 } else { 220 }
    $remaining = if ($Phase -eq 'prepare') { 220 - $batch.Elapsed.TotalSeconds } else { 450 - $batch.Elapsed.TotalSeconds }
    $timeout = [int]([Math]::Min($seconds, $remaining)*1000)
    if ($timeout -le 0) { throw 'Batch lifetime ceiling' }
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $config = [Diagnostics.ProcessStartInfo]::new()
    $config.FileName = $python
    $config.WorkingDirectory = $root
    $config.UseShellExecute = $false
    $config.CreateNoWindow = $true
    $config.RedirectStandardOutput = $true
    $config.RedirectStandardError = $true
    foreach ($arg in (@('-I', '-S', '-B', $runner) + $Arguments)) { $config.ArgumentList.Add($arg) }
    $child = [Diagnostics.Process]::Start($config)
    $folder = Join-Path $out $Id
    $killed = $false
    try {
        $stdout = $child.StandardOutput.ReadToEndAsync()
        $stderr = $child.StandardError.ReadToEndAsync()
        if ($Mode -eq 'interrupted') {
            $unsealed = Join-Path $folder 'unsealed.json'
            $candidate = $null
            while ($null -eq $candidate) {
                if ($child.HasExited -or $watch.Elapsed.TotalSeconds -ge 10) { throw 'Interruption readiness absent' }
                if (Test-Path -LiteralPath $unsealed) {
                    try { $candidate = Get-Content -LiteralPath $unsealed -Raw | ConvertFrom-Json } catch {}
                }
                Start-Sleep -Milliseconds 30
            }
            if ($candidate.state -cne 'raw-only' -or $candidate.promoted -ne $false) { throw 'Invalid interrupted candidate' }
            $candidateHash = (Get-FileHash -LiteralPath $unsealed).Hash.ToLowerInvariant()
            $admit = Get-Content -LiteralPath (Join-Path $folder 'admission.json') -Raw | ConvertFrom-Json
            if ($admit.pid -ne $child.Id -or $admit.mode -cne $Mode -or $admit.freeze -cne $ActualDigest -or
                $admit.member.reported_assigned -ne 1 -or ($admit.member.pids -join ',') -ne $child.Id) {
                throw 'Wrong interrupted worker admission'
            }
            $child.Kill()
            $killed = $true
        }
        $completed = $child.WaitForExit($timeout)
        if (!$completed) {
            $child.Kill()
            $child.WaitForExit()
        }
        $cpu = $null
        try { $cpu = $child.TotalProcessorTime.TotalSeconds } catch {}
        $record = [ordered]@{ mode=$Mode; id=$Id; exit=$child.ExitCode; worker_pid=$child.Id;
            cpu_seconds=$cpu; wall_seconds=$watch.Elapsed.TotalSeconds; timed_out=!$completed; killed=$killed;
            stdout=$stdout.GetAwaiter().GetResult(); stderr=$stderr.GetAwaiter().GetResult() }
        $lifetime.Add($record)
        if (!$completed -or $null -eq $cpu) { throw 'Bounded worker lifetime incomplete' }
        if ($Mode -eq 'stale') {
            if ($record.exit -eq 0 -or !$record.stderr.Contains('source identity') -or
                (Test-Path -LiteralPath (Join-Path $folder 'admission.json'))) { throw 'Stale admission regression' }
        } elseif ($Mode -eq 'interrupted') {
            if ($record.exit -eq 0 -or !$killed -or (Test-Path -LiteralPath (Join-Path $folder 'receipt.json'))) {
                throw 'Interrupted publication regression'
            }
        } elseif ($record.exit -ne 0) { throw "Worker failed in $Mode with exit $($record.exit)" }
        if ($Mode -in @('fixed','stale','interrupted','science')) {
            $record['freeze'] = $ActualDigest
            $record['status'] = 'PASS'
            if ($Mode -eq 'interrupted') { $record['candidate'] = $candidateHash }
            if ($Mode -in @('fixed','science')) {
                $published = Join-Path $folder 'receipt.json'
                $terminal = Get-Content -LiteralPath $published -Raw | ConvertFrom-Json
                if ($terminal.status -cne 'PASS' -or $terminal.freeze -cne $ActualDigest -or
                    @($terminal.commit_bytes).Count -ne 2 -or
                    @($terminal.commit_bytes | Where-Object { $_ -le 0 -or $_ -gt 512MB }).Count) { throw 'Invalid terminal receipt' }
                $record['receipt'] = (Get-FileHash -LiteralPath $published).Hash.ToLowerInvariant()
            }
            Save-Receipt (Join-Path $folder 'archive.json') $record
        }
        return $record.stdout.Trim()
    } finally {
        if (!$child.HasExited) {
            $child.Kill()
            $child.WaitForExit()
        }
        $child.Dispose()
    }
}

try {
    if ($Phase -eq 'prepare') {
        $actual = Invoke-Worker @('freeze') 'freeze' 'preparation' ''
        if ($actual -cnotmatch '^[a-f0-9]{64}$') { throw 'Invalid freeze output' }
        $null = Invoke-Worker @('fixed', $actual, 'fixed-001') 'fixed' 'fixed-001' $actual
        $null = Invoke-Worker @('stale', ('0'*64), 'stale-001') 'stale' 'stale-001' $actual
        $null = Invoke-Worker @('interrupted', $actual, 'interrupted-001') 'interrupted' 'interrupted-001' $actual
        $null = Invoke-Worker @('qualify', $actual) 'qualify' 'preparation' $actual
        Write-Output $actual
    } else {
        if ($Digest -cnotmatch '^[a-f0-9]{64}$') { throw 'Exact freeze digest required' }
        $null = Invoke-Worker @('science', $Digest, 'science-001') 'science' 'science-001' $Digest
    }
} finally {
    $summary = [ordered]@{schema='lcl.d278.lifetime.v1'; phase=$Phase; seconds=$batch.Elapsed.TotalSeconds; commands=$lifetime.ToArray()}
    $bytes = [Text.Encoding]::UTF8.GetBytes(($summary | ConvertTo-Json -Depth 8) + "`n")
    $receiptFile.Write($bytes, 0, $bytes.Length)
    $receiptFile.Dispose()
}
