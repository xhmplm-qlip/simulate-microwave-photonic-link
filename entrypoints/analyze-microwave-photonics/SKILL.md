---
name: analyze-microwave-photonics
description: >-
  Analyze microwave photonic measurements and designs, including RF-over-fiber,
  photonic frequency conversion, channelization, IFM and optical RF filter data.
  用于光载无线选型、微波光子实验和仿真数据分析、光梳射频信道化、光子变频及测频标定。
  Skip ordinary electronic RF circuits, translation and editing.
---

# Microwave photonics analysis

Select the first resource by the decision the user needs. Paths below are relative to this file. Use only relevant resources.

- **Architecture choice** — for RF-over-fiber, filters, delay or modulation tradeoffs, use [link design](../../references/mwp-link-reference.md).
- **Mixing or channel coverage** — for an image, signed IF, Weaver rejection, optical-comb channel overlap or a blind spot, use [frequency mapping](../../references/frequency-conversion.md).
- **Inversion or calibration** — for VPHS, VMAG or I/Q uniqueness, read [physical readout](../../references/readout-calibration.md) first. Separate powers and calibration/evaluation sets.
- **Existing sweeps or traces** — for S21, gain, bandwidth, spectral data or CSV quality, use [offline checks](../../references/export-analysis.md). Run [passband](../../scripts/check_passband.py) or [power and detector](../../scripts/check_mwp_export.py) checks where applicable. An exported file alone requires no simulator.

For a numerical link use [modeling](../../references/modeling.md). For actual OptiSystem project operations or COM troubleshooting use the [Windows guide](../../references/optisystem15.md). For requested plots follow [publication figures](../../references/figures.md). Keep measured and modeled results distinct. Report reference planes, units and the validation supporting the requested result.
