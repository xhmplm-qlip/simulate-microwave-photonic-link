# Analyze an existing export

Resolve scripts relative to the skill root, and pass the actual data path. These commands use Python 3.10+ with the standard library. Input is comma-separated UTF-8 with a header. Work on a copy when mapping vendor headers.

## Choose the observable

| Data | Checks |
| --- | --- |
| Electrical input and output power, gain, noise, spurs | `python scripts/check_mwp_export.py link.csv --mode analog --strict` |
| Measured VPHS, VMAG, I/Q or RMS | `python scripts/check_mwp_export.py sweep.csv --mode detector --group input_power_dBm channel --strict` |
| Frequency response in dB | `python scripts/check_passband.py trace.csv --frequency IF_MHz --response S21_dB --group channel setting --strict` |
| Sampled time trace or complex field | First use the [sampling and spectrum checks](modeling.md). Extract a defined response before running a sweep checker. |

Use only group columns present in the file. Omit `--group` for one trace. In auto mode, phase or detector voltage columns take priority over analog power columns. For mixed tables, explicitly run the relevant mode for each observable.

Analog mode checks each row against a common RF reference. For a power-only table use `input_power_dBm,output_power_dBm,gain_dB`. If the gain column is absent, the checker computes gain from the power pair. Deviations above 0.05 dB are flagged, with a 1e−12 dB allowance for floating-point roundoff. Without a frequency column the report has zero frequency points and null bounds. Keep the actual axis for detector and passband checks.

## Units and traces

- Frequency column prefixes include `frequency`, `rf_frequency`, `frequency_true`, `RF` and `IF`. Supported suffixes are `_Hz`, `_kHz`, `_MHz` and `_GHz`. Results use GHz. For a unitless header pass e.g. `--frequency x --frequency-unit MHz`. If both RF and IF exist, select the axis explicitly.
- For frequency traces, group by all independent settings. The scripts flag common varying condition columns. Include custom columns yourself. Keep sweep direction, seed, runs and held-out data separate. Split a long table before analysis if the same frequency has different physical meanings.
- Detector mode aggregates genuine replicates within each frequency. It checks raw voltage limits first, averages normalized I/Q phasors on the circle, then unwraps in increasing frequency order. Undefined phase, a plateau or sign reversal needs review. An ordered result alone does not establish uniqueness under measurement noise. See [calibration](readout-calibration.md).
- Passband mode expects one sample per frequency per group. Use amplitude or power response in dB relative to a defined reference. It finds the contiguous region around the highest peak. Default edges interpolate in dB at peak minus 3 dB. Use `--edge midpoint` for rectangular masks and quote the crossing brackets as sampling limits. Report absolute peak changes against one common reference.
- Both tools return JSON. With `--strict`, warnings give exit code 2 after JSON is printed. Input errors give exit code 2 with a diagnostic on stderr. For detector or analog reports use `--output report.json` to save the result.

## Sharing a diagnostic

Both tools accept `--share`. It keeps group numbers, counts and diagnostic warnings, omitting filenames, headers, group labels and measurement values. Use it with `--strict` to retain the same exit status. For the power and detector checker, `--output` saves the same JSON as stdout. Its normal report contains the basename. Use `--include-path` only for private local provenance. It conflicts with `--share`.

## Column examples

Generic analog link columns:

```text
frequency_GHz,input_power_dBm,output_power_dBm,gain_dB,noise_floor_dBm,spur_dBc
```

Transfer-function or filter columns:

```text
frequency_GHz,magnitude_dB,phase_deg,group_delay_ps
```

Example AD8302 calibration or evaluation columns:

```text
frequency_GHz,input_power_dBm,VPHS_V,VMAG_V
```

Accepted legacy/ideal detector columns:

```text
frequency_GHz,input_power_dBm,I_V,Q_V,pd_rf_rms_V
```

Useful sweep columns:

```text
sweep_id,scheme,modulation,detection,rf_frequency_GHz,input_power_dBm,
bias_setting,delay_ps,dispersion_ps_nm,filter_setting,seed
```

Useful provenance fields:

```text
simulator,simulator_version,component_version,amplitude_convention,
optical_power_dBm,wavelength_nm,noise_enabled,notes
```

Record the simulator or instrument version, amplitude convention, noise settings, seed, reference plane, bandwidth and substitutions alongside the raw data.
