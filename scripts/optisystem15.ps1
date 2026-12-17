# Dot-source in Windows PowerShell 5.1. Only operate on supplied COM objects.
function Wait-OptiIdle {
    param([Parameter(Mandatory)]$Application, $Document, [int]$TimeoutSeconds=120)
    $watch = [Diagnostics.Stopwatch]::StartNew()
    while (($Document -and $Document.IsBusy()) -or $Application.IsBusy()) {
        if ($watch.Elapsed.TotalSeconds -gt $TimeoutSeconds) {
            throw "OptiSystem busy after $TimeoutSeconds s. Check calculation messages and project dependencies."
        }
        Start-Sleep -Milliseconds 60
    }
}
function Invoke-OptiIteration {
    param([Parameter(Mandatory)]$Application, [Parameter(Mandatory)]$Document,
          [ValidateRange(1,2147483647)][int]$Iteration=1, [int]$TimeoutSeconds=120)
    $layout=$Document.GetLayoutMgr().GetCurrentLayout()
    if ($Iteration -gt $layout.GetMaxIterations()) { throw "Iteration $Iteration outside sweep" }
    $layout.SetCurrentSweepIteration($Iteration)
    if ($layout.GetIteration() -ne $Iteration) { throw "Iteration readback mismatch" }
    $Document.CalculateCurrentSweepIteration(0,1)
    Wait-OptiIdle $Application $Document $TimeoutSeconds
    $errors=@($Document.GetCalcErrorMsgs() | Where-Object { $_ })
    if ($errors.Count) { throw "Iteration $Iteration failed: $($errors -join ' | ')" }
}
function Get-OptiParameters {
    param([Parameter(Mandatory)]$Component)
    $mgr=$Component.GetParameterMgr()
    for ($i=1; $i -le $mgr.GetCount(); $i++) {
        $name=$mgr.GetObjectByIndex($i).Name
        if (!$name) { continue }
        $unit=$null
        try { $unit=$Component.GetParameterUnit($name) } catch {}
        [pscustomobject]@{Component=$Component.Name;Parameter=$name;Unit=$unit;
            Mode=$Component.GetParameterMode($name);Value=$Component.GetParameterValue($name)}
    }
}
function Get-OptiElectricalTrace {
    param([Parameter(Mandatory)]$Component, [int]$Output=1, [int]$ExpectedCount=0,
          [double]$ExpectedRateHz=0)
    $port=$Component.GetOutputPort($Output)
    $key="$($Component.Name)/$($port.Name)"
    if (!$port.HasMonitor()) { throw "$key needs CreateMonitor() before calculation" }
    $signal=$Component.GetSignalByPortName($port.Name,0)
    if (!$signal) { throw "$key has no sampled signal" }
    $real=$null; $imag=$null
    $signal.GetSampledSignalAmplitude([ref]$real,[ref]$imag)
    $fs=[double]$signal.GetSampledSignalSampleRate()
    $n=$real.Count
    if ($n -lt 2 -or $fs -le 0 -or [double]::IsNaN($fs) -or [double]::IsInfinity($fs) -or
        ($ExpectedCount -and $n -ne $ExpectedCount) -or
        ($ExpectedRateHz -and [math]::Abs($fs-$ExpectedRateHz) -gt 1e-9*$ExpectedRateHz)) {
        throw "$key has N=$n and Fs=$fs Hz, check the window and component resampling"
    }
    [pscustomobject]@{Component=$Component.Name;Port=$port.Name;Count=$n;RateHz=$fs;
        BinHz=$fs/$n;Real=[double[]]$real;Imag=[double[]]$imag}
}
function Save-OptiVector {
    param([Parameter(Mandatory)][double[]]$Values,[Parameter(Mandatory)][string]$Path)
    if (![BitConverter]::IsLittleEndian) {throw 'Expected little-endian doubles'}
    $bytes=New-Object byte[] ($Values.Length*8)
    [Buffer]::BlockCopy($Values,0,$bytes,0,$bytes.Length)
    [IO.File]::WriteAllBytes($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path),$bytes)
}

