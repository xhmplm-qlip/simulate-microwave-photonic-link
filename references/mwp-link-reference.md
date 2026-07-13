# Microwave Photonic Link Reference

## Classification Axes

Classify a microwave photonic link by four axes before choosing equations or scripts:

1. Electro-optic modulation: direct laser modulation, external intensity modulation, phase modulation, frequency modulation, IQ/DPMZM SSB, or comb/multi-carrier modulation.
2. Optical-domain processing: plain fiber transport, delay line, dispersion, FBG/filter, interferometer, WDM/comb routing, optical mixing, nonlinear conversion, or integrated photonic processor.
3. Detection/readout: direct PD, balanced PD, filter-assisted PM-to-IM, interferometric detection, coherent/heterodyne receiver, RF power/phase detector, AD8302-like detector, or DSP receiver.
4. Target function: RF transport, remoting, filtering, phase shifting, delay/true-time-delay, frequency conversion, beamforming, sensing, IFM, phase noise measurement, amplitude/phase/AOA estimation, or joint measurement.

Do not treat dispersion IFM as the default. It is one branch in the broader MWP design space.

## Major Structure Families

| Family | Typical chain | Strengths | Main risks | Good fit |
|---|---|---|---|---|
| Direct-modulation IMDD | RF -> directly modulated laser -> fiber -> PD | Few parts, low cost, easy RoF baseline | Laser chirp, RIN, bandwidth and linearity limits | Low-cost radio-over-fiber, short links, first sanity checks |
| External-modulation IMDD | CW laser -> MZM/EAM -> fiber/processor -> PD | More controllable bias, bandwidth, gain, noise, and linearity | MZM bias drift, Vpi drive demand, nonlinear distortion, PD saturation | General analog optical links, antenna remoting, radar/communication distribution |
| DSB direct detection | RF -> MZM DSB+C -> optical path -> PD | Simple external-modulation baseline | Dispersion fading, sideband cancellation, phase flips | Control experiment, fading studies, amplitude comparison |
| SSB+C direct detection | RF -> IQ/DPMZM SSB+C -> optical path/filter/dispersion -> PD | Avoids DSB fading; useful for phase or power mapping | Bias and sideband suppression sensitive; OSA validation required | Dispersive IFM, calibrated phase mapping, wideband analog links where fading must be suppressed |
| Phase modulation with filter/interferometer detection | RF -> phase modulator -> MZI/FBG/filter/balanced PD | High optical power stability; good linearity potential | Filter slope and interferometer stability dominate | High-performance analog links, phase shifters, filters, sensing |
| FM-to-IM detection | Optical FM source/modulator -> frequency discriminator/filter -> PD | High modulation efficiency potential | Discriminator linearity and residual IM sensitivity | Research low-noise links, compact/integrated discriminator links |
| Coherent or heterodyne link | Modulated optical signal + optical LO -> coherent receiver/DSP or OPLL -> RF/baseband | Preserves optical field information; high sensitivity and vector capability | LO, phase lock, laser phase noise, DSP complexity | Long reach, vector RoF, high-fidelity links, advanced sensing |
| Optical frequency conversion/mixing | RF/LO modulation plus optical filtering or beating -> PD output at converted RF/IF | Wideband mixing and isolation possible | Spurs, image rejection, bias drift, conversion loss | Photonic downconversion, channelization, RF front-end simplification |
| Photonic filter/delay/beamforming | Multi-tap delay lines, WDM/comb taps, tunable filters, true-time-delay | Reconfigurable RF filtering and broadband beam squint control | Tap error, loss, dispersion, calibration burden | RF filters, phased arrays, beamforming networks |
| Measurement-specific MWP | Delay/dispersion/interferometer/channelized/ACF structures -> calibrated detector | Can measure very wideband unknown RF signals | Ambiguity, dynamic range, calibration transfer, integration | IFM, phase noise, spectrum sensing, amplitude/phase/AOA measurement |

## Architecture Selection Rules

