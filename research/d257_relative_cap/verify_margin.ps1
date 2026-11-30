$ErrorActionPreference = 'Stop'
$tokens = $null
$errors = $null
$source = (Resolve-Path ./research/d256_size_seven_cap/invoke.ps1).Path
$tree = [System.Management.Automation.Language.Parser]::ParseFile($source,[ref]$tokens,[ref]$errors)
if ($errors.Count -ne 0) { throw 'Retained admission source does not parse' }
$fn = $tree.Find({param($node)
    $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq 'Test-D256AdmissionCpu'
},$false)
if (!$fn) { throw 'Missing exact retained margin gate' }
. ([scriptblock]::Create($fn.Extent.Text))
if ((Test-D256AdmissionCpu 10 8 25) -or !(Test-D256AdmissionCpu 10 8 35) -or
    (Test-D256AdmissionCpu 19 8 35)) {
    throw 'D255 admission-margin known-behavior regression'
}
'D255 old-envelope rejection, qualified-envelope acceptance and equality rejection pass on actual retained D256 function; zero launch.'
