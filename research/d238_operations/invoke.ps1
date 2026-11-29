param(
    [Parameter(Mandatory)][ValidateSet('Check','Inert','Science')][string]$Mode,
    [ValidateSet('normal','interruption')][string]$Case = 'normal'
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$ops = 'research/d238_operations'
. ./research/d235_operations_v2/admission.ps1
Assert-D235 ((Get-Item -LiteralPath $ops).FullName -ceq $PSScriptRoot) 'Run from LCL root'
$config = Read-D235Json "$ops/binding.json"
$science = $config.science
$freezePath = 'evidence/validation/D238_OPERATIONAL_QUALIFICATION_001/FROZEN_SOURCE.json'
$freeze = Read-D235Json $freezePath
$ready = Read-D235Json $config.references.readiness
$registry = Read-D235Json $science.registration_path

function Test-D238Live {
    Assert-D235 ([Environment]::Version.Major -eq 10) 'Retain the qualified .NET 10 TickCount64 bridge'
    $head = Invoke-D235Git @('rev-parse','HEAD')
    Assert-D235 ((Invoke-D235Git @('symbolic-ref','--short','HEAD')) -ceq 'main') 'Require main'
    Assert-D235 (@(Invoke-D235Git @('status','--porcelain')).Count -eq 0) 'Require clean tracked state'
    Assert-D235 (@(Invoke-D235Git @('worktree','list','--porcelain') | Where-Object {$_ -match '^worktree '}).Count -eq 1 -and
        !(Test-Path -LiteralPath '.git/index.lock')) 'Require sole writer'
    Assert-D235 ((Invoke-D235Git @('rev-parse',"$($science.director_acceptance_checkpoint)^")) -ceq
        $science.preparation_checkpoint) 'D238 acceptance ancestry mismatch'
    $null = Invoke-D235Git @('merge-base','--is-ancestor',$science.director_acceptance_checkpoint,$head)
    Assert-D235 ((Invoke-D235Git @('remote','get-url','origin')) -ceq 'https://github.com/drkmtr1/Lobster-Construction-Lab.git' -and
        (Get-D235Ref '.' 'refs/heads/main') -ceq $head -and
        (Invoke-D235Git @('rev-parse','origin/main')) -ceq $head) 'Require live synchronized LCL main'
    $pins = $config.protected
    foreach ($row in @(@('../Math_Discovery_Lab',$pins.mdl),@('../MDL_Bounded_Search',$pins.bounded))) {
        Assert-D235 ((Invoke-D235Git @('-C',$row[0],'rev-parse','refs/heads/main')) -ceq $row[1]) 'Protected upstream pin'
    }
    Assert-D235 ((Invoke-D235Git @('rev-parse',$pins.baseline_tag)) -ceq $pins.tag_object -and
        (Invoke-D235Git @('rev-parse',($pins.baseline_tag+'^{}'))) -ceq $pins.tag_peel -and
        (Get-D235Ref '.' $pins.baseline_tag) -ceq $pins.tag_object -and
        (Get-D235Ref '.' ($pins.baseline_tag+'^{}')) -ceq $pins.tag_peel) 'Protected baseline refs'
    Assert-D235 ((Get-D235Hash $science.manifest_path) -ceq $science.manifest_sha256 -and
        (Get-D235Hash $science.registration_path) -ceq $science.registration_sha256 -and
        (Get-D235Hash $science.runtime_path) -ceq $science.runtime_sha256 -and
        (Get-D235Hash $config.references.readiness) -ceq $config.references.readiness_sha256) 'Frozen documents'
    Assert-D235 ((Get-D235Hash $config.references.retained_powershell) -ceq
        $freeze.files[$config.references.retained_powershell]) 'Retained PowerShell helpers changed'
    $scienceFiles = (Read-D235Json $science.manifest_path).files
    Assert-D235 ($scienceFiles.Count -eq 21) 'Scientific source census'
    foreach ($relative in @($scienceFiles.Keys)+@($freeze.files.Keys)) {
        Assert-D235PlainPath $relative
        $expected = if ($scienceFiles.Contains($relative)) {$scienceFiles[$relative]} else {$freeze.files[$relative]}
        Assert-D235 ((Get-D235Hash $relative) -ceq $expected) "Frozen source identity $relative"
        if ($scienceFiles.Contains($relative)) {
            Assert-D235 ((Invoke-D235Git @('rev-parse',"${head}:$relative")) -ceq
                (Invoke-D235Git @('rev-parse',"$($science.preparation_checkpoint):$relative"))) "Frozen blob $relative"
        }
    }
    $new = Read-D235Json 'evidence/validation/D238_OPERATIONAL_QUALIFICATION_001/CACHE_RECOVERY.json'
    Assert-D235Vacant $new.source
    $custody = @{bytes=$new.bytes;sha256=$new.sha256;creation_utc=$new.preserved_metadata.creation_utc;
                 last_write_utc=$new.preserved_metadata.last_write_utc;attributes=$new.preserved_metadata.attributes}
    Assert-D235Cache $new.preserved $custody
    foreach ($prior in $new.unrelated) {
        Assert-D235PlainPath $prior.path
        Assert-D235 ((Get-Item -LiteralPath $prior.path).Length -eq $prior.bytes -and
            (Get-D235Hash $prior.path) -ceq $prior.sha256) 'Unrelated cache custody'
    }
    foreach ($prior in (Read-D235Json $config.references.d231_cache).files) {
        Assert-D235Vacant $prior.original
        Assert-D235Cache $prior.quarantined $prior.before
    }
    foreach ($name in @($registry.output,$registry.archive)) { Assert-D235Vacant $name }
    if ($Mode -ne 'Science') { Assert-D235Vacant $registry.receipt }
    Assert-D235NoProcess
    $probe = Get-Content -LiteralPath "$ops/probe.py" -Raw | & .venv/Scripts/python.exe -B -
    Assert-D235 ($LASTEXITCODE -eq 0 -and @($probe).Count -eq 1) 'Runtime/closure probe failed'
    $parsed = $probe | ConvertFrom-Json -AsHashtable
    foreach ($name in $parsed.artifacts.Keys) { Assert-D235PlainPath $parsed.artifacts[$name] }
    [ordered]@{checkout=$head; checked_utc=[DateTimeOffset]::UtcNow.ToString('o'); probe=$parsed;
               protected=$pins; scientific_source_bindings=21; rectified_cache=$custody}
}

function Invoke-D238Observer([string]$Receipt,[string]$Prefix,$Budget) {
    $sha = Get-D235Hash $Receipt
    $observerPath = (Resolve-Path -LiteralPath "$ops/observe.py").Path
    $receiptPath = (Resolve-Path -LiteralPath $Receipt).Path
    $outer = Get-Process -Id $PID
    $outer.Refresh()
    $cpu0 = $outer.TotalProcessorTime.TotalSeconds
    $initialUtc = [DateTimeOffset]::UtcNow.ToString('o')
    $start = [Environment]::TickCount64
    $stop = $start + [long](1000*$Budget.outer_stop_seconds)
    $deadline = $start + [long](1000*$Budget.wall_seconds)
    $process = $null
    $members = @{}
    $state = 'NATURAL'
    $errorText = $null
    $argsForObserver = @('-I','-S','-B',('"' + $observerPath + '"'),('"' + $receiptPath + '"'),$sha,([string]$stop))
    try {
        $process = Start-Process -FilePath $ready.runtime.base_executable -ArgumentList $argsForObserver -WorkingDirectory (Get-Location).Path -WindowStyle Hidden -PassThru
        $null = $process.Handle
        while (!$process.HasExited) {
            foreach ($kind in @('suspended','worker')) {
                $path = "$Prefix-$kind.json"
                if (!$members.ContainsKey($kind) -and (Test-Path -LiteralPath $path -PathType Leaf)) {
                    $candidate = $null
                    try {
                        $row = Read-D235Json $path
                        $candidate = Get-Process -Id $row.pid -ErrorAction Stop
                        $null = $candidate.Handle
                        if ($candidate.StartTime.ToFileTimeUtc() -eq [long]$row.times.born) {
                            $members[$kind] = $candidate
                            $candidate = $null
                        }
                    } catch {
                        # Just-publishing or already-signaled members remain observable by the retained observer handles.
                    } finally {
                        if ($null -ne $candidate) { $candidate.Dispose() }
                    }
                }
            }
            $outer.Refresh()
            $process.Refresh()
            $sample = $process.TotalProcessorTime.TotalSeconds + $outer.TotalProcessorTime.TotalSeconds - $cpu0
            foreach ($member in $members.Values) {
                $member.Refresh()
                $sample += $member.TotalProcessorTime.TotalSeconds
            }
            $remaining = [int][Math]::Max(0,$stop - [Environment]::TickCount64)
            if (!$remaining -or $sample -ge $Budget.cpu_tripwire) {
                $state = if (!$remaining) {'OUTER_WALL'} else {'OUTER_SAMPLED_CPU'}
                if (!$process.HasExited) {$process.Kill()}
                break
            }
            $null = $process.WaitForExit([Math]::Min(25,$remaining))
        }
    } catch {
        $state='OUTER_ERROR'
        $errorText=$_.Exception.Message.Substring(0,[Math]::Min(512,$_.Exception.Message.Length))
        if ($null -ne $process -and !$process.HasExited) {
            try {$process.Kill()} catch {$state='OUTER_KILL_ERROR'}
        }
    }
    $signaled = $null -ne $process -and $process.WaitForExit([int][Math]::Max(0,$deadline-[Environment]::TickCount64))
    $memberExit = [ordered]@{}
    foreach ($kind in @('suspended','worker')) {
        if ($members.ContainsKey($kind)) {
            $member=$members[$kind]
            $done=$member.WaitForExit([int][Math]::Max(0,$deadline-[Environment]::TickCount64))
            $memberExit[$kind]=[ordered]@{pid=$member.Id;signaled=$done;cpu_seconds=$(if($done){$member.TotalProcessorTime.TotalSeconds})}
            $member.Dispose()
        }
    }
    $inner = $null
    if (Test-Path -LiteralPath "$Prefix-foreground.json") {
        try {$inner=Read-D235Json "$Prefix-foreground.json"} catch {$state='PARTIAL_OBSERVER_REPORT'}
    }
    $jobCpu = $null
    $cpuBasis = 'UNAVAILABLE'
    if ($inner -and $inner.Contains('job_final') -and $inner.job_final.active -eq 0 -and
        $inner.launcher_signaled -and $inner.Contains('worker_signaled') -and $inner.worker_signaled) {
        $jobCpu=($inner.job_final.user+$inner.job_final.kernel)/10000000
        $cpuBasis='TERMINAL_JOB'
    } elseif ($memberExit.Count -eq 2 -and $memberExit.suspended.signaled -and $memberExit.worker.signaled) {
        $jobCpu=$memberExit.suspended.cpu_seconds+$memberExit.worker.cpu_seconds
        $cpuBasis='TERMINAL_IDENTIFIED_MEMBERS_ONLY'
    }
    $observerCpu = if($signaled){$process.TotalProcessorTime.TotalSeconds}
    $outer.Refresh()
    $outerCpu = $outer.TotalProcessorTime.TotalSeconds-$cpu0
    $measure = [ordered]@{receipt=$Receipt;receipt_sha256=$sha;observer_argv=$argsForObserver;
        start_utc=$initialUtc;end_utc=[DateTimeOffset]::UtcNow.ToString('o');start_tick=$start;absolute_stop_tick=$stop;
        hard_deadline_tick=$deadline;foreground_seconds=([Environment]::TickCount64-$start)/1000;
        observer_signaled=$signaled;observer_cpu_seconds=$observerCpu;
        observer_exit=$(if($signaled){$process.ExitCode});outer_monitor_cpu_seconds=$outerCpu;
        combined_cpu_seconds=$(if($null -ne $jobCpu -and $null -ne $observerCpu){$jobCpu+$observerCpu+$outerCpu});
        member_accounting_basis=$cpuBasis;members=$memberExit;status=$state;error=$errorText;
        observer_report_sha256=$(if($inner){Get-D235Hash "$Prefix-foreground.json"})}
    Write-D235NewJson "$Prefix-outer.json" $measure
    $outer.Refresh()
    $measure.final_foreground_seconds=([Environment]::TickCount64-$start)/1000
    $measure.final_combined_cpu_seconds=if($null -ne $jobCpu -and $null -ne $observerCpu){
        $jobCpu+$observerCpu+$outer.TotalProcessorTime.TotalSeconds-$cpu0}
    if($null -ne $process){$process.Dispose()}
    $outer.Dispose()
    $measure
}

$live = Test-D238Live
if ($Mode -eq 'Check') {$live | ConvertTo-Json -Depth 14 -Compress; exit 0}
if ($Mode -eq 'Science') {
    # No receipt is minted here. Future explicit, reviewed authority is mandatory.
    $authPath = $science.owner_authority
    $qualPath = $science.qualification
    $null = Invoke-D235Git @('cat-file','-e',"$($live.checkout):$authPath")
    $null = Invoke-D235Git @('cat-file','-e',"$($live.checkout):$qualPath")
    Assert-D235PlainPath $registry.receipt
    $receipt = Read-D235Json $registry.receipt
    Assert-D235 ($receipt.execution_checkout -ceq $live.checkout) 'Receipt checkout differs from live checkout'
    $receiptPath = $registry.receipt
    $prefix = $registry.output
    $budget = $science
} else {
    Assert-D235Vacant $science.owner_authority
    $parent = $config.qualification.root
    if (!(Test-Path -LiteralPath $parent)) { $null=New-Item -ItemType Directory -Path $parent }
    Assert-D235PlainPath $parent
    $folder = "$parent/$Case"
    Assert-D235Vacant $folder
    $null=New-Item -ItemType Directory -Path $folder
    $receiptPath = "$folder/admission.json"
    $prefix = "$folder/inert"
    $budget = $config.qualification
    $receipt = [ordered]@{schema=$budget.receipt_schema;decision=$budget.decision;run_id="d238-inert-$Case";case=$Case;
        preparation_checkpoint=$science.preparation_checkpoint;director_acceptance_checkpoint=$science.director_acceptance_checkpoint;
        d237_acceptance=$science.d237_acceptance;execution_checkout=$live.checkout;manifest_sha256=$science.manifest_sha256;
        registration_sha256=$science.registration_sha256;runtime_sha256=$science.runtime_sha256;
        supervision_manifest_sha256=(Get-D235Hash $freezePath);memory_contract=$config.memory_contract;runtime=$ready.runtime}
    Write-D235NewJson $receiptPath $receipt
    Write-D235NewJson "$folder/live-admission.json" $live
}
foreach($suffix in @('stream.bin','suspended.json','released.json','worker.json','foreground.json','fault.json','outer.json','measurement.json')) {
    Assert-D235Vacant "$prefix-$suffix"
}
$receiptFull=(Resolve-Path -LiteralPath $receiptPath).Path
$sha=Get-D235Hash $receiptPath
if ($Mode -eq 'Inert') {
    # This adverse validation handle path cannot launch even on success.
    & $ready.runtime.base_executable -I -S -B "$ops/observe.py" --validate $receiptFull ('0'*64)
    Assert-D235 ($LASTEXITCODE -eq 2) 'Expected hash rejection without launching'
}
& $ready.runtime.base_executable -I -S -B "$ops/observe.py" --validate $receiptFull $sha
Assert-D235 ($LASTEXITCODE -eq 0) 'Receipt prevalidation failed without launching'
$result=Invoke-D238Observer $receiptPath $prefix $budget
$measurement = if ($Mode -eq 'Inert') {"$folder/measurement.json"} else {"$prefix-measurement.json"}
Write-D235NewJson $measurement $result
$result | ConvertTo-Json -Depth 16 -Compress
Assert-D235 ($result.observer_signaled -and $result.final_foreground_seconds -le $budget.wall_seconds -and
    $null -ne $result.final_combined_cpu_seconds -and $result.final_combined_cpu_seconds -lt $budget.cpu_seconds) 'Foreground supervision or accounting failed'
if ($Mode -eq 'Science') {exit [int]($result.status -ne 'NATURAL' -or $result.observer_exit -ne 0)}
