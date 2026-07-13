# Simulate Microwave Photonic Link

This repository contains a Codex skill for designing, comparing, validating, and post-processing microwave photonic link simulations.

The skill is intended for shared research workflows around analog photonic links, radio-over-fiber, microwave photonic filtering, delay/phase links, frequency conversion, beamforming, sensing, IFM, and amplitude/phase/AOA measurement. It is not limited to dispersive frequency measurement; dispersion-based IFM is treated as one architecture family among broader microwave photonic link structures.

## What It Helps With

- Compare common microwave photonic link architectures such as IMDD, SSB/DSB, PM-assisted links, FM-to-IM links, coherent/heterodyne links, photonic filters, delay lines, and measurement-specific links.
- Plan simulation contracts: RF range, power range, modulation method, optical-domain processing, detector/readout, calibration grid, and validation metrics.
- Review OptiSystem or similar simulation models for bias, bandwidth, amplitude convention, delay, noise, saturation, and data provenance issues.
- Post-process exported CSV data and flag phase monotonicity, AD8302 range, and ambiguity risks.

## Repository Contents

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- references/
|   `-- mwp-link-reference.md
`-- scripts/
    `-- check_mwp_export.py
```

## Quick Use

Install or copy this folder into a Codex skills directory, then invoke:

```text
Use $simulate-microwave-photonic-link to compare architectures, design, validate, and post-process a microwave photonic link simulation.
```

To audit a CSV export manually:

```powershell
python scripts/check_mwp_export.py path/to/export.csv
```

## Research Use

This skill is meant as a reusable research assistant guide rather than a fixed simulator project. When using it for collaboration, pair it with the actual OptiSystem project files, exported monitor data, hardware assumptions, and target metrics for the specific study.
