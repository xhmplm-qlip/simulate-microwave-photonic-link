# Installation and usage

[English overview](../README.md) · [简体中文](guide.zh-CN.md) · [Feedback](../FEEDBACK.md)

## Choose what to install

| Goal | Requirements |
| --- | --- |
| Ask about an architecture, equation or experiment | A Codex client with local skill support and the complete skill folder |
| Run IMDD or inspect a CSV in a terminal | Python 3.10+ and the complete folder. The calculations use the standard library. |
| Reproduce the example figure | The above Python environment, Matplotlib and installed Times New Roman regular and bold |
| Control an OptiSystem project | Windows, Windows PowerShell 5.1 in STA mode and a local OptiSystem installation. The bundled guide documents tests on 15.0.0.980. |

## Install the skill

If you received a `.sha256` file, compare its first field to the archive digest before extraction. Replace `trial.zip` with your filename. Use `Get-FileHash -Algorithm SHA256 .\trial.zip` in PowerShell, `shasum -a 256 trial.zip` on macOS or `sha256sum trial.zip` on Linux. If the values differ, request a fresh copy.

**Use the supplied ZIP for this trial.** The public branch may be older. Extract the whole archive. Locate the directory with `SKILL.md` and `VERSION` beside `scripts/`, `references/` and `entrypoints/`. Rename this directory to `simulate-microwave-photonic-link` if the archive added a suffix such as `-main`. Keep `examples/`, `tests/` and the rest of the tree together. Avoid nesting two copies of the folder.

