# Link modeling and fault isolation

## Start from the existing chain

- Identify the RF drive and reference planes, modulator and bias, optical processor, detector, electrical load and observation point. Match the requested software and actual hardware.
- Record the relevant wavelength, optical launch and received powers, insertion loss convention, component bandwidth, saturation and noise sources. Track a source setting, a voltage delivered to a load and a detector input as separate quantities.
- For a sinusoid delivering power to a resistive load, use `P_W = 10**((P_dBm - 30)/10)`, `Vpeak = sqrt(2*R*P_W)`, `Vrms = Vpeak/sqrt(2)`, `Vpp = 2*Vpeak`. A matched 50 Ω generator's open-circuit voltage is twice the voltage across the matched load. Check what the simulator's source parameter represents.
- With a modulator, identify which electrode voltage defines Vπ. Verify DC transmission at the chosen bias before adding RF. Check the carrier and sidebands before interpreting detected RF fading.
- With a photodiode, separate mean current and AC signal. Check whether the current drives one load or splits across a matched source and load. Use the detected fundamental to report RF gain. State noise bandwidth and reference plane with noise figures or floors.
- For a runnable loss-only MZM and PIN model with waveform, gain and noise checks, see [IMDD example](../examples/01-imdd-link/README.md).

## Verify sampling and propagation

1. Identify the representation at each monitor (real RF, complex envelope or optical envelope). Check the occupied band including relevant harmonics, LO products and images against the sampled interval. A real baseband record needs a sampling rate above twice the highest retained frequency.
2. Record `Fs`, `N`, `T = N/Fs` and bin spacing `Fs/N`. Use an integer number of periods for a coherent test. Otherwise account for window coherent gain, leakage and equivalent noise bandwidth. Single-sided real spectra double interior bins only. Check time-domain RMS against integrated spectral power.
3. Allow for propagation, settling and reference-path alignment. Remove common delay only if relative delays and the target observable are unchanged. Preserve physical delay in timing measurements.
4. Refine time step and observation window separately. Check stability of the actual observable before large sweeps.

## Locate the first faulty stage

Use a single known tone and the smallest failing configuration. Inspect input, optical modulation, propagation, detector signal and downstream readout in that order. Compare observations with the expected units, level and sign. If possible, bypass only the suspect component.

## Common Failure Modes

- Empty OptiSystem monitors after opening an `.osd`: calculate the selected sweep iteration first; monitor data may not be embedded in generated project files.
- Suspended or floating modulator input: add a valid termination or zero-level source; an entire branch may be skipped.
- Wrong source amplitude convention: verify whether the sine source expects peak, RMS, or peak-to-peak.
- Bias drift or wrong quadrature point: link gain and distortion can look wrong even when the schematic is connected.
- DSB fading interpreted as frequency mapping: check whether two optical sidebands are cancelling at the PD.
- Non-monotonic AD8302 `VPHS`: reduce IF, dispersion, or frequency span, or add a coarse channel.
- Good ideal I/Q but bad hardware-like readout: check detector phase fold, amplitude ratio, saturation, IF tone extraction, and component bandwidth.
