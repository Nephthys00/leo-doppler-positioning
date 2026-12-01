# Phase 2 — Synthetic signal

## Goal
In this phase we are going to make a synthetic signal and add noise.
Before we get our own real-life signal, we have to test our code on a signal where we know the right answer.

## What I built
**`src/ldp/synth.py`**
- `tone_from_frequency`: returns a tone from a frequency track (the phase is the running sum of the frequency)
- `frequency_per_sample`: interpolates the frequency track (one value per second) to one value per sample
- `add_noise`: adds white Gaussian noise at a chosen SNR
- `add_frequency_error`: adds a frequency bias and a linear drift

**`src/ldp/plots.py`**
- `plot_spectrogram`: draws the spectrogram of the signal (FFT size 4096).
  The colour scale starts at the noise floor, so the signal line is easy to see.
  It can also draw the predicted Doppler curve from Phase 1 on top.

**`scripts/`**
- `simulate_pass.py`: makes the signal of the highest pass in the next 24 hours for my location and shows its spectrogram.
- `make_phase2_figure.py`: makes the fixed figure for this report, with the same pass and example observer as in Phase 1.

## Key concepts
- **Complex baseband (I/Q):** the signal is a complex exponential `x[n] = A · exp(j · φ[n])`.
  I and Q are its real and imaginary parts.
  Because both are kept, positive and negative frequencies can be told apart.
  This is important because half of the Doppler curve is negative.
- **Phase is the integral of frequency:** the instantaneous frequency is `f(t) = (1 / 2π) · dφ/dt`,
  so the phase is the integral of the frequency. In discrete time this is `φ[n] = 2π · cumsum(f) / fs`.
  Using `φ = 2π · f(t) · t` is wrong when the frequency changes:
  its derivative gives `f(t) + t · f'(t)`, which has an extra term.
- **Sample rate:** I used `fs = 48 kHz`, so the signal can cover −24 kHz to +24 kHz.
  The Doppler shift of the ISS at 145.8 MHz is only about ±3.4 kHz, so it fits easily.
  A 10-minute signal has 28.8 million samples and needs about 460 MB of memory.
- **SNR depends on bandwidth:** the noise spreads over all frequencies, but the tone stays at one frequency.
  The FFT splits the 48 kHz band into 4096 small bins (11.7 Hz each).
  Each bin gets only 1/4096 of the noise, but the bin with the tone gets all of the signal.
  This gain is `10 · log10(4096) ≈ 36 dB`, so an SNR of −20 dB per sample becomes about +16 dB inside one bin.
  This is why the line is visible even when the noise is 100 times stronger than the signal.
- **Frequency bias and drift:** the oscillators of the transmitter and of the receiver are not perfect.
  `f_bias` moves the whole Doppler curve up or down, and `f_drift` tilts it slowly over time.
  If we ignore the bias, the zero crossing of the curve moves in time and the position becomes wrong by tens of kilometres.
  The Doppler curve is symmetric, but a bias breaks this symmetry.
  This is why `f_bias` can be solved together with the position in Phase 4.

## Result
![Spectrogram of a synthetic ISS signal](figures/phase2_spectrogram.png)

The figure shows a synthetic ISS signal for the same pass as in Phase 1:
an example observer in Istanbul city centre, peak at 2026-11-24 12:05:38 UTC, peak elevation 65°.
The SNR is −20 dB, the bias is 500 Hz and the drift is 0.5 Hz/s.
The red dashed line is the Doppler curve predicted in Phase 1. The orange line is the synthetic signal.

The orange line is 500 Hz above the prediction at the start and 800 Hz above it at the end
(500 + 0.5 · 600 = 800 Hz), as expected.
It crosses zero about 12 s later than the prediction.
With the ISS moving at 7.66 km/s, this would be a position error of roughly 90 km if the bias were ignored.

I also changed the SNR and looked at the spectrogram:

| SNR per sample (dB) | SNR in one FFT bin (about, dB) | Line visible? |
|---|---|---|
| +10 | +46 | Yes, very bright |
| −10 | +26 | Yes, clear |
| −20 | +16 | Yes, but the middle part is fainter |
| −30 | +6 | Only just; the middle is almost gone |
| −35 | +1 | Only small pieces at the flat ends |
![Spectrograms at four SNR values](figures/phase2_snr_comparison.png)

The middle part fades first. There the frequency changes fastest (about 54 Hz/s),
so during one FFT window (85 ms) the tone moves across several bins and its power is spread out.
At the flat ends the frequency is almost constant, so all the power stays in one bin.

## Tests
I wrote three tests with pytest in `tests/test_synth.py`:
- `add_frequency_error`: with a zero Doppler track, the result starts at 500 Hz and ends at 800 Hz.
- `add_noise`: at −20 dB, the noise power is 100 times the signal power (within 1%).
- `tone_from_frequency`: a constant 1000 Hz tone has its FFT peak at 1000 Hz.

I also broke the code on purpose and saw the test fail, to make sure the tests really check something.

## Assumptions
- The signal is a pure tone with constant amplitude. The real ISS downlink is FM voice,
  so for real data I will choose a satellite with a simple beacon.
- The noise is white and Gaussian.
- The drift is linear in time.
- Ionosphere, multipath and the antenna pattern are ignored.

## Problems and lessons
- At first I did not understand why the line was visible at −20 dB. The answer was the FFT gain:
  the SNR of a signal depends on the bandwidth you look at.
- The default colours of the spectrogram made the line hard to see.
  Starting the colour scale at the noise floor and using the `inferno` colour map fixed this.
- A Doppler curve together with its time can reveal where it was recorded.
  So the report figure uses the example observer, not my real location.

## Time spent
I spent about 3 sessions and again each was approximately 2-3 hours long.
