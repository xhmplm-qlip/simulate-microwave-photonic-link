# OptiSystem 15 / Windows COM

Use Windows PowerShell 5.1 (powershell.exe, STA) with an installed simulator. Inspect registration and the version before launching. Run one known input and check the monitor samples before scaling to a sweep. If calculation fails, report the failed operation and its diagnostic. Label any independent numerical model separately. A direct programmatic run does not need Python COM bindings. The helpers use the v15 interfaces tested on 15.0.0.980.

## Project lifecycle

Open a known compatible .osd before GetActiveDocument(). A fresh server without a document can throw RPC_E_SERVERFAULT. Preserve original projects and relative file dependencies. When building a new design, start from a blank project or a disposable single-layout template copy. Only call RemoveAll(0) on that disposable document. Save to a new path. Quit only an instance created for this run.

```powershell
$ErrorActionPreference = 'Stop'
. 'path/to/scripts/optisystem15.ps1'
$app = New-Object -ComObject OptiSystem.Application
try {
    $app.Open((Resolve-Path -LiteralPath $project).Path)
    Wait-OptiIdle $app
    $doc = $app.GetActiveDocument()
    $layout = $doc.GetLayoutMgr().GetCurrentLayout()
    $component = $layout.GetComponentByName($monitorName)
    if (!$component) {throw "Missing $monitorName in $($layout.Name)"}
    $doc.SaveMonitorData = $true
    $port = $component.GetOutputPort(1)
    if (!$port.HasMonitor()) { $port.CreateMonitor() }
    Invoke-OptiIteration $app $doc 1
    $t = Get-OptiElectricalTrace $component 1
    Save-OptiVector $t.Real $outFile
    $t | Select-Object Component,Port,Count,RateHz,BinHz
} finally { $app.Quit() }
```

The helper polls busy state with a timeout after COM returns. A blocking COM call still needs an external process timeout. Record the trace metadata with the output, including sweep settings and units. Save the imaginary vector separately for complex signals. Read little-endian float64 with numpy.fromfile(path, dtype='<f8'). Check finite values, signal level and spectral peaks before exporting metrics. A designated null port can legitimately be zero.

## Building and probing

- Use the local VBScript reference for library CLSIDs and the component library manual for parameter semantics. Validate names by creating a small test component. Some palette subsystems are not directly creatable by display name.
- Use $layout.GetCurrentCanvas().CreateComponent(type, libraryCLSID, x, y, width, height, 0). Assign a unique Name. Run Get-OptiParameters $component and inspect input and output port names. Check SetParameterMode(name,0), units and values by readback. Keep rate-linked scripts when appropriate.
- Electrical and optical data links use GetOutputPort(1).Connect($next.GetInputPort(1)). An analyzer uses ConnectVisualizer after CreateMonitor. Use splitters for multiple downstream signal consumers. Confirm every required input is driven. A component's first output can have port ID 2 or 3. The helper resolves its name before GetSignalByPortName.
- For a linked sweep, SetTotalSweepIterations(N) on the layout, SetParameterMode(name,2) on each swept component, set units and SetSweepParameterValue(name,index,value) for the same one-based indices. Read GetSweepParameterValue, GetMaxIterations() and GetIteration(). Calculate each chosen index and export immediately. Reopen saved projects and rerun representative cases to catch stale monitors or missing files.
- For a calibrated spectral probe, Measured Pulse Sequence reads two columns (seconds, amplitude). Verify input bins at the RF monitor. Keep a portable demo with native sources or bundle the inputs and a script that resolves their paths. Export actual port arrays. Keep analytical predictions separate.

For converter and channelizer experiments, use the [signed-frequency and paired-probe checks](frequency-conversion.md).
