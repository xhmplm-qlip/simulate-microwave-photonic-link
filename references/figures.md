# Scientific figures

For quantitative link, sweep, calibration and spectral plots, state the comparison and measurement conditions in the caption. Use the user's journal specifications when provided.

- Use **Times New Roman** for Latin text, numerals, tick labels, legends, panel labels and math. Prefer English labels with physical units. If a Chinese caption is needed, put it outside the artwork. Confirm that the regular and bold faces exist before rendering and report a missing font.
- Run `python scripts/doctor.py --plot` from the skill root to check the matched font files and export all three formats in a temporary directory. Keep each simulation and its plots in a new output directory.
- For Python plots, import `paper_style` and `save_paper` from [paper_figure.py](../scripts/paper_figure.py) and apply `with paper_style():` around figure creation and export. See the [IMDD implementation](../examples/01-imdd-link/plot_imdd.py). Keep formatting local to the figure. Supply the output path without an extension.
- Use a white background, inward ticks, readable labels at final size, distinct line patterns or markers and consistent axes for direct comparisons. Typical widths are 89 mm for one column and 178 mm for two. Identify multi-panel plots with (a), (b), etc.
- Label RF and optical reference planes and distinguish electrical dBm, dB ratios and dBm/Hz densities. Show sampling brackets or uncertainty where relevant. Retain unsmoothed source data and distinguish theory, simulation and measurement.
- Export a PDF with embedded TrueType text, editable SVG and a 600 dpi PNG alongside the source data. Inspect for clipped labels, overlaps, unintended font substitution and ambiguous legends. SVG viewing requires the chosen font locally.