Open a terminal in that directory for the [environment check](#environment-check). For command-line analysis you can then run the [IMDD example](../examples/01-imdd-link/README.en.md) or the CSV exercise below.

For Codex, choose **one** [skill location](https://learn.chatgpt.com/docs/build-skills). Create the parent directories if needed and place the complete folder there.

| Scope | Location of the main file |
| --- | --- |
| One project | `<project>/.agents/skills/simulate-microwave-photonic-link/SKILL.md` |
| All projects on Windows | `%USERPROFILE%\.agents\skills\simulate-microwave-photonic-link\SKILL.md` |
| All projects on macOS or Linux | `~/.agents/skills/simulate-microwave-photonic-link/SKILL.md` |

**For the public branch**, select **Code → Download ZIP** on the [repository page](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link) or run these commands in PowerShell, Bash or Zsh for a fresh personal installation. Skip this step if you are testing the trial ZIP.

```sh
git clone https://github.com/xhmplm-qlip/simulate-microwave-photonic-link.git "$HOME/.agents/skills/simulate-microwave-photonic-link"
cd "$HOME/.agents/skills/simulate-microwave-photonic-link"
```

An existing, clean Git installation can be updated from its root with `git pull --ff-only`. Use `git status --short` to check local changes first. For a ZIP update, keep your data outside the installation and replace the folder with the new complete copy.

## Environment check

From the main `SKILL.md` folder, run the following command. Substitute `py -3` on Windows or `python3` on macOS or Linux as needed. Use the same interpreter for installation, checks and simulation.

```sh
python scripts/doctor.py
```

Compare the printed version with [VERSION](../VERSION) and the archive name. The check uses temporary synthetic data to verify the folder structure, 10 km IMDD gain (−26.0843 dB), 43 power rows and a 0.30 GHz passband. It also checks plotting dependencies and Windows COM registration without starting OptiSystem. Optional `WARN` and `SKIP` results allow numerical work. The command exits with 0 for success and 1 for a failed check. Add `--plot` to require a successful test export in all three formats.

Choose a new `--out` directory for each simulation. Quote paths with spaces. The script creates the results directory once all requested files are ready. Keep research data outside the installation.

## Verify in Codex

1. Open a new session in the research project. In the CLI or IDE extension, type `$` or use `/skills`. Look for `simulate-microwave-photonic-link`. Clients that scan nested skills can also show `analyze-microwave-photonics`.
2. Paste this prompt into Codex, outside the shell.

   > Use $simulate-microwave-photonic-link to identify the bundled IMDD example, list its three default output files and tell me how to run it without plotting. Do not run it yet.

3. Check that the answer points to `examples/01-imdd-link/simulate.py` and names `summary.json`, `waveform.csv` and `sweep.csv`. For a second test, ask naturally.

   > I have a microwave photonic frequency measurement receiver. Can one VPHS calibration curve cover two input powers? Explain what to check before combining them.

The second answer should address the individual power sweeps and ambiguity across them. If a natural prompt skips the skill, repeat it with `$analyze-microwave-photonics` or the main name. Both entry points depend on the shared root. Include the two outcomes in [routing feedback](../FEEDBACK.md).

## Analyze a filter trace

Run commands from the folder containing the main `SKILL.md`. Save these synthetic data as `trace.csv` in UTF-8. The first column is in MHz and the response is already in dB.

```csv
frequency_MHz,S21_dB
800,-9
900,-4
1000,-2
1100,0
1200,-2
1300,-4
1400,-9
```

```sh
python scripts/check_passband.py trace.csv --response S21_dB --strict
```

The peak is 0 dB. Interpolating at −3 dB gives edges of **0.95 and 1.25 GHz**, a center of **1.10 GHz** and a bandwidth of **0.30 GHz**. The brackets are 0.90–1.00 and 1.20–1.30 GHz. For a rectangular mask choose `--edge midpoint`.

For your own CSV files, replace the sample filenames and use the actual column names. The first command can check `input_power_dBm,output_power_dBm,gain_dB` directly. It also reports the frequency range if `frequency_GHz` is present. The second uses `frequency_GHz,input_power_dBm,VPHS_V,VMAG_V` and keeps each power separate.

```sh
python scripts/check_mwp_export.py link.csv --mode analog --strict
python scripts/check_mwp_export.py sweep.csv --mode detector --group input_power_dBm --strict
```

The tools print JSON. With `--strict`, exit code 2 with JSON indicates warnings. An input error prints a diagnostic to stderr. For a unitless frequency header such as `x`, supply `--frequency x --frequency-unit MHz`. For multiple independent conditions use `--group input_power_dBm channel` when both columns exist. See [data formats and checks](../references/export-analysis.md).

Both tools support `--share` for [public feedback](../FEEDBACK.md). It keeps only the check type, group numbers, counts and warnings. The normal power and detector report includes the basename, headings, group values and measurements. Use `--include-path` for local records that need absolute paths.

## Figures

Install the [optional plotting dependency](../requirements-plot.txt) and ensure Times New Roman Regular and Bold are available. For an isolated environment run `python -m venv .venv` first and replace `python` below with `.\.venv\Scripts\python.exe` on Windows or `./.venv/bin/python` on macOS/Linux.

```sh
python -m pip install -r requirements-plot.txt
python scripts/doctor.py --plot
python examples/01-imdd-link/simulate.py --plot --out imdd-figures
```

The new folder contains the CSV and JSON data plus `imdd.pdf`, `imdd.svg` and `imdd.png`. The PDF embeds the font, the SVG retains text, and the PNG is 600 dpi. Omit `--plot` for calculations alone.

## OptiSystem projects

Start with a working copy of the `.osd` and keep its input files together. In Windows PowerShell 5.1 (`powershell.exe -STA`), follow the [COM guide](../references/optisystem15.md). To plan the check in Codex, try this prompt.

> Use $simulate-microwave-photonic-link to diagnose an empty electrical monitor in OptiSystem 15. Explain how to verify sweep point 3 before running a batch. Leave the project closed.

For a live run, specify the copy, layout, component, port, sweep index and destination. Check the returned sample count, rate and signal before a full sweep.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| No entry in the selector | Check that the folder is one level below `skills/` and contains `SKILL.md`. Open the right project and restart Codex if necessary. |
| Two copies of the same name | Inspect personal and project installations. Keep one copy of the chosen version. |
| Cannot find a script or module | Start at the main skill folder. Keep `scripts/mwp_csv.py` alongside the two CSV tools. |
| Python is unavailable | Try `py -3 --version` on Windows or `python3 --version` on macOS/Linux. Substitute that command for `python` throughout. |
| Output already exists | Choose a new `--out` directory. Previous files are preserved. |
| Plot export fails | Run `python scripts/doctor.py --plot` to check Matplotlib and both font faces. Retry after installing them, or omit `--plot` for data only. |
| Missing or duplicate frequency values | Specify the correct axis and separate channels, settings and sweeps before interpolation. |

Run the local checks with `python -B -m unittest discover -s tests -v`. These tests use temporary data. The [bilingual prompt set](../tests/trigger_cases.csv) provides separate cases for checking skill selection.
