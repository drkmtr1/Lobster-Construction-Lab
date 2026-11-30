param(
    [Parameter(Mandatory)][ValidateSet('freeze','qualification','science')][string]$Mode,
    [string]$Digest
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$exe = '.venv/d269-runtime/python.exe'
$source = 'research/d269_transfer_orders/run.py'
if ($Mode -eq 'freeze') {
    & $exe -I -S -B $source freeze
    exit $LASTEXITCODE
}
if ($Digest -cnotmatch '^[a-f0-9]{64}$') { throw 'Exact freeze required' }
if ($Mode -eq 'science') {
    & $exe -I -S -B $source launch science $Digest science-001
    exit $LASTEXITCODE
}
$tokens = $null
$errors = $null
$snippet = '1 | ForEach-Object {$_ .ToString()}'
$null = [Management.Automation.Language.Parser]::ParseInput($snippet,[ref]$tokens,[ref]$errors)
if ($errors.Count -lt 1 -or $errors[0].Message -notmatch 'Unexpected token') { throw 'Missing known parser defect' }
$null = [Management.Automation.Language.Parser]::ParseInput('1 | ForEach-Object {$_.ToString()}',[ref]$tokens,[ref]$errors)
if ($errors.Count) { throw 'Corrected member syntax not parsed' }
try {
    & ([scriptblock]::Create('$host = "L4"'))
    throw 'Reserved name was written'
} catch {
    if ($_.FullyQualifiedErrorId -notmatch 'VariableNotWritable') { throw }
}
$keys = [string[]]@("b:2:10$([char]0)s:2","b:2:1$([char]0)s:2")
[Array]::Sort($keys,[StringComparer]::Ordinal)
if ($keys[0] -cne "b:2:1$([char]0)s:2") { throw 'Ordinal name-prefix order' }
$tests = @('fixed','stale','interrupted')
for ($k=0; $k -lt $tests.Count; $k++) {
    $id = 'qualification-{0:000}' -f ($k+1)
    & $exe -I -S -B $source launch $tests[$k] $Digest $id
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $exe -I -S -B $source qualify $Digest
exit $LASTEXITCODE
