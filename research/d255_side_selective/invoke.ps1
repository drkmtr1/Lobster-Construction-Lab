param(
    [Parameter(Mandatory)][ValidateSet('qualification','interruption','scientific')][string]$Mode
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$entryTick = [Environment]::TickCount64
$hostProcess = Get-Process -Id $PID
$hostProcess.Refresh()
$entryCpu = $hostProcess.TotalProcessorTime.TotalSeconds
$ops = 'research/d255_side_selective'
. ./research/d235_operations_v2/admission.ps1
Assert-D235 ((Get-Item -LiteralPath $ops).FullName -ceq $PSScriptRoot) 'Run from LCL root'
$binding = Read-D235Json "$ops/binding.json"
$registry = Read-D235Json "$ops/registration.json"
$paths = $registry[$Mode]
$ready = Read-D235Json $binding.references.readiness
$manifestPath = "$ops/source_manifest.json"
$manifest = Read-D235Json $manifestPath
$budget = $binding[$Mode]
$deadlineSeconds = if ($Mode -eq 'scientific') {360} elseif ($Mode -eq 'qualification') {88} else {35}
$cpuSeconds = if ($Mode -eq 'scientific') {150} elseif ($Mode -eq 'qualification') {65} else {35}
$byteCeiling = if ($Mode -eq 'scientific') {64MB} elseif ($Mode -eq 'qualification') {6MB} else {2MB}

function Write-D255Inventory([string]$Path,$Value) {
    $data=[Text.UTF8Encoding]::new($false).GetBytes(($Value|ConvertTo-Json -Depth 8)+[char]10)
    Assert-D235 ($data.Length -le 1MB) 'Oversized D255 custody inventory'
    $file=[IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try {$file.Write($data); $file.Flush($true)} finally {$file.Dispose()}
}

function Test-D255AdmissionCpu([double]$Elapsed,[double]$Tripwire,[double]$Envelope) {
    return $Elapsed+$Tripwire+8 -lt $Envelope
}

function Assert-D255Startup {
    Assert-D235 (@(Get-ChildItem Env:PYTHON*).Count -eq 0) 'Unexpected Python startup environment'
    foreach($folder in @('.', $ready.runtime.base_prefix, (Join-Path $ready.runtime.base_prefix 'Lib'),
        (Join-Path $ready.runtime.base_prefix 'Lib/site-packages'), '.venv/Scripts', '.venv/Lib/site-packages')){
        if (!(Test-Path -LiteralPath $folder -PathType Container)) { continue }
        Assert-D235 (@(Get-ChildItem -LiteralPath $folder -Force -File -Filter '*.pth').Count -eq 0 -and
                     @(Get-ChildItem -LiteralPath $folder -Force -File -Filter '*._pth').Count -eq 0) 'Unexpected Python startup path file'
        foreach ($hook in @('sitecustomize','usercustomize')){
            Assert-D235 (!(Test-Path -LiteralPath (Join-Path $folder $hook)) -and
                !(Test-Path -LiteralPath (Join-Path $folder ($hook+'.py'))) -and
                !(Test-Path -LiteralPath (Join-Path $folder ($hook+'.pyc')))) 'Unexpected Python site hook'
        }
    }
}

function Test-D255Live {
    Assert-D235 ([Environment]::Version.Major -eq 10) 'Qualified .NET TickCount64 bridge'
    Assert-D255Startup
    $head = Invoke-D235Git @('rev-parse','HEAD')
    Assert-D235 ((Invoke-D235Git @('symbolic-ref','--short','HEAD')) -ceq 'main' -and
        @(Invoke-D235Git @('status','--porcelain=v1')).Count -eq 0 -and
        @(Invoke-D235Git @('worktree','list','--porcelain') | Where-Object {$_ -match '^worktree '}).Count -eq 1 -and
        !(Test-Path -LiteralPath '.git/index.lock')) 'Require clean sole-writer main'
    $null=Invoke-D235Git @('merge-base','--is-ancestor',$binding.d254_acceptance,$head)
    Assert-D235 ((Invoke-D235Git @('remote','get-url','origin')) -ceq 'https://github.com/drkmtr1/Lobster-Construction-Lab.git' -and
        (Get-D235Ref '.' 'refs/heads/main') -ceq $head -and (Invoke-D235Git @('rev-parse','origin/main')) -ceq $head) 'Exact synchronized main'
    foreach ($pair in @(@('../Math_Discovery_Lab','858a8c1fcfda87ba40bb1adee498a6131504a803'),
                         @('../MDL_Bounded_Search','e48b94eec4091b4fe189e325cab2eda464409943'))) {
        Assert-D235 ((Invoke-D235Git @('-C',$pair[0],'rev-parse','refs/heads/main')) -ceq $pair[1]) 'Protected upstream main'
    }
    foreach ($pair in @(@('refs/tags/lcl-v0.1.0-baseline','fddfc1dd9541324b2ed2de2505bc750b3e3f0b9d'),
                         @('refs/tags/lcl-v0.1.0-baseline^{}','36ea1603602491bf3c1c5b81ed4c23aaa2210e70'))) {
        Assert-D235 ((Invoke-D235Git @('rev-parse',$pair[0])) -ceq $pair[1] -and
            (Get-D235Ref '.' $pair[0]) -ceq $pair[1]) 'Protected baseline'
    }
    $qualificationHash = $null
    $preparation = $head
    if ($Mode -eq 'scientific') {
        $qual = Read-D235Json $binding.qualification_record
        Assert-D235 ($qual.status -ceq 'QUALIFIED' -and $qual.manifest_sha256 -ceq (Get-D235Hash $manifestPath)) 'Current exact qualification'
        $preparation = $qual.preparation_checkout
        $null=Invoke-D235Git @('merge-base','--is-ancestor',$preparation,$head)
        $qualificationHash = Get-D235Hash $binding.qualification_record
        $null=Invoke-D235Git @('cat-file','-e',"${head}:$($binding.qualification_record)")
    }
    foreach ($file in @($manifest.files.Keys)+@($manifestPath)) {
        Assert-D235PlainPath $file
        if ($file -cne $manifestPath) {
            Assert-D235 ((Get-D235Hash $file) -ceq $manifest.files[$file]) "Frozen bytes $file"
        }
        Assert-D235 ((Invoke-D235Git @('rev-parse',"${head}:$file")) -ceq
            (Invoke-D235Git @('rev-parse',"${preparation}:$file"))) "Frozen blob identity $file"
    }
    $cache = Read-D235Json $binding.references.d238_cache
    Assert-D235Vacant $cache.source
    $expected=@{bytes=$cache.bytes;sha256=$cache.sha256;creation_utc=$cache.preserved_metadata.creation_utc;
                 last_write_utc=$cache.preserved_metadata.last_write_utc;attributes=$cache.preserved_metadata.attributes}
    Assert-D235Cache $cache.preserved $expected
    foreach ($prior in (Read-D235Json $binding.references.d231_cache).files) {
        Assert-D235Vacant $prior.original
        Assert-D235Cache $prior.quarantined $prior.before
    }
    foreach ($path in @($paths.receipt,$paths.output,$paths.archive)) {Assert-D235Vacant $path}
    foreach ($suffix in @('stream.bin','suspended.json','released.json','worker.json','foreground.json','fault.json','outer.json','measurement.json','live.json','stale.json','stale-closure.json','stale-schema.json','operations-fixtures.json','inventory-fixture.json')) {
        Assert-D235Vacant "$($paths.output)-$suffix"
    }
    Assert-D235NoProcess
    $probe = Get-Content -LiteralPath "$ops/probe.py" -Raw | & .venv/Scripts/python.exe -E -B -
    Assert-D235 ($LASTEXITCODE -eq 0 -and @($probe).Count -eq 1) 'Runtime and import closure probe'
    $parsed = $probe | ConvertFrom-Json -AsHashtable -DateKind String
    foreach ($file in $parsed.artifacts.Values) { Assert-D235PlainPath $file }
    [ordered]@{checkout=$head;preparation=$preparation;qualification_sha256=$qualificationHash;probe=$parsed;
               source_manifest_sha256=(Get-D235Hash $manifestPath);registered_mode=$Mode}
}

function Invoke-D255Observer([string]$Receipt,[string]$Prefix,$Budget) {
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
    $measure.final_outer_monitor_cpu_seconds=$outer.TotalProcessorTime.TotalSeconds-$cpu0
    $measure.final_combined_cpu_seconds=if($null -ne $jobCpu -and $null -ne $observerCpu){
        $jobCpu+$observerCpu+$measure.final_outer_monitor_cpu_seconds}
    if($null -ne $process){$process.Dispose()}
    $outer.Dispose()
    $measure
}


function Get-D255NonOuterCpu($Observation) {
    $Observation.final_combined_cpu_seconds-$Observation.final_outer_monitor_cpu_seconds
}

$live = Test-D255Live
$receiptPath=$paths.receipt
$prefix=$paths.output
$receipt=[ordered]@{schema='lcl.d255.admission.v1';mode=$Mode;attempt=$paths.attempt;
   execution_checkout=$live.checkout;preparation_checkout=$live.preparation;d254_acceptance=$binding.d254_acceptance;
   manifest_sha256=$live.source_manifest_sha256;registration_sha256=(Get-D235Hash "$ops/registration.json");
   runtime_sha256=(Get-D235Hash $binding.runtime);authority_sha256=(Get-D235Hash $binding.authority);
   qualification_sha256=$live.qualification_sha256;runtime=$ready.runtime;memory_contract=$binding.memory_contract}
Write-D235NewJson "$prefix-live.json" $live
$receipt['current_closure_sha256']=Get-D235Hash "$prefix-live.json"
if ($Mode -eq 'qualification') {
    $stale = [ordered]@{} + $receipt
    $stale.authority_sha256 = '0'*64
    Write-D235NewJson "$prefix-stale.json" $stale
    # Replace neither the actual receipt nor the genuinely vacant archive path.
    $probeReceipt=(Resolve-Path -LiteralPath "$prefix-stale.json").Path
    $adverse = & $ready.runtime.base_executable -I -S -B "$ops/observe.py" --validate $probeReceipt (Get-D235Hash $probeReceipt)
    Assert-D235 ($LASTEXITCODE -eq 2 -and $adverse -ceq 'ValueError: receipt binding identity') 'Expected non-launching adverse authority rejection'
    $wrongClosure = [ordered]@{} + $receipt
    $wrongClosure.current_closure_sha256='0'*64
    Write-D235NewJson "$prefix-stale-closure.json" $wrongClosure
    $probeReceipt=(Resolve-Path -LiteralPath "$prefix-stale-closure.json").Path
    $adverse = & $ready.runtime.base_executable -I -S -B "$ops/observe.py" --validate $probeReceipt (Get-D235Hash $probeReceipt)
    Assert-D235 ($LASTEXITCODE -eq 2 -and $adverse -ceq 'ValueError: receipt current-closure identity') 'Expected non-launching adverse closure rejection'
    $wrongSchema = [ordered]@{} + $receipt
    $wrongSchema.schema='lcl.d242.admission.v1'
    Write-D235NewJson "$prefix-stale-schema.json" $wrongSchema
    $probeReceipt=(Resolve-Path -LiteralPath "$prefix-stale-schema.json").Path
    $adverse = & $ready.runtime.base_executable -I -S -B "$ops/observe.py" --validate $probeReceipt (Get-D235Hash $probeReceipt)
    Assert-D235 ($LASTEXITCODE -eq 2 -and $adverse -ceq 'ValueError: receipt identity') 'Expected non-launching stale schema rejection'
    # Counterexample to subtracting the prior sample from a later total.
    $oldOuter=1.25
    $finalOuter=1.375
    $combined=4.375
    $fixture=@{final_combined_cpu_seconds=$combined;final_outer_monitor_cpu_seconds=$finalOuter;outer_monitor_cpu_seconds=$oldOuter}
    Assert-D235 ((Get-D255NonOuterCpu $fixture) -eq 3 -and $combined-$oldOuter -ne 3) 'CPU overlap regression'
    $large=[ordered]@{}
    foreach($i in 0..4499){$large[('inert-{0:d4}.json' -f $i)]=@{bytes=1;sha256='0'*64}}
    Write-D255Inventory "$prefix-inventory-fixture.json" $large
    Assert-D235 ((Get-Item -LiteralPath "$prefix-inventory-fixture.json").Length -gt 512KB -and
        (Read-D235Json "$prefix-inventory-fixture.json").Count -eq 4500) 'Scaled custody index fixture'
    Assert-D235 (!(Test-D255AdmissionCpu 10 8 25) -and (Test-D255AdmissionCpu 10 8 35) -and
        !(Test-D255AdmissionCpu 19 8 35)) 'Reproduce and check interruption admission reserve'
    Write-D235NewJson "$prefix-operations-fixtures.json" ([ordered]@{
        stale_authority_rejected=$true; stale_closure_rejected=$true; stale_schema_rejected=$true;
        startup_overrides_absent=$true; inventory_fixture_entries=4500; nonzero_cpu_sample_delta=$finalOuter-$oldOuter;
        interruption_reserve_regression=$true})
}
Write-D235NewJson $receiptPath $receipt
$receiptFull=(Resolve-Path -LiteralPath $receiptPath).Path
$sha=Get-D235Hash $receiptPath
if ($Mode -eq 'qualification') {
    & $ready.runtime.base_executable -I -S -B "$ops/observe.py" --validate $receiptFull ('0'*64)
    Assert-D235 ($LASTEXITCODE -eq 2) 'Expected receipt digest rejection'
}
# Gate before bootstrap. The inner, outer and combined deadlines all enclose launch.
$preflightSeconds=([Environment]::TickCount64-$entryTick)/1000
Assert-D235 ($preflightSeconds -lt $deadlineSeconds-$budget.wall_seconds-2) 'Admission exceeded reserved foreground interval'
Assert-D235 (Test-D255AdmissionCpu $preflightSeconds $budget.cpu_tripwire $cpuSeconds) 'Admission depleted combined CPU reserve'
$result=Invoke-D255Observer $receiptPath $prefix $budget
$afterMonitorTick=[Environment]::TickCount64
Write-D235NewJson "$prefix-measurement.json" $result

function Archive-D255 {
    Assert-D235Vacant $paths.archive
    $rootItems = @(Get-ChildItem -LiteralPath 'runs' -File | Where-Object {$_.Name.StartsWith($paths.attempt+'-', [StringComparison]::Ordinal)})
    $runItems = if (Test-Path -LiteralPath $paths.output) { @(Get-ChildItem -LiteralPath $paths.output -File) } else { @() }
    $bytes = 0
    $sources = @($rootItems)+@($runItems | Where-Object {$_})
    Assert-D235 ($sources.Count*2+2 -le 9600) 'Retained record census'
    foreach ($item in $sources) {
        Assert-D235PlainPath $item.FullName
        Assert-D235 ($item.Length -le 256KB -or ($Mode -eq 'qualification' -and $item.Name -ceq ($paths.attempt+'-inventory-fixture.json') -and $item.Length -le 1MB)) 'Oversized archived record'
        $bytes += $item.Length
    }
    Assert-D235 ($bytes*2+1280KB -le $byteCeiling) 'Raw plus archive evidence ceiling'
    Assert-D235 ($bytes*3+150MB -le 256MB) 'Copy, hash and bounded preflight input allowance'
    $null=New-Item -ItemType Directory -Path $paths.archive
    $inventory = [ordered]@{}
    foreach ($item in $sources) {
        Assert-D235 (([Environment]::TickCount64-$entryTick)/1000 -lt $deadlineSeconds-.5) 'Archive exceeded foreground reserve'
        if ($null -ne $result.final_combined_cpu_seconds) {
            Assert-D235 ($preflightSeconds+$result.final_combined_cpu_seconds+
                ([Environment]::TickCount64-$afterMonitorTick)/1000+1 -lt $cpuSeconds) 'Archive exceeded combined CPU reserve'
        }
        $target=Join-Path $paths.archive $item.Name
        [IO.File]::Copy($item.FullName,$target,$false)
        $hash=Get-D235Hash $item.FullName
        Assert-D235 ((Get-D235Hash $target) -ceq $hash -and (Get-Item -LiteralPath $target).Length -eq $item.Length) 'Archived bytes mismatch'
        $inventory[$item.Name]=@{bytes=$item.Length;sha256=$hash}
    }
    Write-D255Inventory "$($paths.archive)/INVENTORY.json" $inventory
    [ordered]@{count=$sources.Count;raw_bytes=$bytes;inventory_sha256=(Get-D235Hash "$($paths.archive)/INVENTORY.json")}
}
$custody = Archive-D255
$hostProcess.Refresh()
$foreground=([Environment]::TickCount64-$entryTick)/1000
$jobAndObserver = Get-D255NonOuterCpu $result
$measured = $jobAndObserver + $hostProcess.TotalProcessorTime.TotalSeconds - $entryCpu
$combinedAllowance = $result.final_combined_cpu_seconds + $preflightSeconds +
    [Math]::Max(0,$foreground-$result.final_foreground_seconds-$preflightSeconds)
$reported=[ordered]@{archive=$custody;foreground_seconds=$foreground;measured_job_observer_and_outer_cpu=$measured;
    conservative_combined_debit=[Math]::Max($combinedAllowance,$measured);preflight_elapsed_seconds=$preflightSeconds;observer=$result}
Write-D235NewJson "$($paths.archive)/ACCOUNTING.json" $reported
Assert-D235 (([Environment]::TickCount64-$entryTick)/1000 -lt $deadlineSeconds) 'Deadline through accounting publication'
$reported | ConvertTo-Json -Depth 14 -Compress
Assert-D235 ($result.observer_signaled -and $null -ne $result.final_combined_cpu_seconds -and
    $reported.conservative_combined_debit -lt $cpuSeconds -and $foreground -lt $deadlineSeconds) 'Combined foreground resource accounting'
$raw=Read-D235Json "$prefix-foreground.json"
Assert-D235 ($raw.job_final.active -eq 0 -and $raw.job_final.lifetime -eq 2 -and $raw.launcher_signaled -and
    $raw.worker_signaled -and $raw.resume_previous_count -eq 1) 'Observed native lifetime and drain'
if ($Mode -eq 'interruption') {
   Assert-D235 ($raw.stop_reason -ceq 'INNER_WALL' -and (Test-Path -LiteralPath "$prefix/interrupted.json.tmp" -PathType Leaf) -and
      !(Test-Path -LiteralPath "$prefix/interrupted.json")) 'Controlled interruption or raw temp custody failed'
} else {
   Assert-D235 ($result.status -ceq 'NATURAL' -and $result.observer_exit -eq 0) 'Unsuccessful observer or worker'
}
