# Microwave photonic link design

Start from the RF range, signal bandwidth, available optical power, allowed components, receiver and requested metric. Use a minimal chain that satisfies those constraints. Compare alternatives on the same reference planes, bandwidth and operating points.

## Classification Axes

Classify a microwave photonic link by four axes before choosing equations or scripts:

1. Electro-optic modulation: direct laser modulation, external intensity modulation, phase modulation, frequency modulation, IQ/DPMZM SSB, or comb/multi-carrier modulation.
2. Optical-domain processing: plain fiber transport, delay line, dispersion, FBG/filter, interferometer, WDM/comb routing, optical mixing, nonlinear conversion, or integrated photonic processor.
3. Detection/readout: direct PD, balanced PD, filter-assisted PM-to-IM, interferometric detection, coherent/heterodyne receiver, RF power/phase detector, AD8302-like detector, or DSP receiver.
4. Target function: RF transport, remoting, filtering, phase shifting, delay/true-time-delay, frequency conversion, beamforming, sensing, IFM, phase noise measurement, amplitude/phase/AOA estimation, or joint measurement.

Choose dispersive IFM only for measurement tasks where the calibrated mapping supports the required range.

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

- For direct modulation, compare the laser bandwidth, chirp and linearity against the link requirements.
- Use external-modulation IMDD for a stable generic analog link baseline.
- Use SSB+C when DSB fading or sideband ambiguity would corrupt the target metric.
- Use PM with filter/interferometer detection when optical intensity stability and linearity matter, and the filter/interferometer can be controlled.
- Consider coherent/heterodyne detection when the task needs vector field recovery, high sensitivity, long reach, or DSP-enabled compensation.
- Use optical filters, delay lines, dispersion, or comb taps only when they implement the target function; otherwise leave them out.
- For measurement links, define whether the inverse map is single-valued before claiming unknown-signal measurement.

## Suggested Simulator Blocks

Generic analog link:

```text
RF source -> EO modulator -> optical transport/processor -> PD or coherent receiver
  -> RF load / spectrum analyzer / detector / DSP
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

For parameter checks see [modeling](modeling.md), for measurement blocks and equations see [calibration](readout-calibration.md), and for mixing or channel mapping see [conversion](frequency-conversion.md).
