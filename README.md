# Microwave Photonics for Codex

**English** · [简体中文](README.zh-CN.md) · [Installation and usage](docs/guide.md) · [Give feedback](FEEDBACK.md) · [Contribute](CONTRIBUTING.md) · [Cite](#citation)

Compare microwave photonic link designs, simulate an intensity-modulated direct-detection (IMDD) link, or check a measured RF response. The Python tools run on their own. With Codex, you can also ask a question about your design, work through a calibration, or diagnose an OptiSystem project.

**First run with the trial ZIP** — Extract the whole folder and run `python scripts/doctor.py` beside `SKILL.md`. Check the printed [version](VERSION) against the ZIP and [release notes](CHANGELOG.md). The GitHub default branch may be older.

## Try a 1 GHz link

What happens to RF gain when you add 10 km of fiber? Start with a 1 GHz tone driving a quadrature-biased Mach–Zehnder modulator (MZM), 10 km of fiber and a PIN photodiode driving 50 Ω.

Open a terminal in the folder containing `SKILL.md`. These two commands need only **Python 3.10+**. Use `python3` or `py -3` if that is your local command. Pick a **new directory** for each `--out` and use the same name in the check below.

```sh
python examples/01-imdd-link/simulate.py --out imdd-output
python scripts/check_mwp_export.py imdd-output/sweep.csv --mode analog --strict
```

With **−10 dBm** delivered to the modulator, `imdd-output/summary.json` should give **−36.0843 dBm** at the load and **−26.0843 dB** of RF gain. The checker should report 43 rows and an empty `warnings` list. The two CSV files contain the sampled waveform and the input power sweep.

```sh
python examples/01-imdd-link/simulate.py --fiber-km 20 --out imdd-20km
```

At 20 km the gain falls to **−30.0843 dB**. In this loss-only model an extra 2 dB of optical attenuation reduces RF power by 4 dB because the detected RF current scales with optical power and load power scales with current squared.

![MZM drive and detected AC voltage, RF gain compression and SNR over the input power sweep](examples/01-imdd-link/preview.png)

[Model equations and expected results](examples/01-imdd-link/README.en.md) · [Generate the figure](docs/guide.md#figures)

## Use with Codex

Place the **whole folder** at `.agents/skills/simulate-microwave-photonic-link/` in your project, or install it for your account. The [setup guide](docs/guide.md) covers trial ZIPs, Git, Windows, macOS, Linux and installation checks.

You can ask naturally in English or Chinese. For example, “I have a microwave photonic filter sweep in MHz. Find the 3 dB edges for each channel in GHz and show which samples bracket each edge.”

| Where you are starting | What to provide | Suggested entry |
| --- | --- | --- |
| Designing or simulating a link | RF range, architecture, drive convention and target metric | [`$simulate-microwave-photonic-link`](SKILL.md) |
| Comparing architectures or analyzing data | Your question, column headings, units and sweep conditions | [`$analyze-microwave-photonics`](entrypoints/analyze-microwave-photonics/SKILL.md) |
| Debugging an OptiSystem project | Version, symptom, component, port and sweep index | [`$simulate-microwave-photonic-link`](SKILL.md) |

Both entries share the same references and scripts. The main entry covers every task if your client lists only one. Live COM automation uses Windows PowerShell 5.1 and an installed OptiSystem. Design questions and CSV analysis work independently of the simulator.

## Research workflows

| Question | Guide |
| --- | --- |
| How do SSB and DSB compare for radio over fiber? Which architecture fits my bandwidth and linearity targets? | [Architecture selection](references/mwp-link-reference.md) |
| Could a peak/RMS mismatch, impedance or sampling window explain my result? | [Modeling and fault isolation](references/modeling.md) |
| How do I read a specific iteration from an `.osd` project? | [OptiSystem 15 and COM](references/optisystem15.md) |
| Do my gain columns agree? Where are the passband edges? | [Offline checks and CSV formats](references/export-analysis.md) |
| Can I invert this VPHS curve across powers? How should I average I/Q phase near ±180°? | [Calibration and inversion](references/readout-calibration.md) |
| Which signals reach the same IF? How do I test image rejection or comb channel coverage? | [Conversion and channelization](references/frequency-conversion.md) |

## Help improve the skill

Did a prompt select the wrong guide? Did the computed gain disagree with your model? Is there a setup you would like to see worked through? [Share a trial result or propose a case](FEEDBACK.md) in English or Chinese. A prompt, a few synthetic rows and one expected value with units are often enough.

[Issue tracker](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues) · [Bilingual prompt set](tests/trigger_cases.csv) · [Figure conventions](references/figures.md)

## Citation

If this software contributed to a result, cite the version you ran. Import the [BibTeX entry](CITATION.bib) or use the [citation metadata](CITATION.cff). Record the version from `summary.json` (`skill_version`) or `python scripts/doctor.py`, and retain the ZIP checksum with your simulation parameters.

> xhmplm-qlip (2026). *Microwave Photonics for Codex* (Version 0.2.0-beta.2) [Computer software]. [GitHub](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link).

Please cite the original publications for the physical models you use. The [MIT license](LICENSE) covers this project. See the [contribution guide](CONTRIBUTING.md) to share a reproducible example or correction.
