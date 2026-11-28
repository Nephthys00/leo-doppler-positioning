# Phase 1 — Orbit and Doppler prediction

## Goal
Predict the Doppler shift of a satellite signal for a given observer and time,
and find when the satellite passes over the observer.

## What I built
**`src/ldp/orbit.py`**
- `fetch_tle`: loads a TLE from a local file and downloads a new one from CelesTrak if the file is older than one day.
- `setup_from_config`: builds the timescale, the satellite and the observer from the config files.
- `observer_geometry`: returns the elevation (deg), range (m) and range rate (m/s) of the satellite seen from the observer.
- `doppler_shift`: returns the Doppler shift (Hz) for a given transmit frequency and range rate.
- `find_passes`: returns the rise, peak and set times of each pass above a minimum elevation.

**`src/ldp/config.py`**
- `load_config`: reads `default.yaml` and overrides it with `local.yaml`, which holds my real location and is not in the repository.

**`src/ldp/plots.py`**
- `plot_pass_curves`: draws elevation and Doppler shift against time.

**`scripts/`**
- `predict_passes.py`: prints the passes in the next 24 hours.
- `plot_pass.py`: plots the highest pass in the next 24 hours.
- `make_phase1_figure.py`: makes the fixed figure for this report.

## Key concepts
- **Range rate** is the time derivative of the distance between the observer and the satellite.
  It is negative when the satellite is approaching and positive when it is moving away.
- **Doppler shift:** `Δf = −f0 · v_r / c`. An approaching satellite is heard at a higher frequency.
- **Closest approach (TCA):** the range is at its minimum, the range rate is zero, and so the Doppler shift is zero.
- **The shape of the Doppler curve carries the position information.**
  The time of the zero crossing tells where the observer is along the satellite track.
  The steepness at the zero crossing tells how close the satellite passed:
  the steepest slope is about `(f0 / c) · v² / d_min`.

## Result
![Doppler curve of an ISS pass](figures/phase1_doppler_curve.png)

The figure shows a real ISS pass over an example observer (Istanbul city centre)
on 2026-11-24, with a peak elevation of 65° at 12:05:38 UTC.
The satellite was above the horizon for about 11 minutes and its closest distance was 457 km.
The Doppler shift goes from about +3.3 kHz to −3.3 kHz and crosses zero exactly at the peak.

The ISS downlink is 145.8 MHz. The sanity numbers in the project plan are given for 437 MHz,
so I scaled my results by 437 / 145.8 ≈ 3.0:

| Quantity | At 145.8 MHz | Scaled to 437 MHz | Expected at 437 MHz |
|---|---|---|---|
| Maximum shift | ±3.35 kHz | ±10 kHz | about ±11 kHz |
| Steepest slope | 54 Hz/s | 162 Hz/s | about 164 Hz/s |

The results agree with the expected values.

I also checked the meaning of range rate by hand: I ran the script twice, 59 s apart.
The range decreased by 402 km, and range rate × 59 s also gave about 402 km.

## Tests
I wrote five tests with pytest:
- Three tests for `doppler_shift`: the value for a known case, zero shift without radial motion,
  and the opposite sign when the satellite is moving away.
- The range rate is negative just before the closest approach and positive just after it.
- The steepest Doppler slope is within a factor of two of `(f0 / c) · v² / d_min`.

The tests use a fixed TLE, a fixed example observer and a fixed time.
This way they give the same result every time and do not need the internet or my real location.

## Assumptions
- Ionospheric effects and multipath are ignored. They are small at UHF/VHF for this purpose.
- The transmit frequency is assumed to be exactly known.
  In reality it has an unknown offset, which will be solved as `f_bias` in Phase 4.

## Problems and lessons
- CelesTrak was unavailable several times (timeout, HTTP 500, HTTP 503).
  The local TLE cache and error handling kept the programs working.
- Some bugs were silent: the program ran but gave wrong results
  (for example, computing the elevation at rise instead of at the peak).
  This showed me why automated tests are useful.
- My real location is stored only in `config/local.yaml`, which is ignored by git.
  Once I typed it into the example file by mistake; it was caught before any commit.
- At first the scripts had ISS-specific names and paths. I moved the setup into one function,
  so now I can switch to another satellite by changing only `default.yaml`.


## Time spent
I spent like 3 sessions and each approximately 2-3 hours long.