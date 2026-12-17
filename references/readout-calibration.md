# Measurement, calibration and inversion

## Pick the physical readout

For IFM, amplitude, phase or AOA measurements, identify which observables will actually be present. Use the hardware voltages for a hardware-facing result. Keep ideal I/Q as a named reference. Preserve separate source and detector input powers and separate calibrations when power or bias shifts the mapping.

SSB+C IFM branch:

```text
RF source -> RF splitter
  -> RF drive amp -> 90 deg hybrid -> dual-drive MZM / IQ modulator
CW laser -> modulator -> dispersive element -> PIN PD -> RF BPF
RF splitter reference -> delay/phase trim -> 0/90 deg LO
PD RF -> detector: I/Q mixers or AD8302 model
PD RF -> RF RMS/power readout for amplitude calibration
```

AOA or gain-ratio branch:

```text
antenna/sum-difference or optical SUM/DIFF encoder
  -> gain or ratio detector, often VMAG-like
phase/frequency branch -> phase detector, often VPHS-like
```

## Dispersion and phase conventions

Total dispersion:

```text
D_total_ps_nm = D_coeff_ps_nm_km * L_km
D_coeff_ps_nm_km = D_total_ps_nm / L_km
```

SSB+C dispersive phase mapping:

```text
phi(f) = phi0 + Delta_tau * Omega
       + (beta2 * L / 2) * Omega^2
       + (beta3 * L / 6) * Omega^3 + ...
Omega = 2*pi*f_RF
```

Magnitudes of wavelength shift and IF phase sensitivity near `lambda_nm` (use the actual IF in GHz):

```text
delta_lambda_nm_per_GHz = (lambda_nm^2 / c_nm_per_ps) * 1e-3
c_nm_per_ps = 299792.458
delay_ps_per_GHz = abs(D_total_ps_nm) * delta_lambda_nm_per_GHz
phase_deg_per_GHz = 360 * IF_GHz * delay_ps_per_GHz / 1000
```

The wavelength derivative with respect to increasing optical frequency is negative. Use the selected sideband, dispersion sign, reference subtraction and phasor convention for signed slopes. The IF delay sensitivity and the directly detected RF beat phase above correspond to different readouts.

## AD8302 nominal readout

Use the measured transfer when available. For a first-order model, fold the relative phase to 0–180° before scaling. For example, 190° and 170° give the same nominal output. A sweep crossing 0° can fold even if the total span is less than 180°.

```pycon
>>> def ad8302_nominal(phase_deg, gain_db):
...     folded = abs((phase_deg + 180.0) % 360.0 - 180.0)
...     vphs = 1.8 - 0.01 * folded
...     vmag = min(1.8, max(0.0, 0.9 + 0.03 * gain_db))
...     return vphs, vmag
>>> [round(ad8302_nominal(d, 0)[0], 3) for d in (0, 170, 180, 190, 360, -170)]
[1.8, 0.1, 0.0, 0.1, 1.8, 0.1]
>>> [round(ad8302_nominal(90, g)[1], 3) for g in (-40, -10, 0, 10, 40)]
[0.0, 0.6, 0.9, 1.2, 1.8]

```

Here `gain_db` is INPA relative to INPB. The ideal endpoints approximate the transfer. Use the [AD8302 datasheet, pp. 16–17](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8302.pdf#page=16) for sign, slope and dead zones.

## Decide whether inversion is justified

1. Separate independent traces by power, bias, direction, channel and calibration/evaluation split. Check raw repeats for saturation and scatter before averaging. See [CSV checks](export-analysis.md).
2. For complex I/Q, unwrap along a known ordered sweep only when the expected phase step is below 180°. For folded VPHS, identify the physical branch directly. Do not unwrap a scalar voltage as a complex phase.
3. Test strict ordering, slopes relative to noise, repeated outputs and collisions across any conditions unknown during inference. Distinguish a finite lookup table from interpolation across a continuous band. If ambiguous, restrict the range or use an independently observed coarse channel, calibrated second readout or Vernier method.
4. Fit on calibration points. Evaluate at held-out frequencies or independent runs, covering the claimed power range. Report the error distribution, bias, worst cases and ambiguous or rejected points. Label training residuals separately.
