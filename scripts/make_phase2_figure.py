"""Make the Phase 2 report figure: a synthetic ISS signal over an example observer."""
import numpy as np
import matplotlib.pyplot as plt
from skyfield.api import EarthSatellite, load, wgs84

from ldp.orbit import doppler_shift, observer_geometry
from ldp.plots import draw_spectrogram, plot_spectrogram
from ldp.synth import add_frequency_error, add_noise, frequency_per_sample, tone_from_frequency

# Same fixed pass as the Phase 1 figure: a TLE from 2026-11-23 and a generic public location.
TLE_LINE1 = "1 25544U 98067A   26327.91294507  .00005691  00000+0  10921-3 0  9993"
TLE_LINE2 = "2 25544  51.6322 229.6520 0007379  58.6021 301.5689 15.49568558596519"
DOWNLINK_FREQ_HZ = 145.8e6
FS_HZ = 48_000
HALF_WINDOW_S = 300
SNR_DB = -20.0
BIAS_HZ = 500.0
DRIFT_HZ_PER_S = 0.5
RANDOM_SEED = 42
SNR_LIST_DB = [-10, -20, -30, -35]

ts = load.timescale()
satellite = EarthSatellite(TLE_LINE1, TLE_LINE2, "ISS (ZARYA)", ts)
observer = wgs84.latlon(41.01, 28.98, elevation_m=40.0)  # Istanbul city centre (example)
peak = ts.utc(2026, 11, 24, 12, 5, 38)

track_time_s = np.arange(-HALF_WINDOW_S, HALF_WINDOW_S + 1.0)
_, _, range_rate_m_s = observer_geometry(satellite, observer, peak + track_time_s / 86400)
track_freq_hz = doppler_shift(DOWNLINK_FREQ_HZ, range_rate_m_s)
measured_freq_hz = add_frequency_error(track_time_s, track_freq_hz, BIAS_HZ, DRIFT_HZ_PER_S)

freq_hz = frequency_per_sample(track_time_s, measured_freq_hz, FS_HZ)
signal = tone_from_frequency(freq_hz, FS_HZ)
rng = np.random.default_rng(RANDOM_SEED)
noisy_signal = add_noise(signal, SNR_DB, rng)

title = ("Synthetic ISS signal over an example observer (Istanbul), peak 2026-11-24 12:05:38 UTC\n"
         f"SNR {SNR_DB:.0f} dB, bias {BIAS_HZ:.0f} Hz, drift {DRIFT_HZ_PER_S} Hz/s")
fig = plot_spectrogram(noisy_signal, FS_HZ, track_time_s[0], track_time_s, track_freq_hz, title)
fig.savefig("docs/figures/phase2_spectrogram.png", dpi=150)
print("Saved docs/figures/phase2_spectrogram.png")

# Second figure: the same signal at four SNR values
fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True, sharey=True)
for ax, snr_db in zip(axes.flat, SNR_LIST_DB):
    rng = np.random.default_rng(RANDOM_SEED)
    draw_spectrogram(ax, add_noise(signal, snr_db, rng), FS_HZ, track_time_s[0])
    ax.set_title(f"SNR {snr_db} dB per sample")
    ax.label_outer()

fig.suptitle("Synthetic ISS signal at different SNRs (colour scale: noise floor to +20 dB)")
fig.tight_layout()
fig.savefig("docs/figures/phase2_snr_comparison.png", dpi=100)
print("Saved docs/figures/phase2_snr_comparison.png")