- Use direct-modulation IMDD only when simplicity matters more than maximum linearity or bandwidth.
- Use external-modulation IMDD for a stable generic analog link baseline.
- Use SSB+C when DSB fading or sideband ambiguity would corrupt the target metric.
- Use PM with filter/interferometer detection when optical intensity stability and linearity matter, and the filter/interferometer can be controlled.
- Use coherent/heterodyne detection only when the task needs vector field recovery, high sensitivity, long reach, or DSP-enabled compensation.
- Use optical filters, delay lines, dispersion, or comb taps only when they implement the target function; otherwise leave them out.
- For measurement links, define whether the inverse map is single-valued before claiming unknown-signal measurement.

## Useful Equations and Unit Checks

RF power to sine source peak voltage for a 50 ohm source:

```text
Vpeak = sqrt(2 * R * 10^((PdBm - 30)/10))
```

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

Frequency-offset wavelength shift near `lambda_nm`:

```text
delta_lambda_nm_per_GHz = (lambda_nm^2 / c_nm_per_ps) * 1e-3
c_nm_per_ps = 299792.458
delay_ps_per_GHz = abs(D_total_ps_nm) * delta_lambda_nm_per_GHz
phase_deg_per_GHz = 360 * IF_GHz * delay_ps_per_GHz / 1000
```

Default AD8302-like scaling, only when no better component model is provided:

```text
VPHS ~= clip(1.8 - 0.01 * abs(phase_deg), 0, 1.8)
VMAG ~= clip(0.9 + 0.03 * gain_dB, 0, 1.8)
```

For AD8302, a phase span above 180 deg folds unless a coarse, Vernier, segmented, or channelized method resolves the ambiguity.

## Suggested Simulator Blocks

Generic analog link:

```text
RF source -> EO modulator -> optical transport/processor -> PD or coherent receiver
  -> RF load / spectrum analyzer / detector / DSP
```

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

Photonic filter/delay branch:

```text
RF -> modulator -> multi-tap optical delay/filter/comb processor -> balanced/direct PD
  -> RF transfer-function measurement
```

Coherent branch:

```text
RF -> optical modulation -> fiber/processor -> optical hybrid + LO + balanced PDs
  -> DSP / phase recovery / vector RF reconstruction
```

## Data Contracts

Generic analog link columns:

```text
frequency_GHz,input_power_dBm,output_power_dBm,gain_dB,noise_floor_dBm,spur_dBc
```

Transfer-function or filter columns:

```text
frequency_GHz,magnitude_dB,phase_deg,group_delay_ps
```

Minimum calibration/evaluation columns for AD8302 processing:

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

## Validation Checklist

- Confirm the optical spectrum matches the intended modulation family: direct/IM, DSB, SSB, PM sidebands, comb lines, or coherent carrier/LO.
- Verify modulator bias, Vpi, amplitude convention, impedance, and drive level.
- Check receiver bandwidth, load, shot/thermal/RIN/noise settings, and saturation/clipping.
- For IMDD links, report RF gain, noise figure or noise floor, compression/SFDR when available, and spurs.
- For filters/delay/beamforming, report magnitude, phase, group delay, tap errors, and passband/stopband behavior.
- For frequency conversion, report conversion gain/loss, image rejection, LO leakage, and spur products.
- For measurement links, verify the calibrated inverse map is single-valued over the claimed range.
- Separate calibration and measurement data. Do not estimate accuracy from the same grid used to fit the inverse mapping.
- State when a result is synthetic, ideal-detector-derived, or exported from simulator monitors.

## Common Failure Modes

- Empty OptiSystem monitors after opening an `.osd`: calculate the selected sweep iteration first; monitor data may not be embedded in generated project files.
- Suspended or floating modulator input: add a valid termination or zero-level source; an entire branch may be skipped.
- Wrong source amplitude convention: verify whether the sine source expects peak, RMS, or peak-to-peak.
- Bias drift or wrong quadrature point: link gain and distortion can look wrong even when the schematic is connected.
- DSB fading interpreted as frequency mapping: check whether two optical sidebands are cancelling at the PD.
- Non-monotonic AD8302 `VPHS`: reduce IF, dispersion, or frequency span, or add a coarse channel.
- Good ideal I/Q but bad hardware-like readout: check detector phase fold, amplitude ratio, saturation, IF tone extraction, and component bandwidth.
