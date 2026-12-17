# Frequency converters, Weaver and channelizers

Apply these checks to analytical, numerical and simulator-based chains. Identify the target RF, each LO and IF, sideband choice and observation port first.

1. Derive the signed I+jQ frequency, phase convention and port map. Enumerate all RF inputs reaching a given real IF through every mixer, including secondary images. Map each fixed filter back to input frequency. Compute the passband midpoint separately from its width.
2. Validate single-tone sign and I/Q phase, then inject equal target-only and image-only probes at the same IF. Measure both at the **same output port**. For the image rejection ratio in dB use `20 log10[(Aout,t/Ain,t)/(Aout,i/Ain,i)]`. For power ratios use `10 log10` instead. Use distinct offsets or coded probes for simultaneous reception. Equal-frequency coherent sums cannot identify leakage independently.
3. Choose a coherent FFT grid for inputs, all LOs and their products. Report Fs, N, bin spacing and probe step. Use separate runs if input bins alias, intermodulate or normalize differently. Sample both sides of each edge and check the actual input spectrum. Distinguish single-channel width, channel spacing and contiguous aggregate coverage.
4. For rectangular filters quote edge brackets or their midpoints. For smooth filters estimate crossings relative to each trace's peak and report absolute peak change against one common reference. Check group delay for waveform fidelity. Test finite roll-off and deliberate I/Q errors before using deep ideal nulls as performance evidence.
5. A pair of ideal CW line banks models selected comb teeth. List the omitted comb dynamics, noise and shared-oscillator assumptions. Separate actual photonic/electrical blocks from Python post-processing.

Report the requested conversion gain or loss, LO leakage, spurs, channel overlap or blind zones. Tie claims of feasibility to at least one practical impairment and state the numerical or measurement floor on rejection.
