---
name: simulate-microwave-photonic-link
description: Design, compare, review, debug, parameter-sweep, and post-process microwave photonic link simulations. Use for generic microwave photonics and analog photonic links in OptiSystem or similar tools, including radio-over-fiber, IMDD, external modulation, phase/frequency modulation, SSB/DSB, coherent or direct detection, optical filtering, delay/dispersion links, frequency conversion, beamforming, IFM, amplitude/phase/AOA measurement, AD8302/IQ readout, calibration CSVs, sweep scoring, or validation plots/reports.
---

# Simulate Microwave Photonic Link

## Core Rule

Ground the work in the provided simulator files, exported data, or user-stated hardware constraints. If a required design choice is missing and cannot be inferred safely, ask for it before inventing values.

## Workflow

1. Define the link contract first.
   - Identify the task: RF transport, filtering, phase shifting, delay, frequency conversion, beamforming, sensing, IFM, amplitude/phase/AOA measurement, or a joint function.
   - Identify RF range, input power range, bandwidth, carrier wavelength, optical power, allowed components, output metric, target error/noise/linearity/dynamic-range limits, simulator/version, and whether the result must match a physical readout.
   - Treat experiment-facing detector outputs as authoritative. For example, when modeling AD8302 hardware, use `VPHS`/`VMAG` for conclusions and keep ideal I/Q only as a reference unless the user explicitly chooses an ideal receiver.

2. Choose the link architecture.
   - Classify the link by four axes before designing details: electro-optic modulation, optical-domain processing, detection/readout, and target function.
   - Pick the simplest architecture that can meet the contract. Do not default to a dispersive IFM chain when the task is transport, filtering, conversion, beamforming, or sensing.
   - Compare direct modulation IMDD, external modulation IMDD, SSB/DSB, phase-modulation with filter/interferometer detection, FM-to-IM links, coherent/heterodyne links, and measurement-specific links when the user asks for architecture tradeoffs.
   - If a structure has intrinsic ambiguity, such as DSB dispersion fading or AD8302 phase folding, either redesign the link or report the ambiguity as a limit.

3. Build or audit the simulator model.
   - Name functional blocks clearly: RF source/network, modulator and bias/control, optical processor, photodetector or coherent receiver, electrical receiver/detector, monitors, and calibration/readout blocks.
   - Verify sampling before trusting plots. For a highest RF frequency `f_max`, require enough samples per period and a long enough steady-state window.
   - Account for physical delays, bias points, amplitude conventions, impedance, noise sources, saturation, and component bandwidth. In long fiber models, normalize common delay only when the intended experiment permits it; otherwise enlarge the time window and reference delay.

4. Separate calibration from evaluation.
   - Export calibration on the grid relevant to the function: frequency, power, phase, wavelength, bias, delay, angle, or channel index.
   - Export measurement/evaluation data from independent runs or held-out grid points when claiming accuracy.
   - Keep one long CSV with explicit units in column names rather than many small files.
   - Record simulator version, component amplitude convention, seed/noise settings, and special component substitutions in metadata or notes.

5. Post-process conservatively.
   - Normalize column aliases before analysis.
   - Use the inverse model that matches the architecture: RF gain/noise/dynamic range for analog transport, transfer function for filters, delay/phase slope for phase shifters, conversion efficiency/spur rejection for mixers, and calibrated inverse maps for measurement links.
   - For phase-like readouts, unwrap only along a known ordered sweep and verify the segment is invertible before interpolation.
   - Report error distributions, gain/noise/linearity or equivalent task metrics, and not only best-case curves.

6. Validate before presenting conclusions.
   - Check modulation quality, optical spectrum, receiver bandwidth, noise/saturation, transfer-function shape, ambiguity/folding, sweep repeatability, and data provenance.
   - State when a result is synthetic, derived from ideal I/Q, or exported from a simulator monitor.

## Deliverables

For design work, deliver the schematic recipe, parameter table, sweep plan, expected data columns, and validation checklist.

For data work, deliver summary metrics, key plots, identified ambiguities, and the exact commands or scripts used.

For debugging, lead with the blocking symptom, the most likely physical/simulator causes, and the smallest next validation run.

## Resources

- Read `references/mwp-link-reference.md` when architecture comparisons, equations, units, data contracts, or failure-mode details are needed.
- Run `scripts/check_mwp_export.py` to quickly inspect a CSV export for recognized columns, phase monotonicity, AD8302 range issues, and fold-risk warnings.
