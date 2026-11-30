$ErrorActionPreference = 'Stop'
$timer = [Diagnostics.Stopwatch]::StartNew()
$process = [Diagnostics.Process]::GetCurrentProcess()
$cpu0 = $process.TotalProcessorTime.TotalSeconds
$inherited = 'evidence/validation/D268_PARITY_SKELETON/fixed-001/fixtures.json'
$b2 = 'evidence/validation/D269_TRANSFER_ORDERS/repair-003/science-001/B2.json'
$data = [IO.File]::ReadAllBytes((Join-Path (Get-Location) $inherited))
$other = [IO.File]::ReadAllBytes((Join-Path (Get-Location) $b2))
$rows = ([Text.Encoding]::UTF8.GetString($data) | ConvertFrom-Json).reservoir
$F = $rows.Count
$I = 13
$W = 11
if ($I+$W -ne $F-5 -or $W-$I -ne -2 -or $I+$W -eq $F-4) {
    throw 'Incorrect shared H5 endpoint invariant'
}
$high = 0
foreach ($row in $rows) {
    $role,$i,$w,$index = $row
    if ($role -ceq 'H5') {
        $high++
        if ($i+$w -ne $F-1-5 -or $i+$w -eq $F-5) {throw 'Incorrect shared H5 sum'}
    }
    if ((($i -ge $I) -eq ($w -ge $W)) -ne $role.StartsWith('L')) {throw 'Incorrect threshold signs'}
}
if ($high -ne 15) {throw 'Incorrect H5 count'}
$labels = ([Text.Encoding]::UTF8.GetString($other) | ConvertFrom-Json).labelings[0].labels
$left = [Math]::Abs($labels.'s:0'-$labels.'b:0:0')
$right = [Math]::Abs($labels.'s:3'-$labels.'b:3:0')
if ($left -ne 1 -or $right -ne 4 -or $left -eq 3 -or $right -eq 57) {
    throw 'Alternate exterior inherited a fixed exchange endpoint'
}
[ordered]@{status='PASS'; rows=$F; shared_high_rows=$high; cut=@($I,$W); exterior=@($left,$right);
    sources=@($inherited,$b2); input_bytes=$data.Length+$other.Length;
    cpu_seconds=$process.TotalProcessorTime.TotalSeconds-$cpu0; wall_seconds=$timer.Elapsed.TotalSeconds} |
    ConvertTo-Json -Compress
