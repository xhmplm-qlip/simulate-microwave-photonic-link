---
name: simulate-microwave-photonic-link
description: >-
  Design, simulate and troubleshoot microwave photonic links, including IMDD,
  RF-over-fiber, OptiSystem .osd projects and COM sweeps. Analyze photonic
  RF measurements and exports. 适用于微波光子链路设计、建模、仿真、工程排错与验证。
  Skip purely electronic RF and text editing requests.
---

# Microwave photonic links

Start with the requested outcome and the available evidence. Preserve the user's chosen platform, architecture and scope. Ask only about missing inputs that change the answer. Resolve all resources from this file and write deliverables to the user's project.

## Choose the primary task

| Requested outcome | First resource and action |
| --- | --- |
| Select an architecture, compare modulation formats or derive a link response | [Link design](references/mwp-link-reference.md). Compare the relevant choices at the same reference planes. |
| Simulate a link, audit a numerical model or set sampling | [Modeling and sampling](references/modeling.md). For a runnable Python MZM–PIN baseline see [IMDD example](examples/01-imdd-link/README.md). |
| Open, build, sweep or diagnose an OptiSystem project | [Windows COM guide](references/optisystem15.md) and [PowerShell helpers](scripts/optisystem15.ps1). For procedural advice alone, leave the simulator closed. |
| Estimate frequency, phase, amplitude or AOA and check whether a readout is invertible | [Calibration](references/readout-calibration.md) first, including VPHS, VMAG and I/Q. Keep calibration separate from evaluation. |
| Resolve images, signed IF, Weaver rejection or comb channel coverage | [Conversion and channelization](references/frequency-conversion.md) first, regardless of simulator. Separate width, spacing and coverage. |
| Inspect exported S21, gain, a waveform or a sweep | [Offline analysis](references/export-analysis.md) and the appropriate [detector or power](scripts/check_mwp_export.py) or [passband](scripts/check_passband.py) check. An OptiSystem export alone requires no COM operation. |

Use further resources only as the question requires. For scientific plots follow [figure conventions](references/figures.md).

## Validate the result

- Distinguish source settings, delivered RF power, optical power and detector input. Check impedance, units, peak and RMS conventions.
- Before scaling a simulation, check sampling, level and physical readout at the intended port. Preserve original projects and reopen portable copies to verify representative cases.
- Separate independent conditions. Identify analytical predictions, numerical simulations, simulator monitor exports and measurements by source.
- Give the requested metric, units and a check that supports it. For debugging, lead with the failed stage and smallest discriminating test.
