$ErrorActionPreference = 'Stop'
$root = 'runs/d368-initial-v1'
$dir = 'evidence/validation/D368_DISTRIBUTED_GAPS_CORRECTION_PACKETS'
$exe = 'C:/Users/Will/AppData/Local/Programs/Python/Python313/python.exe'
$cases = @('S1','S2','S3','S4','S5','S6','U3')
if (Test-Path -LiteralPath $root) { throw 'Initial identity already used' }
if ((Get-PSDrive C).Free -lt 32GB) { throw 'Storage floor' }
$freeze = (Get-FileHash -LiteralPath "$dir/SOURCE_FREEZE.json").Hash.ToLowerInvariant()
$release = (Get-FileHash -LiteralPath "$dir/RELEASE.json").Hash.ToLowerInvariant()
if ($args.Count -ne 2 -or $args[0] -ne $freeze -or $args[1] -ne $release) { throw 'Explicit release authorization hash mismatch' }
New-Item -ItemType Directory -Path $root | Out-Null
$ledger = "$root/CONTROLLER.jsonl"
$caseCaps = @{single=120;twogap=12;dp_states=60000;dp_steps=1000000;expansions=15;
              moves=500000;edges=16000000;raw=64MB;read=1GB;write=1GB;cpu=300;wall=450}
$used = @{}
foreach ($key in $caseCaps.Keys) { $used[$key] = 0 }
foreach ($case in $cases) {
    if ((Get-PSDrive C).Free -lt 32GB) { throw 'Storage floor' }
    foreach ($key in $caseCaps.Keys) {
        if ($used[$key] + $caseCaps[$key] -gt 7 * $caseCaps[$key]) { throw "Aggregate cap $key" }
    }
    @{event='booked';case=$case;envelope='INITIAL';release=$release;utc=[DateTime]::UtcNow.ToString('o')} |
        ConvertTo-Json -Compress | Add-Content -LiteralPath $ledger -Encoding utf8
    $clock = [Diagnostics.Stopwatch]::StartNew()
    & $exe -I -S -B "$dir/worker368.py" run $case $freeze $release
    $code = $LASTEXITCODE
    $clock.Stop()
    $where = "$root/$case"
    if (-not (Test-Path -LiteralPath "$where/SEAL.json")) {
        foreach ($key in $caseCaps.Keys) { $used[$key] += $caseCaps[$key] }
        @{event='unsealed';case=$case;exit=$code;charged=$caseCaps;used=$used} |
            ConvertTo-Json -Compress | Add-Content -LiteralPath $ledger -Encoding utf8
        throw "Unsealed $case"
    }
    $seal = Get-Content "$where/SEAL.json" -Raw | ConvertFrom-Json
    $summary = Get-Content "$where/SUMMARY.json" -Raw | ConvertFrom-Json
    if ($seal.summary_sha256 -ne (Get-FileHash -LiteralPath "$where/SUMMARY.json").Hash.ToLowerInvariant()) {
        throw "Summary digest $case"
    }
    $actual = @{}
    foreach ($key in 'single','twogap','dp_states','dp_steps','expansions','moves','edges') {
        $actual[$key] = $summary.counters.$key
    }
    $actual['raw'] = $seal.raw_before_seal + (Get-Item -LiteralPath "$where/SEAL.json").Length
    # Conservative bounded reserve accounts for the last seal write/exit after the native sample.
    $actual['read'] = [Math]::Min([long](1GB), [long]($seal.preseal_sample.read + 1MB))
    $actual['write'] = [Math]::Min([long](1GB), [long]($seal.preseal_sample.write + 1MB))
    $actual['cpu'] = [Math]::Min(300, [double]($seal.preseal_sample.cpu + 0.25))
    $actual['wall'] = [Math]::Min(450, [double]($seal.wall_s + 0.25))
    foreach ($key in $caseCaps.Keys) { $used[$key] += $actual[$key] }
    @{event='sealed';case=$case;status=$summary.status;charged=$actual;used=$used;
      process_wall=$clock.Elapsed.TotalSeconds;worker_exit=$code;excess=$seal.observed_excess} |
        ConvertTo-Json -Compress | Add-Content -LiteralPath $ledger -Encoding utf8
    if ($code -ne 0 -or $seal.observed_excess -or $summary.status -eq 'INVALIDATED') {
        throw "Stop for affected review at $case"
    }
}
