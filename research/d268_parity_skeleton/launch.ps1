param(
    [Parameter(Mandatory)][ValidateSet('freeze','verify','adverse')][string]$Mode,
    [string]$Digest, [string]$Attempt
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$exe = '.venv/Scripts/python.exe'
$source = 'research/d268_parity_skeleton/fixed.py'
if ($Mode -eq 'freeze') {
    & $exe -I -S -B $source freeze
    exit $LASTEXITCODE
}
if ($Mode -eq 'verify') {
    if ($Digest -cnotmatch '^[a-f0-9]{64}$' -or $Attempt -cnotmatch '^fixed-[a-z0-9-]+$') { throw 'Exact fixed invocation required' }
    & $exe -I -S -B $source verify $Digest $Attempt
    exit $LASTEXITCODE
}
if ($Attempt -cnotmatch '^fixed-adverse-[0-9]{3}$') { throw 'Fresh adverse fixture identity required' }
$tokens = $null
$errors = $null
$bad = '1 | ForEach-Object {$_ .ToString()}'
$null = [System.Management.Automation.Language.Parser]::ParseInput($bad,[ref]$tokens,[ref]$errors)
if ($errors.Count -lt 1 -or $errors[0].Message -notmatch 'Unexpected token') { throw 'Missing historical parser rejection' }
$good = '1 | ForEach-Object {$_.ToString()}'
$null = [System.Management.Automation.Language.Parser]::ParseInput($good,[ref]$tokens,[ref]$errors)
if ($errors.Count -ne 0) { throw 'Corrected wrapper did not parse' }
try {
    & ([scriptblock]::Create('$host = "L4"'))
    throw 'Reserved variable assignment unexpectedly worked'
} catch {
    if ($_.FullyQualifiedErrorId -notmatch 'VariableNotWritable') { throw }
    $reserved = $_.FullyQualifiedErrorId
}
$roleName = 'L4'
if ($roleName -cne 'L4') { throw 'Role variable did not survive' }
$keys = [string[]]@("b:2:10$([char]0)s:2","b:2:1$([char]0)s:2")
[Array]::Sort($keys, [StringComparer]::Ordinal)
if ($keys[0] -cne "b:2:1$([char]0)s:2") { throw 'Prefix-sensitive canonical order changed' }
$lines = & $exe -I -S -B $source verify ('0'*64) $Attempt 2>&1
$childExit = $LASTEXITCODE
$trace = @($lines | ForEach-Object {$_.ToString()})
if ($childExit -eq 0 -or ($trace -join "`n") -notmatch 'source identity:.*FREEZE.json') { throw 'Stale bind exit not relayed' }
$record = @{ parser_failure=$bad; corrected_parser=$true; reserved_variable=$reserved;
             prefix_order_validated=$true; stale_exit=$childExit; trace=$trace; attempt=$Attempt }
$bytes = [Text.Encoding]::UTF8.GetBytes((($record|ConvertTo-Json -Depth 6) -replace "`r`n","`n")+"`n")
$file = [IO.File]::Open((Join-Path (Get-Location) "evidence/validation/D268_PARITY_SKELETON/WRAPPER-$Attempt.json"), [IO.FileMode]::CreateNew)
try { $file.Write($bytes,0,$bytes.Length) } finally { $file.Dispose() }
exit 0
