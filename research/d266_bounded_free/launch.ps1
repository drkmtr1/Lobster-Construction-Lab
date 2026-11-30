param(
    [Parameter(Mandatory)][ValidateSet('freeze','verify','stale-control')][string]$Mode,
    [string]$Digest, [string]$Attempt
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$exe = '.venv/Scripts/python.exe'
$source = 'research/d266_bounded_free/fixed.py'
if ($Mode -eq 'freeze') {
    & $exe -I -S -B $source freeze
    exit $LASTEXITCODE
}
if ($Mode -eq 'verify') {
    if ($Digest -cnotmatch '^[a-f0-9]{64}$' -or $Attempt -cnotmatch '^fixed-[a-z0-9-]+$') { throw 'Exact fixed invocation required' }
    & $exe -I -S -B $source verify $Digest $Attempt
    exit $LASTEXITCODE
}
if ($Attempt -cnotmatch '^fixed-adverse-stale-[0-9]{3}$') { throw 'Fresh stale-control identity required' }
$tokens = $null
$errors = $null
$bad = '1 | ForEach-Object {$_ .ToString()}'
$null = [System.Management.Automation.Language.Parser]::ParseInput($bad,[ref]$tokens,[ref]$errors)
if ($errors.Count -lt 1 -or $errors[0].Message -notmatch 'Unexpected token') { throw 'Missing historical parser rejection' }
$good = '1 | ForEach-Object {$_.ToString()}'
$null = [System.Management.Automation.Language.Parser]::ParseInput($good,[ref]$tokens,[ref]$errors)
if ($errors.Count -ne 0) { throw 'Corrected wrapper did not parse' }
$watch = [Diagnostics.Stopwatch]::StartNew()
$lines = & $exe -I -S -B $source verify ('0'*64) $Attempt 2>&1
$exit = $LASTEXITCODE
$watch.Stop()
$trace = @($lines | ForEach-Object {$_.ToString()})
if ($exit -eq 0 -or ($trace -join "`n") -notmatch 'source identity:.*FREEZE.json') { throw 'Stale hash admitted' }
$record = @{parser_fixture=$bad;corrected_parser_pass=$true;attempt=$Attempt;stale_exit=$exit;
            wall_seconds=$watch.Elapsed.TotalSeconds;trace=$trace}
$bytes = [Text.Encoding]::UTF8.GetBytes((($record|ConvertTo-Json -Depth 5) -replace "`r`n","`n")+"`n")
$file = [IO.File]::Open((Join-Path (Get-Location) "evidence/validation/D266_BOUNDED_FREE/WRAPPER-$Attempt.json"),
                       [IO.FileMode]::CreateNew)
try { $file.Write($bytes,0,$bytes.Length) } finally { $file.Dispose() }
"Historical parser rejection and intended stale child exit preserved"
exit 0
