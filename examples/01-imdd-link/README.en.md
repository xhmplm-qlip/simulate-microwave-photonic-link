# IMDD example · From RF drive to receiver SNR

[简体中文](README.md) · [Project overview](../../README.md) · [Installation](../../docs/guide.md)

A continuous-wave laser feeds a quadrature-biased Mach–Zehnder modulator (MZM). The optical signal travels through 10 km of fiber to a PIN photodiode driving one 50 Ω load. Compare the time-domain fundamental with the small-signal solution, then sweep the RF drive to see gain compression.

## Run from the skill root

The commands use Python 3.10+ and its standard library. Use a new `--out` directory for every run. The script creates it once all requested files are ready. An existing directory stops the run and preserves the previous results.

```sh
python examples/01-imdd-link/simulate.py --out imdd-output
python scripts/check_mwp_export.py imdd-output/sweep.csv --mode analog --strict
python examples/01-imdd-link/simulate.py --fiber-km 20 --input-dbm -10 --out imdd-20km
```

| File | Contents |
| --- | --- |
| `summary.json` | Skill version, parameters, operating point, sampling, noise terms and analytical checks |
| `waveform.csv` | 256 samples of drive voltage, optical powers before and after fiber, photocurrent and AC voltage at the load |
| `sweep.csv` | 43 drive powers from −30 through +12 dBm in 1 dB steps |

With Matplotlib and Times New Roman installed, add `--plot` to a simulation command for `imdd.pdf`, `imdd.svg` and `imdd.png`. The PDF embeds the font. The SVG uses editable text and the PNG is 600 dpi.

![Default drive, AC load voltage, RF link gain and signal-to-noise ratio](preview.png)

**Figure 1.** (a) MZM drive. (b) AC voltage across the load. (c) Fundamental gain with the small-signal limit shown by the dashed line. (d) SNR in a 1 MHz equivalent noise bandwidth. Orange circles locate the selected input power. The curves in (c) and (d) connect 43 simulated operating points.

## Model and reference planes

| Component | Default |
| --- | --- |
| Drive | 1 GHz, −10 dBm delivered to 50 Ω, 0.100 V peak |
| CW laser | 10 dBm (10 mW) |
| MZM | 4 V half-wave voltage, 3 dB loss at maximum transmission, half that power at quadrature |
| Fiber | 10 km, 0.2 dB/km attenuation, common delay removed |
| Detector | 0.8 A/W responsivity, ideal current source into one 50 Ω load |
| Noise | 290 K, relative intensity noise (RIN) of −155 dBc/Hz, 1 MHz equivalent bandwidth |
| Sampling | 128 samples per cycle for two cycles, 128 GSa/s |

The model assumes flat device responses over the relevant band and neglects dispersion, chirp, dark current and detector saturation. `--input-dbm` selects the waveform and summary operating point. The power sweep stays fixed. See `Link` in [simulate.py](simulate.py) for other parameters.

Use W, V, A, Ω and Hz in the equations. `Pmax` is the optical power at maximum modulator transmission, `Tf` is the fiber power transmission and `ρ` is the PIN responsivity.

```text
Vpk = sqrt(2 Rin Pin)
v(t) = Vpk cos(2πft)
Pmax = Plaser × 10^(−ILmax/10)
Pmzm(t) = Pmax × [1 + cos(π/2 + πv(t)/Vπ)] / 2
Tf = 10^(−αL/10)
i(t) = ρ Tf Pmzm(t)
Idc = ρ Tf Pmax / 2
Gsmall = (π Idc / Vπ)² Rin RL
```

After DC removal, a coherent sine/cosine projection yields the peak fundamental current `I1pk`. The RF power is `I1pk² RL / 2`. The chosen quadrature slope inverts the waveform. At higher drives some power enters harmonics, so use just the fundamental to compute gain.

The waveform is deterministic. Independent thermal, shot and RIN current noise densities are integrated analytically over the equivalent noise bandwidth `B`. The 2 ns time record is used for the tone projection.

```text
Si = 4 kB T / RL + 2 q Idc + 10^(RIN_dBc_Hz/10) Idc²
Vnoise² = Si B RL²
Pnoise_equiv = Vnoise² / RL
SNR_dB = 10 log10(Pfundamental / Pnoise_equiv)
```

The reported `noise_floor_dBm` is the integrated equivalent noise power across that load. See [Chalmers, section 5.2](https://publications.lib.chalmers.se/records/fulltext/156453.pdf#page=27) and the [RIN measurement note](https://web.ece.ucsb.edu/oewiki/images/7/7a/Lightwave_Signal_Analyzers_Measure_Relative_Intensity_Noise.pdf#page=4) for noise definitions.

## Expected results

| Quantity at the default operating point | Value |
| --- | ---: |
| Mean optical power at the PIN | 1.58114 mW |
| DC photocurrent | 1.26491 mA |
| Fundamental RF power | −36.08430 dBm |
| RF gain | −26.08430 dB |
| Analytical small-signal gain | −26.07760 dB |
| Equivalent noise power in 1 MHz | −102.10561 dBm |
| SNR | 66.02131 dB |

The script checks the mean photocurrent and gain at −30 dBm, where the gain differs from the analytical limit by about 0.000067 dB. The 20 km run adds 2 dB of optical loss and reduces RF power by 4 dB.
